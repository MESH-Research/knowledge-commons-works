# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# Knowledge Commons Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more
# details.

"""File transfer overrides for Scholar-friendly PDF delivery."""

from flask import Response
from invenio_files_rest.utils import guess_mimetype
from invenio_records_resources.services.files.transfer import LocalTransfer


class KCWorksLocalTransfer(LocalTransfer):
    """Local transfer that re-guesses `application/octet-stream` mimetypes.

    Stored ObjectVersion mimetypes are sometimes `application/octet-stream`
    even for `.pdf` keys. That forces `Content-Disposition: attachment` and
    S3 `ResponseContentType=application/octet-stream`, which hurts Google
    Scholar fulltext indexing. When the stored type is generic, re-guess from
    the object key before sending.
    """

    def send_file(self, *, restricted: bool, as_attachment: bool) -> Response:
        """Send file, preferring a guessed type over octet-stream.

        Args:
            restricted: Whether the response should be treated as restricted.
            as_attachment: Force download (`Content-Disposition: attachment`).

        Returns:
            Flask response (typically a 302 to a presigned S3 URL).
        """
        obj = self.file_record.object_version
        mimetype = obj.mimetype
        if mimetype == "application/octet-stream":
            guessed = guess_mimetype(obj.key)
            if guessed and guessed != "application/octet-stream":
                mimetype = guessed
        return obj.file.send_file(
            obj.basename,
            restricted=restricted,
            mimetype=mimetype,
            as_attachment=as_attachment,
        )
