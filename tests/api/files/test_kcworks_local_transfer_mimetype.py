# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# Knowledge Commons Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more
# details.

"""KCWorksLocalTransfer mimetype and filename handling for PDFs and logos.

Stores the real files in `tests/helpers/sample_files` through the
application's file storage and inspects the actual responses.
"""

from collections.abc import Callable
from io import BytesIO
from types import SimpleNamespace

import pytest
from flask import Response
from invenio_files_rest.helpers import sanitize_mimetype
from invenio_files_rest.models import Bucket, ObjectVersion
from kcworks.services.files.transfer import (
    KCWorksLocalTransfer,
    allow_inline_preview_mimetypes,
)


@pytest.fixture
def make_transfer(
    running_app, db, test_sample_files_folder
) -> Callable[..., KCWorksLocalTransfer]:
    """Return a factory for transfers over real stored sample files.

    Args:
        running_app: Application fixture.
        db: Database fixture.
        test_sample_files_folder: Path to `tests/helpers/sample_files`.

    Returns:
        A function taking `(sample_name, key, mimetype=None)` and returning a
        `KCWorksLocalTransfer` for the stored object.
    """
    bucket = Bucket.create()

    def _make(
        sample_name: str, key: str, mimetype: str | None = None
    ) -> KCWorksLocalTransfer:
        with (test_sample_files_folder / sample_name).open("rb") as stream:
            object_version = ObjectVersion.create(
                bucket, key, stream=stream, mimetype=mimetype
            )
        return KCWorksLocalTransfer(
            record=None,
            key=key,
            file_service=None,
            file_record=SimpleNamespace(object_version=object_version),
        )

    return _make


def _body(response: Response) -> bytes:
    """Return the full body of a streamed file response.

    Args:
        response: Response returned by `send_file`.

    Returns:
        The response body bytes.
    """
    response.direct_passthrough = False
    return response.get_data()


def test_allow_inline_preview_mimetypes_whitelists_video() -> None:
    """Preview video types survive sanitize_mimetype after the allow hook."""
    allow_inline_preview_mimetypes()

    assert sanitize_mimetype("video/mp4") == "video/mp4"
    assert sanitize_mimetype("video/webm") == "video/webm"
    assert sanitize_mimetype("application/pdf") == "application/pdf"


def test_send_file_reguesses_pdf_from_octet_stream(
    running_app, make_transfer, test_sample_files_folder
) -> None:
    """A stored octet-stream PDF is served as inline `application/pdf`."""
    transfer = make_transfer(
        "sample.pdf", "sample.pdf", mimetype="application/octet-stream"
    )

    with running_app.app.test_request_context():
        response = transfer.send_file(restricted=True, as_attachment=False)
        body = _body(response)

    assert response.mimetype == "application/pdf"
    assert response.headers["Content-Disposition"] == "inline"
    assert body == (test_sample_files_folder / "sample.pdf").read_bytes()


@pytest.mark.parametrize(
    ("key", "stored_mimetype", "expected_mimetype"),
    [
        ("clip.mp4", "video/mp4", "video/mp4"),
        ("clip.mp4", "application/octet-stream", "video/mp4"),
        ("clip.webm", "video/webm", "video/webm"),
    ],
)
def test_send_file_serves_preview_video_inline(
    running_app,
    db,
    key: str,
    stored_mimetype: str,
    expected_mimetype: str,
) -> None:
    """MP4/WebM are served inline with a real video Content-Type (Safari)."""
    allow_inline_preview_mimetypes()
    bucket = Bucket.create()
    payload = b"\x00\x00\x00\x18ftypmp42"
    object_version = ObjectVersion.create(
        bucket, key, stream=BytesIO(payload), mimetype=stored_mimetype
    )
    transfer = KCWorksLocalTransfer(
        record=None,
        key=key,
        file_service=None,
        file_record=SimpleNamespace(object_version=object_version),
    )

    with running_app.app.test_request_context():
        response = transfer.send_file(restricted=True, as_attachment=False)
        body = _body(response)

    assert response.mimetype == expected_mimetype
    assert response.headers["Content-Disposition"] == "inline"
    assert body == payload


def test_send_file_keeps_explicit_non_octet_mimetype(
    running_app, make_transfer
) -> None:
    """A stored `application/pdf` is left unchanged and honors `as_attachment`."""
    transfer = make_transfer("sample.pdf", "sample.pdf", mimetype="application/pdf")

    with running_app.app.test_request_context():
        response = transfer.send_file(restricted=True, as_attachment=True)

    assert response.mimetype == "application/pdf"
    assert "attachment" in response.headers["Content-Disposition"]
    assert "filename=sample.pdf" in response.headers["Content-Disposition"]


@pytest.mark.parametrize(
    ("sample_name", "stored_mimetype", "expected_mimetype"),
    [
        ("sample.png", None, "image/png"),
        ("sample.png", "application/octet-stream", "image/png"),
        ("sample.jpg", "image/jpeg", "image/jpeg"),
    ],
)
def test_logo_key_is_sent_inline_with_image_type(
    running_app,
    make_transfer,
    test_sample_files_folder,
    sample_name: str,
    stored_mimetype: str | None,
    expected_mimetype: str,
) -> None:
    """The extensionless `logo` key is served inline with an image type."""
    transfer = make_transfer(sample_name, "logo", mimetype=stored_mimetype)

    with running_app.app.test_request_context():
        response = transfer.send_file(restricted=False, as_attachment=False)
        body = _body(response)

    assert response.mimetype == expected_mimetype
    assert response.headers["Content-Disposition"] == "inline"
    assert body == (test_sample_files_folder / sample_name).read_bytes()


@pytest.mark.parametrize(
    ("sample_name", "stored_mimetype", "expected_filename"),
    [
        ("sample.png", None, "logo.png"),
        ("sample.jpg", "image/jpeg", "logo.jpg"),
    ],
)
def test_logo_key_download_name_matches_image_type(
    running_app,
    make_transfer,
    sample_name: str,
    stored_mimetype: str | None,
    expected_filename: str,
) -> None:
    """Downloads of the `logo` key get a `logo.<ext>` name matching the image."""
    transfer = make_transfer(sample_name, "logo", mimetype=stored_mimetype)

    with running_app.app.test_request_context():
        response = transfer.send_file(restricted=False, as_attachment=True)

    assert f"filename={expected_filename}" in response.headers["Content-Disposition"]
