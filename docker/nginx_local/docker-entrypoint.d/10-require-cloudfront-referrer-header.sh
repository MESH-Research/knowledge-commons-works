#!/bin/sh
# Fail container startup when CLOUDFRONT_REFERRER_HEADER is missing or malformed.
# The header name is deliberately kept out of the repository and must be
# supplied at runtime (plain env var or AWS Secrets Manager). It must be in
# nginx variable form: lowercase letters, digits, and underscores only
# (e.g. a header named X-Example-IP is given as x_example_ip).
set -eu

case "${CLOUDFRONT_REFERRER_HEADER:-}" in
  "")
    echo "ERROR: CLOUDFRONT_REFERRER_HEADER is not set." >&2
    exit 1
    ;;
  *[!a-z0-9_]*)
    echo "ERROR: CLOUDFRONT_REFERRER_HEADER must contain only lowercase letters, digits, and underscores." >&2
    exit 1
    ;;
esac
