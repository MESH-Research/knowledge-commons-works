# CLI Commands

## Running Invenio CLI Commands

InvenioRDM includes a number of CLI commands that can be run from the command line. These are invoked using the `invenio` command followed by the command name and any arguments. For example, to run the `invenio users create` command, you would use the following command:

```shell
invenio users create <email> --password <password>
```

For a list of all available CLI commands, run the following command:
```shell
invenio --help
```

Note that the `invenio` command wraps the underlying `flask` CLI command, so any command that can be run with `flask` can also be run with `invenio`.

## Running CLI Commands in the KCWorks Container

Since the main KCWorks processes are run in docker containers, you will need to run the CLI commands inside the ui container (not the worker or api containers).

To run a CLI command in the KCWorks container during local development, you can use the following command:
```shell
docker exec -it kcworks-ui bash
invenio <command> <arguments>
```

On the staging and production instances, the container name is generated dynamically whenever the service is deployed. You can find the correct name by running `docker ps | grep ui` command. Then run the CLI command inside that container:
```shell
docker exec -it <container-name> bash
invenio <command> <arguments>
```

## KCWorks Custom CLI Commands

KCWorks includes a number of custom CLI commands that are not part of the core InvenioRDM system. Further documentation can be found by running any command with the `--help` option.

### `invenio importer`

- **provided by the `invenio-record-importer-kcworks` package**
- bulk imports records into the KCWorks instance.
- this provides the sub-commands:
    - `invenio importer serialize`: serializes records from the legacy CORE database export into a JSON file suitable for import into the KCWorks instance.
    - `invenio importer load`: loads serialized records from a JSON file into the KCWorks instance.
    - `invenio importer read`: reads records from the data to be imported into the KCWorks instance.
    - `invenio importer create-user`: creates a KCWorks user linked to a KC user.
    - `invenio importer count-records`: counts the number of records in the data to be imported.
    - `invenio importer delete-records`: deletes records from the KCWorks instance.
    - `invenio importer create-stats`: creates usage stats aggregations for the imported records to correspond to the records' usage before import.
    - `invenio importer aggregations`: aggregates the synthetic usage events for the imported records to produce usage stats for the imported records.

### `invenio kcworks-index destroy-indices`

- **provided by the main KCWorks package** (`site/kcworks/cli.py`)
- destroys search indices for the KCWorks instance that are *not* destroyed by the main Invenio search destroy command. These are primarily the indices for storing usage events and aggregated usage data.
- **WARNING:** This data *only* exists in OpenSearch. It is not backed up by the database and will be lost if the indices are destroyed. Use this command with extreme caution.

Requires interactive confirmation unless `--yes-i-know` is passed. Use `--force` to ignore 404 errors when an index is already gone.

Example:

```shell
invenio kcworks-index destroy-indices --yes-i-know
```

### `invenio kcworks-records`

- **provided by the main KCWorks package** (kcworks/site/cli.py and kcworks/services/records/cli.py)

#### `invenio kcworks-records export-records`

Bulk exports records from the KCWorks instance. This command is used to export a subset of KCWorks records to an archive file in a local directory.

The set of exported records can be filtered by a number of criteria, including:
- the owner of the records
- the contributor of the records
- the community/collection to export records from
- the date range to export records from
- the sort order for the records

Alternately, a search string can be provided to filter the records to export. This search string is in the standard query string format used by the KCWorks record search API. The options identifying the owner, contributor, and community/collection are mutually exclusive and cannot be combined. If you wish to combine them, you can use the search string option and construct the filters by hand.

The date range is inclusive and may be combined with any of the other filtering options. They starting and ending dates in the range may be formatted as YYYY-MM-DD.

If you specify a sorting order with the `--sort` option must be one of the options available for the KCWorks record search API. The default is "newest" and is a descending sort by creation date.

The archive file will be saved in the directory specified by the `RECORD_EXPORTER_DATA_DIR` configuration variable. By default this is `/opt/invenio/import_data`. Unless an archive name is specified using the `--archive-name` option, the archive file will be named "kcworks-records-export" and will have a timestamp and extension appended. The archive file will be a zip file by default, although you may specify any format supported by the `shutil.make_archive` function (using the `--archive-format` option).

