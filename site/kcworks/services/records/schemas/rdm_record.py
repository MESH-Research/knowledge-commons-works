# Part of Knowledge Commons Works
# Copyright (C) 2023-2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""RDM record Marshmallow schemas with KCWorks title validation.

Upstream `MetadataSchema` / `TitleSchema` use `validate.Length(min=3)` for
titles. KCWorks uses `RDM_RECORDS_MAX_TITLE_LENGTH` and a minimum of one
non-empty character, aligned with the modular deposit form client schema.

Set `RDM_RECORD_SCHEMA` in `invenio.cfg` to `KCWorksRDMRecordSchema`.
"""

from flask import current_app
from flask_principal import Identity
from invenio_access.permissions import system_process
from invenio_administration.permissions import administration_permission
from invenio_i18n import lazy_gettext as _
from invenio_rdm_records.services.schemas.metadata import MetadataSchema, TitleSchema
from invenio_rdm_records.services.schemas.record import RDMRecordSchema
from marshmallow import ValidationError, fields, post_dump
from marshmallow_utils.fields import NestedAttribute, SanitizedUnicode

from .person_or_org import KCWorksContributorSchema, KCWorksCreatorSchema

# Custom fields that stay on the service dump only for administration and
# system-process identities. Storage and search indexing are unchanged.
ADMIN_DUMP_CUSTOM_FIELDS = ("kcr:notes",)


def validate_title_length(value: str) -> None:
    """Reject blank titles and enforce `RDM_RECORDS_MAX_TITLE_LENGTH`.

    Raises:
        ValidationError: If the title is blank or over the limit.
    """
    max_len = int(current_app.config.get("RDM_RECORDS_MAX_TITLE_LENGTH", 260))
    if len(value) < 1:
        raise ValidationError([_("Title cannot be a blank string.")])
    if len(value) > max_len:
        msg = _("Title cannot be longer than {max_len} characters.").format(
            max_len=max_len
        )
        raise ValidationError([msg])


class KCWorksTitleSchema(TitleSchema):
    """Additional titles: same length rules as the primary title."""

    title = SanitizedUnicode(required=True, validate=validate_title_length)


class KCWorksMetadataSchema(MetadataSchema):
    """Metadata with KCWorks title length rules and `name`-preserving creators."""

    title = SanitizedUnicode(required=True, validate=validate_title_length)
    additional_titles = fields.List(fields.Nested(KCWorksTitleSchema))
    creators = fields.List(fields.Nested(KCWorksCreatorSchema))
    contributors = fields.List(fields.Nested(KCWorksContributorSchema))


def identity_can_dump_admin_custom_fields(identity: Identity | None) -> bool:
    """Return whether `identity` may see admin-only custom fields on dump.

    Allows the system process and identities with `administration-access`
    (the Invenio `Administration` / `administration` role check). Missing
    identity is treated as unauthorized so a dump without context does not
    leak those fields.

    Args:
        identity: Dump identity from the service schema context, if any.

    Returns:
        True when the dump may include admin-only custom fields.
    """
    if identity is None:
        return False
    if system_process in identity.provides:
        return True
    return bool(administration_permission.allows(identity))


class KCWorksRDMRecordSchema(RDMRecordSchema):
    """RDM record schema using `KCWorksMetadataSchema` for `metadata`.

    `custom_fields.kcr:notes` is omitted from dumps unless the identity can
    dump admin custom fields. The parent `post_dump` still runs because this
    hook uses a different method name.
    """

    metadata = NestedAttribute(KCWorksMetadataSchema)

    @post_dump
    def restrict_admin_custom_fields(self, data: dict, many: bool, **kwargs) -> dict:
        """Drop admin-only custom fields unless the dump identity is allowed.

        Args:
            data: Marshmallow dump of the record.
            many: Whether this dump is for a list of records.
            **kwargs: Extra marshmallow hook arguments.

        Returns:
            The dump, with admin-only custom fields removed when needed.
        """
        del many, kwargs
        if identity_can_dump_admin_custom_fields(self.context.get("identity")):
            return data
        custom_fields = data.get("custom_fields")
        if not isinstance(custom_fields, dict):
            return data
        for field_name in ADMIN_DUMP_CUSTOM_FIELDS:
            custom_fields.pop(field_name, None)
        return data
