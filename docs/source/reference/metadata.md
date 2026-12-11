(metadata-schema-vocabularies-and-identifiers)=

# Metadata Schema, Vocabularies, and Identifiers

The metadata schema for KCWorks records is based on the core InvenioRDM
adaptation of the DataCite metadata, defined in the `invenio-rdm-records`
package and documented
[here](https://inveniordm.docs.cern.ch/reference/metadata/). InvenioRDM also
includes a number of optional metadata fields which have been enabled in
KCWorks, documented
[here](https://inveniordm.docs.cern.ch/reference/metadata/#optional-fields).
KCWorks also adds some additional fields beyond these core and optional
InvenioRDM fields.

This section complements the InvenioRDM metadata documentation by providing:

1. A full example of a KCWorks record metadata object
2. A list of the [controlled vocabularies](#controlled-vocabularies) and
   [identifier schemes](#identifier-schemes) supported by KCWorks
3. A [listing of the core InvenioRDM schema fields](#core-inveniordm-fields),
   with links to the upstream documentation
4. Discussion of how some of the standard InvenioRDM metadata fields are used in
   KCWorks
5. A list of the custom metadata fields KCWorks adds to the base InvenioRDM
   schema

## Required and recommended fields

Only four fields are actually required in order to create a KCWorks Invenio
document:

- Title (`metadata.title`)
- Resource type (`metadata.resource_type`, see
  [resource types](#vocab-resource-types))
- Publication date (`metadata.publication_date`)
- Creators (`metadata.creators` with at least one creator)

For the `textDocument-journalArticle` resource type, the deposit form also
requires the journal title (`custom_fields.journal:journal.title`).

It is also highly recommended to provide at least:

- Language (`metadata.languages`, see [languages](#vocab-languages))
- Description (`metadata.description` with an abstract)
- Rights (`metadata.rights` with a [license](#vocab-licenses) for the material)
- Subjects (`metadata.subjects` with a list of subjects from the
  [FAST](#vocab-fast) subject terms)
- Keywords (`custom_fields.kcr:user_defined_tags` with any free-text keywords
  that do not have equivalent FAST terms)

And, of course, uploaders are encouraged to fill in as many other metadata
fields as necessary to provide full information about the material being
deposited.

```{important}
**Please include `kc_username` and `orcid` identifiers for creators and
contributors.** Add a `kc_username` identifier for every person who is a KC
member, and an `orcid` identifier for as many people as possible. These
identifiers are what allow KCWorks to connect a person with their records and to
integrate those records with other parts of Knowledge Commons. For example, they
are how the works a person has contributed to are displayed on their KC Profile
page. A name alone is only text and cannot reliably be linked to a person.
```

## Example metadata record

### JSON object for record creation

What follows is an example of a complete metadata record (JSON object) used to
create a KCWorks record. The various fields and their possible values are
described in the sections below.

Note that no single actual record would include all of these fields. The example
is provided to illustrate the structure of the metadata record and the sort of
values that are valid for each field.

```json
{
  "custom_fields": {
    "code:codeRepository": "https://github.com/my-project",
    "code:programmingLanguage": [{ "id": "python" }],
    "code:developmentStatus": { "id": "active" },
    "journal:journal": {
      "title": "My Journal Title",
      "issue": "2",
      "volume": "8",
      "pages": "123-456",
      "issn": "0378-5955"
    },
    "imprint:imprint": {
      "title": "My Book Title",
      "pages": "458",
      "isbn": "0-06-251587-X",
      "place": "Lagos",
      "edition": "3"
    },
    "meeting:meeting": {
      "dates": "October 2022",
      "place": "Michigan State University",
      "title": "Fall 2022 Meeting of the Humanities Commons Working Group",
      "acronym": "MET",
      "url": "https://myevent.org",
      "session": "VI",
      "session_part": "1"
    },
    "kcr:ai_usage": {
      "ai_used": true,
      "ai_description": "I used ChatGPT to generate the references."
    },
    "kcr:book_series": [
      {
        "series_title": "My series",
        "series_volume": "8"
      }
    ],
    "kcr:commons_domain": "hcommons.org",
    "kcr:course_title": "My course",
    "kcr:discipline": "Education",
    "kcr:edition": "2nd",
    "kcr:institution_department": "Education",
    "kcr:media": ["printed paper"],
    "kcr:meeting_organization": "Humanities Commons",
    "kcr:notes": "These are some notes about the deposit not intended for the public record.",
    "kcr:project_title": "My project",
    "kcr:publication_url": "https://mycourse.org",
    "kcr:sponsoring_institution": "MSU",
    "kcr:submitter_email": "jane.doe@hcommons.org",
    "kcr:submitter_username": "janedoe",
    "kcr:volumes": {
      "total_volumes": "8",
      "volume": "1"
    },
    "kcr:user_defined_tags": ["Access", "Digital humanities", "Collaboration"]
  },
  "metadata": {
    "resource_type": {
      "id": "instructionalResource-syllabus"
    },
    "creators": [
      {
        "person_or_org": {
          "name": "Doe, Jane",
          "type": "personal",
          "given_name": "Jane",
          "family_name": "Doe",
          "identifiers": [
            {
              "scheme": "orcid",
              "identifier": "0000-0001-2345-6789"
            }
          ]
        },
        "role": {
          "id": "author"
        },
        "affiliations": [{ "name": "Michigan State University" }]
      }
    ],
    "title": "A Syllabus for a Digital Pedagogy Course",
    "additional_titles": [
      {
        "title": "Teaching in the Age of AI",
        "type": { "id": "subtitle" },
        "lang": { "id": "eng" }
      }
    ],
    "publisher": "KCWorks",
    "publication_date": "2018/2020-09",
    "subjects": [
      {
        "id": "http://id.worldcat.org/fast/958235",
        "subject": "History",
        "scheme": "FAST-topical"
      },
      {
        "id": "http://id.worldcat.org/fast/1086436",
        "subject": "Race",
        "scheme": "FAST-topical"
      },
      {
        "id": "http://id.worldcat.org/fast/966892",
        "subject": "Identity (Psychology)",
        "scheme": "FAST-topical"
      }
    ],
    "contributors": [
      {
        "person_or_org": {
          "name": "John Doe",
          "type": "personal",
          "given_name": "John",
          "family_name": "Doe",
          "identifiers": [
            {
              "scheme": "orcid",
              "identifier": "0000-0001-2345-6780"
            }
          ]
        },
        "role": { "id": "other" },
        "affiliations": [{ "name": "Michigan State University" }]
      }
    ],
    "dates": [
      {
        "date": "2025-01-01",
        "type": { "id": "other" },
        "description": "The date when the syllabus was made available."
      }
    ],
    "formats": ["application/pdf"],
    "languages": [{ "id": "eng" }],
    "identifiers": [
      {
        "identifier": "https://example.com/syllabus",
        "scheme": "url"
      }
    ],
    "related_identifiers": [
      {
        "identifier": "10.1234/foo.bar",
        "scheme": "doi",
        "relation_type": { "id": "iscitedby" },
        "resource_type": { "id": "dataset" }
      }
    ],
    "sizes": ["11 pages", "32 x 24 cm"],
    "version": "v1.0",
    "rights": [
      {
        "id": "cc-by-nc-4.0",
        "description": {
          "en": "Allows re-distribution and re-use of a licensed work on the condition that the creator is appropriately credited and that the re-use is not for commercial purposes."
        },
        "link": "https://creativecommons.org/licenses/by-nc/4.0/legalcode"
      }
    ],
    "description": "<h1>A description</h1> <p>with HTML tags</p>",
    "additional_descriptions": [
      {
        "description": "Some additional description about the methods involved in the syllabus.",
        "type": {
          "id": "methods",
          "title": {
            "de": "Technische Informationen",
            "en": "Technical info"
          }
        },
        "lang": { "id": "eng", "title": { "en": "English" } }
      }
    ],
    "locations": {
      "features": [
        {
          "geometry": {
            "type": "Point",
            "coordinates": [-32.94682, -60.63932]
          },
          "place": "test location place",
          "description": "test location description",
          "identifiers": [
            { "identifier": "12345abcde", "scheme": "wikidata" },
            { "identifier": "12345abcde", "scheme": "geonames" }
          ]
        }
      ]
    },
    "funding": [
      {
        "funder": {
          "id": "00k4n6c32"
        },
        "award": {
          "identifiers": [
            {
              "identifier": "https://sandbox.zenodo.org/",
              "scheme": "url"
            }
          ],
          "number": "111023",
          "title": {
            "en": "Launching of the research program on meaning processing"
          }
        }
      }
    ]
  },
  "access": {
    "record": "public",
    "files": "restricted",
    "embargo": {
      "active": true,
      "until": "2029-01-01",
      "reason": "Publisher requires embargo."
    }
  }
}
```

### JSON object retrieved from the record API

The JSON object retrieved from the record API shares the same basic structure as
the JSON object used to create the record, except that it includes a number of
additional fields. Some properties are also filled out with additional details
(e.g., readable titles for licenses, etc.)

(controlled-vocabularies)=

## Controlled Vocabularies

This section describes the controlled vocabularies used for record metadata. The
[resource type](#vocab-resource-types) and
[creator/contributor role](#vocab-roles) vocabularies are documented in their
own sections following below. Vocabulary files that live in this repository are
linked on the `main` branch on GitHub. Vocabulary files that come from KCWorks'
fork of `invenio-rdm-records` are linked on that fork's `local-working` branch.

### Subject headings

(vocab-fast)=

#### FAST

The FAST controlled vocabulary
(https://www.oclc.org/research/areas/data-science/fast.html) is used for the
`subjects` field. See the [metadata.subjects](#metadata-subjects) section for
more information about how to include FAST subjects in a KCWorks record.

(vocab-homosaurus)=

#### Homosaurus

The FAST vocabulary is augmented in KCWorks by the Homosaurus vocabulary
(https://homosaurus.org/) for subjects related to sexuality and gender identity.
See the [metadata.subjects](#metadata-subjects) section for information about
how to include Homosaurus subjects in a KCWorks record.

(vocab-languages)=

### Languages

The `metadata.languages` field takes ids from the `languages` vocabulary, sent
as objects (e.g., `{ "id": "eng" }`). The ids are three-letter
[ISO 639-3](https://iso639-3.sil.org/) codes. The vocabulary has 7,847 entries,
each with an English `title` and, where one exists, the two-letter ISO 639-1
code in `props.alpha_2`.

Source file: [languages.yaml][languages-file]

(vocab-licenses)=

### Licenses

The `metadata.rights` field takes ids from the `licenses` vocabulary. KCWorks
loads its own list of 419 licenses, which takes priority over the default
InvenioRDM list. Each license has an `id`, an English title, and optionally a
description, icon, tags, URL, SPDX scheme, and OSI approval status.

Source file: [licenses.csv][licenses-file]

(vocab-title-types)=

### Title types

The `type` of each entry in `metadata.additional_titles` is a title type id,
sent as an object (e.g., `{ "id": "subtitle" }`). KCWorks uses its own five-term
vocabulary:

| id                  | Label                        |
| ------------------- | ---------------------------- |
| `alternative-title` | Alternative title            |
| `primary-stripped`  | Primary title, html stripped |
| `subtitle`          | Subtitle                     |
| `translated-title`  | Translated title             |
| `other`             | Other                        |

The `primary-stripped` type marks an alternate copy of the primary title
(`metadata.title`) with HTML and other markup stripped, to facilitate machine
analysis of the text. KCWorks does not create these copies automatically. Staff
or import tools add them by hand through the API, and depositors should not add
them.

Source file: [title_types.yaml][title-types-file]

(vocab-description-types)=

### Description types

The `type` of each entry in `metadata.additional_descriptions` is a description
type id, sent as an object (e.g., `{ "id": "abstract" }`). KCWorks uses its own
seven-term vocabulary:

| id                   | Label                              |
| -------------------- | ---------------------------------- |
| `abstract`           | Abstract                           |
| `acknowledgements`   | Acknowledgements                   |
| `methods`            | Methods                            |
| `primary-stripped`   | Primary description, html stripped |
| `series-information` | Series information                 |
| `table-of-contents`  | Table of contents                  |
| `technical-info`     | Technical info                     |
| `other`              | Other                              |

The `primary-stripped` type marks an alternate copy of the primary description
(`metadata.description`) with HTML and other markup stripped, to facilitate
machine analysis of the text. KCWorks does not create these copies
automatically. Staff or import tools add them by hand through the API, and
depositors should not add them.

Source file: [description_types.yaml][description-types-file]

(vocab-date-types)=

### Date types

The `type` of each entry in `metadata.dates` is a date type id, sent as an
object (e.g., `{ "id": "issued" }`). The vocabulary comes from InvenioRDM and
matches the terms of DataCite's [dateType][datacite-date-type] list:

| id            | Label       |
| ------------- | ----------- |
| `accepted`    | Accepted    |
| `available`   | Available   |
| `collected`   | Collected   |
| `copyrighted` | Copyrighted |
| `created`     | Created     |
| `issued`      | Issued      |
| `other`       | Other       |
| `submitted`   | Submitted   |
| `updated`     | Updated     |
| `valid`       | Valid       |
| `withdrawn`   | Withdrawn   |

Source file: [date_types.yaml][date-types-file]

(vocab-relation-types)=

### Relation types

The `relation_type` of each entry in `metadata.related_identifiers` is a
relation type id, sent as an object (e.g., `{ "id": "iscitedby" }`). The
vocabulary comes from InvenioRDM. It has 34 terms, each mapped to a value of
DataCite's [relationType][datacite-relation-type] list:

| id                    | Label                  | DataCite relation type |
| --------------------- | ---------------------- | ---------------------- |
| `iscitedby`           | Is cited by            | IsCitedBy              |
| `cites`               | Cites                  | Cites                  |
| `issupplementto`      | Is supplement to       | IsSupplementTo         |
| `issupplementedby`    | Is supplemented by     | IsSupplementedBy       |
| `iscontinuedby`       | Is continued by        | IsContinuedBy          |
| `continues`           | Continues              | Continues              |
| `isdescribedby`       | Is described by        | IsDescribedBy          |
| `describes`           | Describes              | Describes              |
| `hasmetadata`         | Has metadata           | HasMetadata            |
| `ismetadatafor`       | Is metadata for        | IsMetadataFor          |
| `hasversion`          | Has version            | HasVersion             |
| `isversionof`         | Is version of          | IsVersionOf            |
| `isnewversionof`      | Is new version of      | IsNewVersionOf         |
| `ispreviousversionof` | Is previous version of | IsPreviousVersionOf    |
| `ispartof`            | Is part of             | IsPartOf               |
| `haspart`             | Has part               | HasPart                |
| `ispublishedin`       | Is published in        | IsPublishedIn          |
| `isreferencedby`      | Is referenced by       | IsReferencedBy         |
| `references`          | References             | References             |
| `isdocumentedby`      | Is documented by       | IsDocumentedBy         |
| `documents`           | Documents              | Documents              |
| `iscompiledby`        | Is compiled by         | IsCompiledBy           |
| `compiles`            | Compiles               | Compiles               |
| `isvariantformof`     | Is variant form of     | IsVariantFormOf        |
| `isoriginalformof`    | Is original form of    | IsOriginalFormOf       |
| `isidenticalto`       | Is identical to        | IsIdenticalTo          |
| `isreviewedby`        | Is reviewed by         | IsReviewedBy           |
| `reviews`             | Reviews                | Reviews                |
| `isderivedfrom`       | Is derived from        | IsDerivedFrom          |
| `issourceof`          | Is source of           | IsSourceOf             |
| `isrequiredby`        | Is required by         | IsRequiredBy           |
| `requires`            | Requires               | Requires               |
| `isobsoletedby`       | Is obsoleted by        | IsObsoletedBy          |
| `obsoletes`           | Obsoletes              | Obsoletes              |

Source file: [relation_types.yaml][relation-types-file]

(vocab-funders)=

### Funders (ROR)

The `funder` of each entry in `metadata.funding` takes an id from the `funders`
vocabulary, sent as an object (e.g., `{ "id": "00k4n6c32" }`). Funder ids are
[ROR](https://ror.org/) ids (see the
[ROR identifier scheme](#identifier-scheme-ror)). Only ids from this vocabulary
are accepted. A funder with no vocabulary entry can be given by `name` instead.
Vocabulary entries also carry other identifiers, such as FundRef DOIs, but these
cannot be used as a record's funder id (see
[Funders identifier schemes](#identifier-scheme-funders)). Awards are described
under [Awards](#vocab-awards).

The full vocabulary is loaded from the ROR data dump and refreshed weekly by the
`process_ror_funders` job (see step 5 of the
[installation guide](../setup/installation.md)). `invenio rdm-records fixtures`
also loads a bundled sample of 21 funders. The sample is small. The weekly ROR
import adds the rest.

Source file (bundled sample): [funders.yaml][funders-file]

(vocab-awards)=

### Awards (OpenAIRE and CORDIS)

The `award` of each entry in `metadata.funding` takes an id from the `awards`
vocabulary, sent as an object. Award ids have the form
`<funder ROR id>::<award code>`, where the funder id comes from the
[funders vocabulary](#vocab-funders). An award that is not in the vocabulary can
be given instead as an object with `title`, `number`, and `identifiers`, as in
the example record above.

The vocabulary is loaded from OpenAIRE Graph project data
(https://graph.openaire.eu/) by the `import_awards_openaire` job. The
`update_awards_cordis` job then adds details for European Commission projects
from CORDIS (https://cordis.europa.eu/). Both jobs run weekly (see step 5 of the
[installation guide](../setup/installation.md)). The bundled fixture file is
empty, so the vocabulary has no entries until the first import has run.

OpenAIRE funder prefixes are mapped to ROR ids by the
`VOCABULARIES_AWARDS_OPENAIRE_FUNDERS` setting, which extends the upstream
mapping with additional funders.

Source files: [awards.yaml][awards-file] (bundled, empty) and
[config/vocabularies.py][vocab-config-file] (funder prefix mapping)

(vocab-affiliations)=

### Affiliations (ROR)

The `affiliations` of a creator or contributor can be given as free-text names
or as ids from the `affiliations` vocabulary, sent as objects (e.g.,
`{ "id": "01ggx4157" }`). Affiliation ids are [ROR](https://ror.org/) ids (see
the [ROR identifier scheme](#identifier-scheme-ror)). See
[creators and contributors](#metadata-creators-metadata-contributors) for the
fields that use them.

The full vocabulary is loaded from the ROR data dump and refreshed weekly by the
`process_ror_affiliations` job (see step 5 of the
[installation guide](../setup/installation.md)). `invenio rdm-records fixtures`
also loads a bundled sample of 17 organizations. The weekly ROR import adds the
rest.

Source file (bundled sample): [affiliations_ror.yaml][affiliations-file]

(vocab-programming-languages)=

### Programming languages

The `custom_fields["code:programmingLanguage"]` field takes a list of ids from
the `code:programmingLanguages` vocabulary, sent as objects (e.g.,
`[{ "id": "python" }]`). The vocabulary has 706 entries, each with an English
`title`. Ids are lowercase versions of the language name, with spaces replaced
by underscores (e.g., `python`, `c++`, `kaitai_struct`). Look an id up in the
source file rather than guessing it. The deposit form's autocomplete queries the
vocabulary at `/api/vocabularies/code:programmingLanguages`.

See also the [code:\* fields](#code-fields).

Source file: [programming_languages.yaml][programming-languages-file]

(vocab-development-status)=

### Development status

The `custom_fields["code:developmentStatus"]` field takes a single id from the
`code:developmentStatus` vocabulary, sent as an object (e.g.,
`{ "id": "active" }`). The vocabulary uses the project statuses defined by
[repostatus.org](https://www.repostatus.org/), as referenced by CodeMeta. It has
8 terms:

- `concept` (Concept): Minimal or no implementation has been done yet, or the
  repository is only intended to be a limited example, demo, or
  proof-of-concept.
- `wip` (Wip): Initial development is in progress, but there has not yet been a
  stable, usable release suitable for the public.
- `suspended` (Suspended): Initial development has started, but there has not
  yet been a stable, usable release; work has been stopped for the time being
  but the author(s) intend on resuming work.
- `abandoned` (Abandoned): Initial development has started, but there has not
  yet been a stable, usable release; the project has been abandoned and the
  author(s) do not intend on continuing development.
- `active` (Active): The project has reached a stable, usable state and is being
  actively developed.
- `inactive` (Inactive): The project has reached a stable, usable state but is
  no longer being actively developed; support/maintenance will be provided as
  time allows.
- `unsupported` (Unsupported): The project has reached a stable, usable state
  but the author(s) have ceased all work on it. A new maintainer may be desired.
- `moved` (Moved): The project has been moved to a new location, and the version
  at that location should be considered authoritative. This status should be
  accompanied by a new URL.

See also the [code:\* fields](#code-fields).

Source file: [development_status.yaml][development-status-file]

[datacite-date-type]:
  https://datacite-metadata-schema.readthedocs.io/en/4.5/appendices/appendix-1/dateType/
[datacite-relation-type]:
  https://datacite-metadata-schema.readthedocs.io/en/4.5/appendices/appendix-1/relationType/
[languages-file]:
  https://github.com/MESH-Research/invenio-rdm-records/blob/local-working/invenio_rdm_records/fixtures/data/vocabularies/languages.yaml
[licenses-file]:
  https://github.com/MESH-Research/knowledge-commons-works/blob/main/app_data/vocabularies/licenses.csv
[title-types-file]:
  https://github.com/MESH-Research/knowledge-commons-works/blob/main/app_data/vocabularies/title_types.yaml
[description-types-file]:
  https://github.com/MESH-Research/knowledge-commons-works/blob/main/app_data/vocabularies/description_types.yaml
[date-types-file]:
  https://github.com/MESH-Research/invenio-rdm-records/blob/local-working/invenio_rdm_records/fixtures/data/vocabularies/date_types.yaml
[relation-types-file]:
  https://github.com/MESH-Research/invenio-rdm-records/blob/local-working/invenio_rdm_records/fixtures/data/vocabularies/relation_types.yaml
[funders-file]:
  https://github.com/MESH-Research/invenio-rdm-records/blob/local-working/invenio_rdm_records/fixtures/data/vocabularies/funders.yaml
[awards-file]:
  https://github.com/MESH-Research/invenio-rdm-records/blob/local-working/invenio_rdm_records/fixtures/data/vocabularies/awards.yaml
[vocab-config-file]:
  https://github.com/MESH-Research/knowledge-commons-works/blob/main/site/kcworks/config/vocabularies.py
[affiliations-file]:
  https://github.com/MESH-Research/invenio-rdm-records/blob/local-working/invenio_rdm_records/fixtures/data/vocabularies/affiliations_ror.yaml
[programming-languages-file]:
  https://github.com/MESH-Research/invenio-rdm-records/blob/local-working/invenio_rdm_records/fixtures/data/vocabularies/contrib/codemeta/programming_languages.yaml

[development-status-file]:
https://github.com/MESH-Research/invenio-rdm-records/blob/local-working/invenio_rdm_records/fixtures/data/vocabularies/contrib/codemeta/development_status.yaml

(vocab-resource-types)=

## Resource types

As an open repository that serves a multidisciplinary audience, KCWorks uses a
custom vocabulary of resource types designed (a) to support the wide variety of
scholarly materials we accept and (b) to facilitate ease of use for depositors.
The terms in this vocabulary are mapped to DataCite's
[resourceTypeGeneral](https://schema.datacite.org/meta/kernel-4.4/doc/DataCite_Schema_v4.4.pdf)
vocabulary and a number of other resource type vocabularies (COAR, CSL, EUREPO,
Schema.org). This allows correct export of metadata to DataCite and in other
metadata formats.

InvenioRDM employs a hierarchical structure of resource types, each of which has
a number of subtypes. In KCWorks the 8 top-level resource types are:

- audiovisual
- dataset
- image
- instructionalResource
- presentation
- software
- textDocument
- other

We selected these top-level types in part to allow division of the many subtypes
into manageable groups. This allows us to provide a wide range of resource types
while also allowing users to easily find the resource type that best fits their
deposit.

Beneath these top-level types are a number of subtypes, which are listed below.
Where the DataCite schema allows free-text, arbitrary subtypes, we have followed
InvenioRDM's approach of using a controlled vocabulary of subtypes. Where our
list of top-level types is short, we have erred on the side of including more
subtypes. Again, this allows us to support a wide range of materials without
forcing them to choose a subtype that does not fit. It also allows us to tailor
the user interface of the upload form to the specific subtype of the record
being deposited, preventing the confusion and overwhelm of users being presented
with many metadata fields which are not relevant to their material.

The following is the complete list of KCWorks resource types with their
subtypes. This list may be expanded in the future.

- audiovisual
  - documentary
  - interviewRecording
  - musicalRecording
  - other
  - performance
  - podcastEpisode
  - audioRecording
  - videoRecording
- dataset
- image
  - chart
  - diagram
  - figure
  - map
  - visualArt
  - photograph
  - other
- instructionalResource
  - curriculum
  - lessonPlan
  - syllabus
  - other
- presentation
  - conferencePaper
  - conferencePoster
  - presentationText
  - slides
  - other
- software
  - 3DModel
  - application
  - computationalModel
  - computationalNotebook
  - service
  - other
- textDocument
  - abstract
  - bibliography
  - blogPost
  - book
  - bookSection
  - conferenceProceeding
  - proceedingsPaper
  - dataManagementPlan
  - documentation
  - editorial
  - essay
  - interviewTranscript
  - journal
  - journalArticle
  - legalComment
  - legalResponse
  - magazineArticle
  - monograph
  - musicalNotation
  - newspaperArticle
  - onlinePublication
  - poeticWork
  - preprint
  - proposal
  - report
  - workingPaper
  - review
  - technicalStandard
  - thesis
  - whitePaper
  - other
- other
  - catalog
  - collection
  - event
  - interactiveResource
  - notes
  - patent
  - peerReview
  - physicalObject
  - workflow

Note that (like with the base InvenioRDM resource types), neither the list of
top-level resource types nor the list of subtypes exactly matches the vocabulary
provided by DataCite under
[resourceTypeGeneral](https://datacite-metadata-schema.readthedocs.io/en/4.6/appendices/appendix-1/resourceTypeGeneral/).
Those types are all included in the KCWorks vocabulary--some as top-level types,
some as subtypes. But because we do not follow DataCite in allowing arbitrary
free-text subtypes, we have needed to greatly expand the list of subtypes to
support the wide variety of materials we accept. As mentioned above, however,
each subtype is mapped to a DataCite resourceTypeGeneral value for correct
export to DataCite and other metadata formats.

(vocab-roles)=

## Creator/contributor roles

In keeping with our support for a wide variety of objects and disciplines, our
creator roles are more diverse than just "author," "editor," or "translator."
For contributors we were influenced by the
[CRediT Taxonomy](https://credit.niso.org/), finding ways of recognizing labor
even when the contribution is not immediately visible. Included in both creator
and contributor roles a selection of types taken from the
[Variations Metadata](https://dlib.indiana.edu/projects/variations3/metadata/guide/controlVocabs/contributorRoles.html)
taxonomy, providing the ability to credit those who engage in creative and
musical works.

The complete list of creator/contributor roles is:

- actor
- adaptor
- annotator
- analyst
- arranger
- artisan
- artist
- attributedName
- author
- authorOfIntroduction
- authorOfForeword
- authorOfAfterword
- committeeChair
- choreographer
- cinematographer
- collaborator
- collector
- committeeMember
- composer
- conductor
- consultant
- contactperson
- correspondent
- curator
- datacollector
- datacurator
- datamanager
- dedicatee
- designer
- director
- distributor
- donor
- drafter
- editor
- examiner
- formerOwner
- hostinginstitution
- illustrator
- interviewee
- interviewer
- inventor
- juror
- licensee
- lyricist
- manufacturer
- organizer
- owner
- performer
- photographer
- printer
- producer
- projectOrTeamLeader
- projectOrTeamManager
- projectOrTeamMember
- recording engineer
- referee
- registrationagency
- registrationauthority
- relatedperson
- reporter
- researcher
- researchgroup
- researchParticipant
- rightsholder
- screenplayAuthor
- speaker
- supervisor
- transcriber
- translator
- witness
- workpackageleader
- writerOfAccompanying

Note that where InvenioRDM provides distinct custom vocabularies for creators
and contributors, KCWorks employs a single creator/contributor vocabulary. This
is in keeping with our handling of the
[`creators` and `contributors` fields](#metadata-creators-metadata-contributors),
discussed below.

(identifier-schemes)=

## Identifier Schemes

Several fields allow specifying one or more `identifiers` for the person,
organization, or entity being described. Each identifier is an object with a
`scheme` (the lowercase scheme id listed below) and an `identifier` value, and
the value is checked against the format of its scheme when the record is saved.
The schemes accepted differ from field to field:

| Field                                                                                                | Supported schemes                                                                                          |
| ---------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `pids`                                                                                               | [Works schemes](#identifier-schemes-works) (DOI and OAI only)                                              |
| `metadata.identifiers`, `metadata.related_identifiers`, `metadata.references[].identifiers`          | [Works schemes](#identifier-schemes-works)                                                                 |
| `meeting:meeting.identifiers`                                                                        | [Works schemes](#identifier-schemes-works)                                                                 |
| `metadata.creators[].person_or_org.identifiers`, `metadata.contributors[].person_or_org.identifiers` | [Person and organization schemes](#identifier-schemes-people)                                              |
| `metadata.locations[].identifiers`                                                                   | [Places](#identifier-schemes-places)                                                                       |
| Identifiers of vocabulary entries (affiliations, funders, awards)                                    | [Organization schemes](#identifier-schemes-organizations) and [Funder schemes](#identifier-scheme-funders) |

```{important}
**Please include `kc_username` and `orcid` identifiers for creators and
contributors.** Add a `kc_username` identifier for every person who is a KC
member, and an `orcid` identifier for as many people as possible. These
identifiers are what allow KCWorks to connect a person with their records and to
integrate those records with other parts of Knowledge Commons. For example, they
are how the works a person has contributed to are displayed on their KC Profile
page. A name alone is only text and cannot reliably be linked to a person.
```

(identifier-forms)=

### Accepted forms of identifier values

An identifier value is validated against the format of its scheme and then
normalized before it is stored. Most schemes accept the bare identifier, which
is the recommended form. Some also accept a prefixed or URL form and convert it
to the stored form shown below. A value that does not match its scheme is
rejected with the message "Invalid _scheme_ identifier."

| Scheme                          | Accepted forms                                                                                                                                            | Stored as                |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| `doi`                           | Bare (`10.1234/abc.5`), with a `doi:` prefix, or as a `doi.org` or `dx.doi.org` URL, with or without `https://`                                           | Bare DOI                 |
| `alternate-doi`, `datacite-doi` | Checked like a DOI, so prefixed and URL forms (with or without `https://`) pass validation. Send the bare DOI                                             | As sent (not normalized) |
| `orcid`                         | Hyphenated (`0000-0002-1825-0097`), 16 digits without hyphens, or an `https://orcid.org/` URL. An `orcid:` prefix or a URL without `https://` is rejected | Hyphenated, without URL  |
| `ror`                           | Bare (`02mhbdp94`), or a `ror.org` URL with or without `https://` (`ror.org/02mhbdp94` or `https://ror.org/02mhbdp94`). A `ror:` prefix is rejected       | Bare id                  |
| `url`                           | A complete URL including its protocol (`https://example.org/a`). A URL without a protocol is rejected                                                     | As sent                  |
| `isni`                          | 16 digits, with or without spaces. A URL is rejected                                                                                                      | As sent                  |
| `gnd`                           | Bare (`118540238`), with a `gnd:` prefix, or as a `d-nb.info/gnd/` URL with or without `https://`                                                         | With `gnd:` prefix       |
| `handle`                        | Bare (`20.1000/100`), with an `hdl:` prefix, or as an `hdl.handle.net` URL with or without `https://`                                                     | Bare handle              |
| `arxiv`                         | Bare (`2101.00001`) or with an `arXiv:` prefix. An `arxiv.org` URL is rejected                                                                            | With `arXiv:` prefix     |
| `issn`                          | Eight digits, with or without the hyphen                                                                                                                  | Hyphenated               |
| `eissn`, `lissn`                | Same rule as `issn`: eight digits, with or without the hyphen                                                                                             | As sent (not normalized) |
| `isbn`                          | ISBN-10 or ISBN-13, with or without hyphens                                                                                                               | Hyphenated ISBN-13       |
| `ean13`                         | 13 digits with a valid check digit, no hyphens or spaces (`9780306406157`)                                                                                | As sent                  |
| `istc`                          | 16 characters with a valid check digit; hyphens and spaces are ignored                                                                                    | As sent                  |
| `pmid`                          | Digits, optionally with a `PMID:` prefix                                                                                                                  | Digits only              |
| `ark`                           | With the `ark:/` prefix (`ark:/13030/tf5p30086k`). A URL is rejected                                                                                      | As sent                  |
| `purl`, `urn`                   | A PURL URL beginning `http://` or `https://` (a PURL without a protocol is rejected); a URN beginning `urn:`                                              | As sent                  |
| `lsid`                          | A URN beginning `urn:lsid:` (`urn:lsid:ubio.org:namebank:11815`). An `lsid:` prefix is rejected                                                           | As sent                  |
| `email`                         | A plain address (`name@example.org`)                                                                                                                      | As sent                  |

For the remaining schemes KCWorks accepts any value and stores it as sent:
`kc_username`, `import_user_id`, `hclegacy-pid`, `hclegacy-record-id`,
`import-recid`, `grid`, `crossreffunderid`, `igsn`, `upc`, `w3id`, and `other`.

Identifiers on vocabulary entries, such as the `id` of an affiliation or funder,
are bare ROR ids. See the [affiliations](#vocab-affiliations) and
[funders](#vocab-funders) vocabularies.

(identifier-schemes-works)=

### Works

These schemes are accepted for identifiers in `metadata.identifiers`,
`metadata.related_identifiers`, `metadata.references`, and the `identifiers`
sub-field of `meeting:meeting`. See [Accepted forms](#identifier-forms) for how
each value may be written.

InvenioRDM's default schemes:

| Scheme id          | Label              |
| ------------------ | ------------------ |
| `ark`              | ARK                |
| `arxiv`            | arXiv              |
| `ads`              | Bibcode            |
| `crossreffunderid` | Crossref Funder ID |
| `doi`              | DOI                |
| `ean13`            | EAN13              |
| `eissn`            | EISSN              |
| `grid`             | GRID               |
| `handle`           | Handle             |
| `igsn`             | IGSN               |
| `isbn`             | ISBN               |
| `isni`             | ISNI               |
| `issn`             | ISSN               |
| `istc`             | ISTC               |
| `lissn`            | LISSN              |
| `lsid`             | LSID               |
| `pmid`             | PMID               |
| `purl`             | PURL               |
| `upc`              | UPC                |
| `url`              | URL                |
| `urn`              | URN                |
| `w3id`             | W3ID               |
| `other`            | Other              |

Schemes added by KCWorks (see the [settings file][vocab-config-file]). Existing
records may still carry the deprecated schemes, and they remain valid.

| Scheme id            | Label                               | Status and use                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| -------------------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `alternate-doi`      | Alternate DOI                       | An additional DOI for the same work, minted outside KCWorks. It is included in the DataCite record as an alternate identifier of type `Other`. See [DOI](#identifier-scheme-doi).                                                                                                                                                                                                                                                                |
| `datacite-doi`       | DOI (DataCite)                      | A DOI minted by DataCite that is recorded on the work but is not its primary identifier. It is left out of the DataCite record that KCWorks sends. See [DOI](#identifier-scheme-doi).                                                                                                                                                                                                                                                            |
| `hclegacy-pid`       | Humanities Commons Legacy PID       | **Deprecated.** Set only by the legacy Humanities Commons migration. Do not use for new records.                                                                                                                                                                                                                                                                                                                                                 |
| `hclegacy-record-id` | Humanities Commons Legacy Record ID | **Deprecated.** Set only by the legacy Humanities Commons migration. Do not use for new records.                                                                                                                                                                                                                                                                                                                                                 |
| `import-recid`       | Import record ID                    | **Import only.** The default id provided during import operations, allowing the import tools to recognize a work. Not used for regular depositors. **Where possible these should be UUIDs or some other universally unique identifier to avoid confusion between imports from different sources. If this is impossible, request a prefix from the KCWorks administrators that can be added to the start of each of your project's identifiers.** |

(identifier-scheme-doi)=

#### DOI (primary identifier)

KCWorks (and InvenioRDM) supports the DOI identifier scheme to identify works in
the repository. Note that two DOIs are used to identify each KCWorks record: one
for the current version of the record, and one for the work as a whole
(including all versions). The version-specific DOI is stored in the `pids`
property of the record (`pids.doi`). The work DOI is stored in the
`parent.pids.doi` property of the `parent` object.

##### KCWorks-minted DOIs

KCWorks managed DOIs are minted by DataCite (https://datacite.org/). If no
external DOI is provided at record creation, a version DOI will be freshly
minted with DataCite. For each new version created in KCWorks, an additional
version DOI will be created unless an external one is provided with the new
version's metadata.

```{important}
It is not possible to change the KCWorks-minted DOI used as the PID for a
version after a record has been published. If you intend to use an external DOI
for a record version, be sure to include it in the record metadata prior to the
version's publication.
```

DOIs for parent records are minted when a version DOI is first minted for the
record. Unlike record versions, a record parent can remain without a registered
DOI, and externally minted DOIs cannot be assigned to record parents. If each
version of a record is given an external DOI, its parent record will have an
internal KCWorks identifier but no minted DOI.

A record whose access is set to restricted does not get a DOI when it is
published. KCWorks mints the missing DOIs on a later publication, once the
record is no longer restricted.

For every DOI (version or parent) that DataCite mints on behalf of KCWorks, the
attached metadata is maintained automatically by KCWorks. Changes to the record
will be automatically reflected in the DataCite registrar metadata.

```{important}
This DataCite registration (at least of the parent DOI) is particularly
important for the broader indexing of your work. Some services like OpenAlex
harvest KCWorks record data exclusively through DataCite, and (if you set the
appropriate permissions with ORCID) your ORCID record will also be updated
automatically based on DataCite's records.
```

##### Externally minted DOIs

Additional DOIs minted elsewhere can be attached to a KCWorks record. If
provided at record creation such external DOIs can be used as the record's
primary identifier (in `pids.doi`). Otherwise, they can be added using the
`identifiers` property of the metadata record using the scheme `alternate-doi`.
In both cases, these externally minted DOIs are **not** maintained automatically
by KCWorks. A DOI can be written bare, with a `doi:` prefix, or as a `doi.org`
URL, and a DOI in `pids.doi` or in an identifier with the scheme `doi` is stored
in its bare form. An `alternate-doi` is stored exactly as sent, so give it as a
bare DOI (see [Accepted forms](#identifier-forms)).

KCWorks does not register or update these DOIs, or their metadata, with DataCite
or any other registrar. This includes the landing page URL. When the KCWorks
record changes, the person who uploaded the work must update the DOI's record at
its registrar by hand.

A `datacite-doi` is a DataCite DOI recorded on a work that is not its primary
identifier. The DataCite export leaves out identifiers that map to the DOI type,
because DataCite accepts only the work's own DOI in that position. An
`alternate-doi` is included in the DataCite record as an alternate identifier of
type `Other`, so use that scheme if the DOI should appear in the DataCite
record.

#### OAI (secondary identifier)

KCWorks also supports the OAI identifier scheme. The OAI identifier for a
KCWorks record is stored in the `pids` property of the record (`pids.oai`).

#### Handle (secondary identifier)

KCWorks also supports the Handle identifier scheme (https://handle.net/). The
Handle identifier for a KCWorks record is stored in the `identifiers` property
of the metadata record (`identifiers[0].identifier`) using the scheme `handle`.

(identifier-scheme-issn)=

#### ISSN (secondary identifier)

An ISSN is an eight digit code that identifies a print or electronic newspaper,
journal, magazine, or other periodical. More information on the ISSN can be
found on
[ISSN.org](https://www.issn.org/understanding-the-issn/what-is-an-issn/).

(identifier-scheme-isbn)=

#### ISBN (secondary identifier)

An ISBN (International Standard Book Number) is a ten (pre-2007) or 13 digit
(2007 to present) identifier used to identify both print and electronic
published books. More information on the ISBN can be found on
[ISBN-international.org](https://www.isbn-international.org/content/what-isbn/10).

(identifier-schemes-people)=

### People

These schemes are accepted in the `person_or_org.identifiers` of
`metadata.creators` and `metadata.contributors`, for both personal and
organizational entries. A creator or contributor can have several identifiers,
but each (scheme, value) pair may appear only once.

| Scheme id        | Label          | Source     |
| ---------------- | -------------- | ---------- |
| `kc_username`    | KC member      | KCWorks    |
| `orcid`          | ORCID          | InvenioRDM |
| `isni`           | ISNI           | InvenioRDM |
| `gnd`            | GND            | InvenioRDM |
| `ror`            | ROR            | InvenioRDM |
| `email`          | Email          | KCWorks    |
| `import_user_id` | Import user ID | KCWorks    |

The `email` scheme is described under
[metadata.creators/metadata.contributors](#metadata-creators-metadata-contributors).
The `import_user_id` scheme identifies people and organizations from imports.
Identifiers for external organizations should be provided using the
`import_user_id` scheme. If an importer will create user accounts from these
identifiers, that requires prior approval and configuration with the KCWorks
administrators.

```{warning}
An `import_user_id` must be unique across all imports to avoid confusion between
imports from different sources. Use a UUID, or request a prefix from the KCWorks
administrators to add to the start of each of your project's identifiers.
```

For why `kc_username` and `orcid` matter, see the note at the top of
[Identifier Schemes](#identifier-schemes).

#### ORCID (recommended)

KCWorks (and InvenioRDM) supports the ORCID identifier scheme. The ORCID of the
submitter of the KCWorks record is stored in the `person_or_org.identifiers`
property of the `creators` array
(`creators[0].person_or_org.identifiers.identifier`). A KCWorks user's ORCID id
is also drawn from their KC profile (if they have provided one) and stored in
their system user profile (as `<user_object>.user_profile.identifier_orcid`).

For details on how to use ORCID identifiers in KCWorks, see the section on
[Metadata.creators](#metadata-creators-metadata-contributors) below.

#### KC Username (recommended)

KCWorks also allows the use of Knowledge Commons usernames as identifiers. The
KC username of the submitter of the KCWorks record is stored in the
`person_or_org.identifiers` property of the `creators` array
(`creators[0].person_or_org.identifiers.identifier`) using the scheme
`kc_username`.

For details on how to use KC usernames in KCWorks, see the section on
[Metadata.creators](#metadata-creators-metadata-contributors) below.

#### GND

KCWorks also supports the Integrated Authority File (GND) identifier scheme
(https://www.dnb.de/EN/Professionell/Standardisierung/GND/gnd_node.html). The
GND identifier of the submitter of the KCWorks record is stored in the
`person_or_org.identifiers` property of the `creators` array
(`creators[0].person_or_org.identifiers.identifier`) using the scheme `gnd`.

#### ISNI

KCWorks also supports the ISNI identifier scheme (https://isni.org/). The ISNI
of the submitter of the KCWorks record is stored in the
`person_or_org.identifiers` property of the `creators` array
(`creators[0].person_or_org.identifiers.identifier`) using the scheme `isni`.

(identifier-schemes-organizations)=

### Organizations

(identifier-scheme-ror)=

#### ROR (recommended)

Organization identifiers can appear in the `creators` and `contributors` arrays,
either for organizational creators/contributors or in the `affiliations` array
of a personal creator/contributor. These fields _may_ identify an organization
using its id in Research Organization Registry (https://ror.org/) using the
scheme `ror`, although free text names are also supported. Affiliations can also
be selected from the [affiliations vocabulary](#vocab-affiliations), which is
loaded from ROR.

#### Grid (deprecated)

The Grid (Global Research Identifier Database, https://www.grid.ac/) scheme,
`grid`, was a registry of research organizations that has been superseded by
ROR. It is deprecated and should not be used for new identifiers. It is not
accepted on creators or contributors. It remains valid in `metadata.identifiers`
and the other work-level fields, and on entries of the affiliations and funders
vocabularies.

#### Identifiers on vocabulary entries

Entries in the [affiliations vocabulary](#vocab-affiliations) can carry
identifiers with the schemes `ror`, `grid`, `gnd`, `isni`, `pic`, and `edmo`.
These are read-only: they come from the vocabulary and are not supplied when
creating a record.

#### GND

KCWorks also supports the Integrated Authority File (GND) identifier scheme
(https://www.dnb.de/EN/Professionell/Standardisierung/GND/gnd_node.html) for
organizations using the scheme `gnd`.

(identifier-scheme-funders)=

### Funders

Funders are identified by their ROR ids from the
[funders vocabulary](#vocab-funders). Entries in that vocabulary can carry
identifiers with the schemes `ror`, `grid`, `gnd`, `isni`, and `doi`. Entries in
the [awards vocabulary](#vocab-awards) can carry identifiers with the schemes
`url` and `doi`. These identifiers are read-only: they come from the vocabulary
and are not supplied when creating a record.

#### Funder ids on records

The `funder` of each entry in `metadata.funding` takes the `id` of an entry in
the [funders vocabulary](#vocab-funders), which is the entry's ROR id. Any other
`id` is rejected when the record is saved, and a FundRef DOI (`10.13039/...`)
cannot be used here. A funder object does not accept a `scheme` key. If there is
no matching vocabulary entry, give the funder's `name` instead. FundRef DOIs
appear only on vocabulary entries, not on record funders.

#### OFR (legacy, no longer supported)

The Open Funder Registry (OFR) identifier scheme (`ofr`) is a legacy scheme that
KCWorks no longer supports. The OFR vocabulary has been migrated and merged into
ROR. Use ROR ids to identify funders (see the
[funders vocabulary](#vocab-funders)).

(identifier-schemes-places)=

### Places

The `identifiers` of each entry in `metadata.locations` accept two schemes:

| Scheme id  | Label    | Source     |
| ---------- | -------- | ---------- |
| `wikidata` | Wikidata | InvenioRDM |
| `geonames` | GeoNames | InvenioRDM |

(core-inveniordm-fields)=

## Core InvenioRDM Fields

This section lists the fields of the core InvenioRDM record schema. For each
field we provide direct links to their sections in the [upstream InvenioRDM
metadata reference][rdm-reference], along with links to any KCWorks-specific
documentation if we extend or modify a field's stock behaviour.

### Top-level fields

#### Client-supplied fields

Send these fields when creating or editing a record.

| Field                  | Upstream documentation             | KCWorks documentation                           |
| ---------------------- | ---------------------------------- | ----------------------------------------------- |
| `metadata`             | [Metadata][rdm-metadata]           | [Metadata fields](#metadata-fields)             |
| `pids` (external DOIs) | [External PIDs][rdm-external-pids] | [Identifier schemes](#identifier-schemes-works) |
| `access`               | [Access][rdm-access]               | —                                               |
| `files`                | [Files][rdm-files]                 | —                                               |
| `custom_fields`        | [Custom Fields][rdm-custom-fields] | [KCWorks custom fields](#kcworks-custom-fields) |

#### Server-supplied fields

The server sets these fields. Any value sent for them is ignored.

| Field                                                                                      | Upstream documentation             | KCWorks documentation                                     |
| ------------------------------------------------------------------------------------------ | ---------------------------------- | --------------------------------------------------------- |
| `id`                                                                                       | [Internal PIDs][rdm-internal-pids] | [Record id](#record-id)                                   |
| `pids` (KCWorks-minted DOIs)                                                               | [External PIDs][rdm-external-pids] | [DOI](#identifier-scheme-doi)                             |
| `parent`                                                                                   | [Parent][rdm-parent]               | [`parent` object](#parent-object)                         |
| `versions`, `is_published`, `status`, `revision_id`, `updated`, `links`, `deletion_status` | —                                  | —                                                         |
| `created`                                                                                  | —                                  | {ref}`Overriding the created date <api-override-created>` |
| `stats`                                                                                    | —                                  | {ref}`Usage statistics <api-usage-stats>`                 |
| `tombstone`                                                                                | [Tombstone][rdm-tombstone]         | —                                                         |

(record-id)=

The `id` field is a system field assigned by KCWorks. Any `id` you send is
ignored. It is an arbitrary string that does not follow any external identifier
scheme. Each version of a work has its own record `id`. The same `id` is kept
across that version's drafts and its published record until a new version is
created. A new version is assigned a fresh `id`. The `parent.id` is shared by
all versions of the work. It is reserved with the first draft and registered at
first publication.

(parent-object)=

#### The `parent` object

The `parent` object holds the fields shared by all versions of a work.

Client-supplied properties:

| Field    | Upstream documentation | KCWorks documentation |
| -------- | ---------------------- | --------------------- |
| `review` | [Parent][rdm-parent]   | —                     |

`review` is accepted when a draft is created and opens a review request, such as
a community submission. Responses include it only for users with curate
permission.

Server-supplied properties:

| Field         | Upstream documentation             | KCWorks documentation         |
| ------------- | ---------------------------------- | ----------------------------- |
| `id`          | [Internal PIDs][rdm-internal-pids] | [Record id](#record-id)       |
| `pids`        | [Parent][rdm-parent]               | [DOI](#identifier-scheme-doi) |
| `access`      | [Parent][rdm-parent]               | —                             |
| `communities` | [Parent][rdm-parent]               | —                             |
| `is_verified` | [Parent][rdm-parent]               | —                             |

(metadata-fields)=

### Metadata fields

The [`metadata`][rdm-metadata] object contains the descriptive fields of the
record.

| Field                              | Upstream documentation                                 | KCWorks documentation                                                                                                                                                               |
| ---------------------------------- | ------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `metadata.resource_type`           | [Resource type][rdm-resource-type]                     | [Resource types](#vocab-resource-types)                                                                                                                                             |
| `metadata.title`                   | [Title][rdm-title]                                     | [Field use by resource type](#field-use-by-resource-type)                                                                                                                           |
| `metadata.publication_date`        | [Publication date][rdm-publication-date]               | —                                                                                                                                                                                   |
| `metadata.creators`                | [Creators][rdm-creators]                               | [Creators and contributors](#metadata-creators-metadata-contributors), [roles](#vocab-roles), [affiliations](#vocab-affiliations), [identifier schemes](#identifier-schemes-people) |
| `metadata.additional_titles`       | [Additional titles][rdm-additional-titles]             | [Title types](#vocab-title-types)                                                                                                                                                   |
| `metadata.description`             | [Description][rdm-description]                         | —                                                                                                                                                                                   |
| `metadata.additional_descriptions` | [Additional descriptions][rdm-additional-descriptions] | [Description types](#vocab-description-types)                                                                                                                                       |
| `metadata.rights`                  | [Rights (Licenses)][rdm-rights]                        | [Licenses](#vocab-licenses)                                                                                                                                                         |
| `metadata.copyright`               | [Copyright][rdm-copyright]                             | —                                                                                                                                                                                   |
| `metadata.contributors`            | [Contributors][rdm-contributors]                       | [Creators and contributors](#metadata-creators-metadata-contributors), [roles](#vocab-roles), [affiliations](#vocab-affiliations), [identifier schemes](#identifier-schemes-people) |
| `metadata.subjects`                | [Subjects][rdm-subjects]                               | [metadata.subjects](#metadata-subjects), [FAST](#vocab-fast), [Homosaurus](#vocab-homosaurus)                                                                                       |
| `metadata.languages`               | [Languages][rdm-languages]                             | [Languages](#vocab-languages)                                                                                                                                                       |
| `metadata.dates`                   | [Dates][rdm-dates]                                     | [Date types](#vocab-date-types)                                                                                                                                                     |
| `metadata.version`                 | [Version][rdm-version]                                 | —                                                                                                                                                                                   |
| `metadata.publisher`               | [Publisher][rdm-publisher]                             | [Field use by resource type](#field-use-by-resource-type)                                                                                                                           |
| `metadata.identifiers`             | [Alternate identifiers][rdm-alternate-identifiers]     | [Identifier schemes](#identifier-schemes-works)                                                                                                                                     |
| `metadata.related_identifiers`     | [Related identifiers/works][rdm-related-identifiers]   | [Relation types](#vocab-relation-types), [Identifier schemes](#identifier-schemes-works)                                                                                            |
| `metadata.sizes`                   | [Sizes][rdm-sizes]                                     | [Field use by resource type](#field-use-by-resource-type)                                                                                                                           |
| `metadata.formats`                 | [Formats][rdm-formats]                                 | [metadata.formats](#metadata-formats)                                                                                                                                               |
| `metadata.locations`               | [Locations][rdm-locations]                             | [Identifier schemes](#identifier-schemes-places)                                                                                                                                    |
| `metadata.funding`                 | [Funding references][rdm-funding]                      | [Funders](#vocab-funders), [Awards](#vocab-awards), [identifier schemes](#identifier-scheme-funders)                                                                                |
| `metadata.references`              | [References][rdm-references]                           | [Identifier schemes](#identifier-schemes-works)                                                                                                                                     |

### Optional field sets

InvenioRDM also provides [optional field sets][rdm-optional-fields] that are
enabled in KCWorks as custom fields.

| Field set         | Upstream documentation   | KCWorks documentation                    |
| ----------------- | ------------------------ | ---------------------------------------- |
| `journal:journal` | [Journal][rdm-journal]   | [journal:journal](#custom-field-journal) |
| `imprint:imprint` | [Imprint][rdm-imprint]   | [imprint:imprint](#custom-field-imprint) |
| `thesis:thesis`   | [Thesis][rdm-thesis]     | [thesis:thesis](#custom-field-thesis)    |
| `meeting:meeting` | [Meeting][rdm-meeting]   | [meeting:meeting](#custom-field-meeting) |
| `code:*`          | [CodeMeta][rdm-codemeta] | [code:\* fields](#code-fields)           |

[rdm-reference]: https://inveniordm.docs.cern.ch/reference/metadata/
[rdm-internal-pids]:
  https://inveniordm.docs.cern.ch/reference/metadata/#internal-pids-id-pid-parentid
[rdm-external-pids]:
  https://inveniordm.docs.cern.ch/reference/metadata/#external-pids-pids
[rdm-parent]: https://inveniordm.docs.cern.ch/reference/metadata/#parent
[rdm-access]: https://inveniordm.docs.cern.ch/reference/metadata/#access
[rdm-files]: https://inveniordm.docs.cern.ch/reference/metadata/#files
[rdm-custom-fields]:
  https://inveniordm.docs.cern.ch/reference/metadata/#custom-fields
[rdm-tombstone]: https://inveniordm.docs.cern.ch/reference/metadata/#tombstone
[rdm-metadata]: https://inveniordm.docs.cern.ch/reference/metadata/#metadata
[rdm-resource-type]:
  https://inveniordm.docs.cern.ch/reference/metadata/#resource-type-1
[rdm-title]: https://inveniordm.docs.cern.ch/reference/metadata/#title-1
[rdm-publication-date]:
  https://inveniordm.docs.cern.ch/reference/metadata/#publication-date-1
[rdm-creators]: https://inveniordm.docs.cern.ch/reference/metadata/#creators-1-n
[rdm-additional-titles]:
  https://inveniordm.docs.cern.ch/reference/metadata/#additional-titles-0-n
[rdm-description]:
  https://inveniordm.docs.cern.ch/reference/metadata/#description-0-1
[rdm-additional-descriptions]:
  https://inveniordm.docs.cern.ch/reference/metadata/#additional-descriptions-0-n
[rdm-rights]:
  https://inveniordm.docs.cern.ch/reference/metadata/#rights-licenses-0-n
[rdm-copyright]:
  https://inveniordm.docs.cern.ch/reference/metadata/#copyright-0-1
[rdm-contributors]:
  https://inveniordm.docs.cern.ch/reference/metadata/#contributors-0-n
[rdm-subjects]: https://inveniordm.docs.cern.ch/reference/metadata/#subjects-0-n
[rdm-languages]:
  https://inveniordm.docs.cern.ch/reference/metadata/#languages-0-n
[rdm-dates]: https://inveniordm.docs.cern.ch/reference/metadata/#dates-0-n
[rdm-version]: https://inveniordm.docs.cern.ch/reference/metadata/#version-0-1
[rdm-publisher]:
  https://inveniordm.docs.cern.ch/reference/metadata/#publisher-0-1
[rdm-alternate-identifiers]:
  https://inveniordm.docs.cern.ch/reference/metadata/#alternate-identifiers-0-n
[rdm-related-identifiers]:
  https://inveniordm.docs.cern.ch/reference/metadata/#related-identifiersworks-0-n
[rdm-sizes]: https://inveniordm.docs.cern.ch/reference/metadata/#sizes-0-n
[rdm-formats]: https://inveniordm.docs.cern.ch/reference/metadata/#formats-0-n
[rdm-locations]:
  https://inveniordm.docs.cern.ch/reference/metadata/#locations-0-n
[rdm-funding]:
  https://inveniordm.docs.cern.ch/reference/metadata/#funding-references-0-n
[rdm-references]:
  https://inveniordm.docs.cern.ch/reference/metadata/#references-0-n
[rdm-optional-fields]:
  https://inveniordm.docs.cern.ch/reference/metadata/#optional-fields
[rdm-journal]: https://inveniordm.docs.cern.ch/reference/metadata/#journal
[rdm-imprint]: https://inveniordm.docs.cern.ch/reference/metadata/#imprint
[rdm-thesis]: https://inveniordm.docs.cern.ch/reference/metadata/#thesis
[rdm-meeting]: https://inveniordm.docs.cern.ch/reference/metadata/#meeting
[rdm-codemeta]: https://inveniordm.docs.cern.ch/reference/metadata/#codemeta

## KCWorks Implementation of Core InvenioRDM Fields

(metadata-title)=

### metadata.title and metadata.additional_titles

The primary `title` is required. KCWorks accepts titles of up to **380
characters**, longer than the InvenioRDM default of 260, because scholarly
titles are often long. The same limit, and a one-character minimum, applies to
the `title` of every entry in `additional_titles`. The length is checked on the
server, so it applies to the deposit form, the REST API, and import tools alike.
It is counted on the submitted string, so any markup in a title counts toward
the limit. A longer title is rejected with the message "Title cannot be longer
than 380 characters."

Put subtitles, translated titles, and alternative titles in `additional_titles`
rather than joining them to the primary title. Each entry has a `title`, a
`type` (see [Title types](#vocab-title-types)), and optionally a `lang` (see
[metadata.languages](#metadata-languages)). KCWorks does not create
`primary- stripped` copies automatically. Staff or import tools add them by
hand, and depositors should not add them.

Example:

```json
{
  "title": "Reading the Archive",
  "additional_titles": [
    {
      "title": "Essays on Memory and Method",
      "type": { "id": "subtitle" }
    },
    {
      "title": "Lire l'archive",
      "type": { "id": "translated-title" },
      "lang": { "id": "fra" }
    }
  ]
}
```

(metadata-resource-type)=

### metadata.resource_type

The `resource_type` is required. It is sent as an object with only an `id`
(e.g., `{ "id": "textDocument-journalArticle" }`). KCWorks uses its own
[resource types](#vocab-resource-types) vocabulary instead of InvenioRDM's
default one. Each id is either a top-level type (e.g., `textDocument`) or a
top-level type and a subtype joined by a hyphen (e.g.,
`audiovisual-interviewRecording`). Ids from the default InvenioRDM vocabulary,
such as `publication-article`, do not exist in KCWorks and are not valid here.

Choose the most specific subtype that fits your material. Most top-level types
have an `-other` subtype (e.g., `textDocument-other`) for material that does not
match any other subtype.

The resource type also controls which fields the deposit form and the detail
page show for a record (see
[Field use by resource type](#field-use-by-resource-type)). The label shown for
the type, and its mapping to DataCite, CSL, Schema.org and other vocabularies,
come from the vocabulary on the server, so you never need to send them.

(metadata-subjects)=

### metadata.subjects

Note that KCWorks employs the FAST controlled vocabulary
(https://www.oclc.org/research/areas/data-science/fast.html) for the `subjects`
field, complemented by the Homosaurus vocabulary (https://homosaurus.org/). See
[FAST](#vocab-fast) and [Homosaurus](#vocab-homosaurus) under Controlled
Vocabularies.

The FAST vocabulary is divided into a number of sub-vocabularies called
"facets", allowing more efficient searching and less ambiguity in the subject
headings. FAST subjects in the `metadata.subjects` array must include the
complete WorldCat url for the subject heading, the standard human-readable
label, and a `scheme` including "FAST" followed by a hyphen and the FAST facet
name in lowercase: i.e., one of

- "FAST-topical"
- "FAST-geographic"
- "FAST-corporate"
- "FAST-formgenre"
- "FAST-event"
- "FAST-meeting"
- "FAST-personal"
- "FAST-title"
- "FAST-chronological"

You can search the FAST subject headings and their corresponding WorldCat urls
[here](https://fast.oclc.org/searchfast). The OCLC also provides helpful tools
such as assignFAST, which suggests FAST subject headings based on a string
(https://fast.oclc.org/assignfast/) and a converter from LCSH subject headings
to FAST subject (http://fast.oclc.org/lcsh2fast).

Subject from the Homosaurus vocabulary must similarly include the complete
homosaurus.org url as the `id`, the standard human-readable label as the
`subject`, and a `scheme` with the value "Homosaurus". The Homosaurus subject
headings can be searched [here](https://homosaurus.org/search/v3).

Example:

```json
{
  "subjects": [
    {
      "id": "http://id.worldcat.org/fast/123456",
      "subject": "Art History",
      "scheme": "FAST-topical"
    },
    {
      "id": "https://homosaurus.org/v3/homoit0000669",
      "subject": "Intersex variations",
      "scheme": "Homosaurus"
    }
  ]
}
```

(metadata-creators-metadata-contributors)=

### metadata.creators/metadata.contributors

**Creators versus contributors.** Creators are the people and organizations that
should be credited for the work, and they come first in its citation.
Contributors are others who helped produce the work. Depending on the citation
style or export format, contributors appear later in a citation or are left out
of it. (The formatted citations built from the record's CSL data list only
creators.) Both groups are displayed on the record's detail page. The short list
under the title shows only creators: the first three, followed by an "and N
others" button that expands the list. The "Contributors" tab shows the full list
of creators followed by the contributors. Because only three creators appear
under the title, list creators in order of prominence. At least one creator is
required. Contributors are optional.

**Roles.** The `role` of each creator or contributor is an object with the
role's `id` (e.g., `{ "id": "author" }`), taken from the
[creator/contributor roles](#vocab-roles) vocabulary. KCWorks uses a custom role
list, much longer than InvenioRDM's default, and supports `role` on creators as
well as on contributors. The same 73 role ids are available for both. A `role`
is optional for creators and required for contributors. For example, the editor
of a volume can be a creator with the role `editor`, while the authors of its
individual chapters are listed as contributors.

The two role lists differ in only one respect. The `author` role is mapped to
DataCite's "Author" for creators and to "Other" for contributors, because
DataCite has no "Author" contributor type.

**Affiliations.** A personal creator's or contributor's `affiliations` can use
ids from the [affiliations vocabulary](#vocab-affiliations) or free-text names.

**Identifiers.** Each creator or contributor can have identifiers in its
`person_or_org.identifiers` array. The accepted schemes are listed under
[People and organizations](#identifier-schemes-people), and
[Accepted forms](#identifier-forms) shows how each value may be written. An
ORCID can be given bare (`0000-0002-1825-0097`) or as an `https://orcid.org/`
URL.

```{important}
**Please include `kc_username` and `orcid` identifiers for creators and
contributors.** Add a `kc_username` identifier for every person who is a KC
member, and an `orcid` identifier for as many people as possible. These
identifiers are what allow KCWorks to connect a person with their records and to
integrate those records with other parts of Knowledge Commons. For example, they
are how the works a person has contributed to are displayed on their KC Profile
page. A name alone is only text and cannot reliably be linked to a person.
```

**Email addresses.** To record a creator's or contributor's email address, add
an identifier with the scheme `email`. The value must be a valid email address.
The `email` scheme is accepted for both creators and contributors. KCWorks also
uses email identifiers, along with `kc_username` and `orcid`, to match a
record's creators and contributors to KC users when it updates display names.

```{warning}
Email identifiers are public. They are part of the record's metadata in the
API and exports, and the detail page shows each one as a mail icon that links to
a `mailto:` address. Add an email address only if the person has agreed to have
it published with the record.
```

Example:

```json
{
  "person_or_org": {
    "identifiers": [
      {
        "scheme": "kc_username",
        "identifier": "jdoe"
      },
      {
        "scheme": "orcid",
        "identifier": "0000-0000-0000-0000"
      },
      {
        "scheme": "email",
        "identifier": "jdoe@example.org"
      }
    ]
  }
}
```

(metadata-dates)=

### metadata.publication_date and metadata.dates

The `publication_date` is required and holds the date on which the work was
published. All other dates go in `dates`. In the deposit form both appear in the
"Publication Dates" block. Each entry in `dates` has a `date`, a `type` (see
[Date types](#vocab-date-types)), and an optional free-text `description`. Put
specific dates such as the dates a work was submitted to or accepted by a
journal in `dates`, with the type `submitted` or `accepted`.

Dates use [EDTF](https://www.loc.gov/standards/datetime/) Level 0. A value can
be a date at year, month, or day precision (`2024`, `2024-05`, `2024-05-01`) or
an interval (`2023/2024`, `2023-09-01/2024-05`). Times of day are not supported.

For a thesis or dissertation, the submission and defense dates have their own
fields, `date_submitted` and `date_defended` (see
[thesis:thesis](#custom-field-thesis)). The `copyrighted` date type records the
date a copyright was established. It does not record who holds the copyright
(see [metadata.rights and metadata.copyright](#metadata-rights-copyright)).

Example:

```json
{
  "publication_date": "2025-03",
  "dates": [
    {
      "date": "2024-06-14",
      "type": { "id": "submitted" },
      "description": "Submitted to the journal"
    },
    {
      "date": "2025-01-20",
      "type": { "id": "accepted" }
    }
  ]
}
```

(metadata-languages)=

### metadata.languages

Each entry in `languages` is an object with an `id` from the
[languages vocabulary](#vocab-languages) (e.g., `{ "id": "eng" }`). The ids are
**three-letter** ISO 639-3 codes (`eng`, `fra`, `spa`, `deu`). The two-letter
ISO 639-1 codes (`en`, `fr`) are not ids in the vocabulary and are not valid
here. They appear only as `props.alpha_2` on vocabulary entries, for reference.
The same three-letter codes are used for the `lang` of `additional_titles` and
`additional_descriptions`.

To find a code, look up the language in the vocabulary's source file,
[languages.yaml][languages-file].

Example:

```json
{
  "languages": [{ "id": "eng" }, { "id": "fra" }]
}
```

(metadata-rights-copyright)=

### metadata.rights and metadata.copyright

These are two separate fields, and a record can have either, both, or neither.

- `rights` is a list of license and permission statements that say how the work
  may be reused. An entry is either a license chosen from the
  [licenses vocabulary](#vocab-licenses) or a free-text statement. It does not
  control who can access the record's files. That is set by the record's access
  settings.
- `copyright` is a single free-text statement of who owns the work, typically
  with the copyright symbol, a year, and the rights holder (e.g., "© 2025 Jane
  Doe"). In the deposit form it is the "Copyright" box in the "Rights and
  Permissions" section. Omit the field instead of sending an empty string,
  because an empty value is rejected.

For a `rights` entry, send **either** a license `id` **or** free text, never
both. See [Vocabulary-backed fields](#metadata-vocabulary-backed-fields) for the
subfields each form takes.

Example:

```json
{
  "rights": [{ "id": "cc-by-4.0" }],
  "copyright": "© 2025 Jane Doe"
}
```

(metadata-vocabulary-backed-fields)=

### Vocabulary-backed fields: what to send

Many core fields take their values from a controlled vocabulary. When you create
or update a record you send only the subfields that identify the vocabulary
entry (usually just the `id`). The server looks up the rest of the entry and
fills it in when the record is read, so the labels and other details in an API
response or on the detail page come from the vocabulary. You do not need to send
them.

| Field                                                                   | Send when creating                                        | Filled in by the server                                 |
| ----------------------------------------------------------------------- | --------------------------------------------------------- | ------------------------------------------------------- |
| `resource_type`                                                         | `id`                                                      | `title`                                                 |
| `creators[].role`, `contributors[].role`                                | `id`                                                      | `title`                                                 |
| `languages[]`                                                           | `id`                                                      | `title`                                                 |
| `lang` on `additional_titles[]` and `additional_descriptions[]`         | `id`                                                      | `title`                                                 |
| `type` on `dates[]`, `additional_titles[]`, `additional_descriptions[]` | `id`                                                      | `title`                                                 |
| `relation_type` and `resource_type` on `related_identifiers[]`          | `id`                                                      | `title`                                                 |
| `rights[]` (license from the vocabulary)                                | `id` only                                                 | `title`, `description`, `link`, `icon`, `props`         |
| `rights[]` (free text)                                                  | `title`, and optionally `description` and `link`; no `id` | Nothing                                                 |
| `creators[].affiliations[]`, `contributors[].affiliations[]`            | `id` (a ROR id) or `name`                                 | `name`, for an `id`                                     |
| `funding[].funder`                                                      | `id` (a ROR id) or `name`                                 | `name`, for an `id`                                     |
| `funding[].award`                                                       | `id`, or `title` and `number`                             | `title`, `number`, and other award details, for an `id` |
| `subjects[]` (FAST and Homosaurus)                                      | `id`, `subject`, and `scheme`                             | Nothing (see [metadata.subjects](#metadata-subjects))   |

A few points about this behavior:

- For a plain vocabulary object such as `resource_type` or `role`, a `title` you
  send is ignored, so the output of one API read can be sent back unchanged.
- For `rights`, an entry with an `id` is rejected if it has any other key. The
  `title` and `description` of a free-text entry are objects with exactly one
  language key (e.g., `{ "en": "Custom license" }`), and the `link` must be a
  valid URL.
- For affiliations, funders, and awards, send an `id` when the vocabulary has a
  matching entry and free-text values only when it does not. The `id` of an
  award has the form `<funder ROR id>::<award code>`.

See [Controlled Vocabularies](#controlled-vocabularies) for the lists of valid
ids.

(metadata-formats)=

### metadata.formats

Type: `Array[string]`

This field lists the formats of the record, such as MIME types (e.g.,
`application/pdf`) or other format descriptions.

**API-only.** This field has no control in the deposit form, so it can only be
set through the API or import tools. The "Materials included, formats, etc."
label in the deposit form refers to `custom_fields.kcr:media`, not to
`metadata.formats`.

On the record detail page, the values appear in a "Formats" row, joined with
commas, for resource types whose detail layout includes that row. The row
appears only when the field has data (see
[Field use by resource type](#field-use-by-resource-type)).

Search aliases: `format` and `formats`.

Example:

```json
{
  "formats": ["application/pdf"]
}
```

(core-fields-faq)=

## Frequently Asked Questions About Core Fields

**How long can a title be?** Up to 380 characters, for the primary title and for
each additional title. See
[metadata.title and metadata.additional_titles](#metadata-title).

**Where do I put a subtitle or a translated title?** In `additional_titles`,
with the type `subtitle` or `translated-title`. See
[Title types](#vocab-title-types).

**Which resource type should I choose?** The most specific subtype that fits.
KCWorks uses its own vocabulary, so ids from the default InvenioRDM list do not
work. See [metadata.resource_type](#metadata-resource-type) and
[Resource types](#vocab-resource-types).

**Should someone be a creator or a contributor?** Creators are credited first in
the citation and appear under the title on the KCWorks record detail page.
Contributors appear later in a citation or are left out of it (depending on role
and citation style), but they are displayed on the detail page's "Contributors"
tab. See
[metadata.creators/metadata.contributors](#metadata-creators-metadata-contributors).

**Can a creator have a role?** Yes. KCWorks supports `role` on creators as well
as on contributors, using the same [role vocabulary](#vocab-roles). The role is
optional for creators and required for contributors.

**Can the same person be listed as creator _and_ contributor?** Yes! Someone can
be listed in both the `creators` and the `contributors` section if they played
more than one role. A person can also be listed twice in the same section with
different roles, although in `creators` this may mean their name appears twice
in the citation.

**How do I control the order of names in the citation?** The list of `creators`
should be provided in the order they are to appear in citations. The list order
from the metadata array is preserved in citations and exports. On the record
upload/edit form you can reorder these people via drag-and-drop.

**Which identifiers should I include for creators and contributors?** A
`kc_username` for every KC member and an `orcid` for as many people as possible.
They are what connect a person to their records elsewhere in Knowledge Commons,
such as on their KC Profile page. See
[People and organizations](#identifier-schemes-people) for all accepted schemes.

**How do I add someone's email address?** Add an identifier with the scheme
`email` to the creator or contributor. It will be public. See
[metadata.creators/metadata.contributors](#metadata-creators-metadata-contributors).

**I already have a DOI for this work. What should I do?** Enter it as the
record's DOI instead of letting KCWorks mint one. In the deposit form, say in
the "Digital Object Identifier" section that you already have a DOI and enter
it. Through the API, set `pids.doi` with `"provider": "external"`. Two things
follow. KCWorks does not maintain the metadata of an externally minted DOI, so
if the record's URL or metadata changes, update the DOI's record at its
registrar by hand. No concept DOI (the DOI for all versions of the work) is
minted for the record. A DOI with KCWorks's own DataCite prefix is rejected,
because those DOIs can only be minted by KCWorks. See
[DOI](#identifier-scheme-doi).

**What if the work has more than one DOI?** A record has only one primary DOI,
in `pids.doi`. Put any additional DOIs for the same work in `identifiers` with
the scheme `alternate-doi`, written as a bare DOI. In the deposit form this is
the "URLs and Other Identifiers" section. KCWorks does not register or update
these DOIs with their registrar, so update their records there by hand when the
record's URL or metadata changes. A DataCite DOI for another copy of the work
uses the scheme `datacite-doi` instead, which KCWorks leaves out of the DataCite
record (see [DOI](#identifier-scheme-doi)). A DOI that belongs to a different
work, such as the published version of a preprint or a dataset your work draws
on, goes in `related_identifiers` with the scheme `doi` and a
[relation type](#vocab-relation-types) such as `isversionof`, `isidenticalto`,
or `cites`.

```json
{
  "identifiers": [
    { "scheme": "alternate-doi", "identifier": "10.1234/example.5678" }
  ],
  "related_identifiers": [
    {
      "scheme": "doi",
      "identifier": "10.1234/example.9999",
      "relation_type": { "id": "isversionof" }
    }
  ]
}
```

**Where do I put the dates a work was submitted or accepted?** In `dates`, with
the type `submitted` or `accepted`. The `publication_date` is only for the
publication date. See
[metadata.publication_date and metadata.dates](#metadata-dates).

**What is the difference between copyright and rights?** `copyright` is one
free-text statement of who owns the work. `rights` is a list of licenses or
permission statements about reuse. See
[metadata.rights and metadata.copyright](#metadata-rights-copyright).

**Which language codes do I use?** Three-letter ISO 639-3 codes such as `eng` or
`fra`, not two-letter codes such as `en`. See
[metadata.languages](#metadata-languages).

**Why is my `rights` entry rejected?** An entry must have either a license `id`
or free-text values, not both. If you send an `id`, send nothing else in that
entry. See [Vocabulary-backed fields](#metadata-vocabulary-backed-fields).

**Which subfields do I send for a vocabulary field?** Usually only the `id`. The
server fills in the labels and other details. See
[Vocabulary-backed fields](#metadata-vocabulary-backed-fields).

## Upstream Custom Fields Enabled in KCWorks

KCWorks enables the following custom field sets from InvenioRDM's
`invenio_rdm_records.contrib` modules, through `invenio-modular-deposit-form`.
Their sub-fields are listed here because the upstream documentation does not
describe the KCWorks deposit form's use of them.

(custom-field-thesis)=

### thesis:thesis

Type: `Object`

Used for theses and dissertations. Sub-fields:

- `university`: the degree-granting institution (also searchable as
  `thesis:thesis.university`). A research centre or lab for the thesis goes in
  `kcr:sponsoring_institution`, not here.
- `department`: the awarding department
- `type`: the thesis type (e.g., `PhD`, `Masters`)
- `date_submitted` and `date_defended`: EDTF date strings. The deposit form asks
  for `YYYY-MM-DD`.

Example:

```json
{
  "thesis:thesis": {
    "university": "Michigan State University",
    "department": "Art History",
    "type": "PhD",
    "date_submitted": "2024-05-01",
    "date_defended": "2024-04-15"
  }
}
```

The `thesis:thesis.department` and `kcr:institution_department` fields both
store a department, and both appear on the thesis deposit form and are indexed
for search. `thesis:thesis.type` is the degree or thesis type field on the form.
`kcr:degree` is deprecated (see below).

(custom-field-imprint)=

### imprint:imprint

Type: `Object`

Used for books, reports, and conference proceedings. Sub-fields: `title`,
`place`, `isbn` (validated as an [ISBN](#identifier-scheme-isbn)), `pages`, and
`edition`. For editorials and magazine and newspaper articles, the form uses
`kcr:edition` instead (see
[Field use by resource type](#field-use-by-resource-type)).

(custom-field-meeting)=

### meeting:meeting

Type: `Object`

Used for conference papers, posters, and presentations, and for other events
with specific dates, such as artistic shows with narrow dates. Sub-fields:
`title`, `acronym`, `dates`, `place`, `url` (validated as a URL), `session`,
`session_part`, and `identifiers`. The `identifiers` sub-field accepts the same
[schemes](#identifier-schemes-works) as `metadata.identifiers`.

(custom-field-journal)=

### journal:journal

Type: `Object`

Used for journal articles and other items published in a periodical. Sub-fields:
`title`, `issue`, `volume`, `pages`, and `issn` (validated as an
[ISSN](#identifier-scheme-issn)). The `journal:journal.title` field is required
for `textDocument-journalArticle`.

(code-fields)=

### code:\* (software)

The programming language and development status fields are backed by controlled
vocabularies and are sent as objects with an `id`, not as plain strings:

- `code:codeRepository`: a single repository URL (validated as a URL).
- `code:programmingLanguage`: a list of programming language vocabulary ids,
  sent as `[{ "id": "python" }]`. See the
  [programming languages vocabulary](#vocab-programming-languages).
- `code:developmentStatus`: a single development status vocabulary id, sent as
  `{ "id": "active" }`. See the
  [development status vocabulary](#vocab-development-status) for the full list
  of ids.

(kcworks-custom-fields)=

## KCWorks Custom Fields (kcworks/site/metadata_fields)

Beyond the standard InvenioRDM metadata fields, KCWorks adds a number of custom
metadata fields to the schema using InvenioRDM's custom field mechanism. These
are all located in the top-level `custom_fields` field of the record metadata.
They are prefixed with two different namespaces:

- `kcr`: custom fields that are used to store data from the KC system. These
  fields **may** be used for new data, but are not required.
- `hclegacy`: custom fields that are used to store data from the legacy CORE
  repository. These fields **must not** be used for new data.

### kcr:ai_usage

Type: `Object[boolean, string]`

This field stores data about any use of generative AI in the production of the
record.

Example:

```json
{
  "kcr:ai_usage": {
    "ai_used": true,
    "ai_description": "This paper was edited using generative AI editing software."
  }
}
```

### kcr:media

Type: `Array[string]`

This field stores a list of media or materials involved in the creation of the
record. This field is used to store free-form user-defined descriptors of the
media or materials and does not impose any controlled vocabulary.

Example:

```json
{
  "kcr:media": ["watercolor", "found objects", "audio recordings"]
}
```

### kcr:commons_domain

Type: `string`

This field stores the KC organizational (Commons) domain associated with the
KCWorks record, if any. The record should also be placed in the KCWorks
collection associated with this organization.

Example:

```json
{
  "kcr:commons_domain": "arlisna.hcommons.org"
}
```

### kcr:chapter_label

Type: `string`

This field stores the label of the chapter associated with the KCWorks record,
if any. This allows us to differentiate between a simple chapter label (e.g.
"Chapter 1") and a more substantive title for the same chapter (e.g., "The Role
of AI in Modern Art").

Example:

```json
{
  "kcr:chapter_label": "Chapter 1"
}
```

### kcr:content_warning

Type: `string`

This field stores an optional content warning for the KCWorks record. This is
used to flag the record for KCWorks users so that they can be aware of
potentially problematic content in the record. **This field is not to be used
for content moderation by KCWorks moderators or admins. It is only to be used
voluntarily and as desired by the record submitter.**

Example:

```json
{
  "kcr:content_warning": "This work contains detailed accounts of abuse that may be distressing to some readers."
}
```

### kcr:course_title

Type: `string`

This field stores the title of the course associated with the KCWorks record. It
is intended primarily for use with syllabi and instructional materials.

Example:

```json
{
  "kcr:course_title": "Introduction to Modern Art"
}
```

### kcr:degree

Type: `string`

**Deprecated.** This field stored the educational degree (e.g., PhD, DPhil, MA,
etc.) for theses and dissertations. It is not part of the current deposit form.
For new data, use `thesis:thesis.type`.

Existing values still appear as the thesis type on the record detail page when
`thesis:thesis.type` is empty, and they are still searchable through the
`degree` alias.

### kcr:discipline

Type: `string`

This field stores the academic discipline associated with the KCWorks record. It
is intended primarily for use with theses, dissertations, and other educational
artifacts. It is not intended as a general-purpose field for describing the
subject matter of the KCWorks record. For that, you should use the
`metadata.subjects` and `kcr:user_defined_tags` fields.

This field is intended to complement the `thesis:thesis.university` and
`kcr:institution_department` fields.

This field is not constrained by any controlled vocabulary.

Example:

```json
{
  "kcr:discipline": "Latin American Literature"
}
```

### kcr:edition

Type: `string`

This field stores a descriptor for the edition of the KCWorks record, if any.

Example:

```json
{
  "kcr:edition": "Second Edition"
}
```

### kcr:meeting_organization

Type: `string`

This field stores the name of the organization associated with the meeting or
conference associated with the KCWorks record. It is intended primarily for use
with conference papers, presentations, proceedings, etc.

This field is separate from `kcr:sponsoring_institution`, which may name the
institution hosting the event, and from `thesis:thesis.university`, which
applies only to theses. See the `kcr:sponsoring_institution` section for the
distinction.

Example:

```json
{
  "kcr:meeting_organization": "American Association of Art Historians"
}
```

### kcr:project_title

Type: `string`

This field stores the title of a project for which the KCWorks record was
created. It can be used flexibly for, e.g., grant-funded projects, research
projects, artistic projects, exhibitions, etc. For visual art, it can hold the
title of the exhibition in which the work was shown.

Example:

```json
{
  "kcr:project_title": "Kingston Poetry Residency, 2024"
}
```

### kcr:publication_url

Type: `string` (URL)

This field stores the URL of the publication or project associated with the
KCWorks record. It is _not_ the URL of the KCWorks record itself or of the work
it contains. For example, if the KCWorks record contains a journal article, it
would _not_ hold the URL for the published journal article. It is intended to
hold the URL of the publication _as a whole_ that the KCWorks record is based on
or is a part of. So it might hold the main URL for the journal in which the
article was published, or the main URL for the book in which the chapter was
published, etc.

The field can also be used flexibly for the main URL of a web site for an event
or a project (such as an artistic project), and for the home page URL of a web
publication, such as a blog. It is distinct from the URL of the work's content
on a specific page of such a site or web publication. That page URL should be
entered as a `metadata.identifiers` entry with the `url` scheme. See
[Identifier schemes](#identifier-schemes-works).

This string must be a valid URL.

The label of this field in the deposit form changes by resource type (for
example, "Project URL" for datasets). See
[Field use by resource type](#field-use-by-resource-type).

Example:

```json
{
  "kcr:publication_url": "https://www.example.com/publication/123456"
}
```

### kcr:sponsoring_institution

Type: `string`

This field stores the name of the institution that sponsored the KCWorks record.
One intended use is for unpublished materials such white papers that were
sponsored or commissioned by an institution. The field may also be used for the
institution hosting a conference or workshop associated with the KCWorks record
(as distinct from the organization that sponsored the event).

Note that this field is not intended for the degree-granting institution
associated with a thesis or dissertation. That institution's title should be
stored in the `thesis:thesis.university` field.

**Relation to other organization fields:**

- `thesis:thesis.university` is the degree-granting institution for a thesis or
  dissertation. Use it for that institution, not this field.
- `kcr:meeting_organization` names the organization that convenes or sponsors a
  meeting or conference. This field may name the institution hosting the event,
  as described above.
- On thesis deposit forms, this field is labeled "Research centre or lab." A
  thesis can therefore have both a university (`thesis:thesis.university`) and a
  research centre or lab (this field).
- The label differs by context. Project records show "Sponsoring institution" on
  the detail page, and course records show "Institution." Thesis record detail
  pages do not display this field.

Example:

```json
{
  "kcr:sponsoring_institution": "University of Toronto"
}
```

### kcr:submitter_email

Type: `string` (email address)

This field stores the email address of the submitter of the KCWorks record. It
must be a valid email address.

Example:

```json
{
  "kcr:submitter_email": "john.doe@example.com"
}
```

### kcr:submitter_username

Type: `string`

This field stores the KC username of the submitter of the KCWorks record. This
should be used even if the submitter is also a contributor to the KCWorks record
and has included the same username in the
`metadata.creators.person_or_org.identifiers` array.

Example:

```json
{
  "kcr:submitter_username": "jdoe"
}
```

### kcr:institution_department

Type: `string`

This field stores the institutional department in which a thesis, dissertation,
or other educational artifact was produced. It is intended to complement the
`thesis:thesis.university` field, which stores the degree-granting institution.

Example:

```json
{
  "kcr:institution_department": "Art History"
}
```

### kcr:book_series

Type: `Array[Object[string, string]]`

This field stores the series that contain the KCWorks record, along with the
optional volume number of the work within each series. Each entry has the keys
`series_title` and `series_volume`.

Example:

```json
{
  "kcr:book_series": [
    {
      "series_title": "The Complete Works of Jane Austen",
      "series_volume": "Volume 1"
    }
  ]
}
```

### kcr:volumes

Type: `Object[string, string]`

This field stores the total number of volumes in a multi-volume work
(`total_volumes`) and the identifier of the current item's volume (`volume`). It
is not used for the volume of a journal in which a journal article appears. For
that, use `journal:journal.volume`.

Example:

```json
{
  "kcr:volumes": {
    "total_volumes": "8",
    "volume": "1"
  }
}
```

### kcr:notes

Type: `string`

This field stores free-text notes about the record. The current schema registers
it as a single string, so the value is a plain string rather than a list of note
objects.

This field is API-only. It is not part of the deposit form layout or the record
detail page layout, so it can be set and read through the API but cannot be
entered or displayed in the web interface. Its search aliases are `note` and
`notes`.

Example:

```json
{
  "kcr:notes": "Notes about this deposit."
}
```

### kcr:user_defined_tags

Type: `Array[string]`

This field stores a list of user-defined tags for the KCWorks record. Unlike the
`metadata.subjects` field, these tags are not constrained by any controlled
vocabulary. Items should be free-form strings that describe the KCWorks record
in a way that is not covered by the `metadata.subjects` field.

```{note}
The `kcr:user_defined_tags` field is intended to supplement the `metadata.subjects` field, not as the primary means of describing the KCWorks record's subject matter. Assigning proper `metadata.subjects` entries allows for much more effective search and discovery of the KCWorks record.
```

Example:

```json
{
  "kcr:user_defined_tags": ["Ukranian refugees", "Migrants in Europe"]
}
```

### kcr:commons_search_recid (system field)

This field is used to store the persistent identifier for the KCWorks record in
the KC central search index.

```{warning}
This field is automatically generated by the `invenio-remote-api-provisioner` service when a KCWorks record is published. It *must not* be set by the user.
```

### kcr:commons_search_updated (system field)

Type: `string` (ISO 8601 datetime string)

This field stores the date and time when the KCWorks record was last updated in
the KC central search index. The value should be an ISO 8601 datetime string,
but the current schema does not validate the format.

```{warning}
This field is automatically generated by the `invenio-remote-api-provisioner` service when a KCWorks record is published. It *must not* be set by the user.
```

(field-use-by-resource-type)=

## Field use by resource type

The deposit form reuses some fields for different purposes depending on the
resource type. It does this by changing each field's label, icon, and
placeholder for that type. The stored field and its data do not change. The
field descriptions above give the default meaning, and the table below lists the
most important per-type labels.

| Field                   | Default label                | Labels by resource type (examples)                                                                                                                                                                                                      |
| ----------------------- | ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `kcr:publication_url`   | Publication URL              | "Project URL" (datasets, images, software, and data management plans); "Project or series URL" (most audiovisual types); "Podcast series URL" (podcast episodes); "Project or program URL" (performances); "Blog home URL" (blog posts) |
| `kcr:project_title`     | Project title                | "Project or series title" (most audiovisual types); "Project or program title" (performances); "Podcast series title" (podcast episodes); "Project title" (images, including visual art)                                                |
| `kcr:media`             | Media and materials          | "Media, equipment, technologies used, etc." (most audiovisual types); the icon varies by audiovisual subtype (film, microphone, archive, or tv)                                                                                         |
| `imprint:imprint.place` | Place                        | "Production location" (most audiovisual types); "Recording location" (interview recordings); "Performance location" (performances); "Location" (images)                                                                                 |
| `journal:journal.title` | Title                        | "Newspaper name" (newspaper articles); "Magazine/periodical title" (magazine articles); "Newspaper/periodical name" (editorials); "Journal/periodical title" (reviews); "Blog title" (blog posts); "Abstract title" (abstracts)         |
| `journal:journal.pages` | Page range or article number | "Article pages" (journal, magazine, and newspaper articles); "Section pages" (book sections); "Essay pages"; "Editorial pages"; "Review pages"; "Comment pages"; "Response pages"; "Abstract pages"; "Page(s)" (figures)                |
| `imprint:imprint.pages` | Pagination                   | "Total report pages" (reports); "Total pages" (notes)                                                                                                                                                                                   |
| `kcr:volumes.volume`    | Volume                       | "Current volume" (notes)                                                                                                                                                                                                                |
| `kcr:edition`           | Edition                      | "Edition" (editorials, magazine articles, newspaper articles)                                                                                                                                                                           |
| `metadata.publisher`    | Publisher                    | "Production company/publisher" (audiovisual); "Producer/publisher" (software)                                                                                                                                                           |
| `metadata.sizes`        | Dimensions                   | "Duration" (audiovisual types and most presentations); "Dataset size" (datasets); "Slide counts" (slides); audiovisual placeholder "e.g. 30 min"                                                                                        |

The `metadata.title` field and the `metadata.identifiers` field are also
relabeled for most resource types (for example, "Dataset title" and "Recording
URL and other identifiers").

Some resource types also make a field required. For
`textDocument-journalArticle`, the deposit form requires
`custom_fields.journal:journal.title`.

**Detail page display.** On the record detail page, a field's row appears only
when the field has a value, and only for resource types whose detail layout
includes that row. A missing value hides the row. An empty list (for example,
`"formats": []`) still counts as a value for some rows, so an empty row can
appear. Omit empty lists instead of sending them.

## HC Legacy Custom Fields

The `hclegacy` namespace is used for custom fields that are used to store data
from the legacy CORE database. These fields should not be used for new data.

### custom_fields.hclegacy:groups_for_deposit

Type: `Array[Object[string, string]]`

This field is used to store the groups to which a legacy CORE record belonged
before import into KCWorks. It was used to create corresponding KCWorks
collections during migration.

Example:

```json
{
  "hclegacy:groups_for_deposit": [
    {
      "group_name": "Group Name",
      "group_identifier": "Group Identifier"
    }
  ]
}
```

### custom_fields.hclegacy:collection

Type: `string`

This field is used to store the org collection to which a legacy CORE record
belonged before import into KCWorks. It was used to create corresponding KCWorks
org collections during migration.

Example:

```json
{
  "hclegacy:collection": "Collection Name"
}
```

### custom_fields.hclegacy:committee_deposit

Type: `integer`

This field is used to store the committee deposit number for a legacy CORE
record. It was not used during migration and is only preserved for historical
purposes. It should not be used for new data.

Example:

```json
{
  "hclegacy:committee_deposit": 123456
}
```

### custom_fields.hclegacy:file_location

Type: `string`

This field is used to store the complete file path to the deposited file on the
original Humanities Commons server for a legacy CORE record. It was not used
during migration and is only preserved for historical purposes. It should not be
used for new data.

Example:

```json
{
  "hclegacy:file_location": "/path/to/file.pdf"
}
```

### custom_fields.hclegacy:file_pid

Type: `string`

This field is used to store the persistent identifier for the file for a legacy
CORE record. It was not used during migration and is only preserved for
historical purposes. It should not be used for new data.

Example:

```json
{
  "hclegacy:file_pid": "hc:123456"
}
```

### custom_fields.hclegacy:previously_published

Type: `string`

This field is used to store the previously published status for a legacy CORE
record. It was not used during migration and is only preserved for historical
purposes. It should not be used for new data.

Example:

```json
{
  "hclegacy:previously_published": "true"
}
```

### custom_fields.hclegacy:publication_type

Type: `string`

This field is used to store the publication type for a legacy CORE record. It
was used during migration to help determine the KCWorks resource type of the
record. It is only preserved for historical purposes. It should not be used for
new data.

Example:

```json
{
  "hclegacy:publication_type": "Journal Article"
}
```

### custom_fields.hclegacy:record_change_date

Type: `string` (ISO 8601 datetime string)

This field is used to store the date of the last change to a legacy CORE record.
It was not used during migration to KCWorks and is only preserved for historical
purposes. It should not be used for new data.

Example:

```json
{
  "hclegacy:record_change_date": "2024-01-01T00:00:00Z"
}
```

### custom_fields.hclegacy:record_creation_date

Type: `string` (ISO 8601 datetime string)

This field is used to store the date of the creation of a legacy CORE record. It
was not used during migration because InvenioRDM does not allow overriding of
the record creation date. It is only preserved for historical purposes and
should not be used for new data.

Example:

```json
{
  "hclegacy:record_creation_date": "2024-01-01T00:00:00Z"
}
```

### custom_fields.hclegacy:record_identifier

Type: `string`

This field is used to store the internal system identifier for a legacy CORE
record. It was not used during migration and is only preserved for historical
purposes. It should not be used for new data.

Example:

```json
{
  "hclegacy:record_identifier": "1001634-1263"
}
```

### custom_fields.hclegacy:submitter_org_memberships

Type: `array[string]`

This field is used to store the organizations to which a legacy CORE record's
submitter belonged before import into KCWorks. It was used to create
corresponding KCWorks org collections during migration and assign the work to
those org collections.

Example:

```json
{
  "hclegacy:submitter_org_memberships": ["arlisna", "mla"]
}
```

### custom_fields.hclegacy:submitter_affiliation

Type: `string`

This field is used to store the organizational affiliation of a legacy CORE
record's submitter at the time of import into KCWorks. It was not used during
migration and is only preserved for historical purposes. It should not be used
for new data.

Example:

```json
{
  "hclegacy:submitter_affiliation": "University of Toronto"
}
```

### custom_fields.hclegacy:submitter_id

Type: `string`

This field is used to store the internal KC system user id of a legacy CORE
record's submitter. It was used during migration to assign ownership of the
newly created record, and is preserved for historical purposes. It should not be
used for new data.

Example:

```json
{
  "hclegacy:submitter_id": "123456"
}
```

### custom_fields.hclegacy:society

Type: `string`

**Deprecated.** This field was registered to store the Humanities Commons
societies to which the original uploader of a legacy CORE deposit belonged. It
was never used during migration. It should not be used for new data.

Example:

```json
{
  "hclegacy:society": "arlisna"
}
```

### custom_fields.hclegacy:total_views

Type: `integer`

This field is used to store the total number of views for a legacy CORE record
prior to import into KCWorks. It was used during migration to create KCWorks
usage stats aggregations for the record. It is only preserved for historical
purposes. It should not be used for new data.

Example:

```json
{
  "hclegacy:total_views": 123456
}
```

### custom_fields.hclegacy:total_downloads

Type: `integer`

This field is used to store the total number of downloads for a legacy CORE
record prior to import into KCWorks. It was used during migration to create
KCWorks usage stats aggregations for the record. It is only preserved for
historical purposes. It should not be used for new data.

Example:

```json
{
  "hclegacy:total_downloads": 123456
}
```
