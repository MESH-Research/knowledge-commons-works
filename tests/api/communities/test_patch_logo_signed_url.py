# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Tests for memoized community-logo signed URLs.

Runs `_send_memoized_s3_logo` against real communities, real logo files, and
the real Redis cache. Only the S3 signer is stubbed, because the test stack has
no S3 service. The `read_logo` dispatch (restricted or local storage falling
through to `item.send_file`) is not covered here.
"""

import itertools
from collections.abc import Iterator
from types import SimpleNamespace
from typing import Any

import pytest
from flask import Response
from invenio_access.permissions import system_identity
from invenio_cache import current_cache
from invenio_communities.proxies import current_communities
from kcworks.services.communities.patch_logo_signed_url import (
    _CACHE_KEY_PREFIX,
    _CACHE_MARGIN_SECONDS,
    _send_memoized_s3_logo,
)

SIGNED_EXPIRATION = 60 * 60 * 24 * 7


@pytest.fixture
def logo_cache_keys(running_app) -> Iterator[list[str]]:
    """Collect memo keys created by a test and delete them afterwards.

    Args:
        running_app: Application fixture.

    Yields:
        A list the test appends memo keys to.
    """
    keys: list[str] = []
    yield keys
    for key in keys:
        current_cache.delete(key)


@pytest.fixture
def signing_config(running_app, monkeypatch: pytest.MonkeyPatch) -> None:
    """Set the logo signed-URL lifetime on the running app.

    Args:
        running_app: Application fixture.
        monkeypatch: Pytest fixture used to set the config value.
    """
    monkeypatch.setitem(
        running_app.app.config, "S3_LOGO_URL_EXPIRATION", SIGNED_EXPIRATION
    )


@pytest.fixture
def fake_s3_fs() -> SimpleNamespace:
    """Return a stand-in S3 filesystem that records and numbers signed URLs.

    Returns:
        A namespace whose `url` mints `https://s3.test/...` URLs and whose
        `calls` lists the keyword arguments of each call.
    """
    counter = itertools.count(1)
    fs = SimpleNamespace(calls=[])

    def url(path: str, expires: int | None = None, **kwargs: Any) -> str:
        fs.calls.append({"path": path, "expires": expires, **kwargs})
        return f"https://s3.test/{path}?sig={next(counter)}"

    fs.url = url
    return fs


def _read_logo_item(community_id: str) -> Any:
    """Return the real logo `FileItem` for a community.

    Args:
        community_id: Community UUID or slug.

    Returns:
        The `FileItem` returned by `CommunityService.read_logo`.
    """
    return current_communities.service.read_logo(system_identity, community_id)


def _memo_key(item: Any) -> str:
    """Return the memo key `_send_memoized_s3_logo` uses for `item`.

    Args:
        item: Logo `FileItem`.

    Returns:
        The cache key for the item's community and current checksum.
    """
    file_instance = item._file.object_version.file
    return f"{_CACHE_KEY_PREFIX}{item._record.id}:{file_instance.checksum}"


def _send(
    item: Any,
    fs: SimpleNamespace,
    monkeypatch: pytest.MonkeyPatch,
) -> Response:
    """Send the logo with the S3 filesystem stubbed for this call only.

    Args:
        item: Logo `FileItem`.
        fs: Stand-in S3 filesystem.
        monkeypatch: Pytest fixture used to patch storage for this call.

    Returns:
        The response from `_send_memoized_s3_logo`.
    """
    storage_cls = type(item._file.object_version.file.storage())
    with monkeypatch.context() as patch:
        patch.setattr(storage_cls, "_get_fs", lambda self, *a, **k: (fs, "bucket/logo"))
        return _send_memoized_s3_logo(item, restricted=False)


def test_first_request_mints_and_caches_signed_url(
    running_app,
    db,
    minimal_community_factory,
    signing_config,
    fake_s3_fs,
    logo_cache_keys,
    monkeypatch,
) -> None:
    """A cache miss mints one signed URL and stores it in the real cache."""
    community = minimal_community_factory(slug="logo-memo-first")
    item = _read_logo_item(community.id)
    key = _memo_key(item)
    logo_cache_keys.append(key)

    response = _send(item, fake_s3_fs, monkeypatch)

    assert response.status_code == 302
    assert len(fake_s3_fs.calls) == 1
    assert fake_s3_fs.calls[0]["expires"] == SIGNED_EXPIRATION
    assert current_cache.get(key) == response.headers["Location"]


def test_second_request_reuses_cached_url(
    running_app,
    db,
    minimal_community_factory,
    signing_config,
    fake_s3_fs,
    logo_cache_keys,
    monkeypatch,
) -> None:
    """A cache hit returns the same `Location` without minting a new URL."""
    community = minimal_community_factory(slug="logo-memo-second")
    item = _read_logo_item(community.id)
    logo_cache_keys.append(_memo_key(item))

    first = _send(item, fake_s3_fs, monkeypatch)
    second = _send(item, fake_s3_fs, monkeypatch)

    assert len(fake_s3_fs.calls) == 1
    assert second.headers["Location"] == first.headers["Location"]


def test_uploading_a_new_logo_mints_a_new_url(
    running_app,
    db,
    minimal_community_factory,
    test_sample_files_folder,
    signing_config,
    fake_s3_fs,
    logo_cache_keys,
    monkeypatch,
) -> None:
    """Replacing the logo file changes the checksum and bypasses the old memo."""
    community = minimal_community_factory(slug="logo-memo-replace")
    original_item = _read_logo_item(community.id)
    original_key = _memo_key(original_item)
    logo_cache_keys.append(original_key)
    first = _send(original_item, fake_s3_fs, monkeypatch)

    with (test_sample_files_folder / "sample.jpg").open("rb") as stream:
        current_communities.service.update_logo(system_identity, community.id, stream)
    replaced_item = _read_logo_item(community.id)
    replaced_key = _memo_key(replaced_item)
    logo_cache_keys.append(replaced_key)
    second = _send(replaced_item, fake_s3_fs, monkeypatch)

    assert replaced_key != original_key
    assert len(fake_s3_fs.calls) == 2
    assert second.headers["Location"] != first.headers["Location"]


def test_octet_stream_logo_is_signed_as_png_inline(
    running_app,
    db,
    minimal_community_factory,
    signing_config,
    fake_s3_fs,
    logo_cache_keys,
    monkeypatch,
) -> None:
    """An octet-stream logo is signed as inline `image/png` with a long max-age."""
    community = minimal_community_factory(slug="logo-memo-octet")
    item = _read_logo_item(community.id)
    logo_cache_keys.append(_memo_key(item))
    item._file.object_version.mimetype = None
    assert item._file.object_version.mimetype == "application/octet-stream"

    response = _send(item, fake_s3_fs, monkeypatch)

    assert response.mimetype == "image/png"
    call = fake_s3_fs.calls[0]
    assert call["ResponseContentType"] == "image/png"
    assert call["ResponseContentDisposition"] == "inline"
    max_age = SIGNED_EXPIRATION - _CACHE_MARGIN_SECONDS
    assert call["ResponseCacheControl"] == f"public, max-age={max_age}"
