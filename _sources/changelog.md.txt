<!-- This file is part of Knowledge Commons Works. -->
<!-- Copyright (C) 2024-2025 Mesh Research. -->

# Changes

## 1.14.3 (2026-12-23)

- **Group collections**: Send API signals to KC WordPress when associating a
  collection with a group (initiated from the KCWorks end). Allows WP to be
  aware of the associated collection. This depends on a yet-to-be-deployed
  knowledge-commons-wordpress PR for the WP endpoint that receives the signals.

## 1.14.2 (2026-12-22)

- **Record detail page**: Make ISBN identifiers link properly to an ISBN
  resolver (wikipedia) and make identifiers generally omit the anchor element if
  no landing page link format is available for the identifier.
- **Dependencies**: Upgrade wcmatch to v 13.0

## 1.14.1 (2026-12-18)

- **Importer**: Fix error when changing ownership of record deliberately left as
  draft.
- **Documentation**: Fix inaccuracy in new admin permissions docs.
- **Access permissions**: Update the role names used to gate amin privileges.

## 1.14.0 (2026-12-17)

- **User network membership**: Receive a user's network membership information
  during user data sync with KC Profiles. Store the updated network memberships
  in a new custom user_profile field. Automatically create prefixed "network---"
  KCWorks roles/groups for each network (discovered lazily from payload keys)
  and add/remove users from these managed groups/roles on sync.
- **Files**: Add an RDMRecordsService permission policy action for file metadata
  extraction operations to help solve the issue of failed extractions. (This
  mirrors an un-backported upstream change in our local fork.)
- **Top nav**: Fix user menu blink on opening. Adjust admin role gating of
  administrative menu items.
- **Documentation**: Add documentation on admin user privileges to the admin
  guide.
- **Testing**: Revert experimental changes to pytest fixture module
  registration.

## 1.13.5 (2026-12-17)

- **User data sync**: Fix a bug where `associated` signals for new KC users
  (without a KCWorks account) were not triggering KCWorks account creation.
- **Error handling**:
  - Handle failures from redundant record delete calls from admin UI when delete
    has succeeded (return 204).
  - Handle other deletion status conflicts without 5xx error by logging WARNING
    and returning 409.
  - Reorganize API error handler overrides into new site/kcworks/resources/
    folder.
- **Import client**: Add support for new "publish" and "review_required" flags
  to import client library and CLI.
- **Documentation**: Add improved documentation on controlled vocabularies and
  updating them.
- **System**:
  - **Background workers**: Switch Celery worker config to avoid prefork workers
    sharing a database connection pool, since this can lead to cross-wired db
    signals.
- **Testing**:
  - Update pytest fixture module registration in main project and submodules.

## 1.13.4 (2026-12-16)

- **Importer**:
  - Allow importing restricted access records. Handle records with
    `access.record: restricted` by publishing the draft directly, then attaching
    it to the community via community-inclusion (instead of
    community-submission, which cannot register a DataCite DOI while the record
    is restricted).
  - Add a `publish` flag (default true). When false, imported records stay
    unpublished drafts; community submission/inclusion is skipped.
  - Honor `review_required` (default now false). When true, submit community
    review and leave the draft unaccepted. When false, accept only if the
    importing user has `include_directly`.
- **Stats dashboard**: Minor theme tweaks.

## 1.13.3 (2026-12-16)

- **Hard delete**: Remove that record version's view/download event and
  aggregate documents and community add/remove events, then rewind stats
  aggregation bookmarks for affected communities, `global`, and record-level
  view/download aggregations to the day before the earliest removed event. Stats
  cleanup is skipped when no stats alias exists yet; otherwise a cleanup failure
  aborts the hard-delete.
- **Community events**: Add `invenio community-stats community-events rebuild`
  to drop one community's add/remove events, recreate added events for current
  members, then rebuild that community's stats and Redis cache. The command
  requires `--yes-i-know`.

## 1.13.2 (2026-12-15)