The files for the exported records will be included in the archive file. These are in a nested folder structure with top-level folders for each year, subfolders for each month, and then one subfolder for each record (named by its record ID). All of the files for a record are included in the same record subfolder. The metadata for all of the exported records is included in a single JSON file in the top-level folder of the archive.

Options:

- `owner_id` (optional): the ID of the owner of the records to export.
- `owner_email` (optional): the email address of the owner of the records to export.
- `contributor_id` (optional): the ID of the contributor of the records to export.
- `contributor_email` (optional): the email address of the contributor of the records to export.
- `contributor_orcid` (optional): the ORCID of the contributor of the records to export.
- `contributor_kc_username` (optional): the username of the contributor of the records to export.
- `community_id` (optional): the ID of the community to export records from.
- `search_string` (optional): a search string to filter the records to export.
- `count` (optional): the number of records to export. Defaults to 1000.
- `start_date` (optional): the start date to export records from. Defaults to None.
- `end_date` (optional): the end date to export records to. Defaults to None.
- `sort` (optional): the sort order for the records. Defaults to "newest".
- `archive_format` (optional): the format of the archive file. Defaults to "zip".
- `output_path` (optional): the path to the directory where the archive file will be saved. Defaults to the directory specified by the `RECORD_EXPORTER_DATA_DIR` configuration variable.
- `archive_name` (optional): the name of the archive file. Defaults to "kcworks-records-export".

The command runs in-process against local RDM services with `system_identity`. It
does not take `--api-token` or `--api-url`. Authorization is
`RecordExportPermissionPolicy` (`can_export_records`): community-scoped exports
allow elevated community roles (owner/manager/curator); owner or contributor
filters allow that same account; administration and system process always
qualify. See [API credentials and CLI authentication](api_credentials.md).

Example exporting a user's records from the last year:
```shell
invenio kcworks-records export-records --owner-id 1234567890 --start-date 2024-01-01 --end-date 2024-12-31
```

Example exporting all of a collection's records:
```shell
invenio kcworks-records export-records --community-id 1234567890
```

#### `invenio kcworks-records import-test-records`

Imports test data from production into the local KCWorks instance.

Arguments:

- `EMAIL` (required): email address of the user who will own the imported records.
- `COUNT` (optional): number of records to import. Defaults to 10, or to the number of IDs in `--record-ids` when that option is used.

By default the import query is ordered by `newest`, a descending sort based on the `created` field. If a date range is provided, the records within that range will still be ordered by `newest`.

The `count` argument gives the number of results from that query that will actually be imported. The `offset` argument gives the number of results to skip before starting to import.

Sometimes it is useful to import a subset of the production data with a wider range of dates than would result from a simple `newest` query. The `spread_dates` argument can be used to spread the records as evenly as possible over a range of dates.

Options:
- `--offset`: the offset from the start of the query results to start importing from. Defaults to 0.
- `--start-date`: the start date to import records from. Defaults to None.
- `--end-date`: the end date to import records to. Defaults to None.
- `--spread-dates`: whether to spread the records over a range of dates. Defaults to False.
- `--record-ids`: a comma-separated list of record IDs to import. Defaults to None.
- `--api-token` (required): bearer for **outbound** reads from the remote instance that supplies sample data. It does not authorize the local CLI (local import is in-process). The command fails immediately if it is missing. See [API credentials and CLI authentication](api_credentials.md).

```{note}
The `import-test-records` command is idempotent, meaning that if a result has already been imported it will not be imported again. (It may, however, be updated if changes have been made to the production record.) The command output will treat these as successful imports, although the detailed import counts presented in the command line output (before the final summary) will specify how many records were new, updated, already existed, etc.
```

Example of importing 10 records with evenly spread dates over the year 2024:
```shell
invenio kcworks-records import-test-records user@example.com 10 --start-date 2024-01-01 --end-date 2024-12-31 --spread-dates
```

Example of importing 2 records with specific record IDs:
```shell
invenio kcworks-records import-test-records user@example.com 2 --record-ids "1234567890,1234567891"
```


