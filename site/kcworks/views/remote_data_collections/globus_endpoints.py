"""Views for Globus Transfer / GCS remote data collection endpoints."""

from typing import Any
from urllib.parse import quote

import requests
from flask import Response, current_app, jsonify, request
from flask.views import View
from flask_login import current_user, login_required
from invenio_base.utils import obj_or_import_string
from invenio_oauthclient.models import RemoteAccount, RemoteToken
from invenio_oauthclient.proxies import current_oauthclient

from kcworks.services.remote_data_collections.errors import (
    GlobusAuthRequiredError,
    GlobusClientError,
    GlobusConsentRequiredError,
    GlobusForbiddenError,
    GlobusRequestFailedError,
    ProviderError,
)
from kcworks.services.remote_data_collections.globus_api import (
    GlobusAPIOAuthSettingsHelper as GlobusHelper,
)
from kcworks.services.remote_data_collections.scopes import gcs_token_type
from kcworks.services.remote_data_collections.transfer_endpoint import (
    GCP_HOST_SENTINEL,
    is_globus_uuid,
    normalize_transfer_endpoint,
)


def _user_in_audience_group(group_name: str | None) -> bool:
    """Whether the current user has the named Invenio role/group.

    Args:
        group_name: Role name from `ui.audience_group` (e.g. `network---MSU`).

    Returns:
        True if the user has that role.
    """
    if not group_name:
        return False
    roles = getattr(current_user, "roles", None) or []
    return any(getattr(role, "name", None) == group_name for role in roles)


def _resolve_configured_server_access(
    *,
    endpoint_config: dict[str, Any],
    netid: str,
    remote_account: Any,
) -> tuple[str, str | None]:
    """Decide enabled / disabled / hidden for a configured institutional server.

    Args:
        endpoint_config: One `GLOBUS_MAPPED_COLLECTIONS` entry.
        netid: User NetID for the access-check callable.
        remote_account: Globus `RemoteAccount` row.

    Returns:
        `(server_access, access_denied_message, access_denield_label)` where
        `server_access` is `enabled`, `disabled`, or `hidden`.
    """
    check_path = endpoint_config.get("check_server_access")
    if not check_path:
        return "enabled", None, None

    try:
        check_fn = obj_or_import_string(check_path)
        result = check_fn(
            netid=netid,
            endpoint_config=endpoint_config,
            remote_account=remote_account,
        )
        is_eligible = (
            # False  # for testing
            bool(result.get("is_eligible")) if isinstance(result, dict) else False
        )
    except ProviderError as err:
        current_app.logger.warning(
            "Configured server access check failed for %s: %s",
            endpoint_config.get("id"),
            err,
        )
        is_eligible = False
    except Exception as err:  # noqa: BLE001 — gate must not break endpoints list
        current_app.logger.exception(
            "Unexpected error in server access check for %s: %s",
            endpoint_config.get("id"),
            err,
        )
        is_eligible = False

    if is_eligible:
        return "enabled", None, None

    ui = endpoint_config.get("ui") or {}
    message = ui.get("access_denied_message") or (
        "For access to this storage server, contact the administrators."
    )
    label = ui.get("access_denied_label") or ("Not authorized")
    if _user_in_audience_group(ui.get("audience_group")):
        return "disabled", message, label
    return "hidden", None, None


def _configured_mapped_collections() -> dict[str, dict[str, Any]]:
    """Index `GLOBUS_MAPPED_COLLECTIONS` by mapped collection UUID.

    Returns:
        Mapping of mapped collection id to its config entry.
    """
    indexed: dict[str, dict[str, Any]] = {}
    configured = current_app.config.get("GLOBUS_MAPPED_COLLECTIONS") or {}
    for config_info in configured.values():
        mapped_id = config_info.get("id")
        if mapped_id:
            indexed[mapped_id] = config_info
    return indexed


def _resolve_required_prefix(
    subfolder_creation: dict[str, Any],
    netid: str,
) -> str | None:
    """Resolve `subfolder_creation.required_prefix`, substituting `{username}`.

    Returns:
        Resolved prefix string, or `None`.
    """
    prefix = subfolder_creation.get("required_prefix")
    if not prefix or ("{username}" in prefix and not netid):
        return None
    return prefix.replace("{username}", netid)


def _apply_configured_collection_fields(
    ep: dict[str, Any],
    config_info: dict[str, Any],
    *,
    netid: str = "",
) -> None:
    """Copy registry UI fields from a mapped-collection config entry onto `ep`.

    Args:
        ep: Endpoint or collection document being returned to the deposit UI.
        config_info: Matching `GLOBUS_MAPPED_COLLECTIONS` entry.
        netid: Parsed institutional NetID / Globus username for resolving
            `subfolder_creation.required_prefix`.
    """
    ep["container_term"] = config_info.get(
        "container_term", ep.get("container_term") or "Folder"
    )
    if config_info.get("domain"):
        ep["domain"] = config_info["domain"]
    if config_info.get("portal_url"):
        ep["portal_url"] = config_info["portal_url"]
    if config_info.get("docs_url"):
        ep["docs_url"] = config_info["docs_url"]
    if config_info.get("subfolder_creation"):
        subfolder = config_info["subfolder_creation"].copy()
        resolved_prefix = _resolve_required_prefix(subfolder, netid)
        if resolved_prefix:
            subfolder["required_prefix"] = resolved_prefix
        else:
            subfolder.pop("required_prefix", None)
        ep["subfolder_creation"] = subfolder
    ui = config_info.get("ui") or {}
    if ui:
        ep["ui"] = ui