- **Importer bug fix**: Avoid attempted re-application of the same DOI when
  re-importing a record. This caused a validation error. Fixed by limiting pids
  field metadata comparison in the import loader to just pids.doi.identifier
  (when we're finding changes to update).
- **Importer**: Allow importing restricted records (`access.record: restricted`)
  by publishing directly, then attaching via community-inclusion.
- **Detail page**: Tweak layout spacing for main content tab description area.

## 1.13.1 (2026-12-15)

- **Notes field protection**: Only include the kcr:notes custom field in record
  metadata dumps for users with admin privileges.

## 1.13.0 (2026-12-15)

- **Imported record stats**: Properly backdate records of community inclusion
  when records are imported with backdated created dates, and roll back the
  stats collection bookmarks for affected communities so that the changes will
  be reflected in the next round of stats calculations.
  - Includes a new CLI command in invenio-stats-dashboard to manually backdate
    events for existing imported records and regenerate the stats.

## 1.12.2 (2026-12-14)

- **Collection theming**: Fix non-functional header theming controls on staging.
  Add missing community theme schema update to invenio-communities fork.
- **Importer**: Fix uwsgi timeouts during long-running imports by raising
  harakiri limits for just the import route.

## 1.12.1 (2026-12-11)

- **Stats dashboards**: Ensure memory limit short circuit during index migration
  is handled gracefully.
- **Testing**:
  - Re-add ty running to local container testing.
  - Sanitize host test running script's report output so that env values can't
    be printed to stdout and quote characters don't cause crashes.
  - Ruff formatting fixes, ty type checking fixes, and one test setup fix.

## 1.12.0 (2026-12-11)

- **Stats dashboards**:
  - Make dashboards pick up community theme colours.
  - Improve background refresh of stats data. Make it more frequent and ensure
    it's displayed immediately in the UI. Also add refresh error handling and a
    short refresh call mulligan cooldown.
- **Record importer**: Fix dropping of certain fields when updating existing
  records.
- **Detail page**: Update default display family to include 'published in'
  strings where appropriate titles exist on the record.
- **Security**: Replace vulnerable orjson dependency with meteorjson fork.

## 1.11.1 (2026-12-10)

- **Search results**: Switch items to use centrally generated composite
  "published-in" lines.
- **Detail page**: Add central utilities for generating composite publication.
- **Deposit form**: Improve form-feedback spinner position & colour.
- **Security**: Update nginx, lxml-html-clean, and filelock with security
  updates.
- **Testing**: Fix test regression in user-data suite.

## 1.11.0 (2026-12-09)

- **Updates to collection UI**
  - **Stats dashboards**: Let community dashboard colours respond to community
    themes.
  - **New header styles**: Add styles and config controls for alternate detail
    page header styles.
  - Also includes some refactoring of community theme css template to use custom
    variables.
- **Other changes**
  - **CLI**: Add single-field updates to user-data CLI.
  - **Detail page**: Hide publisher in details when unknown or unspecified
  - **Chore**: remove vestigial override components

## 1.10.3 (2026-12-08)

- **Contributor links**: Update creator/contributor links on detail page and in
  search result items to use aliases that trigger a best-effort lookup of a KC
  user as the basis of the search.
- **User data CLI**:
  - Add KC username-based sync/create to update command
  - Filter out deleted records from display name backfill command
- **Upload file limits**:
  - Add operator documentation for file upload limits.
  - Update file limit config variables to use new variable names.

## 1.10.2 (2026-12-07)

- Detail page
  - Resource type families:
    - New "audiovisual" display family for which sidebar and details tab show
      Duration instead of Sizes;
    - deposit form labels metadata.sizes as "Duration" for these types.
  - Discipline details panel: New non-thesis "Discipline details" accordion
    panel showing Discipline + Department (kcr:institution_department). Thesis
    keeps these under Thesis/Dissertation details.
  - File Preview:
    - Auto-size iframe height for image previews by measuring the loaded image
      content. Expand iframe on audio preview errors so Video.js error messages
      are readable.
    - Video preview: on Video.js failure, replace stock error with short
      message + Download
  - Creatibutors:
    - Email identifier links no longer include "profile" in their
      aria-label/title.
    - Cleaned up styles/layout of byline items.
  - Publishing details:
    - New "Department" panel (kcr:institution_department) for non-thesis
      records.
    - Improved duration/sizes detection.
    - Fixed truthiness guards on .filter() → .some() for identifiers.
    - Render kcr:book_series (title/volume) in publication details
  - Sidebar details: Show attached heading and update its layout
  - Sidebarr subjects: Show section when only kcr:user_defined_tags (no schemed
    subjects)
  - Roles: Added curator to creator/contributor roles (73 total).
  - CSS: Added .preview-media-error override for flac iframe; added pt-0 to
    details list; added webp to image iframe styles.
- Creator/contributor roles: add new curator role to creatibutor role
  vocabularies
- Security policy: Update media-src and frame-src in CSP to support previews.
- SSO: exclude detail page previewer requests from SSO checks.

## 1.10.1 (2026-12-04)

- **Documentation**: Major overhaul of documentation on metadata schema,
  identifiers and vocabularies. Includes cleanup and removal of deprecated id
  schemes.

## 1.10.0 (2026-12-03)

- **User avatar images**: Adds display of user avatar images drawn from KC
  Profiles. This includes:
  - update to user profile schema to add an avatar_url field;
  - updates to invenio-remote-user-data-kcworks package to ingest the avatar
    URLs along with regular user data updates from KC Profiles;
  - override of the default invenio-app-rdm user avatar api endpoint to (a)
    redirect to the Profiles avatar URL if one is available, otherwise (b) fall
    back to the InvenioRDM generated SVG image;
  - modifications to the user dashboard header template to display avatars
    properly;
  - automated tests of the new components and functionality.

## 1.9.3 (2026-12-03)

- **Record importer bug fixes**
  - **Embargoed record handling**: Fix loader handling of access validation
    issues. Embargoed records without any access.record value were being
    silently skipped. This is solved by fixing two issues:
    1. Ensuring that validation errors from the access object validation (which
       happens separately from the main metadata validation) are picked up in
       the result object as a ValidationError; and
    2. Ensuring that records without an access.status value are assigned a
       default so that they can pass access validation. (Especially if the
       provider of the metadata assumes that `embargoed` renders the `record`
       access value unnecessary.)
  - **Record loader**: Along with these fixes come some organizational refactors
    to improve code clarity and maintainability.
  - **Testing**: This version also includes a small update to CI testing
    configuration to mimic mimetype overrides added to KCWorks.
- **Record title length**: Increase record title length limit to 370 characters
  to allow for some member institutions' valid titles.

## 1.9.2 (2026-12-03)

- **Importer**: Fix uwsgi config settings to properly allow a 300s extended
  timeout on the /api/import route.
- **Display-name utilities**: Fix a bug in db access during the display names
  utility CLI commands.

## 1.9.1 (2026-12-02)

- **Upload form (bug fix)**: There was an infinite re-render bug that froze the
  form page if a record lacked a day and/or month value (e.g., "2026-03"). This
  is now fixed.

## 1.9.0 (2026-12-02)

- **Record importer**:
  - **Zip file handling**: Distinguish properly betwen ZIP files that accompany
    individual records and ZIP files carrying files for a record batch. When the
    API view receives a zip file with a request, check to see whether its name
    matches any of the filenames declared for record files in the accompanying
    metadata.
  - **File name sanitization**: Harmonize file name handling by using the same
    sanitization function when the files are being renamed for upload and
    whenever filenames and metadata file entry keys are being compared.
- **Collections UI**: Several collection UI theme and layout improvements
  - Includes changes to logo handling to provide stable, cacheable URLs for the
    images, along with proper mimetypes and much longer expiries. This allows
    client cacheing of the images, where before they had to be requested on
    every page load.
  - Includes reworking of collection card display and animation for a11y,
    readability and polish
  - Includes button and message layout fixes for collection-related search UI as
    well as subcollection browse/search
- **Server configuration**:
  - Move to composing nginx conf files from templates at runtime so that we can
    store some config values in secrets, injected into the environment when
    necessary.
  - Lazily load the Flask application in each forked uwsgi worker after forking
    from the master process. This is to avoid creating pre-fork db TCP
    connection descriptors during app initialization hooks. If those descriptors
    are copied into the forked workers' app copies, we can get cross-wired
    (interleaved) postgresql communication that fails.

## 1.8.2 (2026-12-01)

- **Google Scholar support**:

Although we earlier enabled the sitemap intended to facilitate Google Scholar
indexing of KCWorks records, this commit includes further changes intended to
un-block GS crawler bots:

- Remove api/ file download links that led to bot-forbidden routes from the
  highwire embedded metadata on detail pages.
- Add sitemap URL to robots.txt to surface it for bots.
- Ensure proper mimetype is supplied for files (like PDFs) that have sometimes
  been saved with application/octet-stream as the mimetype.
- Exempt GS bot user agents and bot-friendly paths (like robots.txt) from SSO
  silent login checks, since those redirects could block bot requests.
- Bump anonymous request rate from 200/minute to 600/minute to facilitate
  crawlers moving through sitemap (although per hour rate remains the same).
- Embed plain-html metadata in the record detail page prior to the React
  initialization of the dynamic detail page app. This provides GS crawlers with
  the no-JS metadata they need. We visually hide this text (and set aria-hidden)
  so that there is no initial flash of unstyled content.

## 1.8.1 (2026-11-30)

- **Importer**:
  - Fix larger body payload limits on importer route
  - Fix file handling so that metadata-only records can be updated to carry
    records when the same recid is reimported.
  - Minor formatting fixes
  - Tests for fixed functionality

## 1.8.0 (2026-11-27)

- **Smarter person search**: Search with person-related fields or aliases now
  tries first to resolve a specific KC user. If it finds one, it does an
  intelligent search for all of that users name forms and identifiers.

- **Name handling**: Harmonize natural vs inverted names across profiles,
  search, deposit, CLI, and the remote-user-data package.

  Scattered name logic treated `full_name` inconsistently as natural or inverted
  form. This release adds inverted `user_profile.display_name` on the KCWorks
  profile schema and wires the rest of the stack to that field.
  - Add `display_name` to `CustomUserProfileSchema`.
  - Bump `invenio-remote-user-data-kcworks` for centralized profile/Names/
    creatibutor sync (`UserProfileService`, `RecordCreatibutorSyncService`,
    Jinja `user_profile_dict`, `user-data users|records` CLIs). See that
    package's 1.1.0 notes.
  - Bump `invenio-modular-deposit-form` so creatibutor `person_or_org.name`
    autofill prefers inverted/bibliographic form from profile `display_name`,
    Names `props.display_name`, or ORCID `credit-name`.
  - Move name-parts / creatibutor-username CLI ownership into `user-data` (drop
    `kcworks-users name-parts` and
    `kcworks-records update_contributors_username`; `migrate_user` now calls the
    `user-data records` command).
  - Relocate `UserSearchHelper` under `services/search/` and build **My Works**
    queries from `full_name`, `display_name`, name aliases, and profile
    identifiers so works stay findable across name forms.
  - Resolve-first person aliases on record search (`author` / `creator` /
    `contributor` / `user` / `name`): match a local Works user, then expand with
    the same creatibutor clause set as My Works; fall back to literal
    multi-field OR on miss or wildcards.
  - Keep only `user_works_search_url` in kcworks template filters;
    `user_profile_dict` now registers from the remote-user-data extension.
  - Docs: field chart / ORCID provenance / `kcworks-user`·`kcworks-cited` tags
    in user-data and Names guides; CLI and My Works search notes. See
    [User Data Management](admin_guide/user_data_management.md#how-are-names-represented).

## 1.7.1 (2026-11-26)

- **Testing**: Update user data test to fit new behaviour.
- **Importer**: Raise uwsgi timeout limit to match nginx for import route.
- **Security (JS assets)**:
  - raise pinned minimum package versions for js packages affected by current
    dependabot alerts: `axios`, `react-router-dom`, `lodash`, `video.js`,
    `admin-lte`, `shell-quote`.
  - sync root `package.json` and `pnpm.lock` (used for testing) with the dynamic
    versions built inside app containers by invenio-assets.

## 1.7.0 (2026-11-26)

- **Group collecctions**: associate existing collection or transfer collection
  between KC groups
  - Until now it has only been possible to link a new community to a KC group.
    This updat3e introduces the ability to associate existing communities with
    KC groups and to transfer that association between groups. These actions are
    exposed through new API endpoints and protected by a combination of OAuth
    scopes, KC group role, KCWorks role, and in some cases role in an existing
    KCWorks collection.
  - This version also includes tests for the new functionality, as well as a
    reorganization of the package's test suite. It can now run either
    stand-alone or as part of the central KCWorks test suite (as with our other
    extension submodules.)
- **Security**: update nginx in Alpine linux container for frontend

## 1.6.0 (2026-11-25)

- **Hard delete**: Introduces the ability to completely and permanently delete a
  record and all of its associated PIDs and artifacts from KCWorks. (This does
  not extend to removing the record from external services we do not control.)
  Includes API and CLI interfaces restricted to administrative users with the
  required OAuth scope.
- **Importer**:
  - Changes the default "all_or_none" and "clean_filesnames" settings. By
    default the importer will not continue after errors or failures with
    individual import records and report the mixed success and failure results.
    It will also now sanitize filenames by default, ensuring any problematic
    characters are removed.
  - Raises request body size limits for the import endpoint to allow large JSON
    metadata payloads (up to 10 Mb).

## 1.5.5 (2026-11-21)

- **Importer**:
  - Fix owner comparison failure if owner of existing record is "system".
  - Fix lazy string evaluation bug with some validation errors when collecting
    error messages.
  - Improve order and naming of JSON result report keys for better readability.
  - Update import client to work with new JSON report shape.

## 1.5.4 (2026-11-20)

- Updates to record importer (now 1.1.0)
  - **Error reporting**
    - Normalize validation errors from all origins to a consistent format: lists
      of {field, messages} with dot-separated field paths for readability.
    - Catch ValidationErrorWithMessageAsList raised by PID failures on
      publication _after_ schema validation passes. (This was causing 502 errors
      that short-circuited the proper result reporting.)
  - **Safer record cleanup**
    - Avoid deleting records or files that weren't created during the current
      import session. (Pre-existing drafts, but especially pre-existing
      published records.)
    - Document limitations to rollback of earlier successfully imported records
      after a subsequent failure with the `all_or_none` flag.
  - **Better partial-success handling**
    - Correctly return HTTP 207 response after a partial success (with
      `all_or_none=False`);
  - **Pre-existing reviews**
    - Properly cancel pre-existing reviews before trying to delete them.
    - Centralize review cancellation logic in a new ReviewsHelper
      (`services/reviews.py`)
  - **Other refactoring**
    - Encapsulate DOI/source-id deleted-record paths;
  - **Other bug fixes**
    - Fix key error caused by empty DOI field.
  - **New/updated tests**
    - Mixed publish-validation REST cases (all_or_none true/false)
    - Empty-DOI / metadata error typing fixes
    - Soft-deleted re-import service test (new)
    - Records-helper coverage additions
    - conftest / uv.lock tweaks
    - tests/fixtures pointer: a18ce09 → f027b59 (source of the 3 ruff fails)

## 1.5.3 (2026-11-20)

- Front page:
  - fixed obsolete "publish" help link
- Upload form:
  - clarified and added an extra sharing link to the access settings restricted
    messages
- Bug fixes:
  - Fix importer issue where metadata-only API imports were triggering an
    attempt to sanitize local filenames
  - Fix regression in the ordering of CommunityService components in ext.py
  - Fix ruff errors

## 1.5.2 (2026-11-18)

- **Upload form**: tweak layout of the error messages
- **Importer**: reorganize the importer test suite in preparation for expanding
  coverage of edge cases
- **Testing**: updates to accommodate changes in the ty type-checker's rules and
  rule naming after recent updates

## 1.5.1 (2026-11-18)

- **Admin**: Updated task_results endpoint for listing running Celery tasks by
  ID (admin restricted)
- **Security**: updated dependency pins for filelock, maxminddb, platformdirs,
  python-discovery, ty
- **Testing**: updated test fixtures submodule

## 1.5.0 (2026-11-17)

- Collections (feature): subcollections now add their pre-existing records to
  the contents of their new parent collection and any other new ancestors.
- Bug fix (importer): fix changed-files handling for published same-metadata
  records

## 1.4.2 (2026-11-14)

- Theme: fix colours for "embargoed" label
- Tests
  - fixes for some flaky test assertions
  - ty and ruff issue fixes

## 1.4.1 (2026-11-14)

- Bug fix: Fix identifier collision when names sync service encountered two
  users with different usernames but the same ORCID.
- Identifiers:
  - Update creator/contributor schemas to allow multiple identifiers with the
    same scheme.
  - Update names sync to _prevent_ merges from leaving multiple same-scheme ids,
    since the Names schema is not easily overridable.
- Security: Update soupsieve Python dependency

## 1.4.0 (2026-11-13)

- Feature
  - New health check that tests app services and connectivity, with CLI, UI, and
    API reports.

## 1.3.2 (2026-11-12)

- Bug fixes
  - api-provisioning: avoid blocking error when no recid to delete (76a2da1e )
  - importer): disable local-file logging for API imports (6f9f10ae)
  - names: avoid PID collision error in component that rolls back db (caa8bdd3)
  - avatars: make AvatarResult.etag ASCII to allow Sentry ingest (0e8cdea4)

## 1.3.1 (2026-11-12)

- Bug fixes
  - ORCID / user-data: missing Names record is no longer treated as an error
  - DataCite: map contributor role Author → Other (schema doesn’t allow Author
    on contributors)
  - Importer: gate local filename sanitizer correctly; only compare file sizes
    when both sides have size
  - Avatars: monkeypatch AvatarResult.etag so non-ASCII initials don’t blow WSGI
    latin1 headers
- Logging
  - handled 5xx errors again reach console/Sentry
- CI
  - temporarily skip Sentry release on prod deploy

## 1.3.0 (2026-11-11)

- Bug fixes
  - File download button: sidebar single-file download no longer triggers
    permission check
  - PDF previewer download button: CSP updated so S3 assets download in preview
    iframes
  - Mobile nav: main sidebar menu no longer shows inappropriate options to
    non-admin users
  - Import API: 502 errors fixed by fixing Nginx configuration for /api/import
    route
- Stability
  - DataCite API calls now retry if there's an error (custom wrapper for
    DataCite provider)
  - Celery DB connections: enable pool_pre_ping so workers don’t get stale RDS
    connections
  - Search API provisioning — user lookup + fuller identifier lookup utils
