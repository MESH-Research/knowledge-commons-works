# Part of Knowledge Commons Works
# Copyright (C) 2023-2026, MESH Research
#
# Knowledge Commons Works is free software; you can redistribute and/or
# modify it under the terms of the MIT License; see LICENSE file for more details.

"""Config variables for file storage and downloads.

Imported into config via invenio.cfg.
"""

import os

# Invenio-S3 and invenio-files-rest
# ================================
S3_REGION_NAME = "us-east-1"
S3_ENDPOINT_URL = os.getenv("INVENIO_S3_ENDPOINT_URL", "")
# Signed-URL lifetime for public community logos (SigV4 max with IAM users).
# Other downloads use `S3_URL_EXPIRATION`.
S3_LOGO_URL_EXPIRATION = 60 * 60 * 24 * 7

RECORDS_RESOURCES_TRANSFERS = [
    "kcworks.services.files.transfer.KCWorksLocalTransfer",
    "invenio_records_resources.services.files.transfer.FetchTransfer",
    "invenio_records_resources.services.files.transfer.RemoteTransfer",
    "invenio_records_resources.services.files.transfer.MultipartTransfer",
]

RATELIMIT_AUTHENTICATED_USER = "50000 per hour;1000 per minute"
# Raise guest minute budget for sitemap/record/PDF crawl scale (was 200/min).
RATELIMIT_GUEST_USER = "10000 per hour;600 per minute"
RATELIMIT_ENABLED = True if os.getenv("INVENIO_RATELIMIT_ENABLED") == "True" else False

# Limit on individual non-file parts of multipart/form data
MAX_FORM_MEMORY_SIZE = 1024 * 500  # 500 Kb, the Werkzeug default
# NOTE: overridden to 10 Mb for importer endpoints (in RequestMultipartParser)

# File size limits need to match client_max_body_size in
# nginx_production/conf.d/default.conf
# For multi-part form data uploads like avatar images
MAX_CONTENT_LENGTH = (1024 * 1024) * 100  # 100 MB
# NOTE: overridden for importer endpoints to 500 GB (in RequestMultipartParser)
# NOTE: this does not normally affect upload form files because
# those are streamed directly to S3

# Bulk import (/api/import) raises this per-request via RequestMultipartParser
# to RECORD_IMPORTER_MAX_CONTENT_LENGTH (default 500 GB); nginx /api/import
# is 500G. Do not raise the global MAX_CONTENT_LENGTH for all of /api.

# Deposit file uploads: preferred Invenio RDM config keys
RDM_FILES_DEFAULT_MAX_FILE_SIZE = (10**10) * 50  # 500 GB
RDM_FILES_DEFAULT_QUOTA_SIZE = (10**10) * 50  # 500 GB

# TODO: Remove these FILES_REST_DEFAULT_* aliases once nothing relies on the
# legacy invenio-files-rest names (RDM already prefers RDM_FILES_DEFAULT_*).
FILES_REST_DEFAULT_MAX_FILE_SIZE = RDM_FILES_DEFAULT_MAX_FILE_SIZE
FILES_REST_DEFAULT_QUOTA_SIZE = RDM_FILES_DEFAULT_QUOTA_SIZE

# Deposit form file quota (keep maxStorage aligned with RDM_FILES_DEFAULT_QUOTA_SIZE)
APP_RDM_DEPOSIT_FORM_QUOTA = {
    "maxFiles": 100,
    "maxStorage": RDM_FILES_DEFAULT_QUOTA_SIZE,
}

WEBPACKEXT_STORAGE_CLS = "kcworks.assets.webpack_storage:FlatLinkStorage"
