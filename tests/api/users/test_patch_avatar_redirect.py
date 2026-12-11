# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Tests for the user avatar redirect to the Profiles image.

Covers URL vetting (`safe_avatar_url`) and the patched
`/api/users/<id>/avatar.svg` endpoint: redirect with cache headers when the
profile has an allowed `avatar_url`, letter-icon SVG fallback otherwise.
"""

import pytest
from flask import Flask
from invenio_db import db
from kcworks.services.users.patch_avatar_redirect import safe_avatar_url

ALLOWED_HOSTS = [
    "www.gravatar.com",
    "kcommons-newprofiles.s3.amazonaws.com",
]
GRAVATAR_URL = (
    "https://www.gravatar.com/avatar/"
    "ffad4c037a71452f104f057a62de261defe2ea04c6ee21d2a9da9ec26c4e8f5c?s=150"
)
PROFILES_S3_URL = (
    "https://kcommons-newprofiles.s3.amazonaws.com/media/profile_images/"
    "8ea42322d1e64e07a5784a31231f85f2.jpg"
)


@pytest.mark.parametrize("url", [GRAVATAR_URL, PROFILES_S3_URL, f"  {GRAVATAR_URL} "])
def test_safe_avatar_url_accepts_allowed_https_hosts(url: str) -> None:
    """Allowed `https` hosts pass through, stripped of whitespace."""
    assert safe_avatar_url(url, ALLOWED_HOSTS) == url.strip()


@pytest.mark.parametrize(
    "url",
    [
        None,
        "",
        "   ",
        123,
        "http://www.gravatar.com/avatar/abc",
        "//www.gravatar.com/avatar/abc",
        "javascript:alert(1)",
        "https://evil.example.org/avatar.jpg",
        "https://www.gravatar.com.evil.example.org/avatar.jpg",
        "https://user:pw@www.gravatar.com/avatar/abc",
        "https://[::1/avatar.jpg",
    ],
)
def test_safe_avatar_url_rejects_unsafe_values(url: object) -> None:
    """Empty, non-string, non-https, userinfo, and off-list hosts are rejected."""
    assert safe_avatar_url(url, ALLOWED_HOSTS) is None


def test_safe_avatar_url_supports_wildcard_host() -> None:
    """`*.example.org` matches subdomains but not the bare or look-alike host."""
    allowed = ["*.example.org"]
    assert safe_avatar_url("https://img.example.org/a.jpg", allowed)
    assert safe_avatar_url("https://example.org/a.jpg", allowed) is None
    assert safe_avatar_url("https://badexample.org/a.jpg", allowed) is None


REDIRECT_MAX_AGE = 1234


def _api_app_from_ui(ui_app: Flask) -> Flask:
    """Return the `/api` Flask app mounted under the combined UI WSGI stack.

    Args:
        ui_app: Combined UI+API Flask application from the test fixtures.

    Returns:
        The Flask app mounted at `/api`.

    Raises:
        TypeError: If the `/api` mount is not a Flask app.
        RuntimeError: If no `/api` DispatcherMiddleware mount is found.
    """
    wsgi: object = ui_app.wsgi_app
    while True:
        mounts = getattr(wsgi, "mounts", None)
        if isinstance(mounts, dict) and "/api" in mounts:
            api_app = mounts["/api"]
            if not isinstance(api_app, Flask):
                raise TypeError(f"Expected Flask API app, got {type(api_app)!r}")
            return api_app
        nested = getattr(wsgi, "app", None)
        if nested is None or nested is wsgi:
            break
        wsgi = nested
    raise RuntimeError("Combined app has no /api DispatcherMiddleware mount")


@pytest.fixture
def avatar_config(app, monkeypatch: pytest.MonkeyPatch) -> None:
    """Set the avatar redirect config on the API app that serves the endpoint.

    The test stack may not carry the `invenio.cfg` values, and the endpoint is
    served by the `/api` app, whose config is separate from the UI app's.

    Args:
        app: Application fixture.
        monkeypatch: Pytest fixture used to set the config values.
    """
    api_app = _api_app_from_ui(app)
    monkeypatch.setitem(api_app.config, "USERS_AVATAR_REMOTE_HOSTS", ALLOWED_HOSTS)
    monkeypatch.setitem(
        api_app.config, "USERS_AVATAR_REDIRECT_MAX_AGE", REDIRECT_MAX_AGE
    )


def _set_avatar_url(user, avatar_url: str | None) -> None:
    """Make the user public and store (or clear) `avatar_url` on the profile."""
    profile = dict(user.user_profile or {})
    if avatar_url is None:
        profile.pop("avatar_url", None)
    else:
        profile["avatar_url"] = avatar_url
    user.user_profile = profile
    user.preferences = {**(user.preferences or {}), "visibility": "public"}
    db.session.commit()


def _get_avatar(app, user):
    with app.test_client() as client:
        return client.get(
            f"{app.config['SITE_API_URL']}/users/{user.id}/avatar.svg",
            follow_redirects=False,
        )


@pytest.mark.parametrize("avatar_url", [GRAVATAR_URL, PROFILES_S3_URL])
def test_avatar_endpoint_redirects_to_profiles_image(
    app, user_factory, avatar_config, avatar_url: str
) -> None:
    """A stored Profiles image URL yields a cacheable 302 to that URL."""
    u = user_factory(email="avatar-redirect@example.org", kc_username="avredirect")
    _set_avatar_url(u.user, avatar_url)

    response = _get_avatar(app, u.user)

    assert response.status_code == 302
    assert response.headers["Location"] == avatar_url
    assert response.cache_control.public
    assert response.cache_control.max_age == REDIRECT_MAX_AGE


@pytest.mark.parametrize(
    "avatar_url",
    [None, "", "http://www.gravatar.com/avatar/abc", "https://evil.example.org/a.jpg"],
)
def test_avatar_endpoint_falls_back_to_letter_icon(
    app, user_factory, avatar_config, avatar_url: str | None
) -> None:
    """Missing, empty, or untrusted URLs serve the generated SVG avatar."""
    u = user_factory(email="avatar-fallback@example.org", kc_username="avfallback")
    _set_avatar_url(u.user, avatar_url)

    response = _get_avatar(app, u.user)

    assert response.status_code == 200
    assert response.mimetype == "image/svg+xml"
    assert b"<svg" in response.data
