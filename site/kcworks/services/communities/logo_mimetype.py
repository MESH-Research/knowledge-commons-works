# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Set `ObjectVersion.mimetype` on community logos at write time.

Register `LogoMimetypeComponent` after `DefaultBrandingComponent`.
"""

from typing import Any

from invenio_records_resources.services.records.components import ServiceComponent

from kcworks.services.files.transfer import LOGO_MIMETYPE

_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
_JPEG_MAGIC = b"\xff\xd8\xff"


def sniff_logo_mimetype(file_instance: Any) -> str:
    """Return `image/png` or `image/jpeg` from the file header.

    Args:
        file_instance: `FileInstance` for the logo object.

    Returns:
        Detected image MIME type, or `LOGO_MIMETYPE` if unknown.
    """
    with file_instance.storage().open("rb") as stream:
        header = stream.read(8)
    if header.startswith(_PNG_MAGIC):
        return "image/png"
    if header.startswith(_JPEG_MAGIC):
        return "image/jpeg"
    return LOGO_MIMETYPE


def ensure_community_logo_mimetype(
    record: Any,
    mimetype: str | None = None,
) -> None:
    """Set `ObjectVersion.mimetype` on `record.files["logo"]` if present.

    Args:
        record: Community record API instance.
        mimetype: Type to store. When `None`, sniff the stored object.
    """
    logo = record.files.get("logo")
    if logo is None or logo.object_version is None:
        return
    if mimetype is None:
        mimetype = sniff_logo_mimetype(logo.object_version.file)
    logo.object_version.mimetype = mimetype


class LogoMimetypeComponent(ServiceComponent):
    """Persist logo MIME type after logo bytes are written."""

    def create(
        self,
        identity: Any,
        data: dict[str, Any] | None = None,
        record: Any = None,
        **kwargs: Any,
    ) -> None:
        """Set create-time logo mimetype to PNG."""
        if record is None:
            return
        ensure_community_logo_mimetype(record, mimetype=LOGO_MIMETYPE)

    def update_logo(
        self,
        identity: Any,
        record: Any = None,
        **kwargs: Any,
    ) -> None:
        """Sniff and store MIME type after a user logo upload."""
        if record is None:
            return
        ensure_community_logo_mimetype(record, mimetype=None)

    def delete_logo(
        self,
        identity: Any,
        record: Any = None,
        deleted_file: Any = None,
        **kwargs: Any,
    ) -> None:
        """Set re-seeded logo mimetype to PNG after delete."""
        if record is None:
            return
        ensure_community_logo_mimetype(record, mimetype=LOGO_MIMETYPE)
