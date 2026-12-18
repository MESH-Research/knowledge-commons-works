#! /bin/bash

# Color variables
red='\033[0;31m'
green='\033[0;32m'
yellow='\033[0;33m'
blue='\033[0;34m'
magenta='\033[0;35m'
cyan='\033[0;36m'
# Clear the color after that
clear='\033[0m'

fixtures=0
destroy=0

while getopts 'fd' flag
do
    case "${flag}" in
        f) fixtures=1 ;;
        d) destroy=1 ;;
        *) echo 'Error in command line parsing' >&2
           exit 1
    esac
done

if [ "$destroy" -eq 1 ]
then
    echo -e "${yellow}Destroying the database...${clear}"
    invenio db destroy --yes-i-know
    echo -e "${yellow}Destroying the OpenSearch index...${clear}"
    invenio index destroy --force --yes-i-know
    echo -e "${yellow}Clearing the search indexing task queues...${clear}"
    invenio index queue init purge
fi

echo -e "${yellow}Setting up services for Knowledge Commons Works instance...${clear}"
echo -e "${yellow}Creating the database...${clear}"
invenio db init create
echo -e "${yellow}Do you want to use s3 or local file storage?${clear}"
select yn in "s3" "local"; do
    case $yn in
        s3 ) echo -e "${yellow}Setting up s3 for storage...${clear}"; invenio files location s3-default s3://hcommons-dev-invenio --default; break;;
        local ) echo -e "${yellow}Setting up local storage...${clear}"; invenio files location create --default default-location /opt/invenio/var/instance/data; break;;
    esac
done

echo -e "${yellow}Setting up admin roles and permissions...${clear}"
invenio roles create admin
invenio roles create administration
invenio roles create administration-moderation
invenio roles create admin-moderator
invenio access allow superuser-access role admin
invenio access allow superuser-access role administration
invenio access allow superuser-access role administration-moderation
invenio access allow administration-access role administration
invenio access allow administration-access role admin
invenio access allow administration-moderation role administration-moderation
echo -e "${yellow}Setting up OpenSearch index...${clear}"
invenio index init
echo -e "${yellow}Setting up custom metadata fields...${clear}"
invenio rdm-records custom-fields init
invenio communities custom-fields init
echo -e "${yellow}Compiling translations...${clear}"
# Project catalog under src/; instance/translations -> src (invenio-cli shape).
pybabel compile -d /opt/invenio/src/translations
rm -rf /opt/invenio/var/instance/translations
ln -sfn /opt/invenio/src/translations /opt/invenio/var/instance/translations
echo -e "${yellow}Setting up task queues...${clear}"
invenio queues declare

if [ "$fixtures" -eq 1 ]
then
    echo -e "${yellow}Setting up fixtures in two stages (this may take a long time!!)...${clear}"
    # Run fixtures with Celery eager mode to avoid flooding the broker
    INVENIO_CELERY_TASK_ALWAYS_EAGER=True INVENIO_CELERY_TASK_EAGER_PROPAGATES=True \
        invenio rdm fixtures
    INVENIO_CELERY_TASK_ALWAYS_EAGER=True INVENIO_CELERY_TASK_EAGER_PROPAGATES=True \
        invenio rdm-records fixtures & pid=$!
    # spinner during fixture setup
    i=1
    sp="\|/-"
    while ps -p $pid > /dev/null
    do
        printf "\b%c" "${sp:i++%4:1}"
        sleep 0.1
    done
    # Seed ROR-backed vocabularies (funders, affiliations) from live ROR via
    # Zenodo. These are not in vocabularies.yaml and so are not loaded by
    # `invenio rdm-records fixtures`; without this step the deposit form's
    # funder and affiliation fields are empty until the first scheduled
    # process_ror_{funders,affiliations} job run.
    #
    # We use `kcworks-jobs upsert ... --run-now` rather than
    # `invenio vocabularies import -v {funders,affiliations}` for two reasons:
    #
    # (a) The upstream `invenio vocabularies import` CLI unconditionally
    #     requires `--filepath` or `--origin` even though `RORHTTPReader`
    #     ignores `origin` and downloads from a hardcoded Zenodo DOI.
    # (b) `--run-now` both registers the recurring schedule AND immediately
    #     dispatches one run, so a fresh install gets seeded data without
    #     waiting up to a week for the next scheduled tick. This matches the
    #     pattern already used for awards below.
    #
    # Eager mode mirrors the surrounding fixtures invocation so writers run
    # inline rather than flooding the broker (and so the seed completes
    # before this script exits, since dev workers may not yet be running).
    echo -e "${yellow}Seeding ROR-backed vocabularies (funders, affiliations) from Zenodo (this requires network egress to doi.org and zenodo.org)...${clear}"
    INVENIO_CELERY_TASK_ALWAYS_EAGER=True INVENIO_CELERY_TASK_EAGER_PROPAGATES=True \
        invenio kcworks-jobs upsert process_ror_funders \
            --title "Load ROR funders" \
            --schedule "crontab:minute=0,hour=3,day_of_week=0" \
            --queue celery \
            --run-now
    INVENIO_CELERY_TASK_ALWAYS_EAGER=True INVENIO_CELERY_TASK_EAGER_PROPAGATES=True \
        invenio kcworks-jobs upsert process_ror_affiliations \
            --title "Load ROR affiliations" \
            --schedule "crontab:minute=0,hour=4,day_of_week=0" \
            --queue celery \
            --run-now
    # Seed the awards vocabulary from OpenAIRE Graph (via Zenodo). Same
    # upsert + --run-now pattern as the ROR vocabs above. For awards this is
    # the *only* available bootstrap path: the upstream `awards`
    # DATASTREAM_CONFIG has no HTTP reader, so `invenio vocabularies import
    # -v awards` would not pull data — the HTTP-driven config lives only
    # inside the import_awards_openaire JobType.
    echo -e "${yellow}Seeding awards vocabulary from OpenAIRE (this requires network egress to zenodo.org and may transfer multi-GB data)...${clear}"
    INVENIO_CELERY_TASK_ALWAYS_EAGER=True INVENIO_CELERY_TASK_EAGER_PROPAGATES=True \
        invenio kcworks-jobs upsert import_awards_openaire \
            --title "Import Awards OpenAIRE" \
            --schedule "crontab:minute=0,hour=5,day_of_week=0" \
            --queue celery \
            --run-now
