# Part of Knowledge Commons Works
# Copyright (C) 2023-2026, MESH Research
#
# Knowledge-Commons-Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more details.

"""Helpers for Globus Auth authorize URLs and token exchange."""

import os
from typing import cast
from urllib.parse import urlencode

import requests


def get_authorize_url(state: str | None = None) -> str:
    """Build the URL that redirects users to Globus Auth `/authorize`.

    Args:
        state: Optional OAuth `state` value to include in the query string.

    Returns:
        The full Globus Auth authorize URL.
    """
    # e.g. https://auth.globus.org/v2/oauth2/authorize
    auth_url = os.getenv("GLOBUS_AUTH_URL")
    client_id = os.getenv("GLOBUS_CLIENT_ID")
    # http://localhost:5000/globus/callback
    redirect_to = os.getenv("GLOBUS_REDIRECT_URI")
    # urn:globus:auth:scope:transfer.api.globus.org:all
    scope = os.getenv("GLOBUS_SCOPE")

    params = {
        "client_id": client_id,
        "redirect_uri": redirect_to,
        "response_type": "code",
        "scope": scope,
    }
    if state:
        params["state"] = state

    return f"{auth_url}?{urlencode(params)}"


def exchange_authorization_code(code: str) -> dict:
    """Exchange a Globus Auth callback `code` for a token payload.

    Args:
        code: Authorization code from the Globus callback.

    Returns:
        JSON payload from the token endpoint, including `access_token` and
        `expires_in`.
    """
    # e.g. https://auth.globus.org/v2/oauth2/token
    token_url = cast(str, os.getenv("GLOBUS_TOKEN_URL"))
    client_id = cast(str, os.getenv("GLOBUS_CLIENT_ID"))
    client_secret = cast(str, os.getenv("GLOBUS_CLIENT_SECRET"))
    redirect_to = os.getenv("GLOBUS_REDIRECT_URI")

    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_to,
    }

    resp = requests.post(
        token_url,
        data=payload,
        auth=(client_id, client_secret),
    )
    resp.raise_for_status()
    return resp.json()
