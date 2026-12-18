# Part of Knowledge Commons Works
# Copyright (C) 2024-2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Parse and classify Globus Transfer endpoint/collection documents."""

from __future__ import annotations

import re
from typing import Any, Literal
from uuid import UUID

EndpointKind = Literal["host", "mapped", "guest"]

# Synthetic Formik / resolve `host_endpoint_id` for Globus Connect Personal.
# GCP mapped collections have no real parent host; the deposit UI groups them
# under this sentinel so they appear as mapped-collection choices.
GCP_HOST_SENTINEL = "globus_connect_personal"
GCP_HOST_DISPLAY_NAME = "Globus Connect Personal"

_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)

_HOST_TYPES = frozenset({"GCSv5_endpoint"})
_MAPPED_TYPES = frozenset({"GCSv5_mapped_collection", "GCP_mapped_collection"})
_GUEST_TYPES = frozenset({"GCSv5_guest_collection", "GCP_guest_collection"})


def is_globus_uuid(value: str) -> bool:
    """Return whether `value` looks like a Globus UUID.

    Args:
        value: Candidate identifier string.

    Returns:
        True if the string is a UUID.
    """
    if not value or not _UUID_RE.match(value.strip()):
        return False
    try:
        UUID(value.strip())
    except ValueError:
        return False
    return True


def classify_entity_type(entity_type: str | None) -> EndpointKind | None:
    """Map a Transfer `entity_type` to host / mapped / guest.

    Args:
        entity_type: Globus Transfer entity type string.

    Returns:
        Kind string, or `None` if unrecognized.
    """
    if entity_type in _HOST_TYPES:
        return "host"
    if entity_type in _MAPPED_TYPES:
        return "mapped"
    if entity_type in _GUEST_TYPES:
        return "guest"
    return None


def normalize_transfer_endpoint(
    data: dict[str, Any],
    *,
    requested_id: str | None = None,
) -> dict[str, Any]:
    """Normalize a Transfer endpoint document for deposit UI / resolve API.

    Args:
        data: Raw Transfer `GET /endpoint/<id>` JSON body.
        requested_id: ID the client asked for (fallback if body omits `id`).

    Returns:
        Dict with `kind`, host/mapped/guest IDs and display names,
        `gcs_manager_url`, `entity_type`, and `needs_gcs_consent`.

    Raises:
        ValueError: If `entity_type` is missing or unrecognized.
    """
    entity_type = data.get("entity_type")
    kind = classify_entity_type(entity_type)
    if kind is None:
        raise ValueError(
            f"Unrecognized Globus entity_type: {entity_type!r}"
        )

    endpoint_id = data.get("id") or requested_id or ""
    display_name = data.get("display_name") or data.get("name") or ""
    gcs_manager_url = data.get("gcs_manager_url")
    parent_host_id = data.get("non_functional_endpoint_id")
    parent_host_name = data.get("non_functional_endpoint_display_name") or ""
    mapped_from_guest = data.get("mapped_collection_id")

    host_endpoint_id: str | None = None
    host_display_name: str | None = None
    mapped_collection_id: str | None = None
    mapped_display_name: str | None = None
    guest_collection_id: str | None = None
    guest_display_name: str | None = None

    if kind == "host":
        host_endpoint_id = endpoint_id
        host_display_name = display_name
    elif kind == "mapped":
        mapped_collection_id = endpoint_id
        mapped_display_name = display_name
        # GCP mapped collections have no parent host; use the UI sentinel.
        if entity_type == "GCP_mapped_collection":
            host_endpoint_id = GCP_HOST_SENTINEL
            host_display_name = GCP_HOST_DISPLAY_NAME
        elif not parent_host_id:
            host_endpoint_id = endpoint_id
            host_display_name = display_name
        else:
            host_endpoint_id = parent_host_id
            host_display_name = parent_host_name or None
    else:  # guest
        guest_collection_id = endpoint_id
        guest_display_name = display_name
        mapped_collection_id = mapped_from_guest or None
        if entity_type == "GCP_guest_collection":
            host_endpoint_id = GCP_HOST_SENTINEL
            host_display_name = GCP_HOST_DISPLAY_NAME
        else:
            host_endpoint_id = parent_host_id
            host_display_name = parent_host_name or None

    # GCS Manager consent is needed for host listing / guest create on GCS hosts.
    needs_gcs_consent = kind in ("host", "mapped") and bool(
        host_endpoint_id
        and entity_type
        and entity_type.startswith("GCSv5")
    )

    return {
        "kind": kind,
        "entity_type": entity_type,
        "id": endpoint_id,
        "display_name": display_name,
        "host_endpoint_id": host_endpoint_id,
        "host_display_name": host_display_name,
        "mapped_collection_id": mapped_collection_id,
        "mapped_display_name": mapped_display_name,
        "guest_collection_id": guest_collection_id,
        "guest_display_name": guest_display_name,
        "gcs_manager_url": gcs_manager_url,
        "needs_gcs_consent": needs_gcs_consent,
        "non_functional_endpoint_id": parent_host_id,
        "non_functional_endpoint_display_name": parent_host_name or None,
    }
