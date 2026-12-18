# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Redirect user avatar requests to the image URL synced from Profiles.

Monkeypatches `UsersResource.avatar` (`/api/users/<id>/avatar.svg`). When the
user's profile has an `avatar_url` on an allowed `https` host, the endpoint
answers with a cacheable 302 to that URL. Otherwise it serves the upstream
letter-icon SVG exactly as `invenio-users-resources` does.

Call `patch_users_avatar_redirect()` from `kcworks.ext` `init_views` before
API blueprints bind the view. The patched method must stay named `avatar`
(Flask endpoint name).
"""

from typing import cast
from urllib.parse import urlsplit

from flask import Response, current_app, g, redirect, send_file
from flask_resources import resource_requestctx
from invenio_records_resources.resources.records.resource import request_view_args
from invenio_users_resources.resources.users.resource import UsersResource
from invenio_users_resources.services.results import AvatarResult

_DEFAULT_REDIRECT_MAX_AGE = 60 * 60


def _host_allowed(host: str, allowed_hosts: list[str]) -> bool:
    """Check a hostname against the allowed avatar hosts.

    Args:
        host: Lowercase hostname from the avatar URL.
        allowed_hosts: Exact hostnames, or `*.example.org` suffix wildcards.

    Returns:
        `True` if the host matches an allowed entry.
    """
    for allowed in allowed_hosts:
        allowed = allowed.strip().lower()
        if allowed.startswith("*."):
            if host.endswith(allowed[1:]):
                return True
        elif host == allowed:
            return True
    return False


def safe_avatar_url(url: object, allowed_hosts: list[str]) -> str | None:
    """Return the avatar URL if it is safe to redirect to.

    Args:
        url: Raw `avatar_url` value from the user profile.
        allowed_hosts: Hosts that may serve avatars (see
            `USERS_AVATAR_REMOTE_HOSTS`).

    Returns:
        The stripped URL for an `https` URL on an allowed host, else `None`
        (including for empty or non-string values).
    """
    if not isinstance(url, str):
        return None
    url = url.strip()
    if not url:
        return None
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
    except ValueError:
        return None
    if parts.scheme != "https" or not host or parts.username or parts.password:
        return None
    if not _host_allowed(host, allowed_hosts):
        return None
    return url


def _send_letter_avatar(avatar: AvatarResult) -> Response:
    """Serve the generated letter-icon SVG (same as upstream).

    Args:
        avatar: Avatar result from `UsersService.read_avatar`.

    Returns:
        File response with the generated SVG.
    """
    return send_file(
        avatar.bytes_io,
        mimetype=avatar.mimetype,
        as_attachment=False,
        download_name=avatar.name,
        etag=avatar.etag,
        last_modified=avatar.last_modified,
        max_age=avatar.max_age,
    )


@request_view_args
def avatar(self: UsersResource) -> Response:
    """Get a user's avatar, redirecting to the Profiles image when available.

    Args:
        self: `UsersResource` instance.

    Returns:
        A cacheable 302 to the synced Profiles avatar, or the generated
        letter-icon SVG when the user has no usable `avatar_url`.
    """
    result = self.service.read_avatar(
        id_=resource_requestctx.view_args["id"],
        identity=g.identity,
    )
    profile = getattr(result._obj, "profile", None) or {}
    url = safe_avatar_url(
        profile.get("avatar_url"),
        current_app.config.get("USERS_AVATAR_REMOTE_HOSTS", []),
    )
    if url is None:
        return _send_letter_avatar(result)

    response = redirect(url, code=302)
    response.cache_control.public = True
    response.cache_control.max_age = current_app.config.get(
        "USERS_AVATAR_REDIRECT_MAX_AGE", _DEFAULT_REDIRECT_MAX_AGE
    )
    # flask.redirect returns werkzeug.Response; ty expects flask.Response.
    return cast(Response, response)


def patch_users_avatar_redirect() -> None:
    """Patch `UsersResource.avatar` (idempotent)."""
    if UsersResource.avatar is avatar:
        return
    UsersResource.avatar = avatar  # type: ignore[method-assign]
