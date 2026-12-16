# Part of Knowledge Commons Works
# Copyright (C) 2026, MESH Research
#
# Knowledge Commons Works is free software; you can redistribute and/or
# modify it under the terms of the MIT License; see LICENSE file for more details.

"""Remove stats index documents for a hard-deleted record and rewind bookmarks."""

from typing import Any

import arrow
from flask import current_app
from invenio_search.proxies import current_search_client
from invenio_search.utils import prefix_index
from invenio_stats.bookmark import BookmarkAPI

from kcworks.services.records.errors import HardDeleteError

try:
    from invenio_stats_dashboard.aggregations.bookmarks import CommunityBookmarkAPI
except ImportError:
    CommunityBookmarkAPI = None

_USAGE_EVENT_ALIASES = (
    "events-stats-record-view",
    "events-stats-file-download",
)
_USAGE_AGG_ALIASES = (
    "stats-record-view",
    "stats-file-download",
)
_COMMUNITY_EVENTS_ALIAS = "stats-community-events"
_STATS_ALIASES = (
    *_USAGE_EVENT_ALIASES,
    *_USAGE_AGG_ALIASES,
    _COMMUNITY_EVENTS_ALIAS,
)
_INVENIO_STATS_AGG_TYPES = ("record-view-agg", "file-download-agg")
_COMMUNITY_EVENTS_DUMMY_AGG = "community-events-agg"
_BOOKMARK_DATE_FORMAT = "YYYY-MM-DDTHH:mm:ss.SSS"


def cleanup_record_stats(record: Any) -> dict[str, Any]:
    """Delete this record's stats docs and rewind affected aggregation bookmarks.

    Collects community ids and earliest event dates first, rewinds bookmarks
    that are later than the day before those dates, then deletes view/download
    event and aggregate documents plus community add/remove events.

    Cleanup runs only after at least one stats alias already resolves. If any
    alias resolves, the others are queried directly.

    Args:
        record: Published or soft-deleted RDM record about to be purged.

    Returns:
        Summary with deleted counts, affected community ids, and rewind targets.
        Empty counts when no stats alias has been created yet.

    Raises:
        HardDeleteError: When search cleanup or bookmark rewind fails.
    """
    recid = str(record.pid.pid_value)
    client = current_search_client
    try:
        if not any(
            client.indices.exists_alias(name=prefix_index(alias))
            for alias in _STATS_ALIASES
        ):
            return {
                "recid": recid,
                "deleted": {},
                "affected_community_ids": [],
                "bookmark_targets": {"community": {}, "invenio_stats": {}},
            }
        inventory = _collect_stats_inventory(client, record, recid)
        rewind_targets = _rewind_bookmarks(client, inventory)
        deleted = _delete_record_stats_docs(client, recid)
        return {
            "recid": recid,
            "deleted": deleted,
            "affected_community_ids": sorted(inventory["community_ids"]),
            "bookmark_targets": rewind_targets,
        }
    except HardDeleteError:
        raise
    except Exception as exc:
        current_app.logger.exception(
            "Stats cleanup failed for recid=%s", recid
        )
        raise HardDeleteError(
            f"Stats cleanup failed for {recid}; aborting hard-delete."
        ) from exc


def _index_pattern(alias: str) -> str:
    """Return a prefixed alias-or-monthly-index pattern.

    Refresh and delete-by-query must target the same indices.

    Returns:
        Prefixed index pattern covering the alias and dated indices.
    """
    return f"{prefix_index(alias)}*"


def _refresh(client: Any, alias: str) -> None:
    """Refresh matching stats indices."""
    client.indices.refresh(index=_index_pattern(alias))


def _parent_community_ids(record: Any) -> set[str]:
    """Return current parent community ids, if any.

    Returns:
        Community ids currently linked to the parent.
    """
    parent = getattr(record, "parent", None)
    communities = getattr(parent, "communities", None) if parent else None
    ids = getattr(communities, "ids", None) if communities else None
    if not ids:
        return set()
    return {str(community_id) for community_id in ids}


def _search_aggs(client: Any, alias: str, body: dict[str, Any]) -> dict[str, Any]:
    """Run an aggregation search against a stats alias.

    Returns:
        Aggregation payload.
    """
    _refresh(client, alias)
    result = client.search(index=prefix_index(alias), body=body, size=0)
    return result.get("aggregations") or {}


def _min_agg_date(aggs: dict[str, Any], name: str) -> arrow.Arrow | None:
    """Parse a min-date aggregation value.

    Returns:
        Parsed date, or `None` when the aggregation has no value.
    """
    bucket = aggs.get(name) or {}
    value = bucket.get("value_as_string") or bucket.get("value")
    if value in (None, ""):
        return None
    return arrow.get(value)


