# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Record resource error-handler overrides."""

from invenio_rdm_records.resources.config import error_handlers
from invenio_rdm_records.services.errors import DeletionStatusException

from kcworks.resources.records.error_handlers import deletion_status_error_handler

RDM_RECORDS_ERROR_HANDLERS = {
    **error_handlers,
    DeletionStatusException: deletion_status_error_handler,
}
"""Records REST error handlers, including deletion-status mapping."""
