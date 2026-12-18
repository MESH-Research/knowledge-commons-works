# Part Knowledge Commons Works
# Copyright (C) 2023-2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""KCWorks extension.

Initialize the main KCWorks extension object along with its services, blueprints,
and components.
"""

import os
import warnings
from typing import Any, cast

from flask import Flask, abort, current_app, g, request
from flask_menu import current_menu  # type: ignore[import-untyped]
from flask_principal import Identity, identity_changed
from invenio_accounts.models import User
from invenio_accounts.proxies import current_datastore
from invenio_communities.communities.services.components import (
    CommunityAccessComponent as BaseCommunityAccessComponent,
)
from invenio_communities.communities.services.components import (
    CommunityParentComponent as BaseCommunityParentComponent,
)
from invenio_oauth2server.proxies import current_oauth2server
from invenio_rdm_records.services.communities.components import (
    CommunityAccessComponent as RDMCommunityAccessComponent,
)
from invenio_rdm_records.services.communities.components import (
    CommunityServiceComponents,
)
from invenio_rdm_records.services.components import DefaultRecordsComponents
from invenio_rdm_records.services.config import FileServiceConfig
from pydantic import BaseModel, ConfigDict
from werkzeug.local import LocalProxy

from invenio_remote_user_data_kcworks.services.components import (
    CitedNamesUpsertComponent,
)
from invenio_remote_user_data_kcworks.utils.broker import extract_bearer_token
from invenio_remote_user_data_kcworks.utils.static_token import (
    resolve_static_token_route,
)
from kcworks.config.celery import KCWORKS_CELERY_BEAT_SCHEDULE
from kcworks.config.oauth_scope_routes import required_scopes_for
from kcworks.resources.error_handlers import install_api_error_transforms
from kcworks.services.communities.community_parent import (
    CommunityParentComponent as KCWorksCommunityParentComponent,
)
from kcworks.services.communities.default_branding import (
    DefaultBrandingComponent,
)
from kcworks.services.communities.index_refresh import (
    CommunityIndexRefreshComponent,
)
from kcworks.services.communities.logo_mimetype import LogoMimetypeComponent
from kcworks.services.communities.parent_records_backfill import (
    ParentRecordsBackfillComponent,
)
from kcworks.services.communities.patch_logo_signed_url import (
    patch_community_logo_signed_url,
)
from kcworks.services.communities.permissions import KCWorksCommunityPermissionPolicy

# Bisect: disabled with the finalize calls below.
# from kcworks.services.health.jobs import log_if_scheduler_heartbeat_job_missing
from kcworks.services.files.patch_extract_file_metadata import (
    patch_extract_file_metadata_service,
    patch_extract_file_metadata_task,
)
from kcworks.services.files.transfer import allow_inline_preview_mimetypes
from kcworks.services.jobs.wrap_runscheduler_job_context import (
    wrap_runscheduler_for_job_context,
)
from kcworks.services.notifications.service import (
    InternalNotificationService,
    InternalNotificationServiceConfig,
)
from kcworks.services.records.community_inclusion.community_access import (
    patch_community_access_restriction_check,
)
from kcworks.services.records.components.first_record_component import (
    FirstRecordComponent,
)
from kcworks.services.records.components.per_field_permissions_component import (
    PerFieldEditPermissionsComponent,
)
from kcworks.services.records.components.sanitize_filenames_component import (
    FileNameSanitizerComponent,
)
from kcworks.services.records.record_communities.community_change_permissions_component import (  # noqa: E501
    CommunityChangePermissionsComponent,
)
from kcworks.services.records.record_communities.record_community_ancestor_component import (  # noqa: E501
    RecordCommunityAncestorComponent,
)
from kcworks.services.records.service import (
    KCWorksRecordsService,
    KCWorksRecordsServiceConfig,
)
from kcworks.services.users.patch_avatar_etag import patch_avatar_etag
from kcworks.services.users.patch_avatar_redirect import patch_users_avatar_redirect
from kcworks.templates.template_filters import (
    community_breadcrumb_items,
    community_dashboard_request_url,
    community_logo_url,
    community_theme_settings_menu_visible,
    user_works_search_url,
)
from kcworks.utils.menu_utils import alter_menu_from_config
from kcworks.utils.ordering import ensure_order
from kcworks.views.error_handlers import (
    register_themed_error_handlers,
    wrap_error_handlers_with_logging,
)

# Stand-ins for request.oauth in the static-token flow. Real OAuth flow sets
# request.oauth to an oauthlib.common.Request with .user (User), .access_token
# (invenio_oauth2server Token model with .scopes), .client. Pydantic gives
# construction-time validation and type safety for the shape we need.


class AccessTokenStandIn(BaseModel):
    """Minimal stand-in for Token; downstream only uses .scopes."""

    scopes: set[str]


class OAuthStandIn(BaseModel):
    """Stand-in for request.oauth; downstream uses .user and .access_token.scopes."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    user: User
    access_token: AccessTokenStandIn