class GlobusEndpointInfo(View):
    """Display information about the user's Globus endpoints."""

    decorators = [login_required]

    def dispatch_request(self) -> Response | tuple[Response, int]:
        """Send a Globus Transfer API request for owned collection endpoints.

        This returns endpoints of five types:

        - GCSv5_endpoint: Host server install (admin/config) (non_functional: true)
        - GCSv5_mapped_collection: Institutional gateway mapped to local accounts
        - GCSv5_guest_collection: Shared overlay on a path under a mapped collection
        - GCP_mapped_collection: Globus Connect Personal (laptop/etc.)
        - GCP_guest_collection: Share created from GCP

        Returns:
            Response: JSON containing the API response.

        Raises:
            GlobusAuthRequiredError: if the user lacks a RemoteAccount with "globus_id"
                in the extra_data, or if the Globus request returns 401
            GlobusForbiddenError: if the Globus request returns 403 Forbidden
            GlobusRequestFailedError: if the Globus request returns 5xx
            GlobusClientError: if the Globus request returns another 4xx
        """
        endpoint_data = []
        user_id = current_user.get_id()

        globus_remote = current_oauthclient.oauth.remote_apps["globus"]
        client_id = globus_remote.consumer_key
        remote_account = RemoteAccount.get(user_id=user_id, client_id=client_id)
        if not remote_account or "globus_id" not in remote_account.extra_data:
            raise GlobusAuthRequiredError(
                "Globus account not linked or missing Globus user ID."
            )

        globus_user_id = remote_account.extra_data["globus_id"]
        netid = remote_account.extra_data.get("username", "")

        endpoint_search_url = GlobusHelper.transfer_endpoints_url(globus_user_id)

        transfer_token = RemoteToken.get(
            user_id=user_id,
            client_id=client_id,
            token_type="transfer",
        )
        if not transfer_token:
            raise GlobusAuthRequiredError(
                f"Globus Transfer Token not found for user {user_id}. Please "
                "disconnect and reconnect the user's Globus account."
            )

        response = globus_remote.get(endpoint_search_url, token=transfer_token.token())
        current_app.logger.debug(f"response status code: {response.status}")
        current_app.logger.debug(f"response.data {response.data}")
        response_message = (
            response.data.get("message", "Unknown error")
            if isinstance(response.data, dict)
            else "Unknown error"
        )
        if response.status == 401:
            raise GlobusAuthRequiredError(
                f"Globus Transfer API returned {response.status} even though "
                "the stored token was sent."
            )
        if response.status == 403:
            raise GlobusForbiddenError(
                f"Globus Transfer API endpoints search returned {response.status} "
                f"even though stored token was sent: {response_message}"
            )
        if response.status >= 500:
            raise GlobusRequestFailedError(
                f"Globus Transfer API endpoints search failed with status code "
                f"{response.status}: {response_message}"
            )
        if response.status != 200:
            raise GlobusClientError(
                response.status,
                "Globus Transfer API endpoints search returned "
                f"{response.status}: {response_message}",
            )

        data = response.data
        current_app.logger.debug("endpoint response data: %s", data)
        endpoint_data = data.get("DATA", []) if isinstance(data, dict) else []

        static_endpoints = current_app.config.get("GLOBUS_MAPPED_COLLECTIONS", {})
        access_by_mapped_id: dict[str, tuple[str, str | None]] = {}
        for _, config_info in static_endpoints.items():
            mapped_id = config_info.get("id")
            if not mapped_id:
                continue
            access_by_mapped_id[mapped_id] = _resolve_configured_server_access(
                endpoint_config=config_info,
                netid=netid,
                remote_account=remote_account,
            )

        for ep in endpoint_data:
            current_app.logger.error(ep)
            ep_id = ep.get("id")
            ep["container_term"] = "Folder"
            for _, config_info in static_endpoints.items():
                if config_info.get("id") == ep_id:
                    _apply_configured_collection_fields(ep, config_info, netid=netid)
                    access, denied_msg, denied_lbl = access_by_mapped_id.get(
                        ep_id, ("enabled", None)
                    )
                    ep["server_access"] = access
                    if denied_msg:
                        ep["access_denied_message"] = denied_msg
                    if denied_lbl:
                        ep["access_denied_label"] = denied_lbl
                    break

        for _, ep_info in static_endpoints.items():
            mapped_id = ep_info["id"]
            access, denied_msg, denied_label = access_by_mapped_id.get(
                mapped_id, ("enabled", None)
            )
            if access == "hidden":
                # Drop any search hit we already enriched as hidden.
                endpoint_data = [
                    ep for ep in endpoint_data if ep.get("id") != mapped_id
                ]
                continue
            if not any(ep.get("id") == mapped_id for ep in endpoint_data):
                synthetic = {
                    "id": mapped_id,
                    "display_name": ep_info["display_name"],
                    "entity_type": "GCSv5_mapped_collection",
                    "non_functional_endpoint_id": ep_info.get("host_id"),
                    "non_functional_endpoint_display_name": ep_info.get(
                        "host_display_name"
                    ),
                    "server_access": access,
                }
                _apply_configured_collection_fields(synthetic, ep_info, netid=netid)
                if denied_msg:
                    synthetic["access_denied_message"] = denied_msg
                if denied_label:
                    synthetic["access_denied_label"] = denied_label
                endpoint_data.append(synthetic)

        return jsonify({
            "endpoints": endpoint_data,
            "has_token": True,
            "netid": netid,
        }), 200


