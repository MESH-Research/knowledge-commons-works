# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""HTTP mapping for record deletion-status conflicts."""

import logging

from invenio_rdm_records.records.api import RDMRecord


def _admin_headers(headers: dict, admin) -> dict:
    """Return JSON headers authenticated as the admin fixture.

    Args:
        headers: Base request headers.
        admin: Admin user fixture with a personal token.

    Returns:
        Headers including `Authorization` for the admin token.
    """
    return {
        **headers,
        "Authorization": f"Bearer {admin.allowed_token}",
    }


def test_repeat_soft_delete_returns_204(
    client,
    headers,
    admin,
    minimal_published_record_factory,
    search_clear,
    db,
    caplog,
):
    """A second DELETE of an already deleted record returns 204."""
    del search_clear, db
    recid = minimal_published_record_factory().id
    auth_headers = _admin_headers(headers, admin)
    payload = {"is_visible": True, "removal_reason": {"id": "spam"}}

    first = client.delete(
        f"/api/records/{recid}/delete",
        headers=auth_headers,
        json=payload,
    )
    assert first.status_code == 204

    original_removal_date = RDMRecord.pid.resolve(recid).tombstone.removal_date

    with caplog.at_level(logging.WARNING):
        second = client.delete(
            f"/api/records/{recid}/delete",
            headers=auth_headers,
            json=payload,
        )
    assert second.status_code == 204
    assert not any(
        "Deletion status conflict" in record.getMessage() for record in caplog.records
    )
    record = RDMRecord.pid.resolve(recid)
    assert record.deletion_status.is_deleted
    assert record.tombstone.removal_date == original_removal_date


def test_restore_published_record_returns_409(
    client,
    headers,
    admin,
    minimal_published_record_factory,
    search_clear,
    db,
    caplog,
):
    """Restoring a record that is still published returns 409 and logs it."""
    del search_clear, db
    recid = minimal_published_record_factory().id

    with caplog.at_level(logging.WARNING):
        response = client.post(
            f"/api/records/{recid}/restore",
            headers=_admin_headers(headers, admin),
        )

    assert response.status_code == 409
    assert response.json["status"] == 409
    assert response.json["message"]
    assert not RDMRecord.pid.resolve(recid).deletion_status.is_deleted
    assert any(
        "Deletion status conflict" in record.getMessage()
        and recid in record.getMessage()
        for record in caplog.records
    )