class KCWorks:
    """The main KCWorks extension object."""

    def __init__(self, app: Flask | None = None) -> None:
        """Initialize the KCWorks extension object.

        Args:
            app (Flask): The Flask application object on which to initialize
                the extension
        """
        self._community_menu_overrides_applied = False
        if app:
            self.init_app(app)

    def init_app(self, app: Flask) -> None:
        """Registers the KCWorks extension on the Flask object at app initialization.

        Args:
            app (Flask): The Flask application object on which to initialize
                the extension
        """
        warnings.filterwarnings(
            "ignore",
            message="pkg_resources is deprecated as an API.*",
            category=UserWarning,
        )

        self.init_services(app)
        self.init_results(app)
        self.init_views(app)
        self.init_components(app)
        self.init_template_filters(app)
        # Early merge so Celery workers that never hit finalize still see it;
        # finalize_app / api_finalize_app merge again after other extensions.
        _merge_kcworks_celery_beat_schedule(app)
        app.extensions["kcworks"] = self

    def init_services(self, app: Flask) -> None:
        """Initialize services for the KCWorks extension.

        Args:
            app (Flask): The Flask application object on which to initialize
                the extension
        """
        self.internal_notifications_service = InternalNotificationService(
            InternalNotificationServiceConfig.build(app)
        )
        self.records_service = KCWorksRecordsService(KCWorksRecordsServiceConfig)

        patch_community_access_restriction_check()
        patch_extract_file_metadata_service()
        allow_inline_preview_mimetypes()

    def init_results(self, app: Flask) -> None:
        """Patch service result objects for the KCWorks extension.

        Args:
            app: Flask application object on which to initialize results.
        """
        patch_avatar_etag()

    def init_views(self, app: Flask) -> None:
        """Patch resource views for the KCWorks extension.

        Call before API blueprints bind the views.

        Args:
            app: Flask application object on which to initialize views.
        """
        patch_users_avatar_redirect()
        patch_community_logo_signed_url()

    def init_components(self, app: Flask) -> None:
        """Initialize service components for the KCWorks extension.

        Args:
            app: Flask application object on which to initialize
                the extension service components
        """
        # Preserve any components already on COMMUNITIES_SERVICE_COMPONENTS
        # (other extensions may have appended). Replace RDM access/parent
        # with the KCWorks variants.
        existing_community_components = app.config.get(
            "COMMUNITIES_SERVICE_COMPONENTS", CommunityServiceComponents
        )

        def _replace_community_component(component):
            if component is RDMCommunityAccessComponent:
                return BaseCommunityAccessComponent
            if component is BaseCommunityParentComponent:
                return KCWorksCommunityParentComponent
            return component

        _community_components = [
            _replace_community_component(c) for c in existing_community_components
        ]
        _community_components = ensure_order(
            _community_components,
            ParentRecordsBackfillComponent,
            KCWorksCommunityParentComponent,
        )
        _kcworks_community_components_tail = [
            DefaultBrandingComponent,
            LogoMimetypeComponent,
            CommunityIndexRefreshComponent,
        ]
        _community_components = [
            c
            for c in _community_components
            if c not in _kcworks_community_components_tail
        ]
        _community_components.extend(_kcworks_community_components_tail)
        app.config["COMMUNITIES_SERVICE_COMPONENTS"] = _community_components
        app.config["COMMUNITIES_PERMISSION_POLICY"] = KCWorksCommunityPermissionPolicy

        existing_rdm_record_components = app.config.get(
            "RDM_RECORDS_SERVICE_COMPONENTS", [*DefaultRecordsComponents]
        )

        # Ensure the existing components list includes all defaults
        # This is a hack to fix component corruption during testing
        if app.config.get("TESTING", False):
            existing_rdm_record_components = self._ensure_rdm_service_components(
                app, existing_rdm_record_components
            )

        app.config["RDM_RECORDS_SERVICE_COMPONENTS"] = [
            *existing_rdm_record_components,
            FirstRecordComponent,
            PerFieldEditPermissionsComponent,
            CitedNamesUpsertComponent,
        ]

        existing_record_file_components = app.config.get(
            "RDM_FILES_SERVICE_COMPONENTS", FileServiceConfig.components
        )
        existing_draft_file_components = app.config.get(
            "RDM_DRAFT_FILES_SERVICE_COMPONENTS", FileServiceConfig.components
        )
        app.config["RDM_FILES_SERVICE_COMPONENTS"] = [
            FileNameSanitizerComponent,
            *existing_record_file_components,
        ]
        app.config["RDM_DRAFT_FILES_SERVICE_COMPONENTS"] = [
            FileNameSanitizerComponent,
            *existing_draft_file_components,
        ]

        existing_record_communities_components = app.config.get(
            "RDM_RECORD_COMMUNITIES_SERVICE_COMPONENTS", []
        )
        record_communities_components = [*existing_record_communities_components]
        if RecordCommunityAncestorComponent not in record_communities_components:
            record_communities_components.append(RecordCommunityAncestorComponent)
        if CommunityChangePermissionsComponent not in record_communities_components:
            record_communities_components.append(CommunityChangePermissionsComponent)
        app.config["RDM_RECORD_COMMUNITIES_SERVICE_COMPONENTS"] = (
            record_communities_components
        )

    def _ensure_rdm_service_components(self, app, components_list):
        """Ensure the components list includes all default RDM components.

        Args:
            app: Flask application
            components_list: List of existing components

        Returns:
            List of components with defaults ensured
        """
        try:
            component_names = [comp.__name__ for comp in components_list]
            default_component_names = [
                comp.__name__ for comp in DefaultRecordsComponents
            ]

            missing_components = [
                name for name in default_component_names if name not in component_names
            ]

            if missing_components:
                app.logger.warning(
                    f"Missing default RDM components: {missing_components}"
                )
                app.logger.warning("Adding default RDM components to the list")
                # Build corrected components list with defaults first
                corrected_components = DefaultRecordsComponents.copy()
                corrected_components.extend(components_list)
                return corrected_components
            else:
                # All defaults present, return original list
                return components_list

        except Exception as e:
            app.logger.error(f"Error ensuring RDM service components: {e}")
            # Fallback: return list with defaults
            corrected_components = DefaultRecordsComponents.copy()
            corrected_components.extend(components_list)
            return corrected_components

    def init_template_filters(self, app: Flask) -> None:
        """Initialize template filters.

        Args:
            app: Flask application
        """
        app.jinja_env.filters["community_breadcrumb_items"] = community_breadcrumb_items
        app.jinja_env.filters["community_logo_url"] = community_logo_url
        app.jinja_env.filters["community_theme_settings_menu_visible"] = (
            community_theme_settings_menu_visible
        )
        app.jinja_env.filters["user_works_search_url"] = user_works_search_url
        app.add_template_global(community_dashboard_request_url)


