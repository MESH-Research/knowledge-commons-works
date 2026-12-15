# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Tests that `custom_fields.kcr:notes` dumps only for admin identities."""

from collections.abc import Callable

from flask_principal import AnonymousIdentity
from flask_sqlalchemy import SQLAlchemy
from invenio_access.permissions import system_identity
from invenio_rdm_records.proxies import current_rdm_records_service as records_service
from kcworks.services.records.schemas import (
    KCWorksRDMRecordSchema,
    identity_can_dump_admin_custom_fields,
)

from tests.conftest import RunningApp
from tests.fixtures.users import AugmentedUserFixture, get_authenticated_identity

NOTES_VALUE = "Deposit notes for curators."


def _record_metadata_with_notes(record_metadata: Callable) -> dict:
    """Return minimal record metadata that includes `kcr:notes`.

    Args:
        record_metadata: `TestRecordMetadata` factory fixture.

    Returns:
        Metadata payload for draft/record creation.
    """
    metadata = record_metadata()
    payload = metadata.metadata_in
    payload["custom_fields"] = {
        **payload.get("custom_fields", {}),
        "kcr:notes": NOTES_VALUE,
    }
    return payload


def test_identity_can_dump_admin_custom_fields(
    running_app: RunningApp,
    db: SQLAlchemy,
    admin: AugmentedUserFixture,
    user_factory: Callable,
    admin_role_need,
):
    """System and administration identities may dump admin custom fields."""
    del running_app, db, admin_role_need
    regular = user_factory(email="notes-reader@example.org")

    assert identity_can_dump_admin_custom_fields(system_identity)
    assert identity_can_dump_admin_custom_fields(
        get_authenticated_identity(admin.user)
    )
    assert not identity_can_dump_admin_custom_fields(
        get_authenticated_identity(regular.user)
    )
    assert not identity_can_dump_admin_custom_fields(AnonymousIdentity())
    assert not identity_can_dump_admin_custom_fields(None)


def test_schema_dump_hides_notes_without_admin_identity(
    running_app: RunningApp,
    db: SQLAlchemy,
    record_metadata: Callable,
    minimal_published_record_factory: Callable,
    user_factory: Callable,
    admin: AugmentedUserFixture,
    admin_role_need,
    search_clear: Callable,
):
    """Schema dump keeps notes for system/admin and strips them otherwise."""
    del running_app, db, admin_role_need, search_clear
    payload = _record_metadata_with_notes(record_metadata)
    record = minimal_published_record_factory(metadata=payload)._record
    regular = user_factory(email="notes-schema@example.org")

    system_dump = KCWorksRDMRecordSchema(
        context={"identity": system_identity, "record": record}
    ).dump(record)
    admin_dump = KCWorksRDMRecordSchema(
        context={
            "identity": get_authenticated_identity(admin.user),
            "record": record,
        }
    ).dump(record)
    user_dump = KCWorksRDMRecordSchema(
        context={
            "identity": get_authenticated_identity(regular.user),
            "record": record,
        }
    ).dump(record)
    anonymous_dump = KCWorksRDMRecordSchema(
        context={"identity": AnonymousIdentity(), "record": record}
    ).dump(record)
    missing_identity_dump = KCWorksRDMRecordSchema().dump(record)

    assert system_dump["custom_fields"]["kcr:notes"] == NOTES_VALUE
    assert admin_dump["custom_fields"]["kcr:notes"] == NOTES_VALUE
    assert "kcr:notes" not in user_dump["custom_fields"]
    assert "kcr:notes" not in anonymous_dump["custom_fields"]
    assert "kcr:notes" not in missing_identity_dump["custom_fields"]
    assert record.custom_fields["kcr:notes"] == NOTES_VALUE


def test_record_api_dump_hides_notes_from_non_admin(
    running_app: RunningApp,
    db: SQLAlchemy,
    record_metadata: Callable,
    minimal_published_record_factory: Callable,
    client_with_login: Callable,
    user_factory: Callable,
    admin: AugmentedUserFixture,
    search_clear: Callable,
    reindex_resource_types: Callable,
):
    """Public and owner API reads omit notes; admin reads include them."""
    del db, search_clear, reindex_resource_types
    app = running_app.app
    payload = _record_metadata_with_notes(record_metadata)
    owner = user_factory(email="notes-owner@example.org")
    record_item = minimal_published_record_factory(
        metadata=payload,
        identity=get_authenticated_identity(owner.user),
    )
    recid = record_item.id

    stored = records_service.read(system_identity, recid).to_dict()
    assert stored["custom_fields"]["kcr:notes"] == NOTES_VALUE

    with app.test_client() as client:
        anonymous = client.get(f"/api/records/{recid}")
        assert anonymous.status_code == 200
        assert "kcr:notes" not in anonymous.json["custom_fields"]

        owner_client = client_with_login(client, owner.user)
        owner_resp = owner_client.get(f"/api/records/{recid}")
        assert owner_resp.status_code == 200
        assert "kcr:notes" not in owner_resp.json["custom_fields"]

        admin_client = client_with_login(client, admin.user)
        admin_resp = admin_client.get(f"/api/records/{recid}")
        assert admin_resp.status_code == 200
        assert admin_resp.json["custom_fields"]["kcr:notes"] == NOTES_VALUE


def test_draft_api_dump_hides_notes_from_non_admin(
    running_app: RunningApp,
    db: SQLAlchemy,
    record_metadata: Callable,
    minimal_draft_record_factory: Callable,
    client_with_login: Callable,
    user_factory: Callable,
    admin: AugmentedUserFixture,
    search_clear: Callable,
):
    """Draft REST dumps follow the same admin-only notes rule.

    Draft read is limited to preview identities, so the admin case uses a
    draft owned by the admin user.
    """
    del db, search_clear
    app = running_app.app
    payload = _record_metadata_with_notes(record_metadata)
    owner = user_factory(email="notes-draft-owner@example.org")
    draft = minimal_draft_record_factory(
        metadata=payload,
        identity=get_authenticated_identity(owner.user),
    )
    draft_id = draft.id
    admin_draft = minimal_draft_record_factory(
        metadata=payload,
        identity=get_authenticated_identity(admin.user),
    )
    admin_draft_id = admin_draft.id

    stored = records_service.read_draft(system_identity, draft_id).to_dict()
    assert stored["custom_fields"]["kcr:notes"] == NOTES_VALUE
    admin_stored = records_service.read_draft(
        system_identity, admin_draft_id
    ).to_dict()
    assert admin_stored["custom_fields"]["kcr:notes"] == NOTES_VALUE

    with app.test_client() as client:
        owner_client = client_with_login(client, owner.user)
        owner_resp = owner_client.get(f"/api/records/{draft_id}/draft")
        assert owner_resp.status_code == 200
        assert "kcr:notes" not in owner_resp.json["custom_fields"]

        admin_client = client_with_login(client, admin.user)
        admin_resp = admin_client.get(f"/api/records/{admin_draft_id}/draft")
        assert admin_resp.status_code == 200
        assert admin_resp.json["custom_fields"]["kcr:notes"] == NOTES_VALUE
