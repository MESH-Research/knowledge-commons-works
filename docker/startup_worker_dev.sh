#!/bin/bash

# set -x  # Enable debug output

cd /opt/invenio/src
source /opt/invenio/src/.venv/bin/activate

# Start celery worker.
# threads: one process, no fork. Prefork inherited a shared Postgres socket
# across worker children.
exec /opt/invenio/src/.venv/bin/python -m celery -A invenio_app.celery worker --beat --pool=threads --concurrency=12 --loglevel INFO

