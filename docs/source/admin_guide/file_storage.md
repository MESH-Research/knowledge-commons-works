# File Storage Administration

## File storage limits

Deposit file limits are enforced in two layers: a **server-side bucket quota**
(what the back-end upload service is allowed to store) and a **deposit-form quota** 
(what the UI shows, pre-checks before upload). Both are configured in
`site/kcworks/config/file_storage.py` and imported via `invenio.cfg`.

### Current defaults

| Limit | Config key | Current value | Meaning |
| ----- | ---------- | ------------- | ------- |
| Per-record total | `RDM_FILES_DEFAULT_QUOTA_SIZE` | 500 GB | Maximum combined size of all files on one record's file bucket |
| Per-file size | `RDM_FILES_DEFAULT_MAX_FILE_SIZE` | 500 GB | Maximum size of any single file in that bucket |
| Deposit UI total | `APP_RDM_DEPOSIT_FORM_QUOTA["maxStorage"]` | 500 GB | Client-side storage budget shown in the deposit form |
| Deposit UI file count | `APP_RDM_DEPOSIT_FORM_QUOTA["maxFiles"]` | 100 | Client-side maximum number of files on one deposit |

The legacy `FILES_REST_DEFAULT_QUOTA_SIZE` and
`FILES_REST_DEFAULT_MAX_FILE_SIZE` names are still set as aliases of the
`RDM_FILES_DEFAULT_*` values (for older Invenio fallbacks). Prefer the
`RDM_FILES_DEFAULT_*` names when changing limits.

`RDM_RECORDS_MAX_FILES_COUNT` (server-side max file count) defaults to 100 when
unset, matching the deposit form's `maxFiles`.

```{note}
`APP_RDM_DEPOSIT_FORM_QUOTA["maxStorage"]` is set from
`RDM_FILES_DEFAULT_QUOTA_SIZE`. Keep them aligned; if the UI budget is higher
than the server quota, deposits can fail after the form has already accepted
the files.
```

### How a record's quota is chosen

When a draft's file bucket is created, Invenio resolves the quota in this
order:

1. A **per-record** override for that work's parent (`rdm_records_quota`), if one
   exists.
2. Otherwise a **per-user** override for the record owner (`rdm_users_quota`),
   if one exists.
3. Otherwise the site defaults above
   (`RDM_FILES_DEFAULT_*`, falling back to `FILES_REST_DEFAULT_*`).

`quota_size` is the total bytes allowed for the record's files. `max_file_size`
is the cap on any one file. Media-file buckets use a separate pair of defaults
(`RDM_MEDIA_FILES_DEFAULT_QUOTA_SIZE` and
`RDM_MEDIA_FILES_DEFAULT_MAX_FILE_SIZE`).

### Raising a limit for one record or user

Site-wide defaults are changed in config and require a deploy. One-off
increases for a specific work or user are stored in the database and applied
through the records API. Both endpoints require the `manage_quota`
permission (user managers / moderators and the system process).

**Raise the quota for one record** (applies to that parent / all versions):

```http
POST /api/records/<record_id>/quota
Content-Type: application/json

{
  "quota_size": 1073741824000,
  "max_file_size": 1073741824000,
  "notes": "Approved larger dataset deposit"
}
```

**Raise the default quota for one user** (used when a record has no
per-record override):

```http
POST /api/records/users/<user_id>/quota
Content-Type: application/json

{
  "quota_size": 1073741824000,
  "max_file_size": 1073741824000,
  "notes": "Institutional dataset depositor"
}
```

Sizes are integers in **bytes**. `notes` is optional and is stored with the
quota row for audit context.

Changing the site-wide defaults does not rewrite existing per-record or
per-user quota rows. Those keep whatever values were set until they are
updated again through the endpoints above.


## Changing the KCWorks S3 file storage bucket

- SSH into the AWS EC2 instance for KCWorks
- Start an interactive shell session in the UI app docker container
  ([Starting an interactive shell](running_commands.md#starting-interactive-shell)).
- Make sure you're at `/opt/invenio/src` directory
  - You should be there by default when you enter the shell session
- Run the command to set the file storage bucket:

```shell
invenio files location s3-new s3://$INVENIO_S3_BUCKET_NAME --default;
```

$INVENIO_S3_BUCKET_NAME will pull the name of the s3 bucket from the environment
variable of that name. Note that this variable needs to be set in the ECS task
definition. If you want to set the bucket name directly, substitute it for
$INVENIO_S3_BUCKET_NAME in the command above.