class GlobusFolderLS(View):
    """API view to fetch directory contents dynamically."""

    decorators = [login_required]

    def dispatch_request(
        self, *args: Any, **kwargs: Any
    ) -> Response | tuple[Response, int]:
        """Send the API request to fetch Globus directory contents.

        Returns:
            Response: JSON containing the directory listing.

        Raises:
            GlobusAuthRequiredError: if no Globus RemoteAccount/token exists, or
                Globus returns 401.
            GlobusForbiddenError: if Globus returns 403.
            GlobusRequestFailedError: if Globus returns 5xx.
            GlobusClientError: if Globus returns another 4xx.
            ProviderError: if a configured institutional `list_root` callable fails.
        """
        endpoint_id = kwargs.get("endpoint_id") or (args[0] if args else None)
        if not endpoint_id:
            return jsonify({"error": "Missing endpoint_id"}), 400

        path = request.args.get("path", "/")

        remote_account = RemoteAccount.query.filter_by(
            user_id=current_user.get_id()
        ).first()
        if not remote_account:
            raise GlobusAuthRequiredError(
                "Globus remote account not linked for this user."
            )

        static_endpoints = current_app.config.get("GLOBUS_MAPPED_COLLECTIONS", {})
        endpoint_config = next(
            (ep for key, ep in static_endpoints.items() if ep.get("id") == endpoint_id),
            None,
        )

        if endpoint_config and endpoint_config.get("list_root") and path == "/":
            netid_full = remote_account.extra_data.get("username", "")
            netid = netid_full.split("@")[0] if "@" in netid_full else netid_full
            list_root = obj_or_import_string(endpoint_config["list_root"])
            try:
                mapped_data = list_root(
                    netid=netid,
                    endpoint_config=endpoint_config,
                    remote_account=remote_account,
                )
            except ProviderError:
                raise
            return jsonify(mapped_data)

        transfer_token = RemoteToken.get(
            user_id=current_user.get_id(),
            client_id=remote_account.client_id,
            token_type="transfer",
        )
        if not transfer_token:
            raise GlobusAuthRequiredError("No transfer token found for user.")

        path_string = quote(path.lstrip("/"), safe="")
        ls_url = GlobusHelper.transfer_ls_url(endpoint_id, path_string)

        headers = {"Authorization": f"Bearer {transfer_token.access_token}"}
        ls_res = requests.get(ls_url, headers=headers)

        if ls_res.status_code == 200:
            data = ls_res.json().get("DATA", [])
            current_app.logger.debug("LS data: %s", data)
            return jsonify(data)

        details = _globus_response_details(ls_res)

        if ls_res.status_code == 401:
            raise GlobusAuthRequiredError(
                f"Globus Transfer API returned 401 for endpoint ls. Response: {details}"
            )
        if ls_res.status_code == 403:
            raise GlobusForbiddenError(
                f"Globus Transfer API returned 403 for endpoint ls. Response: {details}"
            )
        if ls_res.status_code >= 500:
            raise GlobusRequestFailedError(
                "Globus Transfer API returned "
                f"{ls_res.status_code} for endpoint ls. Response: {details}"
            )

        raise GlobusClientError(
            ls_res.status_code,
            "Globus Transfer API returned "
            f"{ls_res.status_code} for endpoint ls. Response: {details}",
        )


def _fetch_transfer_endpoint(endpoint_id: str) -> dict[str, Any]:
    """Fetch a Transfer endpoint document for the current user.

    Args:
        endpoint_id: Globus endpoint or collection UUID.

    Returns:
        Parsed Transfer endpoint JSON object.

    Raises:
        GlobusAuthRequiredError: Missing link/token or Globus 401.
        GlobusConsentRequiredError: ConsentRequired in a 403 body.
        GlobusForbiddenError: Globus 403 without consent required.
        GlobusRequestFailedError: Globus 5xx.
        GlobusClientError: Other Globus 4xx (including not found).
    """
    remote_account = RemoteAccount.query.filter_by(
        user_id=current_user.get_id()
    ).first()
    if not remote_account:
        raise GlobusAuthRequiredError("Globus remote account not linked for this user.")

    transfer_token = RemoteToken.get(
        user_id=current_user.get_id(),
        client_id=remote_account.client_id,
        token_type="transfer",
    )
    if not transfer_token:
        raise GlobusAuthRequiredError("No transfer token found for user.")

    info_url = GlobusHelper.transfer_endpoint_info_url(endpoint_id)
    headers = {"Authorization": f"Bearer {transfer_token.access_token}"}
    info_res = requests.get(info_url, headers=headers)

    if info_res.status_code == 200:
        data = info_res.json()
        if not isinstance(data, dict):
            raise GlobusClientError(
                502,
                "Globus Transfer API returned an unexpected endpoint payload.",
            )
        return data

    details = _globus_response_details(info_res)

    if info_res.status_code == 401:
        raise GlobusAuthRequiredError(
            "Globus Transfer API returned 401 for endpoint details. "
            f"Response: {details}"
        )
    if info_res.status_code == 403:
        if _globus_details_indicate_consent_required(details):
            raise GlobusConsentRequiredError(
                "Additional Globus consent is required to use this "
                "Globus endpoint or collection.",
                mapped_collection_id=endpoint_id,
            )
        raise GlobusForbiddenError(
            "You do not have permission to use this Globus endpoint or collection."
        )
    if info_res.status_code >= 500:
        raise GlobusRequestFailedError(
            "Globus Transfer API returned "
            f"{info_res.status_code} for endpoint details. Response: {details}"
        )
    if info_res.status_code == 404:
        raise GlobusClientError(
            404,
            "We could not find a Globus endpoint or collection with that ID.",
        )

    raise GlobusClientError(
        info_res.status_code,
        "Globus Transfer API returned "
        f"{info_res.status_code} for endpoint details. Response: {details}",
    )