def register_community_menu_items(app: Flask) -> None:
    """Apply KCWorks community header menu overrides from config.

    Args:
        app: Flask UI application object (unused; runs in app context so
            `current_menu` resolves to this app's menu tree).
    """
    alter_menu_from_config(
        app, current_menu.submenu("communities"), "COMMUNITIES_DETAIL_MENU_ITEMS"
    )


def _schedule_community_menu_overrides(app: Flask) -> None:
    """Apply community menu config after every extension has registered menus.

    `invenio_base.finalize_app` entry points run in undefined order. KCWorks
    was running before `invenio_app_rdm` / `invenio_communities` had
    registered `communities` children, so overrides targeted empty stubs and
    were overwritten on the next hook. Defer until the first request instead.
    """

    @app.before_request
    def _apply_community_menu_overrides_once() -> None:
        kcworks_ext = app.extensions.get("kcworks")
        if kcworks_ext is None or kcworks_ext._community_menu_overrides_applied:
            return
        register_community_menu_items(app)
        kcworks_ext._community_menu_overrides_applied = True


def _merge_kcworks_celery_beat_schedule(app: Flask) -> None:
    """Merge KCWorks worker-beat entries into `CELERY_BEAT_SCHEDULE`.

    Additive only — never replace the upstream dict. Used by the worker
    container's embedded beat (`celery worker --beat`), not by
    `RunScheduler`.

    Args:
        app: Flask application whose config holds `CELERY_BEAT_SCHEDULE`.
    """
    existing = app.config.get("CELERY_BEAT_SCHEDULE") or {}
    app.config["CELERY_BEAT_SCHEDULE"] = {
        **existing,
        **KCWORKS_CELERY_BEAT_SCHEDULE,
    }