- System
  - Error logging: 5xx errors log tracebacks again (had been hidden on prod) CI
  - ECS auto-redeploy on push to prod/staging
- Security
  - Updated OS base images: Debian base moved bookworm → trixie.
  - Apt package updated to secure version in image builds
  - Updated submodule JS testing deps + pnpm lock
- Testing
  - Updates Fixtures submodule
  - New tests for datacite retry, search api provisioning
  - Ruff fixes

## 1.2.1 (2026-11-04)

- Importer
  - Bucknell Digital Commons owner email config + welcome email templates
- Bug fixes
  - Groups: fix group role assignment for admin users
  - File previews: stop re-downloading the preview file when switching tabs
  - Stats: remove awkward record stats query permissions
- File Uploads:
  - improve server/uWSGI settings for large file imports and uploads
- Config refactor:
  - split the monolith invenio.cfg into re-exported modules under
    site/kcworks/config/ (deposit form layout, stats, search, communities,
    serving, etc.)
- Dependencies & security - Update lodash (root + deposit form package) - Update
  tornado - Related lockfile / webpack updates Testing & CI - fix ty and ruff
  errors - Test runner fixes - Restore required npm dev dependencies for js
  testing - stop injecting API URL in CI (caused CORS conflicts in testing) -
  TinyMCE webpack assets test Docs - Admin guide index order - new PIDs admin
  guide page