def _terms_min_dates(
    aggs: dict[str, Any], terms_name: str, min_name: str
) -> dict[str, arrow.Arrow]:
    """Map terms-aggregation keys to nested min dates.

    Returns:
        Community or field key to earliest date.
    """
    dates: dict[str, arrow.Arrow] = {}
    buckets = (aggs.get(terms_name) or {}).get("buckets") or []
    for bucket in buckets:
        key = bucket.get("key")
        if key in (None, ""):
            continue
        min_date = _min_agg_date(bucket, min_name)
        if min_date is not None:
            dates[str(key)] = min_date
    return dates


def _collect_stats_inventory(
    client: Any, record: Any, recid: str
) -> dict[str, Any]:
    """Collect affected communities and earliest removed event dates.

    Args:
        client: OpenSearch client.
        record: Record being hard-deleted.
        recid: Record PID value.

    Returns:
        Inventory with `community_ids`, `community_earliest`, and
        `global_earliest`.
    """
    community_ids = _parent_community_ids(record)
    community_ids.add("global")
    community_earliest: dict[str, arrow.Arrow] = {}
    global_earliest: arrow.Arrow | None = None
    agg_size = int(
        current_app.config.get("COMMUNITY_STATS_FILTER_AGGREGATION_SIZE", 10000)
    )

    def _note_date(community_id: str, event_date: arrow.Arrow) -> None:
        nonlocal global_earliest
        current = community_earliest.get(community_id)
        if current is None or event_date < current:
            community_earliest[community_id] = event_date
        if global_earliest is None or event_date < global_earliest:
            global_earliest = event_date

    community_aggs = _search_aggs(
        client,
        _COMMUNITY_EVENTS_ALIAS,
        {
            "query": {"term": {"record_id": recid}},
            "aggs": {
                "min_event_date": {"min": {"field": "event_date"}},
                "by_community": {
                    "terms": {
                        "field": "community_id",
                        "size": agg_size,
                    },
                    "aggs": {
                        "min_event_date": {"min": {"field": "event_date"}},
                    },
                },
            },
        },
    )
    min_community_event = _min_agg_date(community_aggs, "min_event_date")
    if min_community_event is not None:
        _note_date("global", min_community_event)
    for community_id, event_date in _terms_min_dates(
        community_aggs, "by_community", "min_event_date"
    ).items():
        community_ids.add(community_id)
        _note_date(community_id, event_date)

    for alias in _USAGE_EVENT_ALIASES:
        usage_aggs = _search_aggs(
            client,
            alias,
            {
                "query": {"term": {"recid": recid}},
                "aggs": {
                    "min_timestamp": {"min": {"field": "timestamp"}},
                    "by_community": {
                        "terms": {
                            "field": "community_ids",
                            "size": agg_size,
                        },
                        "aggs": {
                            "min_timestamp": {"min": {"field": "timestamp"}},
                        },
                    },
                },
            },
        )
        min_usage = _min_agg_date(usage_aggs, "min_timestamp")
        if min_usage is not None:
            _note_date("global", min_usage)
        for community_id, event_date in _terms_min_dates(
            usage_aggs, "by_community", "min_timestamp"
        ).items():
            community_ids.add(community_id)
            _note_date(community_id, event_date)

    # Membership-only communities inherit this record's overall earliest date.
    if global_earliest is not None:
        for community_id in community_ids:
            community_earliest.setdefault(community_id, global_earliest)

    return {
        "community_ids": community_ids,
        "community_earliest": community_earliest,
        "global_earliest": global_earliest,
    }


def _day_before(event_date: arrow.Arrow) -> arrow.Arrow:
    """Return the start of the calendar day before `event_date`.

    Community and invenio-stats bookmark rewinds share this target date.

    Returns:
        Midnight at the start of the previous calendar day.
    """
    return event_date.floor("day").shift(days=-1)


def _community_agg_types() -> list[str]:
    """Return community aggregation bookmark types that generate stats.

    Returns:
        Aggregation type names whose bookmarks should be rewound.
    """
    aggregations = current_app.config.get("STATS_AGGREGATIONS") or {}
    names = [
        name
        for name in aggregations
        if str(name).startswith("community-")
        and name != _COMMUNITY_EVENTS_DUMMY_AGG
    ]
    if names:
        return names
    return [
        "community-records-delta-added-agg",
        "community-records-snapshot-added-agg",
        "community-usage-delta-agg",
        "community-usage-snapshot-agg",
    ]


