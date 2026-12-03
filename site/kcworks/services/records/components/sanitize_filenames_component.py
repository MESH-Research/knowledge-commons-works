# Part of knowledge-commons-works
# Copyright (C) 2023-2026, MESH Research
#
# knowledge-commons-works is free software; you can redistribute and/or
# modify it under the terms of the MIT License; see LICENSE file for more
# details.

"""Service component to sanitize problematic characters in uploaded filenames."""

from invenio_records_resources.services.files.components.base import (
    FileServiceComponent,
)

from invenio_record_importer_kcworks.services.files import FilesHelper


class FileNameSanitizerComponent(FileServiceComponent):
    """Service component to sanitize problematic characters in filenames.

    This is called by the init_files method of the invenio-rdm-records record
    file service (invenio-records-resources/services/files/service::FileService).

    Filenames are sanitized with `FilesHelper.sanitize_filename` from the
    record importer, so that uploads through the API and imports use the same
    rules. This sanitizes the file key on the record's file manager, the
    uploaded filename, and the record file url links.
    """

    def init_files(self, identity, id_, record, data):
        """Sanitize filenames before initialization."""
        for file_metadata in data:
            raw_key = file_metadata.get("key")
            if isinstance(raw_key, str):
                file_metadata["key"] = FilesHelper.sanitize_filename(raw_key)