## 1.2.0 (2026-10-28)

- File uploads
  - Add full-file integrity check for multi-part Uppy uploads
- Subcollections admin UX
  - improve subcollection enable toggle UX
  - add separate buttons to create/link a subcollection
  - fix existing subcollection select dropdown on form
  - add missing browse message trans and remove msg icon
- PDF previewer
  - add progress bar to pdf previewer for large files
- Security / dependencies
  - update tinymce and add reduxjs/toolkit to dev dependencies
  - sanitize task output against potential user data leakage
- Testing
  - avoid db pool exhaustion and quiet PID logging spam
  - fix workflow pnpm version in deposit form submodule
  - fix minor ty errors
- Configuration
  - add extra Google Analytics URLs to CSP
  - fix CSP setting for S3 bucket domain for staging compatibility
  - remove legacy kcid and hcid personorg identifier schemes

## 1.1.3 (2026-10-27)

- Security / dependencies
  - update dnspython

## 1.1.2 (2026-10-24)

- Security / dependencies
  - update brotli, filelock, and virtualenv for published advisories
  - pin `pdfjs-dist` to `5.3.93` in site `webpack.py` (avoids vulnerable `^5.0`
    float into ≥5.6.83)
- Bug fixes
  - IIIF error handling and logging before generic 5xx responses
  - explicit Celery broker heartbeat configuration
- Tests / CI
  - thin root conftest toward the fixtures package; fix connection defaults for
    docker-services-cli; purge indexer queues between tests
  - user-data and importer suite fixes; install pnpm earlier in CI; stop pulling
    secrets by default in tests

## 1.1.1 (2026-10-21)

- update many dependencies with reported vulnerabilities:
  - pillow, cryptography, mistune, pyjwt, tornado, aiohttp, yarl, certifi,
    bleach, werkzeug, oauthlib, urllib3, msgpack, lxml-html-clean, fsspeck,
    s3fs, soupsieve, mako, virtualenv, distlib, python-discovery, packaging,
    nbconvert, multidict, marshmallow, pygments, setuptools
- bug fixes:
  - fix serialization of embedded schema.org json-ld in detail page template

## 1.1.0 (2026-10-20)