def _rewind_community_bookmark(
    client: Any,
    community_id: str,
    agg_type: str,
    target: arrow.Arrow,
) -> str | None:
    """Rewind one community bookmark when it is later than `target`.

    Returns:
        The stored target date when a rewind happened, otherwise `None`.
    """
    if CommunityBookmarkAPI is None:
        return None
    bookmark_api = CommunityBookmarkAPI(client, agg_type, "day")
    current = bookmark_api.get_bookmark(community_id)
    if current is None or current <= target:
        return None
    value = target.format(_BOOKMARK_DATE_FORMAT)
    bookmark_api.set_bookmark(community_id, value)
    return value


def _latest_invenio_stats_bookmark(
    client: Any, agg_type: str
) -> arrow.Arrow | None:
    """Return the latest stored invenio-stats bookmark date for `agg_type`.

    Returns:
        Latest bookmark date, or `None` when no bookmark is stored.
    """
    index = prefix_index("stats-bookmarks")
    client.indices.refresh(index=index)
    result = client.search(
        index=index,
        body={
            "query": {"term": {"aggregation_type": agg_type}},
            "sort": [{"date": {"order": "desc"}}],
            "size": 1,
        },
    )
    hits = result.get("hits", {}).get("hits") or []
    if not hits:
        return None
    return arrow.get(hits[0]["_source"]["date"])


def _rewind_invenio_stats_bookmark(
    client: Any, agg_type: str, target: arrow.Arrow
) -> str | None:
    """Replace later invenio-stats bookmarks for `agg_type` with `target`.

    `BookmarkAPI.get_bookmark` returns the newest stored date, so older
    rewind documents would be ignored unless later documents are removed.

    Returns:
        The stored target date when a rewind happened, otherwise `None`.
    """
    current = _latest_invenio_stats_bookmark(client, agg_type)
    if current is None or current <= target:
        return None

    index = prefix_index("stats-bookmarks")
    client.delete_by_query(
        index=index,
        body={"query": {"term": {"aggregation_type": agg_type}}},
        refresh=True,
        conflicts="proceed",
    )
    value = target.format(_BOOKMARK_DATE_FORMAT)
    BookmarkAPI(client, agg_type, "day").set_bookmark(value)
    client.indices.refresh(index=index)
    return value


def _rewind_bookmarks(client: Any, inventory: dict[str, Any]) -> dict[str, Any]:
    """Rewind community and invenio-stats bookmarks for removed events.

    Args:
        client: OpenSearch client.
        inventory: Output of `_collect_stats_inventory`.

    Returns:
        Mapping of rewind targets that were applied.
    """
    targets: dict[str, Any] = {"community": {}, "invenio_stats": {}}
    community_earliest: dict[str, arrow.Arrow] = inventory["community_earliest"]
    if not community_earliest:
        return targets

    for community_id in sorted(inventory["community_ids"]):
        earliest = community_earliest.get(community_id)
        if earliest is None:
            continue
        target = _day_before(earliest)
        applied: dict[str, str] = {}
        for agg_type in _community_agg_types():
            rewound = _rewind_community_bookmark(
                client, community_id, agg_type, target
            )
            if rewound is not None:
                applied[agg_type] = rewound
        if applied:
            targets["community"][community_id] = applied

    global_earliest = inventory["global_earliest"]
    if global_earliest is None:
        return targets
    usage_target = _day_before(global_earliest)
    for agg_type in _INVENIO_STATS_AGG_TYPES:
        rewound = _rewind_invenio_stats_bookmark(client, agg_type, usage_target)
        if rewound is not None:
            targets["invenio_stats"][agg_type] = rewound
    return targets


def _delete_by_query(client: Any, alias: str, query: dict[str, Any]) -> int:
    """Delete matching documents from an alias and its monthly/yearly indices.

    Returns:
        Number of deleted documents.
    """
    result = client.delete_by_query(
        index=_index_pattern(alias),
        body={"query": query},
        refresh=True,
        conflicts="proceed",
    )
    return int(result.get("deleted") or 0)


def _delete_record_stats_docs(client: Any, recid: str) -> dict[str, int]:
    """Delete stats event, aggregate, and community-event docs for `recid`.

    Returns:
        Deleted document counts keyed by alias.
    """
    deleted: dict[str, int] = {}
    recid_query = {"term": {"recid": recid}}
    for alias in (*_USAGE_EVENT_ALIASES, *_USAGE_AGG_ALIASES):
        deleted[alias] = _delete_by_query(client, alias, recid_query)
    deleted[_COMMUNITY_EVENTS_ALIAS] = _delete_by_query(
        client,
        _COMMUNITY_EVENTS_ALIAS,
        {"term": {"record_id": recid}},
    )
    return deleted
