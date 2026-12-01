# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# Knowledge Commons Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more
# details.

"""KCWorksLocalTransfer re-guesses octet-stream PDF mimetypes."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

from kcworks.services.files.transfer import KCWorksLocalTransfer


def test_send_file_reguesses_pdf_from_octet_stream() -> None:
    """Stored octet-stream PDF keys are sent as application/pdf inline."""
    file_instance = MagicMock()
    obj = SimpleNamespace(
        key="paper.pdf",
        basename="paper.pdf",
        mimetype="application/octet-stream",
        file=file_instance,
    )
    file_record = SimpleNamespace(object_version=obj)
    transfer = KCWorksLocalTransfer(
        record=MagicMock(),
        key="paper.pdf",
        file_service=MagicMock(),
        file_record=file_record,
    )

    transfer.send_file(restricted=True, as_attachment=False)

    file_instance.send_file.assert_called_once_with(
        "paper.pdf",
        restricted=True,
        mimetype="application/pdf",
        as_attachment=False,
    )


def test_send_file_keeps_explicit_non_octet_mimetype() -> None:
    """Non-octet stored types are left unchanged."""
    file_instance = MagicMock()
    obj = SimpleNamespace(
        key="paper.pdf",
        basename="paper.pdf",
        mimetype="application/pdf",
        file=file_instance,
    )
    transfer = KCWorksLocalTransfer(
        record=MagicMock(),
        key="paper.pdf",
        file_service=MagicMock(),
        file_record=SimpleNamespace(object_version=obj),
    )

    transfer.send_file(restricted=True, as_attachment=True)

    file_instance.send_file.assert_called_once_with(
        "paper.pdf",
        restricted=True,
        mimetype="application/pdf",
        as_attachment=True,
    )
