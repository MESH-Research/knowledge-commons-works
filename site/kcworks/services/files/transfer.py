# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# Knowledge Commons Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more
# details.

"""File transfer overrides for Scholar-friendly PDF delivery and logos."""

from flask import Response
from invenio_files_rest.helpers import MIMETYPE_WHITELIST
from invenio_files_rest.utils import guess_mimetype
from invenio_records_resources.services.files.transfer import LocalTransfer

LOGO_KEY = "logo"
LOGO_MIMETYPE = "image/png"
LOGO_FILENAME = "logo.png"
_LOGO_FILENAME_BY_MIMETYPE = {
    "image/png": "logo.png",
    "image/jpeg": "logo.jpg",
}

# Types safe to serve inline (non-scriptable), matching files-rest's audio/*
# whitelist class. Without these, sanitize_mimetype rewrites to octet-stream
# and forces attachment — which breaks Safari video preview over S3.
_INLINE_PREVIEW_MIMETYPES = (
    "application/pdf",
    "video/mp4",
    "video/webm",
)


def allow_inline_preview_mimetypes() -> None:
    """Add PDF and preview video types to the files-rest inline whitelist.

    `sanitize_mimetype` rewrites any type outside `MIMETYPE_WHITELIST` to
    `application/octet-stream` (and forces attachment) unless the send is
    trusted. That becomes S3 `ResponseContentType=application/octet-stream`,
    which Safari rejects for `<video>` even when codecs are H.264/AAC.
    Idempotent.
    """
    MIMETYPE_WHITELIST.update(_INLINE_PREVIEW_MIMETYPES)


def allow_inline_pdf_mimetype() -> None:
    """Alias for `allow_inline_preview_mimetypes` (historical name)."""
    allow_inline_preview_mimetypes()


class KCWorksLocalTransfer(LocalTransfer):
    """Local transfer that corrects `application/octet-stream` on send.

    Stored ObjectVersion mimetypes are sometimes `application/octet-stream`
    even for `.pdf` keys. That forces `Content-Disposition: attachment` and
    S3 `ResponseContentType=application/octet-stream`, which hurts Google
    Scholar fulltext indexing. When the stored type is generic, re-guess from
    the object key before sending.

    Community logos use the fixed key `logo` (no extension), so key-based
    guessing stays octet-stream and files-rest forces attachment. For that
    key, use the stored mimetype when set, else `LOGO_MIMETYPE`, and a
    matching `logo.<ext>` download name (storage key stays `logo`).
    """

    def send_file(self, *, restricted: bool, as_attachment: bool) -> Response:
        """Send file, preferring a real type over octet-stream.

        Args:
            restricted: Whether the response should be treated as restricted.
            as_attachment: Force download (`Content-Disposition: attachment`).

        Returns:
            Flask response (typically a 302 to a presigned S3 URL).
        """
        obj = self.file_record.object_version
        mimetype = obj.mimetype
        filename = obj.basename

        if obj.key == LOGO_KEY:
            if mimetype == "application/octet-stream":
                mimetype = LOGO_MIMETYPE
            filename = _LOGO_FILENAME_BY_MIMETYPE.get(mimetype, LOGO_FILENAME)
        elif mimetype == "application/octet-stream":
            guessed = guess_mimetype(obj.key)
            if guessed and guessed != "application/octet-stream":
                mimetype = guessed

        return obj.file.send_file(
            filename,
            restricted=restricted,
            mimetype=mimetype,
            as_attachment=as_attachment,
        )