#### `invenio kcworks-records hard-delete`

Permanently hard-deletes one or more published or soft-deleted records. **Cannot
be undone.** Prefer soft-delete in the admin UI for moderation; see the
operator guide [Hard-delete records (API and CLI)](../admin_guide/record_hard_delete.md).

Runs in-process with `system_identity` and `can_hard_delete` (administration /
system). Continues on per-id failures, prints a summary, and exits non-zero if
any failed. Cap: 100 unique ids per identifier scheme. Mixed
`doi:` / `import-recid:` / `recid:` prefixes are grouped into separate batches.

Arguments / options:

- `ids` (optional positional): one or more identifier strings
- `--from-file`: one id per line (`#` comments and blanks ignored)
- `--id-type`: default type for bare ids (`recid`, `doi`, `import-recid`;
  default `recid`; prefixes override)
- `--yes-i-know`: required confirmation flag
- `--note`: optional ops note for the audit log only

Examples:

```shell
invenio kcworks-records hard-delete --yes-i-know abc12-def34

invenio kcworks-records hard-delete --yes-i-know \
  abc12-def34 \
  doi:10.1234/example.v1 \
  --note "purge duplicate"

invenio kcworks-records hard-delete --yes-i-know \
  --id-type doi \
  --from-file /tmp/dois-to-purge.txt
```

#### `invenio kcworks-records bulk-update`

Updates a single metadata field to a single new fixed value for **every** record in a community.

Arguments:
- `community_id`: the ID (the UUID) of the collection to update.
- `metadata_field`: the field to update.
- `new_value`: the new value to set for the field.

Example:
```shell
invenio kcworks-records bulk-update 1234567890 metadata.title "New Title"
```

```{note}
Note that the `new_value` argument may be either a python literal or a plain string. Anything that cannot be parsed as a python literal will be treated as a plain string.
```

```{note}
Also note that the `community_id` argument is the ID (the UUID) of the collection, not the collection name or its url slug. If you're not sure what the collection ID is, you can find it by looking at the api response for the collection.
```

#### `invenio kcworks-records change-record-owner`

Changes record ownership using the record importer's ownership assignment logic so that access grants and parent-record ownership are updated consistently.

**Single record:**

- `--record-id` / `-r`: the record UUID to update.
- `--new-owner-id` / `-n` or `--new-owner-email` / `-e`: the new owner.

**All published records for a user** (by local user id):

- `--old-owner-id`: current owner's local user id.
- `--new-owner-id` / `-n` or `--new-owner-email` / `-e`: the new owner.

Examples:

```shell
# Single record
invenio kcworks-records change-record-owner --record-id abc123-def456 --new-owner-email user@example.org

# All published records owned by user 100 -> user 200
invenio kcworks-records change-record-owner --old-owner-id 100 --new-owner-id 200
```

#### `invenio kcworks-records migrate_user`

Runs account merge in two steps: `change-record-owner` (all published records
from `--old-owner-id` to `--new-owner-id`), then
`user-data records update_contributors_username` (`--old-kc-username` to
`--new-kc-username`).

Named options:

- `--old-owner-id` (required): duplicate account local user id.
- `--new-owner-id` (required): canonical account local user id.
- `--old-kc-username` (required): duplicate KC username on creator/contributor metadata.
- `--new-kc-username` (required): canonical KC username to write.
- `--dry-run`: preview both steps without writing.
- `--background`: queue the contributor-username step on Celery after synchronous ownership transfer.

```shell
invenio kcworks-records migrate_user \
  --old-owner-id 100 \
  --new-owner-id 200 \
  --old-kc-username duplicateuser \
  --new-kc-username canonicaluser
```


### `invenio kcworks-users`

- **provided by the main KCWorks package** (kcworks/site/cli.py and kcworks/services/users/cli.py)

#### `invenio kcworks-users read`
Reads a KCWorks user's data from the database, including associated KC account
and collection memberships, Flask-Security roles, and `UserIdentity` rows
(external auth links such as Knowledge Commons / CILogon).