class GlobusEndpointDetail(View):
    """Return Globus Transfer metadata for a single endpoint or collection."""

    decorators = [login_required]

    def dispatch_request(
        self, *args: Any, **kwargs: Any
    ) -> Response | tuple[Response, int]:
        """Fetch endpoint/collection details by id.

        Propagates Globus auth/consent/forbidden/client errors from the
        Transfer fetch helper.

        Returns:
            Response: Normalized endpoint fields including parent IDs.
        """
        endpoint_id = kwargs.get("endpoint_id") or (args[0] if args else None)
        if not endpoint_id:
            return jsonify({"error": "Missing endpoint_id"}), 400

        data = _fetch_transfer_endpoint(endpoint_id)
        try:
            normalized = normalize_transfer_endpoint(data, requested_id=endpoint_id)
        except ValueError:
            return jsonify({
                "id": data.get("id") or endpoint_id,
                "display_name": (data.get("display_name") or data.get("name") or ""),
                "entity_type": data.get("entity_type"),
                "gcs_manager_url": data.get("gcs_manager_url"),
                "non_functional_endpoint_id": data.get("non_functional_endpoint_id"),
                "mapped_collection_id": data.get("mapped_collection_id"),
            }), 200

        return jsonify(normalized), 200


class GlobusCollectionResolve(View):
    """Resolve a pasted Globus UUID to host/mapped/guest workflow fields."""

    decorators = [login_required]

    def dispatch_request(self) -> Response | tuple[Response, int]:
        """Classify a Globus UUID via Transfer and return normalized fields.

        Expects JSON `{ "identifier": "<uuid>" }`. Propagates Globus
        auth/consent/forbidden errors from the Transfer fetch helper.

        Returns:
            Response: Normalized resolve payload (`kind`, IDs, consent flag).

        Raises:
            GlobusClientError: Unrecognized entity type for this workflow.
        """
        data = request.get_json(silent=True) or {}
        identifier = (data.get("identifier") or "").strip()
        if not identifier:
            return jsonify({
                "status": 400,
                "message": "Missing identifier.",
                "code": "globus_client_error",
            }), 400
        if not is_globus_uuid(identifier):
            return jsonify({
                "status": 400,
                "message": ("Enter a Globus endpoint or collection ID (a UUID)."),
                "code": "globus_client_error",
            }), 400

        raw = _fetch_transfer_endpoint(identifier)
        try:
            normalized = normalize_transfer_endpoint(raw, requested_id=identifier)
        except ValueError:
            raise GlobusClientError(
                400,
                "This Globus ID is not a host, mapped collection, or guest "
                "collection we can use here.",
            ) from None

        # Guest link does not need GCS consent just to fill fields.
        # GCP uses a synthetic host sentinel — never treat it as a GCS host UUID.
        host_id = normalized.get("host_endpoint_id")
        if normalized["kind"] == "guest" or host_id == GCP_HOST_SENTINEL:
            normalized["needs_gcs_consent"] = False
        elif normalized["needs_gcs_consent"] and host_id:
            remote_account = RemoteAccount.query.filter_by(
                user_id=current_user.get_id()
            ).first()
            has_gcs = False
            if remote_account:
                has_gcs = bool(
                    RemoteToken.get(
                        user_id=current_user.get_id(),
                        client_id=remote_account.client_id,
                        token_type=gcs_token_type(host_id),
                    )
                )
            normalized["needs_gcs_consent"] = not has_gcs

        return jsonify(normalized), 200


def _normalize_gcs_mapped_collection(
    item: dict[str, Any],
    *,
    host_id: str,
    host_display_name: str | None,
    gcs_manager_url: str | None,
) -> dict[str, Any] | None:
    """Convert a GCS Manager collection document into deposit endpoint shape.

    Args:
        item: One collection object from GCS Manager list/create responses.
        host_id: Parent GCS host endpoint UUID.
        host_display_name: Optional host display name.
        gcs_manager_url: Manager base URL for this host.

    Returns:
        Normalized mapped-collection dict, or `None` if not a mapped collection.
    """
    collection_type = item.get("collection_type")
    entity_type = item.get("entity_type")
    is_mapped = collection_type == "mapped" or entity_type in (
        "GCSv5_mapped_collection",
        "mapped_collection",
    )
    if collection_type and collection_type != "mapped" and not is_mapped:
        return None

    collection_id = item.get("id")
    if not collection_id:
        return None

    return {
        "id": collection_id,
        "display_name": item.get("display_name") or item.get("name") or collection_id,
        "entity_type": "GCSv5_mapped_collection",
        "non_functional_endpoint_id": host_id,
        "non_functional_endpoint_display_name": host_display_name,
        "gcs_manager_url": gcs_manager_url,
        "container_term": "Folder",
    }


