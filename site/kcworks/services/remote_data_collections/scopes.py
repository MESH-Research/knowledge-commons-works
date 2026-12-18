# Part of Knowledge Commons Works
# Copyright (C) 2024-2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Build Globus OAuth scope strings for Transfer and GCS Manager access."""

from __future__ import annotations

from typing import Any

TRANSFER_RESOURCE_SERVER = "transfer.api.globus.org"
DATA_ACCESS_SCOPE_TMPL = "https://auth.globus.org/scopes/{collection_id}/data_access"
MANAGE_COLLECTIONS_SCOPE_TMPL = (
    "urn:globus:auth:scope:{host_id}:manage_collections"
)
TRANSFER_ALL_SCOPE = f"urn:globus:auth:scope:{TRANSFER_RESOURCE_SERVER}:all"


def gcs_token_type(host_id: str) -> str:
    """Return the `RemoteToken.token_type` used for a GCS Manager host.

    Args:
        host_id: Globus Connect Server host endpoint UUID.

    Returns:
        Token type string of the form `gcs:<host_id>`.
    """
    return f"gcs:{host_id}"


def _data_access_scope(mapped_collection_id: str) -> str:
    """Return a Globus `data_access` scope URL for a mapped collection.

    Args:
        mapped_collection_id: Mapped collection UUID.

    Returns:
        Full `data_access` scope URL string.
    """
    return DATA_ACCESS_SCOPE_TMPL.format(collection_id=mapped_collection_id)


def _with_dependents(base_scope: str, dependent_scopes: list[str]) -> str:
    """Attach dependent scopes in Globus `base[*dep1 *dep2]` form.

    Args:
        base_scope: Parent Globus Auth scope URN.
        dependent_scopes: Dependent scope URLs (without leading `*`).

    Returns:
        Scope string, with dependents in brackets when any are present.
    """
    if not dependent_scopes:
        return base_scope
    deps = " ".join(f"*{s}" for s in dependent_scopes)
    return f"{base_scope}[{deps}]"


def build_globus_oauth_scopes(
    *,
    host_id: str | None = None,
    mapped_collection_id: str | None = None,
    mapped_collections_config: dict[str, Any] | None = None,
) -> str:
    """Build the OAuth `scope` query value for Globus Auth.

    When `host_id` / `mapped_collection_id` are provided, scopes target that
    host and collection. Otherwise scopes are derived from every entry in
    `mapped_collections_config` (typically `GLOBUS_MAPPED_COLLECTIONS`).

    Args:
        host_id: Optional GCS host endpoint UUID.
        mapped_collection_id: Optional mapped collection UUID.
        mapped_collections_config: Optional institutional collection registry.

    Returns:
        Space-separated Globus Auth scope string including `openid profile
        email`, Transfer `all`, and per-host `manage_collections`.
    """
    host_to_mapped: dict[str, list[str]] = {}

    if host_id:
        mapped_ids = [mapped_collection_id] if mapped_collection_id else []
        host_to_mapped[host_id] = [m for m in mapped_ids if m]
    elif mapped_collections_config:
        for entry in mapped_collections_config.values():
            entry_host = entry.get("host_id")
            entry_mapped = entry.get("id")
            if not entry_host:
                continue
            host_to_mapped.setdefault(entry_host, [])
            if entry_mapped and entry_mapped not in host_to_mapped[entry_host]:
                host_to_mapped[entry_host].append(entry_mapped)

    all_mapped: list[str] = []
    for mapped_ids in host_to_mapped.values():
        for mid in mapped_ids:
            if mid not in all_mapped:
                all_mapped.append(mid)

    transfer_scope = _with_dependents(
        TRANSFER_ALL_SCOPE,
        [_data_access_scope(mid) for mid in all_mapped],
    )

    parts = [transfer_scope, "openid", "profile", "email"]
    for hid, mapped_ids in host_to_mapped.items():
        base = MANAGE_COLLECTIONS_SCOPE_TMPL.format(host_id=hid)
        parts.append(
            _with_dependents(base, [_data_access_scope(mid) for mid in mapped_ids])
        )

    return " ".join(parts)