Named arguments:
- `--email` (-e): the email address of the user to read.
- `--user-id` (-u): the ID of the user to read.
- `--kc-id` (-k): the username of the KC user to read.

#### `invenio kcworks-users find-duplicates`
Scans local user accounts for likely duplicates and prints match groups. Does
not modify any data.

Match reasons reported:

- `duplicate_kc_username`: two or more users share the same non-empty
  `user_profile.identifier_kc_username`.
- `duplicate_orcid`: two or more users share the same non-empty
  `user_profile.identifier_orcid`.
- `kc_username_equals_username`: one user's `identifier_kc_username` equals
  another user's `username`.
- `kc_username_equals_prefixed_username`: one user's `identifier_kc_username`
  equals another user's `username` after stripping a leading
  `knowledgeCommons-` prefix from that username.

Each match includes the shared value and a short summary of the involved users
(id, email, username, KC username, ORCID).

#### `invenio kcworks-users groups`
Lists all the groups (flask-security roles) available in the KCWorks instance.

#### `invenio kcworks-users group-users`
Lists the users that belong to a KCWorks group (flask-security role).

Arguments:
- `group_name`: the name of the group to list users for.

#### `invenio kcworks-users user-groups`
Lists the groups (flask-security roles) that a KCWorks user belongs to.

Arguments:
- `--email` (-e): the email address of the user to list groups for.
- `--user-id` (-u): the ID of the user to list groups for.
- `--kc-id` (-k): the username of the KC user to list groups for.
- `--collection-role` (-r): the name of the collection role to list groups for.

#### `invenio kcworks-users ensure-service-capabilities`
Idempotent aggregate of package (and empty site-stub) capability ensures:
creates capability roles (`users-sync`, `groups-sync`, `users-logout`,
`group-collections-write`), binds each to its `invenio_access` action, creates
the three service accounts if missing (`svc-commons-profiles`,
`svc-commons-sso`, `svc-group-collections`), and assigns each account its
roles. The owning packages also run their ensures on app finalize; this
command is for explicit deploy/ops use. Accounts are active and confirmed with
no password (API / token use only). See
[API credentials and CLI authentication](api_credentials.md) and
[Service accounts and OAuth scopes](service_accounts_and_scopes.md).

### `invenio kcworks-jobs`

- **provided by the main KCWorks package** (`site/kcworks/cli.py`)
- thin wrapper around the `invenio-jobs` `JobsService` for declarative, idempotent management of `Job` rows at deploy time. `invenio-jobs` itself ships no CLI; this command lets a Job row (which the `RunScheduler` beat picks up) be created or updated from a script without going through the admin UI.
- Instance-wide schedule (beat + jobs): [Scheduled events](../admin_guide/scheduled_events.md).

#### `invenio kcworks-jobs upsert`

Creates or updates a single `invenio-jobs` `Job` row for a registered task. The lookup key is `(task, title)`; if a row matches, it is updated in place, otherwise a new row is created. Uses `current_jobs_service` with the system identity.

Arguments:

- `TASK` (positional, required): the registered task id, e.g. `process_ror_funders`
  or `merge_names_orcid_duplicates`. Must match a task registered via the
  `invenio_jobs.jobs` entry point.

Named options:

- `--title TEXT`: the Job title (also part of the upsert key). Defaults to the task id.
- `--description TEXT`: optional human-readable description.
- `--schedule TEXT`: schedule expression. Two forms are accepted:
  - `crontab:minute=0,hour=3,day_of_week=0` (fields are strings, mirroring `celery.schedules.crontab`)
  - `interval:days=7` or `interval:hours=6,minutes=30` (fields are integers, mirroring `datetime.timedelta`)
  - Omit for a manual-only Job (no automatic runs).
- `--queue TEXT`: Celery queue name (must be a key in `JOBS_QUEUES`).
- `--active / --inactive`: whether the Job is active (i.e. eligible to be picked up by the scheduler). Defaults to `--active`.
- `--run-now`: after upserting the Job row, also dispatch one immediate run, in addition to the normal schedule. Useful on fresh installs to bootstrap data for vocabularies (e.g. `awards`) whose datastream config only exists inside a `JobType` and that therefore can't be seeded with `invenio vocabularies import`. Mirrors the upstream `RunScheduler.create_run` pattern (creates a `Run` row with NULL `started_by_id` and dispatches `execute_run` on the job's `default_queue`).