_AUDIENCE_UI_KEYS = (
    "audience_field_label",
    "audience_description",
    "description_helptext",
)


def _inject_remote_data_collection_audience_ui(app: Flask) -> None:
    """Attach sanitized audience UI overrides to the remote data collection field.

    Copies only public display fields from `GLOBUS_MAPPED_COLLECTIONS` entries
    that specify `ui.audience_group` onto the `kcr:remote_data_collection`
    widget's `props.audienceUiConfigs` in `RDM_CUSTOM_FIELDS_UI`. This lets
    `RemoteDataCollectionField` render group-specific labels, descriptions,
    and help tooltips before the user connects a Globus account.

    Replaces the matching section and field dicts with shallow copies so
    module-level `KCR_REMOTE_DATA_COLLECTION_*` constants are not mutated
    across app instances.

    Args:
        app: Flask application whose config holds `GLOBUS_MAPPED_COLLECTIONS`
            and `RDM_CUSTOM_FIELDS_UI`.
    """
    mapped_collections = app.config.get("GLOBUS_MAPPED_COLLECTIONS") or {}
    audience_ui_configs: list[dict[str, str]] = []
    for config_info in mapped_collections.values():
        if not isinstance(config_info, dict):
            continue
        ui = config_info.get("ui") or {}
        audience_group = ui.get("audience_group")
        if not audience_group:
            continue
        entry: dict[str, str] = {"audience_group": audience_group}
        for key in _AUDIENCE_UI_KEYS:
            value = ui.get(key)
            if value:
                entry[key] = value
        docs_url = config_info.get("docs_url")
        if docs_url:
            entry["docs_url"] = docs_url
        if len(entry) > 1:
            audience_ui_configs.append(entry)

    if not audience_ui_configs:
        return

    custom_fields_ui = app.config.get("RDM_CUSTOM_FIELDS_UI")
    if not isinstance(custom_fields_ui, list):
        return

    updated_sections: list[dict[str, Any]] = []
    found = False
    for section in custom_fields_ui:
        fields = section.get("fields") if isinstance(section, dict) else None
        if not isinstance(fields, list):
            updated_sections.append(section)
            continue
        updated_fields = []
        section_changed = False
        for field in fields:
            if (
                isinstance(field, dict)
                and field.get("field") == "kcr:remote_data_collection"
            ):
                existing_props = field.get("props") or {}
                updated_fields.append({
                    **field,
                    "props": {
                        **existing_props,
                        "audienceUiConfigs": audience_ui_configs,
                    },
                })
                section_changed = True
                found = True
            else:
                updated_fields.append(field)
        if section_changed:
            updated_sections.append({**section, "fields": updated_fields})
        else:
            updated_sections.append(section)

    if found:
        app.config["RDM_CUSTOM_FIELDS_UI"] = updated_sections


def finalize_app(app: Flask) -> None:
    """Register KCWorks UI error handlers and instrument blueprint ones.

    Registers themed HTML error pages via
    `register_themed_error_handlers`, then wraps blueprint-scoped
    handlers with logging. Themed registration must run before the wrap
    step so both app-wide and blueprint handlers log before returning
    fallback responses.

    The wrap step must run after every other extension's `finalize_app` /
    `api_finalize_app` has had a chance to register its blueprints and
    blueprint-scoped error handlers; entry-point ordering means this isn't
    fully guaranteed, but in practice all relevant invenio extensions have
    registered theirs by the time KCWorks' `finalize_app` runs. Any
    blueprint that registers handlers later than this would simply be
    skipped (still works, just no logging).
    """
    funcs = app.before_request_funcs.get(None, [])
    app.before_request_funcs[None] = [_setup_csrf_protected_routes] + funcs
    _schedule_community_menu_overrides(app)
    register_themed_error_handlers(app)
    wrap_error_handlers_with_logging(app)
    wrap_runscheduler_for_job_context(app)
    _merge_kcworks_celery_beat_schedule(app)
    patch_extract_file_metadata_task()
    _inject_remote_data_collection_audience_ui(app)
    # Bisect: disabled while staging UI hangs after health deploy.
    # log_if_scheduler_heartbeat_job_missing(app)


