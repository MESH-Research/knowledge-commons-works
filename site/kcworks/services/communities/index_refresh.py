# Part of Knowledge Commons Works
# Copyright (C) 2023-2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Refresh the communities search index after create.

New communities are indexed without `refresh=True`. Subcollection create-new
requests redirect immediately to a request detail page that expands
`created_by` via search (`read_many`). Without a refresh, the child can still
be missing from the index and render as a ghost ("Deleted collection").
"""

from invenio_records_resources.services.records.components.base import ServiceComponent
from invenio_records_resources.services.uow import IndexRefreshOp


class CommunityIndexRefreshComponent(ServiceComponent):
    """Force a communities index refresh after create commits."""

    def create(self, identity, data=None, record=None, **kwargs):
        """Register a post-commit refresh of the communities index.

        Args:
            identity: Identity performing the create.
            data: Create payload (unused).
            record: Community record being created (unused).
            **kwargs: Additional service component kwargs.
        """
        self.uow.register(IndexRefreshOp(indexer=self.service.indexer))
