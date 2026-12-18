# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""HTTP mapping for RDM record deletion-status errors."""

from flask import Response, current_app, make_response, request
from flask_resources import HTTPJSONException
from invenio_i18n import lazy_gettext as _
from invenio_rdm_records.services.errors import DeletionStatusException
from werkzeug.wrappers import Response as WerkzeugResponse

from kcworks.utils.utils import safe_str


def _record_id(record: object | None) -> str | None:
    """Return the record PID value when the exception carries a record.

    Args:
        record: Record attached to the deletion-status exception.

    Returns:
        The PID value, or `None` when it cannot be read.
    """
    if record is None:
        return None
    pid = getattr(record, "pid", None)
    pid_value = safe_str(getattr(pid, "pid_value", None))
    if pid_value:
        return pid_value
    return safe_str(getattr(record, "id", None))


def _deletion_status_value(record: object | None) -> str | None:
    """Return the record's current deletion status code.

    Args:
        record: Record attached to the deletion-status exception.

    Returns:
        Status code such as `P`, `D`, or `X`, or `None`.
    """
    if record is None:
        return None
    return safe_str(getattr(getattr(record, "deletion_status", None), "status", None))


def _expected_status_value(expected_status: object) -> str:
    """Return a log-safe expected deletion status.

    Args:
        expected_status: Status stored on `DeletionStatusException`.

    Returns:
        Enum value when present, otherwise the string form.
    """
    value = safe_str(getattr(expected_status, "value", None))
    if value:
        return value
    return str(expected_status)


def deletion_status_error_handler(
    exc: DeletionStatusException,
) -> Response | WerkzeugResponse:
    """Map `DeletionStatusException` to a client response.

    A repeated `DELETE` of a record that is already deleted is treated as
    success (`204`). Other deletion-workflow mismatches return `409` and are
    logged at WARNING.

    Args:
        exc: The service exception, including the target record.

    Returns:
        An empty `204` response for an idempotent repeat delete, or a JSON
        `409` response for any other deletion-status mismatch.
    """
    record = exc.record
    if (
        request.method == "DELETE"
        and request.endpoint == "records.delete_record"
        and record is not None
        and record.deletion_status.is_deleted
    ):
        return make_response("", 204)

    current_app.logger.warning(
        "Deletion status conflict for %s %s (endpoint=%s, record=%s, "
        "status=%s, expected=%s).",
        request.method,
        request.path,
        request.endpoint,
        _record_id(record),
        _deletion_status_value(record),
        _expected_status_value(exc.expected_status),
    )
    return HTTPJSONException(
        code=409,
        description=_("The record's deletion status does not allow this action."),
    ).get_response()
