# API

KCWorks provides a robust REST API that allows clients to perform most
operations on KCWorks records and collections.

## The InvenioRDM REST API

KCWorks is built on top of InvenioRDM, which provides a REST API for creating,
managing, and querying records. This API is documented at
[https://inveniordm.docs.cern.ch/reference/rest_api_index/](https://inveniordm.docs.cern.ch/reference/rest_api_index/).

```{note}
"Collections" are referred to as "communities" in the InvenioRDM API and its documentation. To avoid confusion with the social groups that are part of the Knowledge Commons network, KCWorks uses the term "collections" in its documentation and user interface. But operations involving collections are handled via the "communities" endpoint in the InvenioRDM REST API.
```

This REST API allows clients to retrieve and manage the following resources:

| Resource               | Supported Operations                                                      | Requires Authentication | Endpoint                                             | InvenioRDM API documentation                                                                        |
| ---------------------- | ------------------------------------------------------------------------- | ----------------------- | ---------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| draft works            | read                                                                      | yes                     | GET /api/records/{id}/draft                          | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#get-a-draft-record               |
|                        | create                                                                    | yes                     | POST /api/records/                                   | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#create-a-draft-record            |
|                        | update                                                                    | yes                     | PUT /api/records/{id}                                | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#update-a-draft-record            |
|                        | publish                                                                   | yes                     | POST /api/records/{id}/draft/actions/publish         | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#publish-a-draft-record           |
|                        | delete                                                                    | yes                     | DELETE /api/records/{id}/draft                       | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#delete-a-record                  |
|                        | list files                                                                | yes                     | GET /api/records/{id}/draft/files                    | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#list-a-drafts-files              |
|                        | upload files[^draft-file-upload]                                          | yes                     | POST /api/records/{id}/draft/files                   | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#start-draft-file-uploads         |
|                        | view file metadata                                                        | yes                     | GET /api/records/{id}/draft/files/{filename}         | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#get-a-draft-files-metadata       |
|                        | download file                                                             | yes                     | GET /api/records/{id}/draft/files/{filename}/content | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#download-a-draft-file            |
|                        | delete file                                                               | yes                     | DELETE /api/records/{id}/draft/files/{filename}      | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#delete-a-draft-file              |
| published works        | read[^published-work-read]                                                | no                      | GET /api/records/                                    | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#get-a-record                     |
|                        | read all versions                                                         | no                      | GET /api/records/{id}/versions                       | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#get-all-versions                 |
|                        | read latest version                                                       | no                      | GET /api/records/{id}/versions/latest                | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#get-latest-version               |
|                        | search                                                                    | no                      | GET /api/records/                                    | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#search-records                   |
|                        | update[^published-work-update]                                            | yes                     | POST /api/records/{id}/draft                         | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#update-a-draft-record            |
|                        | create new version                                                        | yes                     | POST /api/records/{id}/versions                      | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#create-a-new-version             |
|                        | attach files from a previous version[^attach-files-from-previous-version] | yes                     | POST /api/records/{id}/draft/actions/files-import    | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#link-files-from-previous-version |
|                        | list files                                                                | no                      | GET /api/records/{id}/files                          | https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#get-all-files                    |
| collections            | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_communities/                                     |
| collection memberships | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_members/                                         |
| reviews                | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_reviews/                                         |
| requests               | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_requests/                                        |
| users                  | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_users/                                           |
| groups[^groups]        | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_groups/                                          |
| vocabularies           | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_vocabularies/                                    |
| names                  | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_names/                                           |
| funders                | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_funders/                                         |
| awards                 | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_awards/                                          |
| OAI-PMH sets           | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_oaipmh_sets/                                     |
| statistics             | _Documentation forthcoming_                                               |                         |                                                      | https://inveniordm.docs.cern.ch/reference/rest_api_statistics/                                      |

[^published-work-read]:
    Note that each version of a published work has its own `id`. The `read`
    operation retrieves the specific version whose `id` is provided.

[^published-work-update]:
    Published works cannot be updated directly. Rather, the update API call
    creates a new draft of the published work. The original version of the
    published work is not yet modified and remains discoverable via the search
    API. This draft may then be published, in which case it replaces the
    original published work. Note that this kind of update can only be made to
    the metadata of the published work, not to the files associated with it. In
    order to update the files associated with a published work, the client must
    create a new version of the work.

[^draft-file-upload]: The file upload process involves three separate API calls:

    - `POST /api/records/{id}/draft/files` to start the upload process
    - `POST /api/records/{id}/draft/files/{filename}/content` to upload the
      file's content
    - `POST /api/records/{id}/draft/files/{filename}/commit` to finalize the
      upload and attach the file to the draft record

[^attach-files-from-previous-version]:
    The `files-import` operation attaches files from a previous version of a
    work to _the current draft_ of that work. If the work already has multiple
    versions, clients must specify the `id` of the version whose files are to be
    attached.

[^groups]:
    Note that the `groups` managed by the `groups` API endpoint are not the same
    as KCWorks social groups or InvenioRDM collections. These are instead sets
    of users sharing a set of system permissions. (Under the hood these are
    wrappers around the invenio-accounts `Role` class.) This might include the
    "administration" group who are assigned certain admin permissions. It might
    also include a group who are all assigned "curator" permissions for a
    collection, etc.

Note that for some operations where authentication is required, the client must
also possess the appropriate permissions. (E.g., to edit a draft work, manage
collection requests, etc.)

Note that several operations are NOT possible via the REST API, including:

- searching draft records
  - Draft records are by definition not intended to be distributed, and so are
    not discoverable via the search API until they have been published.
- creating a published work directly
  - Published works can only be created by first creating a draft work and then
    publishing it.
- deleting a published work
  - Published works are generally considered to be permanent and so cannot be
    deleted. If desired, access to a published work, or a version of a published
    work, can be set to "restricted", in which case the work is no longer
    discoverable via the search API.
- modifying files for a published work
  - Again, published works are generally considered to be permanent and so their
    files cannot be modified. The only way to update the files associated with a
    published work is to create a new version of the work. If desired, access to
    the original version of the published work can be set to "restricted", in
    which case only the new version and its files are discoverable.
- creating or modifying user accounts
  - The REST API endpoint for users is currently read-only. It is not possible
    to create or modify user accounts, or change and user profile information,
    via the REST API. These operations are handled via the KCWorks admin
    interface or via CLI commands.
- creating or modifying groups (permissions)
- creating or modifying controlled vocabularies

### Creating a new Work via the InvenioRDM REST API

Creating a new Work via the REST API requires several steps.

- Step 1: Create a draft record

- Step 2: Initialize the file upload

- Step 3: Upload the file content
  - This step must be repeated for each file being added to the work.

- Step 4: Commit the file upload

- Step 5: Publish the draft record

If you want the work to be included in a collection at publication time, you
must submit a request for the work to be published in the collection. The first
four steps are the same as above, but in place of Step 5 (publication), you must
submit a request for the work to be published in the collection.

- Step 5: Create a review request

- Step 6: Submit review request

If the collection in question requires review before publication, the request
will not be published until the review is accepted.

- Step 7: Accept and publish the record

## Hard-delete records (admin)

KCWorks adds irreversible hard-delete endpoints for published or soft-deleted
records (not part of upstream InvenioRDM soft-delete). Prefer soft-delete for
moderation; use hard-delete only when a permanent purge is required.

| Operation                        | Auth                                                     | Endpoint                               |
| -------------------------------- | -------------------------------------------------------- | -------------------------------------- |
| Hard-delete one record           | Bearer + scope `records:delete`; administration identity | `DELETE /api/records/{id}/hard-delete` |
| Hard-delete many (one `id_type`) | same                                                     | `POST /api/records/hard-delete`        |

Operator procedures, identifier types (`recid` / `doi` / `import-recid`), bulk
caps, response codes (including **207** on partial failure), and the matching
CLI: [Hard-delete records (API and CLI)](../admin_guide/record_hard_delete.md).

## Streamlined Import API

In order to streamline the process of uploading works to KCWorks, particularly
for works intended for publication in a collection, KCWorks provides a
streamlined import API. This API allows clients to upload a work and its files
in a single step, without the need to create a draft record, initialize file
uploads, commit file uploads, or submit a review request.

Why is this API needed? The InvenioRDM REST API can be fragile and difficult to
use, particularly for clients who are not familiar with the system. The creation
and acceptance of a review request is redundant where collection administrators
are uploading works for a collection they administer. The file upload steps are
also not truly stateless, introducing the possibility of a file upload being
interrupted and left incomplete, even if the upload of the file's content was
successful.

```{note}
KCWorks provides a standalone Python package [`kcworks-import-client`](https://github.com/MESH-Research/kcworks-import-client) that simplifies using the import API (library classes and CLI). Package documentation: [kcworks-import-client docs](https://mesh-research.github.io/kcworks-import-client/). The single-collection importer handles authentication, file uploads, and response formatting automatically. See {ref}`the script documentation <api:kcworks-api-importer-script>` below for a summary. For importing into multiple collections (creating collections and parent links as needed), see {ref}`the multi-collection importer <api:kcworks-multi-collection-importer-script>`.
```

### Who can use the import API?

The import API is available to authorized organizations who have obtained an
OAuth token for API operations. The import API places the works directly in a
collection, without passing through the review process. So, the user to whom the
token is issued must have sufficient permissions to publish directly in the
collection. The exact role required depends on the collection's review policy:

- _If the review policy allows managers and curators to skip the review
  process_, the user of the import API must have one of the roles "manager,"
  "curator," or "owner" in the collection.
- _If the review policy requires all submissions to be reviewed_, the user of
  the import API must have the "owner" role in the collection. The import API
  places the works directly in a collection, without passing through the review
  process. So, the user to whom the token is issued must have sufficient
  permissions to publish directly in the collection. The exact role required
  depends on the collection's review policy:
- _If the review policy allows managers and curators to skip the review
  process_, the user of the import API must have one of the roles "manager,"
  "curator," or "owner" in the collection.
- _If the review policy requires all submissions to be reviewed_, the user of
  the import API must have the "owner" role in the collection.

### The import request

#### Request

```cli
POST https://works.hcommons.org/api/import/<my-collection-id> HTTP/1.1
```

#### Required headers

```cli
Content-Type: multipart/form-data
Accept: application/json
Authorization: Bearer <your-api-key>
```

#### Request url path parameters

Only one URL path parameter is required:

| Name         | Required | Type     | Description                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ------------ | -------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `collection` | yes      | `string` | The ID (either the url slug or the UUID) of the collection to which the work should be submitted. With `publish` `"true"` (default), the work is submitted to the collection after import. `review_required` `"true"` leaves that submission unaccepted. `review_required` `"false"` (default) accepts only when the uploader has `include_directly` for the collection. `publish` `"false"` leaves an unpublished draft with no community connection. |

#### Request body

This request must be made with a `multipart/form-data` request. The request body
must include parts with following names:

| Name                   | Required | Content Type               | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ---------------------- | -------- | -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `files`                | yes      | `application/octet-stream` | The (binary) file content to be uploaded. If multiple files are being uploaded, a body part with this same name ("files") must be provided for each file. If more than three or four files are being uploaded, it is recommended to provide a single zip archive containing all of the files. The files will be assigned to the appropriate work based on filename, so where multiple files are provided these file names **must be unique**. If a zip archive is provided, the files must be contained in a single compressed folder with no subfolders.      |
| `metadata`             | yes      | `application/json`         | An array of JSON metadata objects, each of which will be used to create a new work. Each must conform to the KCWorks implementation of the InvenioRDM metadata schema described {ref}`here <metadata:metadata-schema-vocabularies-and-identifiers>`. In addition, an array of owners for the work may optionally be provided by adding a `parent.access.owned_by` property to each metadata object. Note that if no owners are provided, the work will be created with the organizational account that issued the OAuth token as the owner.                    |
| `review_required`      | no       | `text/plain`               | A string representation of a boolean. `"true"` submits the work to the collection and leaves the review unaccepted. `"false"` (default) accepts the submission only if the uploader has RDM `include_directly` for the collection (open policy: curators; members policy: members; closed policy: nobody except system). Ignored when `publish` is `"false"`. |
| `publish`              | no       | `text/plain`               | A string representation of a boolean. `"true"` (default) submits the work to the collection; acceptance is controlled by `review_required`. `"false"` leaves an unpublished draft with no community connection. |
| `strict_validation`    | no       | `text/plain`               | A string representation of a boolean (either "true" or "false") indicating whether the import request should be rejected if any validation errors are encountered. If this value is "false", the imported work will be created in KCWorks even if some of the provided metadata does not conform to the KCWorks metadata schema, provided these are not required fields. If this value is "true", the import request will be rejected if any validation errors are encountered. (Default: "true")                                                              |
| `all_or_none`          | no       | `text/plain`               | A string representation of a boolean (either "true" or "false") indicating whether the entire import request should be aborted if any of the works fail (validation, upload, or other errors). If "false", earlier successes are kept and the response lists both created works and failures (`207` when mixed). If "true" (default), the batch stops on the first failure and the importer attempts to roll back earlier successes in **this request only**. See the warning below: rollback of successful edits to pre-existing works is **not** guaranteed. |
| `notify_record_owners` | no       | `text/plain`               | A string representation of a boolean (either "true" or "false") indicating whether the owners of the work should be notified by email of the work's creation. (Default: `"false"`)                                                                                                                                                                                                                                                                                                                                                                             |
| `id_scheme`            | no       | `text/plain`               | Identifier scheme used to match existing works for idempotent re-import (looked up in each work's `metadata.identifiers`). Default: `import-recid`. The scheme must already be defined in KCWorks (`RDM_RECORDS_IDENTIFIERS_SCHEMES`), or arranged with the KCWorks team for addition before import. Built-in import-oriented schemes include `import-recid`.                                                                                                                                                                                                  |
| `alternate_id_scheme`  | no       | `text/plain`               | Optional secondary identifier scheme checked after `id_scheme` when looking up existing works. Same constraint as `id_scheme`. (Default: empty / unused)                                                                                                                                                                                                                                                                                                                                                                                                       |
| `no_updates`           | no       | `text/plain`               | When `"true"`, refuse to change an existing matched work if its **metadata** differs from the import payload (soft skip; file handling is not reached in that case). When `"false"` (default), differing metadata is applied to the existing draft/record, and files are reconciled as described below under {ref}`api:import-existing-record-files`. Matching uses DOI / `id_scheme` so identical re-imports do not create duplicates.                                                                                                                        |

```{warning}
`all_or_none` does **not** guarantee a full rollback when a later item fails after earlier items succeeded.

What *can* be undone: works **newly created** in this request (still draft or already published), and an **edit draft this import opened** on a published work (reconcile found no existing draft and called `edit()`, and that draft is still open).

What **cannot** be undone: successful metadata or file edits to **pre-existing** works once those changes have been applied—especially once re-published—and updates to a draft that already existed before the request. There is no stored prior snapshot of metadata or files, so `all_or_none` must not be treated as a transactional guarantee for idempotent re-imports that update existing records.
```

#### Identifying the owners of the work

The array of owners, if provided in a metadata object's `parent.access.owned_by`
property, must include at least the full name and email address of the users to
be added as owners of the work. If the user already has a Knowledge Commons
account, their username should also be provided. Additional identifiers (e.g.,
ORCID) may be provided as well to help avoid duplicate accounts, since a KCWorks
account will be created for each user if they do not already have one.

| key           | required | type     | description                                                                                                                                                                                                                                                                                                                                                                                                           |
| ------------- | -------- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `full_name`   | yes      | `string` | The full name of the user (natural order).                                                                                                                                                                                                                                                                                                                                                                            |
| `email`       | yes      | `string` | The email address of the user.                                                                                                                                                                                                                                                                                                                                                                                        |
| `identifiers` | no       | `array`  | An array of identifiers for the user. Any identifier schemes supported by KCWorks will be accepted. If the user already has a KCWorks account, the `kc_username` scheme should be used and the user's username provided as the identifier. If you wish to provide an ORCID, it is recommended to use the `orcid` scheme. Identifiers for external organizations should be provided using the `import_user_id` scheme. |

```{note}
Import owners only require `full_name` (plus `email`). Once a local account
exists, KCWorks also persists `user_profile.display_name` (inverted /
bibliographic form) alongside `full_name`, structured name parts, and
identifiers. See
[How are names represented?](../admin_guide/user_data_management.md#how-are-names-represented).
```

The resulting `owners` list should be shaped like this:

```json
[
  {
    "full_name": "John Doe",
    "email": "john.doe@example.com",
    "identifiers": [
      {
        "identifier": "0000-0000-0000-0000",
        "scheme": "orcid"
      },
      {
        "identifier": "jdoe",
        "scheme": "kc_username"
      },
      {
        "identifier": "1234567890",
        "scheme": "import_user_id"
      }
    ]
  }
]
```

Note that it is _not_ assumed that the creators of a work should be the work's
owners. The creators will only be added as owners if each of them is listed in
the `access.owned_by` property of the work's metadata object.

> Note, too, that only the first member of the owners array will technically be
> assigned as the work's owner in KCWorks. The other owners will be assigned
> access grants to the work with "manage" permissions.

#### KC accounts for work owners

KCWorks will create an internal KCWorks account for each work owner who does not
already have an account on Knowledge Commons. Note that this _does not_ create a
full Knowledge Commons account. The owner will still need to visit Knowledge
Commons to create an account through the usual registration process. When they
do so, their KCWorks account will be linked to their Knowledge Commons account
and they will be able to manage and edit their uploaded works.

> It is vital that the owner provide an identifier when they create their
> Knowledge Commons account that matches an identifier provided for them in the
> `owned_by` property of the work's metadata object. This allows KCWorks to link
> the owner's KCWorks account to their Knowledge Commons account after they
> register. The connecting identifier may be
>
> - the same primary email address
> - the same ORCID identifier

If an owner does not already belong to the collection to which the records are
being imported, that owner will also be added to the collection's membership
with the "reader" role. The allows them access to any records restricted to the
collection's membership, but does not afford them any additional permissions.
What it does mean is that collection managers will be able to see all of the
work owners in the list of collection members on the collection's landing page.

#### Email notifications for work owners

When a work is imported into a collection, the work owners will receive an email
notification only if the `notify_record_owners` parameter is set to `"true"`.
(The default is `"false"`.) This email will include a link to the work's landing
page on KCWorks. The email subject line and the email template used for this
notification are configurable on a collection-by-collection basis. Authorized
organizations should discuss the desired content with the KCWorks team.

For KCWorks developers: The configuration for this email is found in the config
variable `RECORD_IMPORTER_COMMUNITIES` in the KCWorks instance's `invenio.cfg`
file. This is a dictionary whose keys are the collection slugs and whose values
are dictionaries with the following keys:

- `email_subject_import`: The subject line for the email notification.
- `email_template_import`: The name of the Jinja2 template file to use for the
  email notification. These templates must be located in the
  `templates/security/email` directory. One template file with an `.html`
  extension and one with a `.txt` extension are required, with identical names
  apart from the extension. The name provided in the `email_template_import` key
  should be the filename without the `.html` or `.txt` extension.

The template will receive the following variables:

- `record`: A dictionary containing the metadata for the imported work.
- `community_page_url`: The URL of the collection's landing page on KCWorks.
- `kc_registration_link`: The URL of the Knowledge Commons registration page.
- `user`: The KCWorks User object for the user being notified.

#### Identifying the work for import

It is crucial that each work to be imported is assigned a unique identifier.
This may be an identifier used internally by the importing organization, it may
be a universally unique string such as a UUID, or it may be a universal
identifier such as a DOI or a handle. In either case it must be unique across
all works to be imported for the collection. This identifier will be used to
identify the work in the response, and will be used to identify the work when
checking for duplicate imports.

By default, the identifier is provided in the `metadata` object as an
`identifiers` array with the scheme `import-recid`. E.g.,

```json
{
  "identifiers": [
    {
      "identifier": "1234567890",
      "scheme": "import-recid"
    }
    // ... other identifiers ...
  ]
}
```

To use a different scheme for deduplication, set the request form field
`id_scheme` (and optionally `alternate_id_scheme`) to that scheme name, and use
the same scheme in each work's `metadata.identifiers`. The scheme must already
be defined in KCWorks (`RDM_RECORDS_IDENTIFIERS_SCHEMES`), or arranged with the
KCWorks team for addition before import. Built-in import-oriented schemes
include `import-recid`. DOI values in `pids.doi` are also used
for matching when present.

(import-existing-record-files)=

#### Files when re-importing an existing work (`no_updates` is `"false"`)

When an import matches an existing draft or published work and `no_updates` is
`"false"` (the default), or when `no_updates` is `"true"` but metadata is
unchanged so the load continues, KCWorks reconciles files against the existing
record as follows:

- Same filename (key) and same size → leave the existing file; no re-upload.
- Same filename but different size, or a file still marked pending → delete the
  existing object and upload the new file.
- Filename present only in the import payload → upload as a new file.
- Filename present only on the existing record → delete it from the record.

Comparison is by **filename and size**, not by checksum or byte content. Two
different files with the same name and size are treated as unchanged.

When `no_updates` is `"true"` and metadata **differs**, the import stops before
this file step; existing files are not modified.

### Example import request

The following example shows a request to import a single work with two files and
a single owner.

#### Metadata JSON object

The metadata JSON string for a journal article with a PDF file and a Word file,
with a single owner might look like the sample below.

```{note}
The metadata must be provided as an array of metadata objects, even if it contains only a single object.
```

```json
[
  {
    "metadata": {
      "resource_type": {
        "id": "textDocument-journalArticle"
      },
      "creators": [
        {
          "person_or_org": {
            "type": "personal",
            "name": "Fitzpatrick, Kathleen",
            "given_name": "Kathleen",
            "family_name": "Fitzpatrick",
            "identifiers": [{ "identifier": "kfitz", "scheme": "kc_username" }]
          },
          "role": { "id": "author" },
          "affiliations": [{ "name": "Modern Languages Association" }]
        }
      ],
      "title": "Giving It Away: Sharing and the Future of Scholarly Communication",
      "publisher": "University of Toronto Press Inc. (UTPress)",
      "publication_date": "2012",
      "languages": [{ "id": "eng" }],
      "identifiers": [
        { "identifier": "1234567890", "scheme": "import-recid" },
        { "identifier": "10.3138/jsp.43.4.347", "scheme": "doi" },
        { "identifier": "1710-1166", "scheme": "issn" }
      ],
      "rights": [
        {
          "id": "cc-by-4.0",
          "title": {
            "en": "Creative Commons Attribution 4.0 International"
          }
        }
      ],
      "description": "Open access has great potential to transform the future of scholarly communication, but its success will require a focus on values -- and particularly generosity -- rather than on costs."
    },
    "custom_fields": {
      "journal:journal": {
        "title": "Journal of Scholarly Publishing",
        "issue": "4",
        "volume": "43",
        "pages": "347-362",
        "issn": "1198-9742"
      },
      "kcr:user_defined_tags": ["open access", "Scholarly communication"]
    },
    "parent": {
      "owned_by": [
        {
          "full_name": "Kathleen Fitzpatrick",
          "email": "kfitz@msu.edu",
          "identifiers": [{ "identifier": "kfitz", "scheme": "kc_username" }]
        }
      ]
    },
    "files": {
      "enabled": true,
      "entries": {
        "fitzpatrick-givingitaway.docx": {
          "size": 149619,
          "key": "fitzpatrick-givingitaway.docx"
        },
        "fitzpatrick-givingitaway.pdf": {
          "size": 234567,
          "key": "fitzpatrick-givingitaway.pdf"
        }
      }
    }
  }
]
```

#### Request

To submit the article to be included in the `my-organization` collection, one
might use a command line tool like `curl`, with the following command.

```
curl -X POST https://works.hcommons.org/api/import/my-collection-id \
  -H "Content-Type: multipart/form-data" \
  -H "Accept: application/json" \
  -H "Authorization: Bearer <your-api-key>" \
  -F "files=@path/to/files/fitzpatrick-givingitaway.pdf" \
  -F "files=@path/to/files/fitzpatrick-givingitaway.docx" \
  -F "metadata={// ... metadata JSON object goes here as a string ... //}"
```

Of course, in most cases the request will be made programmatically, not via a
command line tool. The syntax for the request will vary depending on the
programming language and tools being used.

### Overriding specific metadata fields

(api-override-created)=

#### Overriding the record "created" date

Normally, when KCWorks creates a new work record, it places an ISO 8601
timestamp with the current date and time (UTC timezone) in the record's
"created" field. This can cause problems with things like statistics generation.
The history of record additions to the source system for an import end up being
lost, and it looks (on the KCWorks collection stats dashboard) like all records
were added at the time of import into KCWorks.

The streamlined import API solves this problem by optionally overriding the
automatic "created" datestamp. If you wish to back-date the imported work's
"created" datestamp, simply place a "created" field at the root level of the
work's import JSON metadata like this:

```json
{
  "created": "2026-12-03T00:06:53.841671+00:00",
  "metadata": {
    // ...
  }
  // ...
}
```

The importer will replace the automatic import timestamp with the supplied date
and time.

The automatic timestamp is an ISO 8601 string with a UTC offset, for example
2021-11-10T15:06:20.123456+00:00. For an override "created" date and time, you
must also provide a similar ISO 8601 date string. If you include a timezone
offset, this can be included in one of two formats:

- 2021-11-10T15:06:20Z
- 2021-11-10T15:06:20+00:00

Any offset is converted to UTC. You may also use a naive string with no offset:

- 2021-11-10T15:06:20

In this case the string will be assumed to be in UTC time. It is also allowable
to provide more basic dates like these:

- 2021-11-10 (becomes 2021-11-10T00:00:00+00:00
- 2021-11 (becomes 2021-11-01T00:00:00+00:00)
- 2021 (becomes 2021-01-01T00:00:00+00:00)

If month and day are provided, the order must be year-month-day.

If no "created" datestamp is included, the import API simply leaves the
automatic timestamp on the imported record.

(api-usage-stats)=

#### Usage statistics

Records imported from a legacy system can carry usage counts from that system.
These counts can be turned into synthetic view and download events, so that an
imported record shows its earlier usage. The streamlined import API does not
create these events yet. A future update is planned to add API access, so the
events can be created during the import.

Until then, the importer's `stats` command creates the events. It reads the
import file, or the records already in the database when `--from-db` is given.
By default, it reads the counts from `custom_fields.hclegacy:total_views` and
`custom_fields.hclegacy:total_downloads`. It spreads the events between the
record's publication date (the default `--date-field`,
`metadata.publication_date`) and the present. Start dates earlier than
2019-01-01 are set to 2019-01-01. After the events are created, run the
importer's `aggregations` command to turn them into record statistics.

### Using the KCWorks API Importer Script

(kcworks-api-importer-script)=

KCWorks provides a standalone Python package that simplifies the process of
importing works via the import API. The package
([`kcworks-import-client`](https://github.com/MESH-Research/kcworks-import-client),
module `kcworks_import_client`) handles authentication, file uploads, multipart
form data encoding, and provides human-readable success and error messages. Full
client documentation:
[kcworks-import-client docs](https://mesh-research.github.io/kcworks-import-client/).

#### Requirements

The client requires Python 3.12 or later and the `requests` library. Install
from the monorepo package directory:

```bash
pip install -e site/kcworks/dependencies/kcworks-import-client
# or with uv:
uv pip install -e site/kcworks/dependencies/kcworks-import-client
```

This installs the `kcworks-api-importer` and `kcworks-multi-collection-importer`
console commands.

#### Library API

Applications can import service classes instead of shelling out to the CLI:

```python
from kcworks_import_client import ImportClient, MultiCollectionImporter

client = ImportClient(api_key="...")
result = client.import_works(
    "my-collection",
    metadata=[{"metadata": {"title": "Example"}}],  # path, JSON str, list, or dict
    files=["paper.pdf"],  # paths or (filename, fileobj[, mime]) tuples
)
# result.ok, result.status_code, result.data, result.errors

importer = MultiCollectionImporter(api_key="...")
multi = importer.run_manifest("manifest.json", assign_parents=True)
```

`ImportResult` / `MultiCollectionImportResult` are returned for HTTP outcomes;
transport failures raise `ImportRequestError`. Prefer these classes over the
CLI-oriented `import_works(...)` helper (which prints status and returns an exit
code).

#### Command-Line Arguments

The script accepts the following command-line arguments:

| Argument                  | Description                                                                                                                                                                                                                                        |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--api-key KEY`           | API key for authentication. If not provided, checks `KCWORKS_IMPORT_API_KEY` environment variable, or prompts interactively.                                                                                                                       |
| `--collection-id ID`      | Collection ID or slug to import records into. If not provided, checks `KCWORKS_IMPORT_COLLECTION_ID` environment variable, or prompts interactively.                                                                                               |
| `--metadata PATH`         | Path to the metadata JSON file. The metadata must be a JSON array of metadata objects, even if importing a single record. If not provided, checks `KCWORKS_IMPORT_METADATA_PATH` environment variable, or prompts interactively.                   |
| `--files PATH [PATH ...]` | One or more file paths to upload with the records. Multiple files can be specified by providing multiple arguments. If not provided, checks `KCWORKS_IMPORT_FILES_PATH` environment variable (comma or space-separated), or prompts interactively. |
| `--output PATH`           | Optional path to save the API response as JSON. If not provided, checks `KCWORKS_IMPORT_OUTPUT_PATH` environment variable, or prompts interactively (can be skipped by pressing Enter).                                                            |
| `--testing`               | Use a local testing instance (`https://localhost`).                                                                                                                                                                                                |
| `--notify-record-owners`  | Send email notifications to users listed as record owners in metadata. Default: off.                                                                                                                                                               |
| `--id-scheme SCHEME`      | Identifier scheme for import deduplication (default: `import-recid`). Must be defined in KCWorks or pre-arranged for addition.                                                                                                                     |
| `--alternate-id-scheme`   | Optional secondary identifier scheme for deduplication. Same constraint as `--id-scheme`.                                                                                                                                                          |
| `--no-updates`            | Refuse to change an existing matched record when **metadata** differs (skips file reconciliation in that case). Default: allow metadata updates; files then follow the key/size rules under {ref}`api:import-existing-record-files`.               |
| `--no-publish`            | Leave imported records as unpublished drafts with no community connection (`publish` `"false"`). Default: submit each draft to the collection.                                                                                                         |
| `--review-required`       | Submit each work to the collection and leave the review unaccepted. Default: accept only if the uploader has RDM `include_directly`. Ignored with `--no-publish`.                                                                                       |

#### Environment Variables

All command-line arguments can also be provided via environment variables:

- `KCWORKS_IMPORT_API_KEY` - API key for authentication
- `KCWORKS_IMPORT_COLLECTION_ID` - Collection ID or slug
- `KCWORKS_IMPORT_METADATA_PATH` - Path to metadata JSON file
- `KCWORKS_IMPORT_FILES_PATH` - File paths, comma or space-separated
- `KCWORKS_IMPORT_OUTPUT_PATH` - Path to save response JSON

#### Usage Examples

**Basic usage with all arguments:**

```bash
kcworks-api-importer \
  --api-key "your-api-key" \
  --collection-id "my-collection" \
  --metadata "metadata.json" \
  --files "file1.pdf" "file2.docx" \
  --output "response.json"
```

**Using environment variables:**

```bash
export KCWORKS_IMPORT_API_KEY="your-api-key"
export KCWORKS_IMPORT_COLLECTION_ID="my-collection"
export KCWORKS_IMPORT_METADATA_PATH="metadata.json"
export KCWORKS_IMPORT_FILES_PATH="file1.pdf file2.docx"
python -m kcworks_import_client.api_importer --output "response.json"
```

**Interactive mode (will prompt for missing values):**

```bash
python -m kcworks_import_client.api_importer
```

**Single file upload:**

```bash
python -m kcworks_import_client.api_importer \
  --api-key "your-api-key" \
  --collection-id "my-collection" \
  --metadata "metadata.json" \
  --files "document.pdf"
```

#### Response Handling

The script provides human-readable output for both successful and failed
imports:

- **Success (201)**: Shows checkmark, number of records imported, record IDs,
  and URLs
- **Partial success (207)**: Shows warning, lists successful and failed records
  with error details
- **Failure (400, 403, 500)**: Shows error message, explains the issue, and
  lists failed records with specific errors

If an output path is provided, the full API response is also saved to that file
as formatted JSON (or plain text if the response is not JSON).

#### Exit Codes

- `0` - Success
- `1` - Error (invalid input, file not found, API error, etc.)

### Using the Multi-Collection Importer Script

(kcworks-multi-collection-importer-script)=

For bulk imports that span multiple collections, use
[`kcworks-multi-collection-importer`](https://github.com/MESH-Research/knowledge-commons-works/tree/main/site/kcworks/dependencies/kcworks-import-client)
(`kcworks_import_client.multi_collection_importer`). Install with the `yaml`
extra if you use YAML manifests
(`pip install -e "site/kcworks/dependencies/kcworks-import-client[yaml]"`). It
reads a JSON or YAML **manifest**, creates any missing collections via the
communities API, optionally links parent/child collections, and then calls the
same import logic as the single-collection importer for each entry.

The single-collection importer remains usable on its own. The multi-collection
wrapper is for when you want one command driven by a manifest.

#### Manifest format

YAML example:

```yaml
collections:
  - slug: my-university
    name: My University
    metadata: ./university/metadata.json
    files: ./university/files.zip
    output: ./university/response.json

  - slug: dept-history
    name: Department of History
    parent_slug: my-university
    metadata: ./history/metadata.json
    files:
      - ./history/a.pdf
      - ./history/b.pdf
    id_scheme: import-recid
    notify_record_owners: true
```

Equivalent JSON:

```json
{
  "collections": [
    {
      "slug": "my-university",
      "name": "My University",
      "metadata": "./university/metadata.json",
      "files": "./university/files.zip",
      "output": "./university/response.json"
    },
    {
      "slug": "dept-history",
      "name": "Department of History",
      "parent_slug": "my-university",
      "metadata": "./history/metadata.json",
      "files": ["./history/a.pdf", "./history/b.pdf"],
      "id_scheme": "import-recid",
      "notify_record_owners": true
    }
  ]
}
```

Relative paths in the manifest are resolved against the manifest file's
directory. YAML manifests require [PyYAML](https://pyyaml.org/).

Each collection **slug** may appear only once in a given manifest. The importer
treats that as a single create/link/import batch for that collection. Duplicate
slugs are not supported as multiple batches (later rows silently override
earlier ones for the same slug). To import more records into a collection later,
use another manifest run or the single-collection importer.

Optional per-entry fields:

- `id_scheme` / `alternate_id_scheme` — override the CLI defaults for that
  collection. Schemes must already be defined in KCWorks
  (`RDM_RECORDS_IDENTIFIERS_SCHEMES`), or arranged with the KCWorks team for
  addition before import.
- `notify_record_owners` — `true`/`false` for that collection; overrides
  `--notify-record-owners` for the entry.
- `no_updates` — `true`/`false` for that collection; overrides `--no-updates`
  for the entry. Default is to allow metadata updates on existing matches (with
  file reconciliation as in {ref}`api:import-existing-record-files`).
- `publish` — `true`/`false` for that collection; overrides `--no-publish` for
  the entry. Default is to submit each draft to the collection. `false` leaves
  unpublished drafts with no community connection.
- `review_required` — `true`/`false` for that collection; overrides
  `--review-required` for the entry. Default is to accept only when the uploader
  has RDM `include_directly`. Ignored when `publish` is `false`.

#### Parent / child links

With `--assign-parents`, entries that list `parent_slug` are linked under that
parent. The script:

1. Ensures the parent has `children.allow=true` (collection owners can set this
   on KCWorks).
2. Submits a subcommunity **join-request**. When the OAuth user owns both
   collections, the request is **auto-accepted** and the link is created
   immediately.

See
[Collection hierarchy and subcollection requests](../admin_guide/collection_hierarchy.md)
for the full operator documentation on collection hierarchy.

#### Command-Line Arguments

| Argument                 | Description                                                                                                                                                    |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--api-key KEY`          | API key (or `KCWORKS_IMPORT_API_KEY`, or interactive prompt).                                                                                                  |
| `--manifest PATH`        | Path to the JSON/YAML manifest (or `KCWORKS_IMPORT_MANIFEST_PATH`, or interactive prompt).                                                                     |
| `--assign-parents`       | Create parent/child links for entries that list `parent_slug`.                                                                                                 |
| `--testing`              | Use a local testing instance (`https://localhost`).                                                                                                            |
| `--notify-record-owners` | Default notify flag for entries that do not set `notify_record_owners`.                                                                                        |
| `--id-scheme SCHEME`     | Default import dedupe scheme (default: `import-recid`); overridable per entry.                                                                                 |
| `--alternate-id-scheme`  | Default secondary dedupe scheme; overridable per entry.                                                                                                        |
| `--no-updates`           | Default block on metadata updates for existing matches; overridable per entry. Default: allow updates (see {ref}`api:import-existing-record-files` for files). |
| `--no-publish`           | Default draft-only import; overridable per entry with `publish`. Default: submit each draft to the collection.                                                 |
| `--review-required`      | Default leave community review unaccepted; overridable per entry. Default: accept only if the uploader has `include_directly`. Ignored when publish is false. |

#### Usage Example

```bash
kcworks-multi-collection-importer \
  --api-key "your-api-key" \
  --manifest "import_manifest.yaml" \
  --assign-parents
```

### A successful import response

```
HTTP/1.1 201 Created
Content-Type: application/json
```

This response will include a JSON object with the following fields:

- `status`: The status of the import request, which will be "success" if the
  import request was successful.
- `message`: A message describing the import request. (In a successful import,
  this will be "All records were successfully imported".)
- `errors`: An array of JSON objects, one for each record that failed to be
  created. (In a successful import, this array will be empty.)
- `imported_records`: An array of JSON objects, one for each record that was
  successfully imported (created or updated) in the operation.

Each object in the `imported_records` array will have the following fields:

| key             | type      | description                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| --------------- | --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `item_index`    | `integer` | The index of the record in the import request. (Starting with 0 for the first record.)                                                                                                                                                                                                                                                                                                                                                             |
| `record_id`     | `string`  | The internal KCWorks ID of the new work.                                                                                                                                                                                                                                                                                                                                                                                                           |
| `source_id`     | `string`  | The external identifier for the work that was provided in the import request using the `import-recid` scheme.                                                                                                                                                                                                                                                                                                                                      |
| `record_url`    | `string`  | The URL of the new work. This is the URL of the work's landing page on KCWorks. Other URLs for the work, including the endpoints for API operations, are available in the `links` property of the record's `metadata` object.                                                                                                                                                                                                                      |
| `files`         | `object`  | An object whose keys are the filenames for the files that were successfully uploaded and whose values are 2 member arrays. The first member is a string representing the status of the file upload operation. The second member is an array of string error messages if any errors occurred during the upload. Further details about the files, including their size and checksum, are available in the `files` property of the `metadata` object. |
| `collection_id` | `string`  | The ID of the collection to which the work was published, if any. This is provided for convenience. Details about the collection are available in the `parent.communities` property of the `metadata` object.                                                                                                                                                                                                                                      |
| `errors`        | `array`   | A list of objects, each of which describes an error that occurred during the import process. These might include validation errors for certain fields in the provided metadata that did not prevent creation of the work.                                                                                                                                                                                                                          |
| `metadata`      | `object`  | The metadata for the created work, in JSON format, following the KCWorks implementation of the InvenioRDM metadata schema described {ref}`here <metadata:metadata-schema-vocabularies-and-identifiers>`. The returned metadata will include internal KCWorks system fields such as `created`, `updated`, `revision_id`, `id`, etc. It is identical to the metadata that would be returned by a GET request to the records API endpoint on KCWorks. |

The response object will be shaped like this:

```json
{
  "status": "success",
  "message": "All records were successfully imported.",
  "errors": [],
  "imported_records": [
    {
      "item_index": 0,
      "record_id": "1234567890",
      "record_url": "https://works.hcommons.org/records/1234567890",
      "files": {
        "file1.pdf": ["success", []],
        "file2.pdf": ["success", []]
      },
      "collection_id": "1234567890",
      "errors": [],
      "metadata": {
        /* ... */
      }
    },
    {
      "item_index": 1,
      "record_id": "1234567891",
      "record_url": "https://works.hcommons.org/records/1234567891",
      "files": {
        "file1.pdf": ["success", []],
        "file2.pdf": ["success", []]
      },
      "collection_id": "1234567890",
      "errors": [],
      "metadata": {
        /* ... */
      }
    }
  ]
}
```

### An unsuccessful import response

#### The token does not have the necessary permissions

```
HTTP/1.1 403 Forbidden
Content-Type: application/json
```

This response will include a JSON object with the following fields:

```json
{
  "status": "error",
  "message": "The user does not have the necessary permissions."
}
```

#### The request metadata is malformed or invalid

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json
```

This response is returned when some of the provided metadata for all of the
works to be imported is malformed or invalid. This indicates that _none of the
works has been created_ and a new request must be made with corrected metadata.
This response will only be received if either a. the `strict_validation` request
parameter was set to "true" and all of the supplied metadata objects raise
validation errors, or b. the `strict_validation` parameter is set to "false",
but the validation errors affected fields that are required for the works to be
created. c. the `all_or_none` request parameter is set to "true" and some of the
supplied metadata objects raise validation errors.

When `all_or_none` is `"true"` and a later item fails after earlier items
already succeeded, the importer tries to undo those earlier successes before
returning this error response. As warned above, that is **not** a full
transactional rollback: successful edits to pre-existing records may remain.
Only new creations and still-open edit drafts this import opened are deleted;
drafts that already existed, and updates already re-published onto a
pre-existing work, are left as-is.

The response will include a JSON object with the same shape as the successful
response, but with the following differences:

- The `status` field will be "error".
- The `imported_records` field will be an empty array.
- The `errors` field will be an array of objects, each of which describes a work
  that failed to be created. In each object the `record_id` and `record_url`
  fields will be `null`, since the work was not created. The `errors` field will
  be an array of objects, each of which describes an error that occurred during
  the attempt to create the work. The `metadata` field will still contain the
  metadata that was provided in the request for reference.

```json
{
    "status": "error",
    "message": (
        "No records were successfully imported. Please check the list of failed records "
        "in the 'errors' field for more information. Each failed item should have its own "
        "list of specific errors."
    ),
    "errors": [
        {
            "item_index": 0,
            "record_id": null,
            "record_url": null,
            "errors": [
                {
                    "field": "title",
                    "message": "Required field missing."
                }
            ],
            "files": {},
            "collection_id": "1234567890",
            "metadata": {
                /* ... */
            }
        },
        {
            "item_index": 1,
            "record_id": null,
            "record_url": null,
            "errors": [
                {
                    "field": "metadata.creators.0.occupation",
                    "message": "Unknown field."
                },
                {
                    "field": "metadata.publication_date",
                    "message": "Date is not in Extended Date Time Format (EDTF)."
                }
            ],
            "files": {},
            "collection_id": "1234567890",
            "metadata": {
                /* ... */
            }
        }
    ],
    "imported_records": []
}
```

### A partially successful import response

If only some of the works to be imported are malformed or invalid, and the
`all_or_none` request parameter is set to "false", the response will be
`207 Multi-Status`. In this case the response will be shaped much like the
successful and unsuccessful responses described above, but there will be items
in _both_ the `imported_records` and `errors` arrays. The items in the
`imported_records` array will be works that were successfully created (or
successfully updated, when the import matched an existing work), and the items
in the `errors` array will be works that failed. With `all_or_none` false there
is no rollback of the successes.

The response will be shaped like this:

```json
{
    "status": "multi_status",
    "message": (
        "Some records were successfully imported, but some failed. Please check the "
        "list of failed records in the 'errors' field for more information. Each failed "
        "item should have its own list of specific errors."
    ),
    "errors": [
        {
            "item_index": 0,
            "record_id": null,
            "source_id": "xxx1234567890",
            "record_url": null,
            "errors": [
                {
                    "field": "title",
                    "message": "Required field missing."
                }
            ],
            "files": {},
            "collection_id": "1234567890",
            "metadata": {
                /* ... */
            }
        },
    ],
    "imported_records": [
        {
            "item_index": 1,
            "record_id": "1234567891",
            "source_id": "xxx1234567891",
            "record_url": "https://works.hcommons.org/records/1234567891",
            "files": {
                "file1.pdf": ["success", []],
                "file2.pdf": ["success", []]
            },
            "collection_id": "1234567890",
            "errors": [],
            "metadata": {
                /* ... */
            }
        }
    ]
}
```

#### The request file upload failed

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json
```

If the file content is uploaded but for some reason is considered corrupted or
invalid, a `400 Bad Request` response will be returned. This response will
include a JSON object with the following fields:

```json
{
    "status": "error",
    "message": (
        "No records were successfully imported. Please check the list of failed records "
        "in the 'errors' field for more information. Each failed item should have its own "
        "list of specific errors."
    ),
    "errors": [
        {
            "item_index": 0,
            "record_id": null,
            "source_id": "xxx1234567890",
            "record_url": null,
            "errors": [
                {
                    "validation_error": {
                        "metadata": {"title": ["Missing data for required field."]}
                    }
                }
            ],
            "files": {
                "file1.pdf": ["uploaded", []]
            },
            "collection_id": "1234567890",
            "metadata": {
                /* ... */
            }
        },
        {
            "item_index": 1,
            "record_id": null,
            "source_id": "xxx1234567891",
            "record_url": null,
            "errors": [
                {
                    "validation_error": {
                        "metadata": {"creators" {"occupation": ["Unknown field."]}}
                    }
                },
                {
                    "validation_error": {
                        "metadata": {"publication_date": ["Date is not in Extended Date Time Format (EDTF)."]}
                    }
                },
                {
                    "file upload failures": {
                        "sample.pdf": [
                            "failed",
                            ["File sample.pdf not found in list of files."],
                        ]
                    },
                },
            ],
            "files": {
                "sample.pdf": ["failed", ["File sample.pdf not found in list of files."]],
            },
            "collection_id": "1234567890",
            "metadata": {
                /* ... */
            }
        }
    ],
    "imported_records": []
}
```

If an upload simply fails to complete and times out, the client will instead
receive a `504 Gateway Timeout` response.

### What happens to an import request that fails?

If all steps of an import request do not complete successfully, the work will
not be created. The files that were successfully uploaded will be deleted, and
any draft record created as part of the import request will be deleted. The
client may attempt the import request again.

### Making duplicate import requests

Note that it is possible to make duplicate import requests _unless_ the work to
be imported includes a pre-existing DOI identifier or some other unique
identifier that has already been registered in KCWorks. In this case, the import
request will be rejected with a `409 Conflict` response code and a `Location`
header pointing to the existing work.

In the absence of such a unique identifier, however, KCWorks will not try to
detect duplicate works based on the metadata, file name, or file content. If the
same work is imported multiple times without a pre-existing unique identifier,
it will be created multiple times in KCWorks and each version will be assigned a
newly minted DOI.

## Group Collections API

```
https://works.hcommons.org/api/group_collections
```

The `group_collections` REST API endpoint allows a client to create, read,
associate, transfer, or delete a collection in KCWorks owned and administered by
a Knowledge Commons group. Requests require an OAuth token with
`group-collections:read` (GET) or `group-collections:write` (POST / PATCH /
DELETE). A token owned by the `svc-group-collections` service account may be
used for any of these tasks. (See {doc}`service_accounts_and_scopes`.) Otherwise
methods that change collection data may only be used by an admin user or by a
user who is both (a) an admin of the associated KC Group, and (b) an owner of
any pre-existing KCWorks collections being modified.

This endpoint is not configured to receive all of the metadata about associated
KC Groups directly. Rather, the `group_collections` endpoint obtains the full
required metadata via an API callback to the Commons instance.

```{note}
KCWorks uses the term "collection" in place of the default term "community" employed in other InvenioRDM installations. This is partly to accommodate exactly the integration with Knowledge Commons groups that is discussed here.
```

### Group collection ownership and membership

Invenio communities are owned by users or account roles, not by a Commons group
as such. When a group collection is **created**, KCWorks:

1. Adds the site `administration` role as a community **owner** (group-type
   member), so site admins can manage the collection without tying ownership to
   a single person’s account.
2. Creates Invenio account roles for the Commons group’s configured remote roles
   (`{commons_instance}---{commons_group_id}|{label}`) and adds them as
   community members at the permission levels from
   `REMOTE_USER_DATA_API_ENDPOINTS[…].groups.group_roles` (for example `owner`,
   `manager`, `curator`, `reader`).

**Associate** and **transfer** attach (or swap) those Commons group roles and
`kcr:commons_*` fields the same way; they do not invent a separate
`group-collections-owner` user. Individual people who hold the Commons group
admin role locally satisfy the non-admin permission path for associate/transfer
when they are also community owners.

### Endpoint configuration

The configuration variable `GROUP_COLLECTIONS_METADATA_ENDPOINTS` must be
provided in the `invenio.cfg` file in order to use this endpoint. This variable
should hold a dictionary whose keys are Commons instance names. The value for
each key is a dictionary containing the following keys:

| key                  | value type       | required | value                                                                                                                                                                                                            |
| -------------------- | ---------------- | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `url`                | str              | Y        | The url on the Commons instance where a GET request can retrieve the metadata for a group. The url should include the placeholder `{id}` where the Commons instance id for the requested group should be placed. |
| `token_name`         | str (upper case) | Y        | The name of the environment variable that will hold the authentication token for requests to the Commons instance url for retrieving group metadata.                                                             |
| `placeholder_avatar` | str              | N        | The filename or last url component that identifies a placeholder avatar in the avatar image url supplied for the Commons group avatar.                                                                           |

A typical configuration might look like the following:

```python
GROUP_COLLECTIONS_METADATA_ENDPOINTS = {
    "knowledgeCommons": {
            "url": "https://hcommons-dev.org/wp-json/commons/v1/groups/{id}",
            "token_name": "COMMONS_PROFILES_API_TOKEN",
            "placeholder_avatar": "mystery-group.png",
    },
}
```

### Retrieving Group Collection Metadata (GET)

A GET request to this endpoint will retrieve metadata on Invenio collections
that are owned by a Commons group. A request to the bare endpoint without a
group ID or collection slug will return a list of all collections owned by all
Commons groups. (Commons Works collections not linked to a Commons group will
not be included. If you wish to query all groups, please use the `communities`
API endpoint.)

#### Query parameters

Four optional query parameters can be used to filter the results:

| Parameter name     | Description                                                                                                                                                        |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `commons_instance` | the name of the Commons instance to which the group belongs. Defaults to `knowledgeCommons` when omitted. Filters to collections owned by groups in that instance. |
| `commons_group_id` | the ID of the Commons group. If this parameter is provided, the response will only include collections owned by that group.                                        |
| `collection`       | the slug of the collection. If this parameter is provided, the response will include only metadata for that collection.                                            |
| `page`             | the page number of the results                                                                                                                                     |
| `size`             | the number of results to include on each page                                                                                                                      |
| `sort`             | the kind of sorting applied to the returned results                                                                                                                |

#### Sorting

The `sort` parameter can be set to one of the following sort types:

| Field name   | Description                              |
| ------------ | ---------------------------------------- |
| newest       | Descending order based on `created` date |
| oldest       | Ascending order based on `created` date  |
| updated-desc | Descending order based on `updated` date |
| updated-asc  | Ascending order based on `updated` date  |

By default the results are sorted by `updated-desc`

#### Pagination

Long result sets will be paginated. The response will include urls for the
`first`, `last`, `previous`, and `next` pages of results in the `link` property
of the response body. A url for the current page of results will also be
included in the list as a `self` link. By default the page size is 25, but this
can be changed by providing a value for the `size` query parameter.

#### Requesting all collections

##### Request

```http
GET https://works.hcommons.org/api/group_collections HTTP/1.1
```

##### Successful Response Status Code

`200 OK`

##### Successful response body

```json
{
    "aggregations": {
        "type": {
            "buckets": [
                {
                    "doc_count": 50,
                    "is_selected": false,
                    "key": "event",
                    "label": "Event",
                },
                {
                    "doc_count": 50,
                    "is_selected": false,
                    "key": "organization",
                    "label": "Organization",
                },
            ],
            "label": "Type",
        },
        "visibility": {
            "buckets": [
                {
                    "doc_count": 100,
                    "is_selected": false,
                    "key": "public",
                    "label": "Public",
                }
            ],
            "label": "Visibility",
        },
    },
    "hits": {
        "hits": [
            {
                "id": "5402d72b-b144-4891-aa8e-1038515d68f7",
                "access": {
                    "member_policy": "open",
                    "record_submission_policy": "open",
                    "review_policy": "closed",
                    "visibility": "public",
                },
                "children": {"allow": false},
                "created": "2024-01-01T00:00:00Z",
                "updated": "2024-01-01T00:00:00Z",
                "links": {
                    "self": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7",
                    "self_html": "https://works.hcommons.org/communities/panda-group-collection",
                    "settings_html": "https://works.hcommons.org/communities/panda-group-collection/settings",
                    "logo": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/logo",
                    "rename": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/rename",
                    "members": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/members",
                    "public_members": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/members/public",
                    "invitations": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/invitations",
                    "requests": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/requests",
                    "records": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/records",
                    "featured": "https://works.hcommons.org/api/"
                                "communities/"
                                "5402d72b-b144-4891-aa8e-1038515d68f7/"
                                "featured",
                },
                "revision_id": 1,
                "slug": "panda-group-collection",
                "metadata": {
                    "title": "The Panda Group Collection",
                    "curation_policy": "Curation policy",
                    "page": "Information for the panda group collection",
                    "description": "This is a collection about pandas.",
                    "website": "https://works.hcommons.org/pandas",
                    "organizations": [
                        {
                            "name": "Panda Research Institute",
                        }
                    ],
                    "size": 100,
                },
                "deletion_status": {
                    "is_deleted": false,
                    "status": "P",
                },
                "custom_fields": {
                    "kcr:commons_instance": "knowledgeCommons",
                    "kcr:commons_group_description": "This is a group for panda research.",
                    "kcr:commons_group_id": "12345",
                    "kcr:commons_group_name": "Panda Research Group",
                    "kcr:commons_group_visibility": "public",
                },
                "access": {
                    "visibility": "public",
                    "member_policy": "closed",
                    "record_submission_policy": "open",
                    "review_policy": "open",
                }
            },
            /* ... */
        ],
        "total": 100,
    },
    "links": {
        "self": "https://works.hcommons.org/api/group_collections",
        "first": "https://works.hcommons.org/api/group_collections?page=1",
        "last": "https://works.hcommons.org/api/group_collections?page=10",
        "prev": "https://works.hcommons.org/api/group_collections?page=1",
        "next": "https://works.hcommons.org/api/group_collections?page=2",
    }
    "sortBy": "newest",
    "order": "ascending",
}
```

##### Successful Response Headers

| Header name  | Header value       |
| ------------ | ------------------ |
| Content-Type | `application/json` |

#### Requesting collections for a Commons instance

##### Request

```http
GET https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&sort=updated-asc HTTP/1.1
```

##### Successful response status code

`200 OK`

##### Successful Response Body:

```json
{
    "aggregations": {
        "type": {
            "buckets": [
                {
                    "doc_count": 45,
                    "is_selected": false,
                    "key": "event",
                    "label": "Event",
                },
                {
                    "doc_count": 45,
                    "is_selected": false,
                    "key": "organization",
                    "label": "Organization",
                },
            ],
            "label": "Type",
        },
        "visibility": {
            "buckets": [
                {
                    "doc_count": 90,
                    "is_selected": false,
                    "key": "public",
                    "label": "Public",
                }
            ],
            "label": "Visibility",
        },
    },
    "hits": {
        "hits": [
            {
                "id": "5402d72b-b144-4891-aa8e-1038515d68f7",
                "access": {
                    "member_policy": "open",
                    "record_submission_policy": "open",
                    "review_policy": "closed",
                    "visibility": "public",
                },
                "children": {"allow": false},
                "created": "2024-01-01T00:00:00Z",
                "updated": "2024-01-01T00:00:00Z",
                "links": {
                    "self": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7",
                    "self_html": "https://works.hcommons.org/communities/panda-group-collection",
                    "settings_html": "https://works.hcommons.org/communities/panda-group-collection/settings",
                    "logo": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/logo",
                    "rename": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/rename",
                    "members": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/members",
                    "public_members": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/members/public",
                    "invitations": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/invitations",
                    "requests": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/requests",
                    "records": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/records",
                    "featured": "https://works.hcommons.org/api/"
                                "communities/"
                                "5402d72b-b144-4891-aa8e-1038515d68f7/"
                                "featured",
                },
                "revision_id": 1,
                "slug": "panda-group-collection",
                "metadata": {
                    "title": "The Panda Group Collection",
                    "curation_policy": "Curation policy",
                    "page": "Information for the panda group collection",
                    "description": "This is a collection about pandas.",
                    "website": "https://works.hcommons.org/pandas",
                    "organizations": [
                        {
                            "name": "Panda Research Institute",
                        }
                    ],
                    "size": 100,
                },
                "deletion_status": {
                    "is_deleted": false,
                    "status": "P",
                },
                "custom_fields": {
                    "kcr:commons_instance": "knowledgeCommons",
                    "kcr:commons_group_description": "This is a group for panda research.",
                    "kcr:commons_group_id": "12345",
                    "kcr:commons_group_name": "Panda Research Group",
                    "kcr:commons_group_visibility": "public",
                },
                "access": {
                    "visibility": "public",
                    "member_policy": "closed",
                    "record_submission_policy": "open",
                    "review_policy": "open",
                }
            },
            /* ... */
        ],
        "total": 90,
    },
    "links": {
        "self": "https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons",
        "first": "https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&page=1",
        "last": "https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&page=9",
        "prev": "https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&page=1",
        "next": "https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&page=2",
    }
    "sortBy": "updated-asc",
}
```

##### Successful response headers

| Header name  | Header value                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Content-Type | `application/json`                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Link         | `<https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&page=1>; rel="first", <https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&page=9>; rel="last", <https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&page=1>; rel="prev", <https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&page=2>; rel="next"` |

#### Requesting collections for a specific group

Note that if you specify a `commons_group_id` value, you must _also_ provide a
`commons_instance` value. This is to avoid confusion if different Commons
instances use the same internal id for groups.

##### Request

```http
GET https://works.hcommons.org/api/group_collections?commons_instance=knowledgeCommons&commons_group_id=12345 HTTP/1.1
```

##### Successful response status code

`200 OK`

##### Successful Response Body:

```json
{
    "aggregations": {
        "type": {
            "buckets": [
                {
                    "doc_count": 2,
                    "is_selected": false,
                    "key": "event",
                    "label": "Event",
                },
                {
                    "doc_count": 2,
                    "is_selected": false,
                    "key": "organization",
                    "label": "Organization",
                },
            ],
            "label": "Type",
        },
        "visibility": {
            "buckets": [
                {
                    "doc_count": 4,
                    "is_selected": false,
                    "key": "public",
                    "label": "Public",
                }
            ],
            "label": "Visibility",
        },
    },
    "hits": {
        "hits": [
            {
                "id": "5402d72b-b144-4891-aa8e-1038515d68f7",
                "access": {
                    "member_policy": "open",
                    "record_submission_policy": "open",
                    "review_policy": "closed",
                    "visibility": "public",
                },
                "children": {"allow": false},
                "created": "2024-01-01T00:00:00Z",
                "updated": "2024-01-01T00:00:00Z",
                "links": {
                    "self": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7",
                    "self_html": "https://works.hcommons.org/communities/panda-group-collection",
                    "settings_html": "https://works.hcommons.org/communities/panda-group-collection/settings",
                    "logo": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/logo",
                    "rename": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/rename",
                    "members": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/members",
                    "public_members": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/members/public",
                    "invitations": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/invitations",
                    "requests": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/requests",
                    "records": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/records",
                    "featured": "https://works.hcommons.org/api/"
                                "communities/"
                                "5402d72b-b144-4891-aa8e-1038515d68f7/"
                                "featured",
                },
                "revision_id": 1,
                "slug": "panda-group-collection",
                "metadata": {
                    "title": "The Panda Group Collection",
                    "curation_policy": "Curation policy",
                    "page": "Information for the panda group collection",
                    "description": "This is a collection about pandas.",
                    "website": "https://works.hcommons.org/pandas",
                    "organizations": [
                        {
                            "name": "Panda Research Institute",
                        }
                    ],
                    "size": 2,
                },
                "deletion_status": {
                    "is_deleted": false,
                    "status": "P",
                },
                "custom_fields": {
                    "kcr:commons_instance": "knowledgeCommons",
                    "kcr:commons_group_description": "This is a group for panda research.",
                    "kcr:commons_group_id": "12345",
                    "kcr:commons_group_name": "Panda Research Group",
                    "kcr:commons_group_visibility": "public",
                },
                "access": {
                    "visibility": "public",
                    "member_policy": "closed",
                    "record_submission_policy": "open",
                    "review_policy": "open",
                }
            },
            /* ... */
        ],
        "total": 4,
    },
    "links": {
        "self": "https://works.hcommons.org/api/group_collections",
        "first": "https://works.hcommons.org/api/group_collections?page=1",
        "last": "https://works.hcommons.org/api/group_collections?page=1",
        "prev": "https://works.hcommons.org/api/group_collections?page=1",
        "next": "https://works.hcommons.org/api/group_collections?page=1",
    }
    "sortBy": "newest",
}
```

##### Successful response headers

| Header name  | Header value       |
| ------------ | ------------------ |
| Content-Type | `application/json` |

#### Requesting a specific collection

While other kinds of requests require query parameters, a request for metadata
on a specific Commons Works collection can be made by simply adding the
community's slug to the end of the url path. Once again, this will only succeed
for collections that are linked to a Commons instance group. Collections that
exist independently on Knowledge Commons Works will not be found at the
`group_collections` endpoint and should be requested at the `communities`
endpoint instead.

##### Request

```http
GET https://works.hcommons.org/api/group_collections/my-collection-slug HTTP/1.1
```

##### Successful Response Status Code

`200 OK`

##### Successful Response Body:

```json
{
    "id": "5402d72b-b144-4891-aa8e-1038515d68f7",
    "created": "2024-01-01T00:00:00Z",
    "updated": "2024-01-01T00:00:00Z",
    "links": {
        "self": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7",
        "self_html": "https://works.hcommons.org/communities/panda-group-collection",
        "settings_html": "https://works.hcommons.org/communities/panda-group-collection/settings",
        "logo": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/logo",
        "rename": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/rename",
        "members": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/members",
        "public_members": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/members/public",
        "invitations": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/invitations",
        "requests": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/requests",
        "records": "https://works.hcommons.org/api/communities/5402d72b-b144-4891-aa8e-1038515d68f7/records",
        "featured": "https://works.hcommons.org/api/"
                    "communities/"
                    "5402d72b-b144-4891-aa8e-1038515d68f7/"
                    "featured",
    },
    "revision_id": 1,
    "slug": "panda-group-collection",
    "metadata": {
        "title": "The Panda Group Collection",
        "curation_policy": "Curation policy",
        "page": "Information for the panda group collection",
        "description": "This is a collection about pandas.",
        "website": "https://works.hcommons.org/pandas",
        "organizations": [
            {
                "name": "Panda Research Institute",
            }
        ],
        "size": 100,
    },
    "deletion_status": {
        "is_deleted": false,
        "status": "P",
    },
    "custom_fields": {
        "kcr:commons_instance": "knowledgeCommons",
        "kcr:commons_group_description": "This is a group for pandas research.",
        "kcr:commons_group_id": "12345",
        "kcr:commons_group_name": "Panda Research Group",
        "kcr:commons_group_visibility": "public",
    },
    "access": {
        "visibility": "public",
        "member_policy": "closed",
        "record_submission_policy": "open",
        "review_policy": "open",
    }
}
```

### Creating a Collection for a Group (POST)

A POST request to this endpoint creates a new collection in Invenio owned by the
specified Commons group. If the collection is successfully created, the response
status code will be 201 Created, and the response body will be a JSON object
containing the URL slug for the newly created collection.

The POST request will trigger a callback to the Commons instance to get the
metadata for the specified group, using the configuration dictionary declared in
the `GROUP_COLLECTIONS_METADATA_ENDPOINTS` config variable, under the key
matching the Commons instance's SAML IDP provider name (declared in the
`SSO_SAML_IDPS` config variable). This callback request will be sent to the
"url" specified in the configuration dictionary (e.g.,
`GROUP_COLLECTIONS_METADATA_ENDPOINTS["knowledgeCommons"]["url"]`). This request
will be authenticated using the environment variable whose name matches the
`token_name` from the same configuration dictionary. The metadata from this
callback request will then be used to populate the collection metadata in
Invenio.

If the metadata returned from the Commons instance includes a url for an avatar,
that avatar will be downloaded and stored in the Invenio instance's file
storage. Since we do not want to use a placeholder avatar for the group, the
instance's configuration can include a `placeholder_avatar` key. If the file
name or last segment of the supplied avatar url matches this
`placeholder_avatar` value, it will be ignored.

#### Permissions and access in newly created collections

By default, the newly created collection will have the following access
settings:

- Visibility: "public"
- Member visibility: "public"
- Member policy: "closed"
- Record policy: "closed"
- Review policy: "closed"

They will appear in search results and be visible to non-members of the
collection. But users who are not group members will not be able to request
membership, and all submissions to the group will be held for review by the
collection curators.

The collection's administrators can change these settings in the collection's
settings page.

#### Handling group name changes

Note that when a collection is created for a group, the collection's slug will
be generated from the group's name. If the group's name is changed in the
Commons instance, the collection's slug will not be automatically updated. This
is to avoid breaking links to the collection. If the group's name is changed,
the collection's slug will remain the same, but the collection's metadata will
be updated to reflect the new group name.

#### Handling collection name collisions

It is possible for two groups on Commons instances to share the same human
readable name, even though their ids are different. Knowledge Commons Works
_will_ allow multiple collections to share identical human readable names, but
group url _slugs_ must be unique across all KC Works collections. So where group
names collide, only the first of the identically-named collections will have its
slug generated normally. Susequent collections with the same name will have a
numerical disambiguator appended to the end of their slugs. So if we have three
groups named "Panda Studies," the first collection created for one of the groups
will have the slug `panda-studies`. The other collections created by these
groups will be assigned the slugs `panda-studies-1` and `panda-studies-2`, in
order of their creation in Knowledge Commons Works.

#### Handling deleted group collections

If a group collection is deleted, its slug will be reserved in the Invenio PID
store and cannot be re-used for a new collection. If a new collection is created
for the same group, the slug will have a numerical disambiguator appended to the
end, exactly as in cases of group name collision. E.g., if the group
`panda-studies` were deleted earlier, a request to create a new collection for
the "Panda Studies" group would be assigned the URL slug `panda-studies-1`. This
is to avoid breaking links to the deleted collection.

In future it may be possible to restore deleted collections, but this is not
currently implemented.

<!-- TODO: Implement collection restoration -->

#### Request

```http
POST https://works.hcommons.org/api/group_collections HTTP/1.1
```

Required request headers:

| Header name   | Header value       |
| ------------- | ------------------ |
| Content-Type  | `application/json` |
| Authorization | `Bearer <token>`   |

#### Request body

The request body must be a JSON object with the following fields:

| Field name              | Required | Description                                                                                                                                            |
| ----------------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `commons_instance`      | N        | The name of the Commons instance to which the group belongs. Must match a key in `GROUP_COLLECTIONS_METADATA_ENDPOINTS`. [default: `knowledgeCommons`] |
| `commons_group_id`      | Y        | The ID of the Commons group that will own the collection.                                                                                              |
| `collection_visibility` | N        | The visibility setting for the collection to be created. Must be either "public" or "restricted". [default: "restricted"]                              |

The resulting request body will be shaped like this:

```json
{
  "commons_instance": "knowledgeCommons",
  "commons_group_id": "12345",
  "collection_visibility": "public"
}
```

#### Successful response status code

`201 Created`

#### Successful response body

```json
{
  "commons_group_id": "12345",
  "collection_slug": "new-collection-slug"
}
```

#### Unsuccessful response codes

- 400 Bad Request: The request body is missing required fields or contains
  invalid data.
- 404 Not Found: The specified group could not be found by the callback to the
  Commons instance.
- 403 Forbidden: The request is not authorized to modify the collection.
- 409 Conflict: A collection already exists in Knowledge Commons Works linked to
  the specified group.

### Associating an Existing Collection (PATCH …/associate)

Associates an existing KCWorks collection (community) that is **not** yet linked
to a Commons group. The path `<slug>` is the collection being linked. This does
not create a new community; it writes `kcr:commons_*` custom fields and adds
group roles as members. Collection title, description, and website are left
unchanged.

Other modifications to Commons group metadata should be handled by signalling
the Commons group metadata update webhook. Modifications to internal metadata or
settings for the Invenio collection should be made via the `communities` API or
the collection settings UI.

Authorization (in addition to the `group-collections:write` OAuth scope):

- the `group-collections-write` capability role (assigned by KCWorks admins), or
- Administration / system process, or
- community ownership **and** the KC group admin role for the target group
  (`{commons_instance}---{commons_group_id}|administrator`)

For operator steps, see {doc}`../admin_guide/group_collections`.

#### Request

```http
PATCH https://works.hcommons.org/api/group_collections/my-collection-slug/associate HTTP/1.1
```

Required request headers:

| Header name   | Header value       |
| ------------- | ------------------ |
| Content-Type  | `application/json` |
| Authorization | `Bearer <token>`   |

#### Request body

```json
{
  "commons_instance": "knowledgeCommons",
  "commons_group_id": "12345",
  "collection_visibility": "public"
}
```

`commons_instance` defaults to `knowledgeCommons` when omitted.
`collection_visibility` is optional.

#### Successful response status code

`200 OK`

#### Successful response body

```json
{
  "commons_group_id": "12345",
  "collection": "my-collection-slug",
  "collection_id": "…"
}
```

#### Unsuccessful response codes

- 400 Bad Request: Required fields missing.
- 403 Forbidden: Caller lacks the write capability, administration, or ownership
  plus KC group admin role.
- 404 Not Found: Collection or Commons group not found.
- 409 Conflict: Collection already linked to another group (use transfer), or
  the target group already owns a different active collection.

### Transferring Group Ownership (PATCH …/transfer)

Moves an **already linked** collection from one Commons group to another. The
path `<slug>` is the collection being transferred. Old group role memberships
are removed via disown (individuals are re-added as individual members); new
group roles are attached. Individual memberships granted through the Invenio UI
are left unchanged.

Authorization (in addition to the `group-collections:write` OAuth scope):

- the `group-collections-write` capability role, or
- Administration / system process, or
- community ownership **and** the KC group admin role for **both** old and new
  groups

For operator steps, see {doc}`../admin_guide/group_collections`.

#### Request

```http
PATCH https://works.hcommons.org/api/group_collections/my-collection-slug/transfer HTTP/1.1
```

Required request headers:

| Header name   | Header value       |
| ------------- | ------------------ |
| Content-Type  | `application/json` |
| Authorization | `Bearer <token>`   |

#### Request body

```json
{
  "commons_instance": "knowledgeCommons",
  "commons_group_id": "67890",
  "old_commons_instance": "knowledgeCommons",
  "old_commons_group_id": "12345",
  "collection_visibility": "public"
}
```

`commons_instance` defaults to `knowledgeCommons` when omitted. `old_*` must
match the collection’s current link. `collection_visibility` is optional.

#### Successful response status code

`200 OK`

#### Successful response body

```json
{
  "commons_group_id": "67890",
  "old_commons_group_id": "12345",
  "collection": "my-collection-slug",
  "collection_id": "…"
}
```

#### Unsuccessful response codes

- 400 Bad Request: Required fields missing, collection is unlinked (use
  associate), or `old_*` does not match the current link.
- 403 Forbidden: Caller lacks the write capability, administration, or ownership
  plus KC admin on both groups.
- 404 Not Found: Collection or target Commons group not found.
- 409 Conflict: Target group already owns a different active collection.

`PATCH /group_collections/<slug>` (without `/associate` or `/transfer`) returns
`501` and directs clients to the paths above.

### Deleting a Group's Collection (DELETE)

A DELETE request to this endpoint soft-deletes a collection in Invenio owned by
the specified Commons group. The request must include:

- the collection slug as the url path parameter
- the Commons identifier of the group which owns the collection, in the
  `commons_group_id` query parameter

The `commons_instance` query parameter is optional and defaults to
`knowledgeCommons`. If the slug or `commons_group_id` is missing the request
will fail with a `400 Bad Request` error.

If the collection is successfully deleted, the response status code will be 204
No Content.

```{note}
Once a group collection has been deleted, its former URL slug is still registered in Invenio's PID store and reserved for the (now deleted) collection. Subsequent requests to create a collection for the same group cannot re-use the same URL slug. Instead the new slug will have a numerical disambiguator added to the end, exactly as in cases of group name collision. E.g., if the group `panda-studies` were deleted earlier, a request to create a new collection for the "Panda Studies" group would be assigned the URL slug `panda-studies-1`.
```

```{note}
Group collections are soft deleted and can in principle be restored within a short period after the delete signal has been sent. Eventually, though, the soft deleted collection records will be
automatically purged entirely from the database. There is also no API mechanism for restoring them. So delete operations should be regarded as permanent and irrevocable.
```

#### Request

```http
DELETE https://works.hcommons.org/api/group_collections/my-collection-slug?commons_instance=knowledgeCommons&commons_group_id=12345 HTTP/1.1
```

Required request headers:

| Header name   | Header value       |
| ------------- | ------------------ |
| Content-Type  | `application/json` |
| Authorization | `Bearer <token>`   |

#### Successful response status code

`204 No Content`

#### Unsuccessful response codes

- 400 Bad Request: The request did not include the required parameters or the
  parameters are not well formed.
- 403 Forbidden: The requesting agent is not authorized to delete the
  collection. The collection may not belong to the Commons instance making the
  request, or it may not belong to the specified Commons group.
- 404 Not Found: The collection does not exist.
- 422 UnprocessableEntity: The deletion could not be performed because the

## User and Group Data Updates (Internal Only)

**Preferred endpoint:**

```
https://works.hcommons.org/api/webhooks/users/update
```

**Deprecated (still operational):** `/api/webhooks/user_data_update`

```{warning}
This API endpoint is intended for internal use only. It is not intended to be used by clients outside of the Knowledge Commons system.
```

```{note}
This API was implemented with a distributed network of independent Commons instances in mind. Currently, only the Knowledge Commons instance exists and is supported as a SAML IDP by KCWorks.
```

The endpoint `/api/webhooks/users/update` (and the deprecated
`/api/webhooks/user_data_update`) is provided for Knowledge Commons applications
and instances to signal that user or group metadata has been changed. These
endpoints do not receive the actual updated data. They only receive notices
_that_ the metadata for a user or group has changed. KCWorks will then query the
Commons instance's endpoint to retrieve current metadata for the user or group.

In addition to ordinary metadata-change notifications, this endpoint also
accepts `created` events for newly-registered Commons users so that KCWorks can
lazily provision a matching local user account on demand. There is no
corresponding `deleted` event for users -- see
[No `deleted` event for users](#no-deleted-event-for-users) below for the
rationale.

### User/Groups Metadata updates and SAML authentication

It is assumed that Commons instances have registered a SAML authentication IDP
with KCWorks. The Commons identifiers for users in metadata update signals must
be the **OAuth `sub`** values that the instance's SAML/OAuth IDP issues for
those users -- i.e. the same identifier KCWorks stores as `UserIdentity.id` when
the user logs in. They are **not** Commons usernames. This allows KCWorks to
reliably identify the correct KCWorks user account, even if the same identifier
happens to be used internally by multiple Commons instances. It also allows
KCWorks to store Commons instance user ids in one central place within KCWorks,
minimizing the chances of those links between a Commons instance user account
and a KCWorks user account becoming corrupted.

When KCWorks needs to address a status callback to the Commons-side
`/api/v1/members/{member_name}/works/status` endpoint, it resolves the KC member
name (Commons username) locally from the `sub` via `UserIdentity` ->
`User.user_profile["identifier_kc_username"]`. If no local member name can yet
be resolved (e.g. the very first attempt to provision a brand-new user failed
before the local row was created), the callback URL falls back to the literal
slug `unknown` and the request body still carries the raw `sub` so the Profiles
operator can correlate manually. See [Status callback](#status-callback) below.

### GET requests

A `GET` request to either endpoint can be used to check that the webhook
receiver is available and receiving messages. The response should have a `200`
status code and should carry the following JSON response body:

```json
{
  "message": "Webhook receiver is active",
  "status": 200
}
```

### POST requests

#### Payload objects

Update notices should be sent via a `POST` request to
`/api/webhooks/users/update` (or the deprecated
`/api/webhooks/user_data_update`) with a JSON payload object shaped like this:

```json
{
  "idp": "knowledgeCommons",
  "updates": {
    "users": [
      { "id": "auth0|abc123", "event": "updated" },
      { "id": "auth0|def456", "event": "created" }
    ],
    "groups": [{ "id": "1234", "event": "updated" }]
  }
}
```

Top level payload object properties:

| Property  | Type   | Description                                                                                                                                                                                                                                                                                    | Required |
| --------- | ------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| `idp`     | string | The name used by KCWorks to identify the identity provider the Commons instance has registered with KCWorks. This id should have been provided by the KCWorks administrators when the Commons instance's IDP connection was established. For Knowledge Commons the value is `knowledgeCommons` | Y        |
| `updates` | object | This object identifies the metadata updates that have taken place on the Commons instance. It allows updates of different kinds and for multiple entities to be signalled in a single request. Its properties are described below.                                                             | Y        |

`updates` object properties:

| Property | Type  | Description                                                                        | Required |
| -------- | ----- | ---------------------------------------------------------------------------------- | -------- |
| `users`  | array | An array of objects each representing one metadata change event for a single user. | N        |
| `groups` | array | An array of objects each representing one metadata change for a single group.      | N        |

```{note}
A valid payload *must* provide either a `users` array or a `groups` array with at least one member. Requests providing neither `users` nor `groups`, or providing only empty arrays, will result in an error response.
```

`users` and `groups` object properties:

| Property | Type   | Description                                                                                                                                                                                                                                                                                                       | Required |
| -------- | ------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| `id`     | string | For `users`: the OAuth `sub` for the user as issued by the Commons instance's IDP (the same value KCWorks stores as `UserIdentity.id`). **Not** a Commons username. For `groups`: the local identifier of the group on the Commons instance, used to retrieve the group's metadata at the corresponding endpoint. | Y        |
| `event`  | string | The nature of the metadata change for the entity. For `users`: `created` or `updated` (see [Per-event behaviour](#per-event-behaviour) below for what each does, and why no `deleted` event is supported). For `groups`: `created`, `updated`, or `deleted`.                                                      | Y        |

NOTE: A valid payload's user and/or group objects must each include _both_ an
`id` _and_ an `event` value.

#### Per-event behaviour

For `users` events:

- **`created`** — KCWorks treats this as a request to lazily provision a local
  user matching the supplied OAuth `sub`. KCWorks queries the Commons instance
  for the user's full profile, then either matches an existing local user (by
  external id, ORCID, KC username, or email) and links the OAuth identity, or
  creates a new local user from the profile data. The provisioning is
  idempotent: re-sending `created` for a sub that's already linked just
  refreshes the user's profile data via the `updated` path.
- **`updated`** — KCWorks queries the Commons instance for the user's current
  profile and applies any changes (profile fields, group memberships, etc.) to
  the matching local user. If the supplied `sub` does not correspond to any
  known local user, KCWorks **automatically converts the event to `created`**
  and provisions the user lazily. A warning is logged so operators can spot
  cases where a `created` event was missed earlier; no separate response code is
  returned.
- **`deleted`** — _Not supported._ See
  [No `deleted` event for users](#no-deleted-event-for-users).

For `groups` events:

- **`created`** and **`updated`** are processed; KCWorks fetches the group's
  current metadata from the Commons instance and updates (or creates) the
  corresponding KCWorks group collection.
- **`deleted`** is currently dropped at the dispatcher with a warning logged;
  deletion of group collections is handled by the operator-driven
  `invenio_group_collections_kcworks` flow rather than by automatic webhook
  deletion.

#### No `deleted` event for users

KCWorks intentionally does **not** implement automatic deletion of local users
in response to `users.deleted` webhook events. KCWorks records (deposits,
drafts, communities, comments) created by a user on KCWorks belong to that user
even after the user has left the originating Commons instance, and we do not
want a remote deletion to silently orphan or remove them. If a Commons instance
does send a `users.deleted` event for a user, KCWorks will accept the payload
(the event passes payload validation) but the dispatcher will log a warning and
take no further action on the local user account.

User account removal in KCWorks should instead be handled by an operator-driven
flow that explicitly decides what to do with each user's items (transfer
ownership, mark as community-owned, archive, anonymise, etc.) before deleting
the local account.

#### Event timing

There may be some delay between KC Works' receiving an update signal and the
updating of the corresponding entity's metadata in KC Works. The actual updates
are handled by background workers and in some cases there may be a slight delay
before a worker is free. Usually this will only be a fraction of a second, but
if intensive background tasks (like indexing) are ongoing it could be several
minutes. The update also depends on a successful callback request from KC Works
to the Commons instance's endpoint for serving user or group metadata. If that
request fails, the metadata update can fail even though the webhook signal
itself was received and acknowledged successfully. KCWorks applies bounded
exponential-backoff retries (5 attempts, 30s -> 600s) followed by a long-delay
reschedule (default 1 hour) when the Commons-side metadata endpoint is
unreachable, and reports each transition via the
[status callback](#status-callback).

#### Status callback

For each `users` event KCWorks accepts (whether `created`, `updated`, or an
`updated`-converted-to-`created`), KCWorks fires a best-effort callback to the
Commons-side `/api/v1/members/{member_name}/works/status` endpoint once the work
item has been resolved. This lets the Commons side correlate each webhook it
sent with KCWorks' eventual outcome.

The callback URL uses the **resolved KC member name** (Commons username) for
`member_name`, looked up locally from the `sub` via `UserIdentity` ->
`User.user_profile["identifier_kc_username"]`. If no local member name can be
resolved (typically only on the very first failed attempt to provision a
brand-new user), the URL falls back to the literal slug `unknown` and the body
still carries the raw `sub` so a Profiles operator can correlate manually.

The callback request uses the static bearer token configured via
`COMMONS_PROFILES_API_TOKEN` and sends a JSON body of the form:

```json
{
  "username": "myusername",
  "sub": "auth0|abc123",
  "status": "PROCESSED",
  "event": "created",
  "retry_at": "2026-04-21T16:30:00+00:00",
  "note": "profiles_api:Timeout"
}
```

| Field      | Type           | Description                                                                                                                                                                                                                                |
| ---------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `username` | string \| null | The resolved KC member name. `null` when the member name cannot yet be resolved.                                                                                                                                                           |
| `sub`      | string         | The OAuth `sub` from the original webhook event. Always present.                                                                                                                                                                           |
| `status`   | string         | `"PROCESSED"` for successful resolution, `"FAILED"` for any failure (including transient failures that KCWorks will retry).                                                                                                                |
| `event`    | string         | `"created"` or `"updated"`, mirroring the inbound webhook `event` field (after any `updated`-to-`created` conversion described above).                                                                                                     |
| `retry_at` | string \| null | When `status` is `"FAILED"` and another attempt is already scheduled, an ISO 8601 UTC timestamp for that next attempt (so the Profiles side can avoid prompting an operator while a retry is pending). Omitted when no retry is scheduled. |
| `note`     | string \| null | Optional freeform diagnostic, typically the failing exception class (e.g. `profiles_api:Timeout`, `profiles_api:Timeout:retries_exhausted_rescheduled`, `integrity_error_unresolved`, `no_profile_data`). Omitted on success.              |

#### Success responses

If a signal is received successfully, the response will have a status of `202`
and carry a JSON response object shaped like this:

```json
{
  "message": "Webhook notification accepted",
  "status": 202,
  "updates": {
    "users": [
      { "id": "auth0|abc123", "event": "updated" },
      { "id": "auth0|def456", "event": "created" }
    ],
    "groups": [{ "id": "1234", "event": "updated" }]
  }
}
```

The `updates` object echoes the `updates` object provided in the `POST` request.
A `202` response only confirms that the notification was accepted and queued;
the actual outcome of each per-user resolution is reported asynchronously via
the [status callback](#status-callback).

#### Error responses

If multiple update signals are received in one `POST` request, it is possible
that only some of the updates can be processed. The request might, for example,
provide `updated` event signals for a number of entities, some of whose ids do
not exist in KC Works. In this case the response code will be `207 Multi-Status`
and the response payload will be a JSON object (documented in the source). Note
that for `users` events, an `updated` signal for an unknown sub is **not** an
error -- it is silently converted to `created` and provisioning proceeds (a
warning is logged on the KCWorks side).

## Central User Logout Receiver (Internal Only)

```
https://works.hcommons.org/api/webhooks/users/logout
```

```{warning}
This API endpoint is intended for internal use only. It is not intended to be used by clients outside of the Knowledge Commons system.
```

The endpoint `/api/webhooks/users/logout` allows the central Knowledge Commons
identity/service layer to signal that a user has logged out on another
application in the network. KCWorks will then invalidate all of that user's
KCWorks sessions so they are logged out of KCWorks as well (single sign-out
style behavior).

### Authentication and authorization

The endpoint is protected by a static Bearer token. Requests must include this
token in the `Authorization` header (e.g. `Authorization: Bearer <token>`). The
token is configured per deployment via the `COMMONS_PROFILES_API_TOKEN`
environment variable and must match exactly; it is not an OAuth or user-identity
token.

### GET requests

A `GET` request can be used to check that the endpoint is available. The
response has status `200` and a JSON body:

```json
{
  "message": "Webhook receiver is active",
  "status": 200
}
```

### POST requests

A `POST` request triggers logout for a single user. The user is identified by
the **KC username** (Commons username), passed as a query parameter.

**Query parameters**

| Parameter  | Type   | Description                                      | Required |
| ---------- | ------ | ------------------------------------------------ | -------- |
| `username` | string | The KC (Commons) username of the user to log out | Y        |

**Example**

```bash
curl -X POST "https://works.hcommons.org/api/webhooks/users/logout?username=john_doe" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json"
```

#### Success response (200 OK)

If the user exists in KCWorks and their sessions were invalidated successfully:

```json
{
  "message": "User john_doe logged out",
  "status": "success"
}
```

#### User not found (404 Not Found)

If no KCWorks user exists for the given username:

```json
{
  "message": "User john_doe not found in KCWorks; no sessions invalidated",
  "status": "not found"
}
```

#### Server error (500 Internal Server Error)

If session invalidation fails (for example, a database or session-store error):

```json
{
  "message": "Failed to log out john_doe",
  "status": "error"
}
```

#### Other error responses

- **400 Bad Request**: The `username` query parameter is missing.
- **401 Unauthorized**: The Bearer token is missing or does not match the
  configured static token (`COMMONS_PROFILES_API_TOKEN`).

####Validation Checklist Before Ingest

- All required fields are present
- Dates must be in EDTF format as YYYY or YYYY-MM-DD (can be ranges)
- Names split into first name and last name
- Language codes are ISO 639-2 (e.g., eng)
- Identifiers are valid URLs or DOIs (URLs including https:// but DOIs without
  any doi: prefix)
- Creators include structured names
- No duplicate identifiers (only one identifier per scheme is allowed in a given
  metadata field’s list)
- JSON validates against KCWorks schema