Example — create or update the recurring ROR funders refresh:

```shell
invenio kcworks-jobs upsert process_ror_funders \
    --title "Load ROR funders" \
    --schedule "crontab:minute=0,hour=3,day_of_week=0" \
    --queue celery
```

Example — register the weekly Names ORCID-merge job (see
[Names Vocabulary Lifecycle](../admin_guide/names_vocabulary.md#scheduled-jobs-invenio-jobs)):

```shell
invenio kcworks-jobs upsert merge_names_orcid_duplicates \
    --title "Merge Names ORCID duplicates" \
    --schedule "crontab:minute=0,hour=7,day_of_week=0" \
    --queue celery
```

Example — register the awards-from-OpenAIRE schedule and trigger an immediate first run (e.g. on a fresh install):

```shell
invenio kcworks-jobs upsert import_awards_openaire \
    --title "Import Awards OpenAIRE" \
    --schedule "crontab:minute=0,hour=5,day_of_week=0" \
    --queue celery \
    --run-now
```

```{note}
For the scheduled run to actually fire, the `scheduler` service in `docker-compose.yml` (which runs `celery beat --scheduler invenio_jobs.services.scheduler:RunScheduler`) must be up. That is the standard upstream setup for `invenio-jobs`. `--run-now`, by contrast, dispatches a one-off run via the regular Celery worker queue and does not depend on the scheduler service.
```

### `invenio kcworks-communities`

- **provided by the main KCWorks package** (`site/kcworks/cli.py` and `site/kcworks/services/communities/cli.py`)
- administrative utilities for community (collection) management

#### `invenio kcworks-communities set-parent`

Assigns or removes a community's parent link, establishing or changing subcommunity hierarchy. The command runs with the system identity and uses the same community service path as the REST API (`CommunityService.update` with a `parent` field).

KCWorks allows nested subcommunity hierarchies of arbitrary depth (unlike upstream Invenio Communities, which limits nesting to one level).

Arguments:

- `CHILD` (required): the child community to update, identified by slug or UUID.
- `PARENT` (optional): the parent community to assign, identified by slug or UUID. Required when assigning a parent; omit when using `--clear`.

Named options:

- `--clear`: remove the child's existing parent link instead of assigning one. `PARENT` must not be supplied with this flag. If the child has no parent, the command succeeds with a no-op message.
- `--enable-children`: if the proposed parent does not have `children.allow` set, enable it on the parent before linking the child. Without this flag, the command exits with an error when the parent is not allowed to have children.
- `--force`: replace an existing parent with a different one. Without this flag, the command refuses when the child already has a parent other than the one requested. If the child already has the requested parent, the command succeeds as a no-op without requiring `--force`.

Example — assign a parent by slug:

```shell
invenio kcworks-communities set-parent my-subcommunity my-parent-org
```

Example — assign a parent when the parent is not yet configured to allow children:

```shell
invenio kcworks-communities set-parent my-subcommunity my-parent-org --enable-children
```

Example — move a subcommunity to a different parent:

```shell
invenio kcworks-communities set-parent my-subcommunity new-parent-org --force
```

Example — remove a parent link:

```shell
invenio kcworks-communities set-parent my-subcommunity --clear
```

```{note}
This command is intended for administrative use (for example, correcting hierarchy after import or migration). The normal UI workflow for joining a parent community is the subcommunity request/invitation flow in Invenio Communities.
```

#### `invenio kcworks-communities update-index-mapping`

Applies **additive** OpenSearch mapping updates to the live **communities**, **RDM records**, and **RDM drafts** indices, using each index's registered mapping JSON (`communities-communities-v2.0.0` from `invenio-communities`; record/draft mappings from the vendored [`invenio-rdm-records`](customizations.html#invenio-rdm-records) fork).

Fresh installs that run `invenio index init` pick up current mapping files automatically. Run this command when **migrating existing indices** that predate mapping additions (for example `theme.autogeneratedLogo` on communities and on embedded community snapshots under `parent.communities.entries` in record/draft indices).

On existing instances, the live communities index often **drifts** from that file: KCWorks custom fields added via `invenio communities custom-fields init`, locale subfields materialized by dynamic templates (for example `metadata.type.title.de`), and similar. In those cases **`invenio index update communities-communities-v2.0.0` fails** because it compares the entire file and aborts when the diff includes anything other than pure additions.

This command instead:

- reads the registered mapping file and the live index mapping;
- builds a **`put_mapping` patch containing only fields/subfields present in the file but missing on the live index**;
- leaves live-only fields untouched;
- skips fields whose definitions already exist but differ (OpenSearch cannot change them in place), reporting them with `--verbose`.

Use it when deploying mapping changes (for example `theme.autogeneratedLogo`) to **existing** indices. Fresh installs that run `invenio index init` on an empty cluster do not need it.

Named options:

- `--dry-run`: print the `put_mapping` body without writing.
- `--verbose`: print fields skipped because the live mapping differs and cannot be updated in place.

Example — inspect the patch:

```shell
invenio kcworks-communities update-index-mapping --dry-run
```

Example — apply updates on a migrated instance (run **before** branding backfill when the index predates new theme fields):

```shell
invenio kcworks-communities update-index-mapping
invenio communities rebuild-index
invenio kcworks-communities backfill-default-branding
```

#### `invenio kcworks-communities backfill-default-branding`

Backfills default geopattern logos and theme colors on existing communities that are missing them.

```{note}
On migrated instances whose indices were created before `theme.autogeneratedLogo` was added, run [`update-index-mapping`](#invenio-kcworks-communities-update-index-mapping) first (communities **and** record/draft indices). Otherwise indexing during backfill or record reindex will fail on strict mapping.
```

The command scans all communities and, for each one, fills in only what is currently absent:

- **Logo**: adds a slug-derived geopattern PNG when `record.files["logo"]` is missing.
- **Theme**: seeds any missing default `theme.style` keys from the service
  default for that community's logo type (slug-derived palette and header
  flags for geopattern logos; site-neutral palette with
  `mainHeaderUseLogo=false` for user-uploaded logos). With
  `--reset-theme`, any key that differs from the current service default
  is overwritten (colors and header flags).

User-uploaded logos are never overwritten. Admin-customized theme values
are preserved by regular community updates and by backfill unless
`--reset-theme` is passed.

Named options:

- `--dry-run`: report what would change without writing.
- `--limit`: stop after touching this many communities.
- `--logo-only`: only generate missing logos; skip theme.
- `--theme-only`: only seed missing theme colors; skip logo.
- `--reset-theme`: overwrite existing theme values with current service defaults.
- `--async`: enqueue a Celery task per needy community instead of applying inline (requires a worker).

Example:

```shell
invenio kcworks-communities backfill-default-branding --dry-run
```

### `invenio group-collections`

- **provided by the main KCWorks package** (kcworks/site/cli.py and kcworks/services/communities/cli.py)

#### `invenio group-collections check-group-memberships`

Checks and fixes community group memberships for all communities that have group IDs configured.

This command will:
1. Find all communities with group IDs
2. Check if the expected group roles exist
3. Create missing roles if needed
4. Add missing role memberships to communities
5. Fix incorrect role permissions
6. Report the results

The command will create three types of roles for each group collection:
- `{commons_instance}---{group_id}|administrator` (owner permission)
- `{commons_instance}---{group_id}|moderator` (curator permission)
- `{commons_instance}---{group_id}|member` (reader permission)

Example:
```shell
invenio group-collections check-group-memberships
```

The command will output a summary showing how many communities were unchanged, fixed, or had errors. If any communities had errors, the command will exit with a non-zero status code.

#### `invenio group-collections assign-org-records`

Assigns published records owned by org members to the corresponding org communities, based on a CSV mapping file.

Arguments:

- `CSV_FILE`: path to a CSV file where the first column is the KC username and subsequent columns are org identifiers (column headers such as `mla` map to org community slugs).

Named options:

- `--org`: process only one org column.
- `--start-date` / `--end-date`: include only records created within the date range (YYYY-MM-DD, inclusive).
- `--max-rows`: process only the first _N_ rows of the CSV.
- `--log-file`: write cumulative results to a JSON log file (merged with an existing log if present).

Example:

```shell
invenio group-collections assign-org-records /path/to/org_members.csv
```

See [Organization Management](../admin_guide/organization_management.md) for CSV format and operational guidance.

### `invenio community-stats`

- **provided by the `invenio-stats-dashboard` package**
- manages community statistics infrastructure: aggregation, cache, usage-event migration, community-event generation, and background process monitoring

Top-level commands and groups (run `invenio community-stats --help` for the full tree):

- `aggregate`, `aggregate-background`: run community statistics aggregation
- `read`: display aggregated statistics
- `status`: show aggregation bookmark and completeness status
- `clear-bookmarks`: reset aggregation progress bookmarks
- `clear-lock`: clear aggregation locks
- `enable-dashboards`: enable dashboard configuration for communities
- `destroy-indices`: destroy OpenSearch indices created by this package (**destructive**)
- `cache`: cache generation and maintenance (`generate`, `clear-all`, `clear-pattern`, `clear-item`, `info`, `list`, `test`)
- `community-events`: generate and inspect community add/remove events, backdate added dates for records in one community, and drop/recreate one community's add/remove events before rebuilding that community's stats and Redis cache
- `usage-events`: generate, migrate, and clean up usage (view/download) events
- `processes`: monitor or cancel background jobs started by `*-background` commands

Detailed option reference for these commands lives in the package source at `site/kcworks/dependencies/invenio-stats-dashboard/docs/source/cli.md`.

### `invenio user-data`

- **provided by the `invenio-remote-user-data-kcworks` package**
- syncs user and group metadata from remote KC services and maintains the Names vocabulary

Subgroups:

- `invenio user-data users` — bulk user provisioning / re-pull from Profiles, local name-parts, `display_name` backfill
- `invenio user-data names` — Names vocabulary maintenance and duplicate review
- `invenio user-data records` — creatibutor username / display_name rewrites on RDM records

See [User Data Management](../admin_guide/user_data_management.md) for operational workflows.

#### `invenio user-data users update`

Re-pulls user (or group) metadata from the remote KC user data service for one or more identities. With `--by-username`, also creates a KCWorks account when the KC member does not have one yet.

Arguments:

- `IDS` (optional): one or more local user ids, KC usernames, email addresses, or local-id ranges such as `1-10`. When omitted, all local users with a remote `UserIdentity` are updated. Ranges are not expanded when `--by-username` is set.

Named options:

- `--groups` / `-g`: update groups rather than users (group update is not yet implemented).
- `--source` / `-s`: remote source name (default: `knowledgeCommons`). Should match the OAuth/SAML IDP in `UserIdentity.method`.
- `--by-email` / `-e`: treat each ID as an email address. Requires an existing local account.
- `--by-username` / `-n`: treat each ID as a KC username. Refreshes the matching KCWorks account from Profiles, or creates one when none exists. Does not send a Profiles status callback.
- `--rate-per-second`: maximum Profiles sync attempts per second (default: `2`; `0` disables pacing). Skips from `--only-if-empty` do not consume a slot.
- `--only-field`: apply the full sync only when this syncable field differs from Profiles (`avatar_url`, `identifier_orcid`, `affiliations`, `full_name`, `display_name`, `name_parts`, `identifier_kc_username`, `email`, or `username`).
- `--only-if-empty`: with `--only-field`, skip the Profiles fetch when the local field is already non-empty.
- `--limit`: stop after this many Profiles sync attempts.

Examples:

```shell
invenio user-data users update 12345
invenio user-data users update kcusername --by-username
invenio user-data users update user@example.org --by-email
invenio user-data users update --only-field avatar_url --only-if-empty
invenio user-data users update --rate-per-second 0.5 --limit 50
```

#### `invenio user-data users ingest-profiles-dump`

Bulk-creates or updates local users from a Profiles API JSONL dump or a CSV of usernames. Accepts `--background` to queue the work on Celery instead of running synchronously.

#### `invenio user-data users name-parts`

Reads or updates the local name-parts override (`user_profile.name_parts_local`)
used to construct display strings and deposit autofill. A successful update
also refreshes persisted `user_profile.display_name` (inverted form) and queues
an asynchronous Names vocabulary sync for the user.

Positional arguments:

- `user_id`: the local Invenio user id to read or update.

Named arguments:

- `--given` (`-g`): given / first name
- `--family` (`-f`): family / last name
- `--middle` (`-m`): one or more middle names, separated by spaces
- `--suffix` (`-s`): suffix after the family name (e.g. `Jr.`, `III`)
- `--family-prefix` (`-r`): family-name particle not kept for alphabetical sorting
- `--family-prefix-fixed` (`-x`): family-name particle kept for alphabetical sorting
- `--spousal` (`-u`): spousal family name kept ahead of the family name for sorting
- `--parental` (`-p`): parental / patronymic name between given and family
- `--undivided` (`-n`): undivided name string for alphabetical lists
- `--nickname` (`-k`): nickname

```shell
invenio user-data users name-parts 12345
invenio user-data users name-parts 12345 --given "María" --family "García López"
```

#### `invenio user-data users backfill-display-names`

Fills empty `user_profile.display_name` values from `name_parts_local` or
`name_parts` (inverted form). Does not rewrite creatibutor strings on records
(use `user-data records backfill-creatibutor-names` for that).

Named options:

- `--dry-run`: count would-be writes without committing
- `--force`: overwrite existing non-empty `display_name` values
- `--limit`: stop after this many profile updates
- `--sync-names`: upsert each updated user's Names vocabulary entry

```shell
invenio user-data users backfill-display-names --dry-run
invenio user-data users backfill-display-names --sync-names
```

#### `invenio user-data records update_contributors_username`

Rewrites `kc_username` identifiers in record `metadata.creators` and
`metadata.contributors`. For account merge/migration after
`change-record-owner` when creator blocks still cite the duplicate's KC
username. Calls `rewrite_records_for_kc_username_change` with
`prune_names=False` (record metadata only; no Names prune).

Named options:

- `--old-kc-username` / `-o` (required): KC username on matching creator/contributor entries.
- `--new-kc-username` / `-n` (required): KC username to write in its place.
- `--dry-run`: list matching record IDs without writing changes.
- `--background`: queue the rewrite on Celery instead of running synchronously.

```shell
invenio user-data records update_contributors_username \
  -o duplicateuser \
  -n canonicaluser
```

#### `invenio user-data records backfill-creatibutor-names`

Sets creatibutor `person_or_org.name` to each matched user's profile
`display_name` (by `kc_username` / `orcid` / `email` identifiers). Requires
`display_name` to already be set (`user-data users backfill-display-names`).

Named options:

- `--dry-run`: report what would change without writing.
- `--limit`: stop after updating this many records (published + drafts).
- `--user-id`: only process creatibutors for one local user id.

```shell
invenio user-data records backfill-creatibutor-names --dry-run
```

#### `invenio user-data names`

Names vocabulary maintenance commands:

- `sync-now`: re-sync Names entries from current local profile data (per-user ids, or `--all` for bulk backfill; accepts `--by-email`, `--by-username`, and `--source`; does not create KCWorks accounts; `--missing-only`, `--dry-run`, and `--limit` apply with `--all`; supports `--background`)
- `backfill-cited-from-records`: bulk backfill Names entries from published record metadata
- `show`: inspect a Names record by pid or ORCID
- `merge-orcid-duplicates`: auto-merge duplicate Names entries that share an ORCID
- `find-duplicates`, `list-duplicates`, `dismiss-duplicate`, `undismiss-duplicate`, `list-dismissed-duplicates`: duplicate-review workflow

Example:

```shell
invenio user-data names sync-now user@example.org --by-email
invenio user-data names sync-now --all --missing-only --dry-run
```