class GlobusHostCollections(View):
    """List mapped collections on a GCS host that the user can access."""

    decorators = [login_required]

    def dispatch_request(
        self, *args: Any, **kwargs: Any
    ) -> Response | tuple[Response, int]:
        """List mapped collections for `host_id` via GCS Manager.

        Returns:
            JSON `{ "collections": [ ... ] }` (possibly empty).

        Raises:
            GlobusAuthRequiredError: Missing Globus link/token or Globus 401.
            GlobusConsentRequiredError: Host-scoped GCS token or consent needed.
            GlobusForbiddenError: User cannot list collections on this host.
            GlobusRequestFailedError: Globus 5xx.
            GlobusClientError: Other Globus 4xx.
        """
        host_id = kwargs.get("host_id") or (args[0] if args else None)
        if not host_id:
            return jsonify({"error": "Missing host_id"}), 400
        if not is_globus_uuid(host_id):
            return jsonify({
                "status": 400,
                "message": "Host ID must be a Globus UUID.",
                "code": "globus_client_error",
            }), 400

        remote_account = RemoteAccount.query.filter_by(
            user_id=current_user.get_id()
        ).first()
        if not remote_account:
            raise GlobusAuthRequiredError(
                "Globus remote account not linked for this user."
            )

        host_doc = _fetch_transfer_endpoint(host_id)
        host_display_name = host_doc.get("display_name") or host_doc.get("name") or ""
        gcs_manager_url = host_doc.get("gcs_manager_url")
        if not gcs_manager_url:
            # Personal / non-GCS hosts: nothing to list via Manager.
            return jsonify({"collections": []}), 200

        gcs_token = RemoteToken.get(
            user_id=current_user.get_id(),
            client_id=remote_account.client_id,
            token_type=gcs_token_type(host_id),
        )
        if not gcs_token:
            raise GlobusConsentRequiredError(
                "Additional Globus consent is required to list collections "
                "on this server.",
                host_id=host_id,
            )

        list_url = GlobusHelper.gcs_collections_url(gcs_manager_url)
        headers = {"Authorization": f"Bearer {gcs_token.access_token}"}
        params = {"filter": "mapped_collections"}
        list_res = requests.get(list_url, headers=headers, params=params)

        if list_res.status_code == 401:
            details = _globus_response_details(list_res)
            if _globus_details_indicate_consent_required(details):
                raise GlobusConsentRequiredError(
                    "Additional Globus consent is required to list collections "
                    "on this server.",
                    host_id=host_id,
                )
            raise GlobusAuthRequiredError(
                "Globus GCS Manager API returned 401 when listing collections."
            )
        if list_res.status_code == 403:
            details = _globus_response_details(list_res)
            if _globus_details_indicate_consent_required(details):
                raise GlobusConsentRequiredError(
                    "Additional Globus consent is required to list collections "
                    "on this server.",
                    host_id=host_id,
                )
            raise GlobusForbiddenError(
                "You do not have permission to manage collections on this "
                "Globus server."
            )
        if list_res.status_code >= 500:
            details = _globus_response_details(list_res)
            raise GlobusRequestFailedError(
                "Globus GCS Manager API returned "
                f"{list_res.status_code} when listing collections. "
                f"Response: {details}"
            )
        if list_res.status_code != 200:
            details = _globus_response_details(list_res)
            raise GlobusClientError(
                list_res.status_code,
                "Globus GCS Manager API returned "
                f"{list_res.status_code} when listing collections. "
                f"Response: {details}",
            )

        payload = list_res.json()
        raw_items: list[Any] = []
        if isinstance(payload, dict):
            data = payload.get("data")
            if isinstance(data, list):
                raw_items = data
            elif isinstance(payload.get("DATA"), list):
                raw_items = payload["DATA"]
        elif isinstance(payload, list):
            raw_items = payload

        collections: list[dict[str, Any]] = []
        configured_by_id = _configured_mapped_collections()
        netid = remote_account.extra_data.get("username", "")
        for item in raw_items:
            if not isinstance(item, dict):
                continue
            normalized = _normalize_gcs_mapped_collection(
                item,
                host_id=host_id,
                host_display_name=host_display_name or None,
                gcs_manager_url=gcs_manager_url,
            )
            if normalized:
                config_info = configured_by_id.get(normalized["id"])
                if config_info:
                    _apply_configured_collection_fields(
                        normalized, config_info, netid=netid
                    )
                collections.append(normalized)

        return jsonify({"collections": collections}), 200


