# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Memoize public community-logo S3 signed URLs for browser caching.

Monkeypatches `CommunityResource.read_logo`. Call
`patch_community_logo_signed_url()` from `kcworks.ext` `init_views` before
API blueprints bind the view. The patched method must stay named `read_logo`
(Flask endpoint name).
"""

from time import time
from typing import Any

from flask import Response, current_app, g
from flask_resources import resource_requestctx
from invenio_cache import current_cache
from invenio_communities.communities.resources.resource import CommunityResource
from invenio_records_resources.resources.records.resource import request_view_args
from invenio_s3.helpers import redirect_stream

from kcworks.services.files.transfer import LOGO_FILENAME, LOGO_MIMETYPE

_CACHE_MARGIN_SECONDS = 120
_CACHE_KEY_PREFIX = "kcworks:community-logo:signed-url:"


def _send_memoized_s3_logo(item: Any, *, restricted: bool) -> Response:
    """302 to a memoized S3 signed URL for a public community logo.

    Args:
        item: Logo `FileItem`.
        restricted: Passed through to `redirect_stream`.

    Returns:
        Flask 302 response with a stable signed `Location` for the memo TTL.
    """
    file_record = item._file
    object_version = file_record.object_version
    file_instance = object_version.file
    community_id = str(item._record.id)
    checksum = file_instance.checksum or str(object_version.version_id)
    key = f"{_CACHE_KEY_PREFIX}{community_id}:{checksum}"
    cached_url = current_cache.get(key)

    mimetype = object_version.mimetype
    if mimetype == "application/octet-stream":
        mimetype = LOGO_MIMETYPE
    filename = "logo.jpg" if mimetype == "image/jpeg" else LOGO_FILENAME

    if cached_url:
        return redirect_stream(
            lambda **_kwargs: cached_url,
            filename,
            mimetype=mimetype,
            restricted=restricted,
            as_attachment=False,
        )

    storage = file_instance.storage()
    fs, path = storage._get_fs()
    expires = current_app.config["S3_LOGO_URL_EXPIRATION"]
    cache_timeout = max(60, expires - _CACHE_MARGIN_SECONDS)
    minted: dict[str, str] = {}

    def s3_url_builder(**kwargs: Any) -> str:
        kwargs.setdefault(
            "ResponseCacheControl",
            f"public, max-age={cache_timeout}",
        )
        url = fs.url(path, expires=expires, **kwargs)
        minted["url"] = url
        return url

    response = redirect_stream(
        s3_url_builder,
        filename,
        mimetype=mimetype,
        restricted=restricted,
        as_attachment=False,
    )
    if "url" in minted:
        current_cache.set(key, minted["url"], timeout=cache_timeout)
    return response


@request_view_args
def read_logo(self: CommunityResource) -> Response:
    """Read community logo; memoize S3 signed URLs for public communities.

    Args:
        self: `CommunityResource` instance.

    Returns:
        File response (302 to S3, or streamed content for local storage).
    """
    community_pid = resource_requestctx.view_args["pid_value"]
    item = self.service.read_logo(
        g.identity,
        community_pid,
    )
    is_restricted = item._record.access.visibility_is_restricted
    is_s3 = item._file.object_version.file.uri.startswith("s3://")

    if is_restricted or not is_s3:
        response = item.send_file(restricted=is_restricted)
        if not is_restricted:
            max_age = current_app.config["S3_LOGO_URL_EXPIRATION"]
            response.cache_control.public = True
            response.cache_control.max_age = max_age
            response.expires = int(time() + max_age)
        return response

    return _send_memoized_s3_logo(item, restricted=False)


def patch_community_logo_signed_url() -> None:
    """Patch `CommunityResource.read_logo` (idempotent)."""
    if CommunityResource.read_logo is read_logo:
        return
    CommunityResource.read_logo = read_logo  # type: ignore[method-assign]