else
    echo -e "${yellow}Skipping setting up fixtures (-f flag was not passed)...${clear}"
fi

# Register recurring vocabulary refresh jobs as invenio-jobs Job rows.
# Idempotent: re-running upserts in place. Safe to run regardless of the -f
# flag because (without --run-now) it does not load data; it only records the
# schedule that the `scheduler` compose service (celery beat with
# RunScheduler) will dispatch. Schedules are offset by an hour so the four
# heavy network/index pulls don't overlap. The CORDIS pass is scheduled an
# hour after OpenAIRE because it only augments existing award records (its
# writer runs with insert=False, update=True), so it depends on the OpenAIRE
# pass having loaded the master award list first.
echo -e "${yellow}Registering scheduled vocabulary refresh jobs...${clear}"
invenio kcworks-jobs upsert process_ror_funders \
    --title "Load ROR funders" \
    --schedule "crontab:minute=0,hour=3,day_of_week=0" \
    --queue celery
invenio kcworks-jobs upsert process_ror_affiliations \
    --title "Load ROR affiliations" \
    --schedule "crontab:minute=0,hour=4,day_of_week=0" \
    --queue celery
invenio kcworks-jobs upsert import_awards_openaire \
    --title "Import Awards OpenAIRE" \
    --schedule "crontab:minute=0,hour=5,day_of_week=0" \
    --queue celery
invenio kcworks-jobs upsert update_awards_cordis \
    --title "Update Awards CORDIS" \
    --schedule "crontab:minute=0,hour=6,day_of_week=0" \
    --queue celery
invenio kcworks-jobs upsert process_fast_subject_updates \
    --title "Update FAST subjects" \
    --schedule "crontab:minute=0,hour=2,day_of_week=3" \
    --queue celery

# Names vocabulary maintenance (event-driven kcworks-user / kcworks-cited
# upserts still run without these). Order: ORCID merge, then soft-duplicate
# scan, then missing kcworks-user backfill. Offset after the ROR/awards window
# so index load is staggered.
echo -e "${yellow}Registering scheduled Names vocabulary jobs...${clear}"
invenio kcworks-jobs upsert merge_names_orcid_duplicates \
    --title "Merge Names ORCID duplicates" \
    --schedule "crontab:minute=0,hour=7,day_of_week=0" \
    --queue celery
invenio kcworks-jobs upsert find_names_duplicates \
    --title "Find Names duplicate candidates" \
    --schedule "crontab:minute=0,hour=8,day_of_week=0" \
    --queue celery
invenio kcworks-jobs upsert sync_names_missing_users \
    --title "Sync missing kcworks-user Names records" \
    --schedule "crontab:minute=0,hour=9,day_of_week=0" \
    --queue celery

# Lightweight RunScheduler heartbeat (dedicated scheduler container).
# Worker embedded-beat heartbeat is in CELERY_BEAT_SCHEDULE (config), not here.
invenio kcworks-jobs upsert scheduler_heartbeat \
    --title "KCWorks scheduler heartbeat" \
    --schedule "interval:minutes=15" \
    --queue celery

echo -e "${green}All done setting up services."
echo -e "${green}Building and symlinking assets..."
bash ./scripts/build-assets.sh
echo -e "${green}Your instance is now ready to use.${clear}"