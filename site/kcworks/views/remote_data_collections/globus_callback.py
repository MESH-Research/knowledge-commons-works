# Part of Knowledge Commons Works
# Copyright (C) 2023-2026, MESH Research
#
# Knowledge-Commons-Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more details.

"""Callback view for Globus Auth authorization-code redirects."""

from flask import redirect, request, session, url_for
from flask.views import View

from kcworks.services.remote_data_collections.auth_helpers import (
    exchange_authorization_code,
)


class GlobusCallback(View):
    """Handle the redirect back from Globus Auth."""

    def dispatch_request(self):
        """Exchange the callback code and store the token in the session.

        Returns:
            A redirect to the stored post-login destination, or a 400
            response when the authorization code is missing.
        """
        code = request.args.get("code")
        if not code:
            return "Missing authorization code", 400

        token_data = exchange_authorization_code(code)
        session["globus_token"] = token_data

        dest = session.pop("after_globus", url_for("invenio_index"))
        return redirect(dest)