- Authentication & API security
  - Least-privilege OAuth scopes and role-based API auth
  - Scopes for record importer, user-data API, search-provisioner bearer token
- Upload form
  - Access settings moved into a collapsible panel for less visual clutter
  - Animated accordion support in the form
  - Widget spacing and resource-type selector UI tweaks
- Collections UI
  - Parent/child relationship creation UI (for collection owners/managers)
  - Dynamic community card browse layout
  - New featured communities carousel that's CSS-driven for improved a11y and
    performance
- Detail page
  - added animations on all accordion open/close events
  - added created and updated dates to sidebar
  - publishing details
    - family-based layout config for main-tab and sidebar details by resource
      type
    - improved imprint string composition (including edition); overhauled
      details rows for journal, book, book-section, and instructional materials
      progress)
  - copyright & permissions
    - folded copyright and licenses into a single sidebar segment
    - prepend © when the copyright statement does not already start with © or
      (c)
  - AI usage alert styling changed from warning to default message type
  - sharing
    - removed VK but added WeChat
    - fixed focus problems on Mastodon sharing link
- Theming
  - broad CSS refactor: moved overrides out of the site.overrides monolith into
    component override files
  - button styles reworked for composition (transparent / padded / borderless /
    borderless-hover, left-aligned, shared ring and padding amounts via CSS
    variables)
  - many other theme tweaks throughout
- A11y and theming improvements to main navigation (desktop and mobile)
  - stopped treating top nav as a menu for the purposes of roles and aria
    attributes
  - stripped out some style overrides and made markup more consistent
  - improved theming and layout of sidebar nav
  - tweaked layout of top nav
- Jobs
  - fixed bug preventing logs from being recorded for runs initiated by the
    scheduler or via our cli command
- Infrastructure / developer tooling
  - add --prod flag to kcworks_startup.sh script to simulate a production
    container environment in local dev
  - update all submodules to merge their dev/next working commits into their
    main branches
  - add script to reload Flask apps without restarting the full project
  - make health check respect the instance's port configuration
  - fix docs API app pid name error
  - support for a mock profiles API via knowledge-commons-profiles-mock
- Security updates
  - updates for several dependency libraries that have published CVEs, as well
    as for certifi (which drops some compromised CA certificates).

## 1.0.0 (2026-09-24)

This 1.0.0 release represents not only an upgrade of our underlying InvenioRDM
platform, but a major step forward in features, stability, and security. These
enhancements include:

- Upgrade from InvenioRDM v12 to v13
  - OpenSearch bumped for v13
  - New v13 jobs / scheduler service
- Upload form upgrades
  - Full form layout and workflow overhaul, allowing clearer and faster
    completion of required fields
  - Better layout adaptation for many resource types
  - Sharing UI to set and configure access grants to drafts or restricted
    records
  - UI to surface hidden field values and errors (when a field isn't shown on
    the current resource type)
  - Uppy file uploader with better multi-file handling, modal confirmation to
    avoid abandoned uploads
  - upload filename sanitization
  - Contributor names typeahead and autofill from ORCID and a local names index
    (client ORCID API)
  - Separation of primary and secondary contributors
  - UI for users to fix their own display name in-place (and remember the fix)
  - new fields
    - funding (with orgs from ROR, awards from OpenAIRE and CORDIS)
    - copyright
  - Validation improvements (e.g., now allows multiple URLs in identifiers
    field)
  - Clearer error and submission result messaging
  - many a11y improvements
  - Improved responsive adaptation to tablet and mobile screens
  - Improved layout architecture (e.g., sticky footer, footer subsection
    nesting)
- Record detail page
  - more powerful share controls with individual and group access grants
  - access-request UI where files are restricted
  - primary / secondary contributors distinguished
  - moderation controls for administrators
  - file selector on content-tab preview
  - metadata-only records get a prominent content URL
  - resource-type label links to faceted search
  - richer embedded metadata (with FAIR signposting level 2)
  - subjects sidebar height-constrained/expandable
  - html rendered in descriptions field
  - PDF previewer returned to the upstream pdf.js viewer (no longer custom js)
    for maintainability
- Stats-dashboard and template tweaks
- Communities / collections improvements
  - removal of many communities UI overrides for better maintainability
  - shift to using translations for "community" -> "collection" language
    override
  - nested subcommunities (unrestricted nesting levels)
  - subcommunity browse and search pages
  - CLI and API to set parent-child relationships
  - child collection records included in all ancestor collections (not just
    immediate parents)
  - custom community themes (colors/fonts settings UI)
  - improved default collection theming
  - default geopattern logos now generated and saved on the back end
  - community record mapping updates for theme (and related) fields, with new
    CLI to put mappings
- Search
  - OpenSearch upgrade (above)
  - full search-path aliasing with multi-path support
  - default search fields/weights fixed (now includes keywords, etc.)
  - facet “clear” controls restored
  - pagination theming fixes
- Vocabularies & scheduled jobs
  - automated ROR funders and affiliations updates
  - automated OpenAIRE awards ingest (jobs + validation/filename fixes) and
    expanded OpenAIRE funder coverage
  - automated FAST scheduled subject updates + upsert tooling
  - improved Homosaurus import utilities
  - Homosaurus vocabulary updated to v5
  - large resource-types expansion/realignment (OpenAIRE/COAR/schema.org
    mappings)
  - new resource types (journal, proceedings paper, proposal, musical notation)
- Names vocabulary & user data
  - automated Names record creation/update
  - CLI utilities to initialize and backfill Names from KCProfiles
  - Names database enriched from contributors on work records (based on ORCID
    data)
  - automated jobs to maintain Names index
  - tools to find and merge duplicates
- User account security & applications settings exposed to all users
  - allowing self-service API token generation
- Security improvements
  - All testing (jest and pytest/ty/ruff) moved inside a dedicated, sandboxed
    test-runner container
  - secrets moved out of local .env files and into AWS Secrets Manager
  - CI permission blocks and pinned action SHAs
- User management tools
  - update user’s contributor data on works when username changes
  - bulk owner / citation migration CLI
  - account merge / migration tools
- Import / tooling packages
  - record importer fixes
  - stronger idempotent update of existing records
  - multi-collection import client (now its own installable package)
- Knowledge-base sync submodule for docs sections
- Notifications & exports
  - Unread message notification improvements (dismiss from message list!)
  - BibTeX export fixes for core KCWorks resource types
- Testing / ops
  - JS lint/test hardening
  - All testing (jest and pytest/ty/ruff) moved inside a dedicated, sandboxed
    test-runner container
  - Fixture overhaul for v13 and search_clear/vocab index retention
  - SSO bypass fixtures
  - admin/superuser fixture fixes.
  - Port-aware test runner
  - Secrets removed completely from testing environment
  - Unified check_health for local/container/EC2.