def _static_token_before_request() -> None:
    """Set request.oauth when path and Bearer token match STATIC_API_TOKEN_ROUTES.

    When we set request.oauth and request.oauth_verify_has_run, the later
    verify_oauth_token_and_set_current_user in the before_request list will
    no-op. Otherwise we do nothing and OAuth verification runs as usual.

    Each route may bind its own token env var and impersonated user id so
    sync and logout credentials stay on separate service accounts.
    """
    if getattr(request, "oauth_verify_has_run", False):
        return

    binding = resolve_static_token_route(
        request.path,
        current_app.config.get("STATIC_API_TOKEN_ROUTES") or {},
        current_app.config,
    )
    if binding is None or binding.user_id is None:
        return
    static_token = os.environ.get(binding.token_env)

    # Check whether the token is valid.
    if not static_token:
        return
    try:
        token = extract_bearer_token(request.headers.get("Authorization") or "")
    except ValueError:
        return
    if token != static_token:
        return

    user = current_datastore.find_user(id=binding.user_id)
    if not user or not user.active:
        return

    # Same as invenio_oauth2server: set request user and notify Principal without
    # triggering user_logged_in (no login_user()). Mark oauth2 so
    # require_api_auth does not run JWT verification on the static bearer.
    user.login_via_oauth2 = True
    g._login_user = user
    identity_changed.send(
        cast(LocalProxy, current_app)._get_current_object(),
        identity=Identity(user.id),  # type: ignore
    )
    # Provide the OAuth stand-in objects for the request.
    scopes = {
        sid for sid, _ in current_oauth2server.scope_choices(exclude_internal=False)
    }
    request.oauth = OAuthStandIn(  # ty: ignore[missing-attribute]
        user=user,
        access_token=AccessTokenStandIn(scopes=scopes),
    )
    # Skip CSRF and OAuth verification.
    request.skip_csrf_check = True  # ty: ignore[missing-attribute]
    request.oauth_verify_has_run = True  # ty: ignore[missing-attribute]


def _setup_csrf_protected_routes() -> None:
    """Force the CSRF cookie on selected HTML page loads.

    Upstream views often omit `request.csrf_cookie_needs_reset`; without
    that flag, `invenio_rest` may not set `csrftoken` on GET page
    responses. Pages whose UI issues DELETE/POST need the cookie first.
    """
    protected_routes = (
        current_app.config.get("KCWORKS_EXTRA_CSRF_PROTECTED_ROUTES") or []
    )
    if any(request.path.startswith(r) for r in protected_routes):
        request.csrf_cookie_needs_reset = True  # ty: ignore[missing-attribute]


def _check_oauth_token_scopes() -> None:
    """Ensure that an oauth session's token scopes are allowed for the request.

    Must run *after* invenio_oauth2server.ext.verify_oauth_token_and_set_current_user()
    """
    oauth = getattr(request, "oauth", None)
    if oauth is not None and request.url_rule is not None:
        token_scopes = set(oauth.access_token.scopes)
        required = required_scopes_for(request.url_rule.rule, request.method)
        if required is None:
            pass  # TODO: unmapped routes: audit? deny?
        elif not required.issubset(token_scopes):
            abort(403)


def api_finalize_app(app: Flask) -> None:
    """Entry point for `invenio_base.api_finalize_app` (API app).

    Installs the static-token before-request hook when configured.
    Themed HTML error handlers stay on the UI app (`finalize_app`).
    Here we instrument blueprint error handlers for logging (same helper as
    the UI app) and optionally transform selected unhandled exceptions into
    HTTPExceptions via `install_api_error_transforms` from
    `kcworks.resources.error_handlers`.
    """
    routes_map = app.config.get("STATIC_API_TOKEN_ROUTES") or {}
    prepended_funcs = []
    if routes_map:
        prepended_funcs = [_static_token_before_request]

    funcs = app.before_request_funcs.get(None, [])
    app.before_request_funcs[None] = (
        prepended_funcs + funcs + [_check_oauth_token_scopes]
    )

    # After blueprints have registered handlers: log buried domain errors.
    wrap_error_handlers_with_logging(app)
    # Per-rule endpoint scope lives in API_EXCEPTION_TRANSFORMS.
    install_api_error_transforms(app)
    _merge_kcworks_celery_beat_schedule(app)
    patch_extract_file_metadata_task()
    # Bisect: disabled while staging UI hangs after health deploy.
    # log_if_scheduler_heartbeat_job_missing(app)