class GlobusGuestCollectionProvision(View):
    """API view to handle provisioning new buckets/guest collections."""

    decorators = [login_required]

    def dispatch_request(self) -> Response | tuple[Response, int]:
        """Handle provisioning new buckets/guest collections.

        Returns:
            Response: JSON success payload (201), or 400 for bad client input /
            unsupported endpoint.

        Raises:
            GlobusAuthRequiredError: if the user has no Globus RemoteAccount.
            ProviderError: if the configured `create_folder` callable fails.
        """
        # parsing JSON payload from frontend
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON payload"}), 400

        bucket_name = data.get("bucket_name")
        mapped_collection_id = data.get("mapped_collection_id")
        size_gb_raw = data.get("size_gb")

        if not bucket_name or not mapped_collection_id:
            return jsonify({
                "error": "Missing bucket_name or mapped_collection_id"
            }), 400

        remote_account = RemoteAccount.query.filter_by(
            user_id=current_user.get_id()
        ).first()
        if not remote_account:
            raise GlobusAuthRequiredError(
                "Globus remote account not linked for this user."
            )

        # extracting netid from username/email
        netid = remote_account.extra_data.get("username", "")
        globus_sub = remote_account.extra_data.get("globus_id", "")

        # checking if selected mapped collection has configured provisioning url
        static_endpoints = current_app.config.get("GLOBUS_MAPPED_COLLECTIONS", {})
        endpoint_config = next(
            (
                ep
                for key, ep in static_endpoints.items()
                if ep.get("id") == mapped_collection_id
            ),
            None,
        )

        if not endpoint_config or not endpoint_config.get("create_folder"):
            # Fallback if no custom API is configured (returns an error since
            # normal Globus can't arbitrarily provision buckets)
            return jsonify({
                "error": (
                    "Folder creation is not configured or supported for this endpoint."
                )
            }), 400

        required_prefix = _resolve_required_prefix(
            endpoint_config.get("subfolder_creation") or {}, netid
        )
        if required_prefix:
            if not bucket_name.startswith(required_prefix):
                bucket_name = f"{required_prefix}{bucket_name}"
            if bucket_name == required_prefix:
                return jsonify({
                    "error": "Bucket name cannot be empty after the required prefix."
                }), 400

        size_gb, size_error = _resolve_provision_size_gb(
            size_gb_raw, endpoint_config.get("subfolder_creation")
        )
        if size_error:
            return jsonify({"error": size_error}), 400

        create_folder = obj_or_import_string(endpoint_config["create_folder"])
        try:
            result = create_folder(
                netid=netid,
                globus_sub=globus_sub,
                bucket_name=bucket_name,
                endpoint_config=endpoint_config,
                remote_account=remote_account,
                size_gb=size_gb,
            )
        except ProviderError:
            raise

        return jsonify({
            "status": "success",
            "bucket_id": result["bucket_id"],
            "path": result["path"],
        }), 201


def _resolve_provision_size_gb(
    size_gb_raw: Any,
    subfolder_creation: dict[str, Any] | None,
) -> tuple[int | None, str | None]:
    """Validate optional `size_gb` against `subfolder_creation` config.

    Args:
        size_gb_raw: Value from the provision request JSON (may be absent).
        subfolder_creation: Endpoint config block, e.g.
            `{"enabled": True, "max_gb": 50}`, or `None`.

    Returns:
        `(size_gb, error)`. `size_gb` is an int when the caller may set size
        (or `None` to keep the provider default). `error` is a client message
        when validation fails.
    """
    size_enabled = bool(subfolder_creation and subfolder_creation.get("enabled"))
    max_gb = subfolder_creation.get("max_gb") if subfolder_creation else None

    if size_gb_raw is not None and not size_enabled:
        return None, "Bucket size cannot be set for this endpoint."

    if not size_enabled:
        return None, None

    if not isinstance(max_gb, int) or max_gb < 1:
        return None, "Bucket size limits are misconfigured for this endpoint."

    if size_gb_raw is None:
        return max_gb, None

    try:
        size_gb = int(size_gb_raw)
    except (TypeError, ValueError):
        return None, "size_gb must be an integer number of gigabytes."

    if size_gb < 1 or size_gb > max_gb:
        return None, f"size_gb must be between 1 and {max_gb}."

    return size_gb, None


def _globus_response_details(response: requests.Response) -> dict[str, Any]:
    """Parse a Globus HTTP response body for error reporting.

    Args:
        response: The `requests` response from Globus.

    Returns:
        Parsed JSON if available, otherwise a dict with raw text.
    """
    try:
        data = response.json()
    except Exception:
        return {"raw": response.text}
    if isinstance(data, dict):
        return data
    return {"raw": data}


def _globus_details_indicate_consent_required(details: dict[str, Any]) -> bool:
    """Whether a Globus error payload indicates missing consent/scopes.

    Args:
        details: Parsed Globus error body from `_globus_response_details`.

    Returns:
        True if the payload mentions `ConsentRequired` (or equivalent).
    """
    code = details.get("code")
    if code == "ConsentRequired":
        return True
    for key in ("message", "detail", "error", "raw"):
        value = details.get(key)
        if isinstance(value, str) and "ConsentRequired" in value:
            return True
    errors = details.get("errors")
    if isinstance(errors, list):
        for item in errors:
            if not isinstance(item, dict):
                continue
            for key in ("code", "detail", "message", "title"):
                value = item.get(key)
                if value == "ConsentRequired" or (
                    isinstance(value, str) and "ConsentRequired" in value
                ):
                    return True
    return False