- Project architecture improvements
  - Frontend build architecture massively sped up by moving from npm → pnpm,
    webpack → rspack
  - Corepack/pnpm pinning for CI security
  - Build-script improvements
  - Docker/compose multi-stage build with thinner and more secure production
    images
  - Config modularization
- Documentation
  - many, many updates!

## 0.8.1 (2026-06-09)

- Bug fix release
  - Sanitize uploaded filenames to remove problem characters (,#;:%/\) that were
    often causing "jammed" uploads.

## 0.8.0 (2026-05-19)

Major feature release

- New single-sign-on login and user-data sync system based on KCProfiles and
  CILogon.
  - Replace Comanage/WP SAML login with KC Profiles SSO broker
  - Refactor user-data sync to communicate with KCProfiles
  - Add central logout via Profiles webhooks and static-token routes
  - Add silent SSO login via calls to the KCProfiles broker

- Other app and UI changes
  - Custom HTTP error pages and API error handling, improving UX on auth errors.
  - Group collections and org membership aligned with Profiles API
  - Collection search: additional sort/facet options
  - Stats dashboard menu registration and documentation updates
  - Relax record/collection visibility matching so that group-collection
    visibility sync and community inclusion aren’t blocked by public-vs-
    restricted checks.
  - Standalone record importer gets tests and drops halo dependency
  - Submodule updates (deposit form, remote-user-data, group-collections,
    rdm-records, stats-dashboard, shared test fixtures)

- Bug fixes
  - Header profile links fixed
  - Deposit/upload form fixes (review submission, profile lookup, field labels
    and copy)
  - Collection logo replacement bug fixed
  - Collection search: pagination fixes

- Documentation
  - Clarifies admin-moderator role and difference from
    administration-moderation.
  - Documents multiple-local-instance installation for development.
  - Better documentation for record importer
  - Better documentation for user-data and SSO logout webhooks
  - New documentation of outgoing signals to other systems, including emitted
    SSO logout signals

- Build and testing
  - Brings requirements up to Python 3.12
  - Now using uv with ty for faster type checking
  - Drop invenio-saml and xmlsec dependencies
  - CI: bump GitHub Actions in the build workflow; push production/staging
    images to separate ECR repo paths for clearer rollbacks
  - Allow multiple local Docker stacks via KCWORKS_CONTAINERS_BASE_NAME in
    compose and configurable ports per-instance
  - Broad test suite updates for broker auth, fixtures submodule, and
    user/community flows
  - Added timeouts to pytest suite in case of hung CI runs.

## 0.7.3 (2026-02-12)

Bug fix release

- Collections
  - Fix bug that prevented uploaded a new collection logo if one had previously
    been deleted for the collection.
    - Involves a patch to our forked invenio-communities.
    - Includes a utility script to clean up orphaned logo files that might exist
      from before this fix.
- Upload form:
  - Fix broken upload form submission when submitting record for publication
    review by a collection.
  - Typo fix and "Duration/Size" field description tweaks for audiovisual
    resource types on the detail page.
- Utility improvements
  - Update Github workflow action versions
  - Move to using separate ECR production and staging repos to facilitate easier
    emergency rollbacks.
- Documentation improvements
  - Updates installation documentation with info on installing multiple
    instances on the same machine.

## 0.7.2 (2026-01-20)

- Search paging and navigation improvements
  - Made search results scroll to top of page when a new page is loaded.
  - Added pager widget and page-size selector to top of results list (as well as
    at bottom).
  - Made pager widget full-size for accessibility
  - Made mobile pager widget include first and last page links (previously
    lacked them).
  - Modified result count badge and page size selector to make the display more
    responsive.
  - Improved aria-properties and labelling of page selector widget
- Collection works list filter and sort improvements
  - Expanded sort options for collection works pages to include all options
    available on main search page (including "earliest published" and "latest
    published")
  - Expanded search filter options for collection works pages (includes file
    type and resource type)
- Bug fixes
  - Fix stats dashboard chart link bug that caused linked search results to open
    in many tabs at once.
  - Bug fixes and improvements to stand-alone importer script.

## 0.7.1 (2025-12-19)

- Bug fix
  - Clicking on stats dashboard chart items sometimes led to search results that
    weren't filtered by community properly.
- User script for import API
- Back-end
  - Added initial Agents.md file.

## 0.7.0 (2025-12-15)

- Major new feature: Stats dashboards for collections and KCWorks as a whole
- Other misc. user-facing improvements and bug fixes:
  - user dashboard uploads tab
    - added badge to indicate when listed published work has a draft
    - changed stats display to be hidden for drafts (that have no stats)
  - search
    - updated search result items to include DOI
  - work detail pages
    - make DOIs in detail page sidebar clickable links with accessible copy
      buttons
    - fix URL encoding of special characters in previewer URL (occasionally
      broke preview for some files)
    - fix URLs for users' GND identifiers
    - layout tweaks to contributor/creator display
  - upload form
    - fix validation of contributors' GND identifiers
  - theming
    - fix styling of close button in info messages-
- Back-end updates and improvements:
  - record importer
    - significant refactoring
    - fix updating of "created" date during import
    - other minor bug fixes
  - core
    - improve the way KCWorks extends the default service component lists
  - build
    - change submodule dependency path handling for locally forked modules in
      invenio-record-importer-kcworks (provides a model for handling with other
      packages that have nested dependencies)
    - solve cairo dependency issue on Macos and documented fix for dev setup.
    - solve initial service setup issue on fast processors, where messaging
      queue and opensearch would get overwhelmed
  - cli
    - new cli commands to manage community stats and dashboards
    - new cli commands to change work owners
    - new cli commands to assign org members' records to org communities
    - new cli command to update "created" dates in existing records
    - new cli command to import production records into a testing instance
  - docs
    - cleanup duplication in import API docs
    - updated README pages
  - misc
    - new script to count subjects by scheme in the database
  - testing
    - greatly expanded jest test coverage for javascript components
    - improved test fixtures (records, caching, users, jinja templates, sample
      records)
    - integrated test suites for invenio-stats-dashboard and
      invenio-record-importer-kcworks via symlinks into the main KCWorks test
      suite
    - new pytest plugin to maintain
    - migration from black to ruff for linting and code style
    - major cleanup of tests, including resolving all mypy and ruff issues
    - major reorganization of tests
    - make test environment use actual production settings by default, for
      better simulation of production conditions
    - improve test runner scripts, with safer handling of container conflicts,
      better handling of test .env files
    - fixtures to ensure various vocabularies are loaded when tests need them
    - fixture to allow function-scoped config changes during tests

## 0.5.6 (2025-09-30)

- Upload form
  - Fixed text in embargo message when adding embargo.

## 0.5.5 (2025-09-10)

- Upload form
  - Added explainer message to upload form collection field about delays for
    publication submissions.

## 0.5.4 (2025-08-14)

- Bug fixes
  - Fixed a bug where a collection inclusion request's detail page weren't
    displaying properly when viewed from the collection page.
  - Allowed proper display of special characters (slash, ampersand, etc.) in the
    publication information line of search result items.
- Footer
  - Added NSF grant statement
  - Improved text contrast for accessibility

## 0.5.3 (2025-07-17)

- Group collections
  - Fixed a bug where the groups that facilitate proper permissions for
    group-based collections were not being assigned correctly as members of the
    collections.
  - Added a new CLI command and service class to allow admins to check the group
    memberships of all communities and fix them if necessary.
- Remote user data service
  - Centralized the creation of roles related to KC groups in
    invenio-group-collections-kcworks.
  - Regularized the owner role name for linked group collections to use
    "administrator" where previously we had duplicated "admin" and
    "administrator" roles (because of API response inconsistency).
- Importer
  - Fixed a bug where the importer was not correctly handling the case where a
    record was already published in a collection and the user was trying to add
    it to the same collection again.
  - Added ability to override the auto-generated created date of a record when
    importing it.
  - Added handling of community addition events for imported records (to support
    upcoming stats dashboard).
- Documentation
  - Added developer documentation of the new group collections checking CLI
    command.
  - Added developer documentation about working with user data.
  - Minor updates to installation instructions.
- Testing
  - Added new -S flag to run-tests.sh to skip the translation build step.
  - Silenced deprecation warnings during GH tests workflow.
  - Test runner script now checks for running docker-compose projects and warns
    if they are found.
  - Added new integration tests for the new group collections checker.
  - Updated tests related to group collection roles and permissions.
  - Miscellaneous test fixture updates and test fixes.
- Build
  - Updated versions of forked Invenio dependencies: invenio-communities,
    invenio-rdm-records, invenio-vocabularies.
- Public roadmap updates

## 0.5.2 (2025-05-29)

- Added a new CLI command to allow admins to bulk update a single metadata field
  to a single new fixed value for every record in a collection.
- Added public roadmap to the documentation.

## 0.5.1 (2025-05-13)

- Removed BETA status from the site.
  - Also changed the welcome email templates to remove the BETA status.
- Upload form
  - Improved validation of the AdditionalTitlesField and
    AdditionalDescriptionsField.
- Bug fixes
  - Improved the search used by the "My Works" dashboard tab.
  - Fixed bugs in upload form error handling.
  - Fixed minor layout issues in the upload form.
  - Fixed a bug where the languages field was not being populated correctly from
    the client-side form state.
  - Updated the language subfield of AdditionalTitlesField and
    AdditionalDescriptionsField to use a new SingleLanguageSelector component
    that also populates and preserves the value properly from the client-side
    form state.
- Themeing
  - Minor tweaks to the alignment in AdditionalDescriptionsField
- Testing
  - Added new jest tests for upload form validation, the languages field, the
    access rights field, and the additional descriptions and additional titles
    fields.
- Documentation
  - Added developer documentation of workflow for adding a new custom extension
    to KCWorks.

## 0.5.0-beta13 (2025-05-05)

- Dashboard
  - Added a new "My Works" dashboard tab that links to a search for works the
    user has contributed to.
  - Reworded other tabs to be clearer about what they contain.
- Bug fixes
  - Fixed missing "email" scheme for contributor identifiers.
  - Fixed bug where users with permissions couldn't see the action buttons to
    manage collections with editing restrictions on the detail page.
  - Addressed complaints about non-primary contributors being displayed in the
    creators list under the detail page work title by truncating that list to
    the first three contributors. The full list is still displayed on the
    "Contributors" tab. Work owners can adjust the creators order on the upload
    form to determine which three contributors appear first.
- Testing
  - Added a new Github Actions workflow to run Ghost Inspector tests on the
    staging and production sites.
- Documentation
  - Minor documentation fixes.

## 0.4.0-beta12 (2025-04-30)

- Per-field editing permissions for collections, along with UI for managing
  them.
  - Before publishing to a collection or adding a work to a collection:
    - Alerts users when a collection has editing restrictions for some fields.
    - Alerts users when a collection will restrict removal of a work from the
      collection once it is published.
    - Confirms the user's acceptance of the collection's editing restrictions
      before publishing or submitting a request.
  - After publishing or submitting a request:
    - Displays appropriate reminders to users with the appropriate permissions
      to manage the collection.
    - Displays error messages if the user attempts to edit restricted fields on
      the upload form.
    - Displays a warning if the user attempts to remove a work from a collection
      that has restricted work removal.
- Bug fixes
  - Fixed a bug where an ORCID id was not accepted if it was formatted as a URL.
    These will not be accepted by the upload form.
  - Style fixes for some upload form widgets.
- Stability
  - Major refactoring of the upload form error handling and error messages. This
    includes more reliable integration of client-side validation with
    server-side validation.
  - Major refactoring of the detail page to make state management more robust
    and maintainable.
  - Project reorganization to move main project files (pyproject.toml, etc.) to
    the root directory.
- Documentation
  - Restructured the documentation for better navigation.
  - Added documentation for content moderation for admins.
  - Added documentation of known issues.
  - Added documentation of the new per-field editing permissions for
    collections.
  - Added more developer documentation, including updated installation
    instructions for python3.12 and uv.
  - Added sphinx-copybutton to make it easier to copy code blocks from the
    documentation.
- Build
  - Updated to use python3.12 and node 20.
  - Updated the build system to use uv for dependency management.
  - Added a mypy type-checking step to the test suite.
  - Added a step to build the documentation and compile the translations to the
    test suite.
- Testing
  - Added the beginnings of a jest test suite for frontend code and added it to
    the test suite run on Github Actions.

## 0.3.8-beta11 (2025-03-14)

- File Uploads
  - Fixed a bug causing large file uploads to fail.
  - Partially fixed a bug causing some parallel file uploads to fail. (A
    complete fix will require changes to InvenioRDM.)
  - Added a button to allow deleting files (and so retrying them) when an upload
    has failed.
  - Minor UI improvements to the upload form file upload widget:
    - layout improvements for the file list
    - changed the "pending" label to "failed" when a file's content upload has
      failed.
    - added a note advising against parallel uploads of large files
    - added a flag in the file list if a file type cannot be previewed
- Search
  - Added a note to the subjects widget of the upload form to advise users to
    select a subject category.
- Documentation
  - Some improvements to the developer documentation.
- Testing
  - Several improvements to the test suite allowing the tests to pass on Github
    as well as locally.
- Server
  - Upgraded the nginx server to version 1.27.4
  - Added automated building of the kcworks-frontend docker image on push to
    each branch, just as with the main kcworks image.

## 0.3.7-beta10 (2025-03-01)

- Importer
  - Added email notifications to the owners of records imported using the new
    importer API.
  - Added a new API flag to disable these email notifications.

## 0.3.6-beta9 (2025-02-25)

- Importer
  - Added a new streamlined importer API.
- Remote user data service
  - Fixed bug where user profile data was not being updated because comparison
    with initial data was not being made correctly.
  - Improved handling of timeout errors when fetching data from the remote
    source.
- Documentation
  - Added documentation for the new importer API.
  - Improved documentation for other API endpoints and metadata fields.
  - Added documentation of InvenioRDM service architecture for developers.
- Email notifications
  - Improved formatting of moderation email notifications for first
    uploads/publications.
- Testing
  - Extensive improvements to the test suite, including new tests for the new
    importer API and remote user data service.
  - Added workflow to run tests on Github
- User data sync
  - Fixed several bugs in the user data sync process.
  - Added cli commands to fetch KCWorks user and group data
- Search provisioning
  - Fixed bugs in search provisioning and implemented new tests.
- Export menu
  - Fixed a bug preventing the export menu from working on the detail page.
- Large uploads
  - Raised max content length for large uploads.
- Account linking
  - Now can link existing KCWorks accounts to KC accounts on login based on
    email address, ORCID id, or KC username.

## 0.3.5-beta8 (2025-01-10)

- Dashboard works search
  - Fixed the bug that broke works searching from the dashboard.

## 0.3.4-beta7 (2025-01-09)

- Upload form collection selector
  - Fixed bug in collection selection modal where search results were always
    sorted by "newest" instead of "bestmatch" and so were useless for large
    result sets (original fix only worked in detail page)
- Documentation
  - Moved documentation from README.md and site/CHANGES.md into a static
    documentation site to be served by Github Pages.
  - Added more documentation for cli commands,
    metadata/identifiers/vocabularies, installation, and version control.
- Build system
  - Pinned the version of invenio-logging to less than 2.1.2 to avoid a webpack
    build conflict.

## 0.3.3-beta6 (2024-12-18)

- Names
  - Added the infrastructure to customize the division of users' names into
    parts so that it can be divided as desired when, e.g., the user's name is
    being auto-filled in the name fields of the upload form. This involves
    - a new "name_parts_local" field to the user profile schema. This field
      contains the user's name parts if they have been modified within the
      KCWorks system. This is sometimes necessary when the user data synced from
      the remote user data service does not divide the user's name correctly.
    - a cli command to update the user's name parts.
    - a new "names" js module that contains functions to get the user's full
      name, full name in inverted order, family name, and given name from the
      user's name parts.
    - updates to the CreatibutorsField component to use the new "names" js
      module and the customized name parts if they are present in a user's
      profile.
- Detail page
  - Added missing aria-label properties for accessibility
- Collections
  - Fixed wording of empty results message for collection members search
    - Previously, the empty results message used "community" instead of
      "collection".
  - Tweaks to layout of collection detail page header
- Remote user data service
  - Fixed bug where user profile data was not being updated because comparison
    with initial data was not being made correctly. This means that, among other
    things, ORCID ids will now be added correctly when the user chooses "add
    self" on the upload form.

## 0.3.2-beta5 (2024-12-11)

- Added Bluesky sharing option to detail page
- Fixed line wrapping of long values in record sidebar details
- Added OpenGraph image metadata property to record detail page
  - This allows social media platforms to display the KCWorks logo instead of a
    random image they might find on the page.

## 0.3.1-beta4 (2024-12-10)

- Added sort options for publication date to record search
  - This allows users to sort records by the date they were published.
  - It also allows publication-date sorting in API requests to the search API.
    Among other things, this allows users' KC profiles to display records in
    publication date order.
- Community selection modal bug fixes
  - This affects the modal that appears both during record submission on the
    upload form and during collection management on the detail page.
  - Fixed the sort order of search results in the modal. These were being sorted
    by record creation date, leading to a confusing sort order. It now sorts by
    "best match". This allows, e.g., "Knowledge Commons" to find the main KC
    collection.
  - Also fixed the handling of '/' in the search query string. This allows,
    e.g., "ARLIS/NA" to find the ARLIS/NA collection, where previously it would
    produce an error.

## 0.3.0-beta3 (2024-11-30)

- Record detail page
  - Added ui for collection management
    - A new menu appears in the detail page sidebar when a user has permission
      to edit a record. This allows users to manage the record's collections
      right from the detail page.
    - With this menu users can now
      - submit a request to have an existing published record added to a
        collection.
      - add a record to multiple collections
      - remove a record from some or all of its collections
      - view pending collection submissions for the record
    - change which collection appears as the primary collection for the record
      (i.e., the collection whose logo appears in the record's detail page
      sidebar)
  - Refactored record management menu
  - Refactored all sidebar menus (including the record management menu) to allow
    accessible keyboard navigation
  - Fixed display of event metadata
  - Added display for work doi as well as version doi
    - Each record has at least two DOIs: a work DOI and a version DOI. The work
      DOI is the DOI for the record as a whole. It always points to the most
      recent version of the work, even if the user creates new versions in the
      future. The other identifier is the version DOI, which will always point
      to the specific version of the work that the user is currently viewing.
      Previously, only the version DOI was displayed, which could be confusing
      if the user created a new version of the work.

- Upload form
  - Added proper messages to collections widget for published records
    - since collections for published records are now managed from the detail
      page, the collections widget now displays messages to users pointing them
      to the detail page to manage collections.
  - Added clearer titles to form when editing an existing record or creating a
    new version
    - Previously, the form would display "Editing Published Record" both when
      editing the metadata of an existing published version _and_ when creating
      a new version. The header now displays "Creating New Version" when
      creating a new version, and "Editing Published Record" when editing the
      metadata of an existing published version.
  - Changed default publisher from "unknown" to "Knowledge Commons"
    - Previously, the default publisher was "unknown". This was especially
      confusing for resource types where the publisher field is hidden on the
      upload form. Now, the default publisher is "Knowledge Commons".

- Solved collection links bug with custom routes
  - This is a back-end technical fix that should not be visible to users.
