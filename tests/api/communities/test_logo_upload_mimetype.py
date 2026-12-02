# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Integration tests for the logo mimetype recorded on community upload.

Uploads the real files in `tests/helpers/sample_files` through
`CommunityService.update_logo`.
"""

import pytest
from invenio_access.permissions import system_identity
from invenio_communities.proxies import current_communities


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("sample.png", "image/png"),
        ("sample.jpg", "image/jpeg"),
        ("sample.pdf", "image/png"),
    ],
)
def test_upload_records_sniffed_mimetype(
    running_app,
    db,
    minimal_community_factory,
    test_sample_files_folder,
    filename: str,
    expected: str,
) -> None:
    """The stored logo object gets the sniffed image type (PNG for non-images)."""
    item = minimal_community_factory(slug="logo-upload-mimetype")

    with (test_sample_files_folder / filename).open("rb") as stream:
        current_communities.service.update_logo(system_identity, item.id, stream)

    record = current_communities.service.record_cls.pid.resolve(item.id)
    logo = record.files.get("logo")
    assert logo is not None
    assert logo.object_version.mimetype == expected
