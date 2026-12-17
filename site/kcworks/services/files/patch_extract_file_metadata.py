# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""Backport records-resources PRs 702 and 718 onto invenio-records-resources 8.8.0.

PR 702 retries file metadata extraction on the published file service when the
draft is already gone, and checks the `extract_file_metadata` permission action.
PR 718 retries the same fallback on `StaleDataError`. KCWorks still runs 8.8.0,
which has neither change.

Call `patch_extract_file_metadata_service()` from `init_services`. Call
`patch_extract_file_metadata_task()` from `finalize_app` / `api_finalize_app`
after `invenio_celery` has set `AppContextTask`. Assigning
`extract_file_metadata.run` before that finalizes Celery too early and builds
already-imported shared tasks as plain `Task` objects.
"""

from functools import wraps

from flask import current_app
from invenio_access.permissions import system_identity
from invenio_pidstore.errors import PIDDoesNotExistError
from invenio_records_resources.proxies import current_service_registry
from invenio_records_resources.services.files.service import FileService
from invenio_records_resources.services.uow import (
    RecordCommitOp,
    UnitOfWork,
    unit_of_work,
)
from sqlalchemy.orm.exc import NoResultFound, StaleDataError

_SERVICE_PATCHED = False
_TASK_PATCHED = False


def _published_fallback_service_id(service_id: str) -> str | None:
    """Map `draft-*` file services to their published counterparts.

    Args:
        service_id: Registry id of the file service that queued the task.

    Returns:
        Published service id, or `None` when `service_id` is not a draft
        file service.
    """
    prefix = "draft-"
    if service_id.startswith(prefix):
        return service_id[len(prefix) :]
    return None


def _extract_file_metadata(service_id: str, record_id: str, file_key: str) -> None:
    """Extract metadata for a file.

    If the draft was published before this task ran, retry on the matching
    published file service (`draft-files` → `files`, etc.).

    Args:
        service_id: Registry id of the file service that queued the task.
        record_id: Record or draft PID value.
        file_key: File key whose metadata should be extracted.

    Raises:
        NoResultFound: Draft lookup failed and no published fallback exists.
        PIDDoesNotExistError: Draft PID lookup failed and no fallback exists.
        StaleDataError: Draft file row was gone and no fallback exists.
    """
    active_service_id = service_id
    try:
        service = current_service_registry.get(active_service_id)
        try:
            service.extract_file_metadata(system_identity, record_id, file_key)
        # we commit the file, this task still runs on the draft. if publish
        # already happened the draft is gone. NoResultFound /
        # PIDDoesNotExistError: the draft record or file is missing.
        # StaleDataError: publish deleted the draft file row, so the update
        # hits a stale row. then we retry on the published files service.
        except (NoResultFound, PIDDoesNotExistError, StaleDataError):
            fallback_service_id = _published_fallback_service_id(service_id)
            if fallback_service_id is None:
                raise

            active_service_id = fallback_service_id
            service = current_service_registry.get(active_service_id)
            service.extract_file_metadata(system_identity, record_id, file_key)
    except Exception as error:
        current_app.logger.exception(
            "Failed to extract file metadata. service_id=%s record_id=%s "
            "file_key=%s exception_type=%s exception=%s",
            active_service_id,
            record_id,
            file_key,
            type(error).__name__,
            error,
        )


@unit_of_work()
def _extract_file_metadata_service(
    self, identity, id_, file_key, uow: UnitOfWork | None = None
):
    """Extract metadata from a file and update the file metadata file.

    Args:
        self: File service instance.
        identity: Identity performing the extraction.
        id_: Record or draft PID value.
        file_key: File key whose metadata should be extracted.
        uow: Unit of work, injected by `@unit_of_work`.

    Returns:
        File metadata result item.
    """
    assert uow is not None  # injected by `@unit_of_work()`
    record = self._get_record(
        id_,
        identity,
        "extract_file_metadata",
        file_key=file_key,
    )
    file_record = record.files[file_key]

    self.run_components(
        "extract_file_metadata",
        identity,
        id_,
        file_key,
        record,
        file_record,
        uow=uow,
    )

    uow.register(RecordCommitOp(file_record))

    return self.file_result_item(
        self,
        identity,
        record.files[file_key],
        record,
        links_tpl=self.file_links_item_tpl(id_),
    )


def patch_extract_file_metadata_service() -> None:
    """Patch `FileService.extract_file_metadata` for the PR 702 action name.

    Call from `kcworks.ext` `init_services`. Safe before Celery setup; this
    does not touch the Celery task.
    """
    global _SERVICE_PATCHED
    if _SERVICE_PATCHED:
        return

    FileService.extract_file_metadata = wraps(FileService.extract_file_metadata)(
        _extract_file_metadata_service
    )
    _SERVICE_PATCHED = True


def patch_extract_file_metadata_task() -> None:
    """Replace `extract_file_metadata.run` with the 702/718 task body.

    Call from `finalize_app` / `api_finalize_app` after `invenio_celery` has
    set `AppContextTask`. Importing and assigning `.run` earlier finalizes
    Celery while `celery.Task` is still the default class.
    """
    global _TASK_PATCHED
    if _TASK_PATCHED:
        return

    # Import here so service-only imports of this module do not load the
    # Celery task module during early extension init.
    from invenio_records_resources.tasks import extract_file_metadata

    extract_file_metadata.run = _extract_file_metadata
    _TASK_PATCHED = True
