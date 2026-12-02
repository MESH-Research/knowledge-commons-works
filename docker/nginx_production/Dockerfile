FROM nginx:1.31.10-alpine

COPY ./conf.d /etc/nginx/conf.d
# default.conf is rendered from this template at container start (envsubst),
# injecting the secret client IP header name from CLOUDFRONT_REFERRER_HEADER.
COPY ./templates /etc/nginx/templates
COPY ./docker-entrypoint.d/ /docker-entrypoint.d/
COPY ./uwsgi_params /etc/nginx/uwsgi_params
