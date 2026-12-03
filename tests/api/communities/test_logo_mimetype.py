# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# Knowledge Commons Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more
# details.

"""Tests for community logo mimetype sniffing and persistence.

Uses the real files in `tests/helpers/sample_files`, written through the
application's file storage.
"""

from collections.abc import Callable

import pytest
from invenio_communities.proxies import current_communities
from invenio_files_rest.models import Bucket, FileInstance, ObjectVersion
from kcworks.services.communities.logo_mimetype import (
    ensure_community_logo_mimetype,
    sniff_logo_mimetype,
)
from kcworks.services.files.transfer import LOGO_MIMETYPE


@pytest.fixture
def store_sample(
    running_app, db, test_sample_files_folder
) -> Callable[[str], FileInstance]:
    """Return a function that stores a sample file and returns its `FileInstance`.

    Args:
        running_app: Application fixture.
        db: Database fixture.
        test_sample_files_folder: Path to `tests/helpers/sample_files`.

    Returns:
        A function taking a sample filename and returning the stored
        `FileInstance`.
    """
    bucket = Bucket.create()

    def _store(filename: str) -> FileInstance:
        with (test_sample_files_folder / filename).open("rb") as stream:
            object_version = ObjectVersion.create(bucket, "logo", stream=stream)
        return object_version.file

    return _store


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("sample.png", "image/png"),
        ("sample.jpg", "image/jpeg"),
        ("sample.pdf", LOGO_MIMETYPE),
    ],
)
def test_sniff_reads_header_of_stored_file(
    store_sample, filename: str, expected: str
) -> None:
    """The stored file's header decides the type; non-images fall back."""
    assert sniff_logo_mimetype(store_sample(filename)) == expected


def test_ensure_with_explicit_mimetype_overwrites_stored_type(
    running_app, db, minimal_community_factory
) -> None:
    """An explicit mimetype replaces whatever is stored on the logo object."""
    item = minimal_community_factory(slug="logo-ensure-explicit")
    record = current_communities.service.record_cls.pid.resolve(item.id)
    logo = record.files.get("logo")
    assert logo is not None

    ensure_community_logo_mimetype(record, mimetype="image/jpeg")

    assert logo.object_version.mimetype == "image/jpeg"


def test_ensure_without_mimetype_sniffs_the_seeded_png(
    running_app, db, minimal_community_factory
) -> None:
    """With no explicit mimetype, the seeded branding PNG is sniffed as PNG."""
    item = minimal_community_factory(slug="logo-ensure-sniff")
    record = current_communities.service.record_cls.pid.resolve(item.id)
    logo = record.files.get("logo")
    assert logo is not None
    logo.object_version.mimetype = None
    assert logo.object_version.mimetype == "application/octet-stream"

    ensure_community_logo_mimetype(record)

    assert logo.object_version.mimetype == "image/png"