def _gcs_created_collection_id(res_data: dict[str, Any]) -> str | None:
    """Extract the new collection id from a GCS Manager create response.

    GCS returns a Result envelope (`data[0].id`). Some clients/SDKs unpack that
    so a top-level `id` may also be present; prefer the envelope, then fall back.

    Args:
        res_data: Parsed JSON body from a successful GCS create call.

    Returns:
        Collection UUID string, or `None` if missing.
    """
    data = res_data.get("data")
    if isinstance(data, list) and data:
        first = data[0]
        if isinstance(first, dict):
            collection_id = first.get("id")
            if collection_id:
                return collection_id
    top_level_id = res_data.get("id")
    return top_level_id if top_level_id else None


class GlobusGuestCollectionCheck(View):
    """API view to fetch all existing guest collections for a given mapped endpoint."""

    decorators = [login_required]

    def dispatch_request(self) -> Response | tuple[Response, int]:
        """Send a Globus request to fetch guest collections for a mapped collection.

        Returns:
            Response: JSON with `matches`.

        Raises:
            GlobusAuthRequiredError: if the Globus account/token is missing, or
                Globus returns 401.
            GlobusForbiddenError: if Globus returns 403.
            GlobusRequestFailedError: if Globus returns 5xx.
            GlobusClientError: if Globus returns another 4xx.
        """
        endpoint_id = request.args.get("endpoint_id")
        if not endpoint_id:
            return jsonify({"error": "Missing endpoint_id parameter"}), 400

        remote_account = RemoteAccount.query.filter_by(
            user_id=current_user.get_id()
        ).first()
        if not remote_account or "globus_id" not in remote_account.extra_data:
            raise GlobusAuthRequiredError(
                "Globus account not linked or missing Globus ID"
            )

        transfer_token = RemoteToken.get(
            user_id=current_user.get_id(),
            client_id=remote_account.client_id,
            token_type="transfer",
        )
        if not transfer_token:
            raise GlobusAuthRequiredError(
                "Missing required Globus transfer token. Please reconnect Globus."
            )

        transfer_headers = {"Authorization": f"Bearer {transfer_token.access_token}"}
        search_url = GlobusHelper.transfer_guest_collection_search_url()
        search_res = requests.get(search_url, headers=transfer_headers)

        if search_res.status_code == 200:
            data = search_res.json().get("DATA", [])
            matched_collections = []
            for ep in data:
                # Filter down to only those on the selected mapped collection
                # (e.g., MSU Data Hub)
                if ep.get("mapped_collection_id") == endpoint_id:
                    matched_collections.append({
                        "id": ep.get("id"),
                        "display_name": ep.get("display_name"),
                    })
            return jsonify({"matches": matched_collections})

        details = _globus_response_details(search_res)
        current_app.logger.error(
            "Globus API returned error during guest collection check: %s", details
        )
        if search_res.status_code == 401:
            raise GlobusAuthRequiredError(
                "Globus Transfer API returned 401 for shared-by-me endpoint "
                f"search (guest collection check). Response: {details}"
            )
        if search_res.status_code == 403:
            raise GlobusForbiddenError(
                "Globus Transfer API returned 403 for shared-by-me endpoint "
                f"search (guest collection check). Response: {details}"
            )
        if search_res.status_code >= 500:
            raise GlobusRequestFailedError(
                "Globus Transfer API returned "
                f"{search_res.status_code} for shared-by-me endpoint search "
                f"(guest collection check). Response: {details}"
            )
        raise GlobusClientError(
            search_res.status_code,
            "Globus Transfer API returned "
            f"{search_res.status_code} for shared-by-me endpoint search "
            f"(guest collection check). Response: {details}",
        )


