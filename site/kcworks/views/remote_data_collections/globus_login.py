# Part of Knowledge Commons Works
# Copyright (C) 2023-2026, MESH Research
#
# Knowledge-Commons-Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more details.

"""View functions for initiating a Globus authentication."""

from typing import cast

from flask import Response, current_app, redirect, request, session, url_for
from flask.views import View
from flask_login import login_required
from invenio_oauthclient._compat import _create_identifier
from invenio_oauthclient.handlers import set_session_next_url
from invenio_oauthclient.proxies import current_oauthclient
from invenio_oauthclient.utils import get_safe_redirect_target, serializer

from kcworks.services.remote_data_collections.scopes import build_globus_oauth_scopes


class GlobusStart(View):
    """GET /globus/login/start -> Globus Auth authorize with dynamic scopes."""

    decorators = [login_required]

    def dispatch_request(self) -> Response:
        """Start Globus OAuth with scopes for Transfer and GCS Manager.

        Query params:

        - `next`: return URL after authorization (deposit page).
        - `host_id`: optional GCS host UUID for `manage_collections`.
        - `mapped_collection_id`: optional mapped collection UUID for
          `data_access` dependents.

        When host/mapped IDs are omitted, scopes are built from
        `GLOBUS_MAPPED_COLLECTIONS`.

        Returns:
            Redirect to Globus Auth authorize URL.
        """
        next_url = request.args.get("next") or get_safe_redirect_target(arg="next")
        if not next_url:
            next_url = "/uploads/new"

        host_id = request.args.get("host_id") or None
        mapped_collection_id = request.args.get("mapped_collection_id") or None

        config = current_app.config.get("GLOBUS_MAPPED_COLLECTIONS") or {}
        scope = build_globus_oauth_scopes(
            host_id=host_id,
            mapped_collection_id=mapped_collection_id,
            mapped_collections_config=None if host_id else config,
        )

        # Persist next URL the same way invenio-oauthclient login does.
        set_session_next_url("globus", next_url)
        session["after_globus"] = next_url

        oauth = current_oauthclient.oauth
        remote_app = "globus"
        if remote_app not in oauth.remote_apps:
            current_app.logger.error("Globus OAuth remote app is not configured.")
            return cast(Response, redirect(next_url))

        callback_url = url_for(
            "invenio_oauthclient.authorized",
            remote_app=remote_app,
            _external=True,
            _scheme="https",
        )
        state_token = serializer.dumps(
            {
                "app": remote_app,
                "next": next_url,
                "sid": _create_identifier(),
            }
        )

        # Pass `scope` as authorize kwargs so it overrides static
        # `request_token_params` without mutating process-global config.
        return cast(
            Response,
            oauth.remote_apps[remote_app].authorize(
                callback=callback_url,
                state=state_token,
                scope=scope,
            ),
        )