class GlobusGuestCollectionCreate(View):
    """API view to create a new Globus Guest Collection."""

    decorators = [login_required]

    def dispatch_request(self) -> Response | tuple[Response, int]:
        """Send the Globus API request to create a new guest collection.

        Returns:
            Response: JSON success (201), or 400 for bad client/config input.

        Raises:
            GlobusAuthRequiredError: if account/tokens are missing, or Globus
                returns 401.
            GlobusConsentRequiredError: if a host-scoped GCS token or additional
                Globus consent is required.
            GlobusForbiddenError: if Globus returns 403 without consent required.
            GlobusRequestFailedError: if Globus returns 5xx.
            GlobusClientError: if Globus returns another 4xx.
        """
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON payload"}), 400

        mapped_collection_id = data.get("mapped_collection_id")
        display_name = data.get("display_name")
        is_public = bool(data.get("public"))
        collection_base_path = data.get("collection_base_path")

        if not mapped_collection_id or not display_name or not collection_base_path:
            return jsonify({"error": "Missing required fields"}), 400

        if not collection_base_path.endswith("/"):
            collection_base_path += "/"

        remote_account = RemoteAccount.query.filter_by(
            user_id=current_user.get_id()
        ).first()
        if not remote_account:
            raise GlobusAuthRequiredError("Globus account not linked")

        transfer_token = RemoteToken.get(
            user_id=current_user.get_id(),
            client_id=remote_account.client_id,
            token_type="transfer",
        )
        if not transfer_token:
            current_app.logger.warning("Missing Globus Transfer token for user.")
            raise GlobusAuthRequiredError(
                "Missing Globus permissions. Please reconnect Globus."
            )

        endpoint_info_url = GlobusHelper.transfer_endpoint_info_url(
            mapped_collection_id
        )
        transfer_headers = {"Authorization": f"Bearer {transfer_token.access_token}"}
        ep_response = requests.get(endpoint_info_url, headers=transfer_headers)
        if ep_response.status_code != 200:
            details = _globus_response_details(ep_response)
            current_app.logger.error(
                "Failed to fetch endpoint details for %s: %s",
                mapped_collection_id,
                details,
            )
            if ep_response.status_code == 401:
                raise GlobusAuthRequiredError(
                    "Globus Transfer API returned 401 when fetching mapped "
                    f"collection {mapped_collection_id}. Response: {details}"
                )
            if ep_response.status_code == 403:
                if _globus_details_indicate_consent_required(details):
                    raise GlobusConsentRequiredError(
                        "Additional Globus consent is required to use this "
                        "mapped collection.",
                        mapped_collection_id=mapped_collection_id,
                    )
                raise GlobusForbiddenError(
                    "You do not have permission to use this Globus endpoint "
                    "or collection."
                )
            if ep_response.status_code >= 500:
                raise GlobusRequestFailedError(
                    "Globus Transfer API returned "
                    f"{ep_response.status_code} when fetching mapped collection "
                    f"{mapped_collection_id}. Response: {details}"
                )
            raise GlobusClientError(
                ep_response.status_code,
                "Globus Transfer API returned "
                f"{ep_response.status_code} when fetching mapped collection "
                f"{mapped_collection_id}. Response: {details}",
            )

        ep_data = ep_response.json()
        gcs_manager_url = ep_data.get("gcs_manager_url")
        host_id = ep_data.get("non_functional_endpoint_id")
        if not gcs_manager_url:
            return jsonify({
                "error": (
                    "The selected Globus endpoint does not have a GCS "
                    "Manager URL configured."
                )
            }), 400
        if not host_id:
            return jsonify({
                "error": (
                    "The selected Globus collection does not identify a "
                    "parent host endpoint."
                )
            }), 400

        gcs_token = RemoteToken.get(
            user_id=current_user.get_id(),
            client_id=remote_account.client_id,
            token_type=gcs_token_type(host_id),
        )
        if not gcs_token:
            raise GlobusConsentRequiredError(
                "Additional Globus consent is required to manage collections "
                "on this server.",
                host_id=host_id,
                mapped_collection_id=mapped_collection_id,
            )

        create_url = GlobusHelper.gcs_collections_url(gcs_manager_url)
        headers = {
            "Authorization": f"Bearer {gcs_token.access_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "DATA_TYPE": "collection#1.0.0",
            "collection_type": "guest",
            "mapped_collection_id": mapped_collection_id,
            "display_name": display_name,
            "collection_base_path": collection_base_path,
            "public": is_public,
        }

        current_app.logger.info("Attempting to create Guest Collection on GCS API...")
        response = requests.post(create_url, headers=headers, json=payload)

        if response.status_code in (200, 201):
            res_data = response.json()
            new_gc_id = _gcs_created_collection_id(res_data)
            if not new_gc_id:
                current_app.logger.error(
                    "GCS create succeeded but response had no collection id: %s",
                    res_data,
                )
                return jsonify({
                    "error": (
                        "Guest collection was created but Globus did not "
                        "return its id. Please refresh and select it from "
                        "your existing guest collections."
                    )
                }), 502
            current_app.logger.info("Successfully created GC: %s", new_gc_id)
            return jsonify({
                "status": "success",
                "guest_collection_id": new_gc_id,
            }), 201

        error_details = _globus_response_details(response)
        current_app.logger.error(
            "Globus API failed to create collection. Status: %s, Details: %s",
            response.status_code,
            error_details,
        )
        if response.status_code == 401:
            if _globus_details_indicate_consent_required(error_details):
                raise GlobusConsentRequiredError(
                    "Additional Globus consent is required to create a guest "
                    "collection on this server.",
                    host_id=host_id,
                    mapped_collection_id=mapped_collection_id,
                )
            raise GlobusAuthRequiredError(
                "Globus GCS Manager API returned 401 when creating a guest "
                f"collection. Response: {error_details}"
            )
        if response.status_code == 403:
            if _globus_details_indicate_consent_required(error_details):
                raise GlobusConsentRequiredError(
                    "Additional Globus consent is required to create a guest "
                    "collection on this server.",
                    host_id=host_id,
                    mapped_collection_id=mapped_collection_id,
                )
            raise GlobusForbiddenError(
                "You do not have permission to manage collections on this "
                "Globus server."
            )
        if response.status_code >= 500:
            raise GlobusRequestFailedError(
                "Globus GCS Manager API returned "
                f"{response.status_code} when creating a guest collection. "
                f"Response: {error_details}"
            )

        error_message = "Failed to create Guest Collection."
        if "message" in error_details:
            error_message = error_details["message"]
        elif "detail" in error_details:
            error_message = error_details["detail"]
        elif error_details.get("errors"):
            error_message = error_details["errors"][0].get("detail", error_message)

        raise GlobusClientError(
            response.status_code,
            "Globus GCS Manager API returned "
            f"{response.status_code} when creating a guest collection. "
            f"{error_message}. Response: {error_details}",
        )
