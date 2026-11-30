# Part of Knowledge Commons Works
# Copyright (C) 2023-2026, MESH Research
#
# Knowledge-Commons-Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more details.

"""Middleware service to resolve the current request's network context."""

from flask import Flask, request
from flask_login import current_user
from kcworks.services.networks.models import NetworkContext

from invenio_remote_user_data_kcworks.client import sso_silent_login_check

KCWORKS_PAGE_TYPES = {
    "record_detail": [
        "invenio_app_rdm_records.record_detail",
        "invenio_app_rdm_requests.read_request",
        # landing page after responding to access request invite
    ],
    "community_detail": [
        "invenio_communities.communities_about",
        "invenio_communities.communities_curation_policy",
        "invenio_communities.communities_new_subcommunity",
        "invenio_communities.communities_subcommunities",
        "invenio_communities.communities_settings",
        "invenio_communities.communities_requests",
        "invenio_communities.communities_settings_privileges",
        "invenio_communities.communities_settings_submission_policy",
        "invenio_communities.communities_settings_pages",
        "invenio_communities.members",
        "invenio_communities.invitations",
        "invenio_app_rdm_communities.communities_detail",
        "invenio_app_rdm_communities.communities_home",
        "invenio_app_rdm_communities.communities_browse",
        "invenio_app_rdm_communities.community_static_page",
        "invenio_app_rdm_communities.community_collection",
        "invenio_app_rdm_requests.community_dashboard_request_view",
        "kcworks_communities_settings.communities_settings_theme",
        "kcworks_communities_settings.communities_settings_subcollections",
    ],
    "front_page": [
        "invenio_app_rdm.index",
    ],
    "records_search": [
        "invenio_search_ui.search",
    ],
    "communities_search": [
        "invenio_communities.communities_frontpage",
        "invenio_communities.communities_search",
        "invenio_communities.deprecated_communities_search",
    ],
    "community_create": [
        "invenio_communities.communities_new",
        "invenio_communities.deprecated_communities_new",
    ],
    "deposit": [
        "invenio_app_rdm_records.deposit_create",
        "invenio_app_rdm_records.deposit_edit",
        "invenio_app_rdm_records.community_upload",
    ],
    "administration": [
        "administration.static",
        "administration.dashboard",
        "administration.community-details",
        "administration.communities",
        "administration.audit-logs",
        "administration.drafts",
        "administration.records",
        "administration.user-moderation-details",
        "administration.moderation",
        "administration.domains_create",
        "administration.domains_details",
        "administration.domains_edit",
        "administration.domains",
        "administration.users",
        "administration.banner_create",
        "administration.banner-details",
        "administration.banner_edit",
        "administration.banners",
        "administration.oaipmh_create",
        "administration.oaipmh_edit",
        "administration.OAI-PMH",
        "administration.vocabulary-types",
        "administration.pages_edit",
        "administration.page-details",
        "administration.pages",
        "administration.jobs-create",
        "administration.job-details",
        "administration.jobs-edit",
        "administration.jobs",
        "administration.run-details",
    ],
    "help": [
        "invenio_app_rdm.help_search",
        "invenio_app_rdm.help_statistics",
        "invenio_app_rdm.help_versioning",
    ],
    "dashboard": [
        "invenio_app_rdm_requests.user_dashboard_request_view",
        "invenio_app_rdm_users.uploads",
        "invenio_app_rdm_users.communities",
        "invenio_app_rdm_users.requests",
    ],
    "user_settings": [
        "invenio_oauthclient_settings.index",
        "invenio_userprofiles.profile",
    ],
    "global_stats": [
        "invenio_stats_dashboard.global_stats_dashboard",
    ],
    "community_stats": [
        "invenio_stats_dashboard.community_stats_dashboard",
    ],
    "utility": [
        "kcworks.task_results",
        "kcworks.admin_login",
        "kcworks.dev_ui_gallery",
        "kcworks.health_report_page",
    ],
}

KCWORKS_PAGE_NETWORK_OWNERSHIP = {
    "network_owned": [
        "community_detail",
        "community_stats",
    ],
    "never_owned": [
        "front_page",
        "records_search",
        "communities_search",
        "administration",
        "user_settings",
        "global_stats",
        "utility",
    ],
    "conditional_ownership": [
        "record_detail",
        "community_create",
        "deposit",
        "help",
        "dashboard",
    ],
}


class NetworkResolver:
    """Middleware service to resolve the current request's network context."""

    @staticmethod
    def _resolve_page_network(
        referrer,
        current_host,
        page_type,
        page_network,
        last_network_choice,
        login_method,
        user_emails,
        user_memberships,
    ) -> str:
        return "test_network"

    @staticmethod
    def _get_page_community():
        """Find the community described by the current page."""
        ...

    @staticmethod
    def resolve_network_context(app: Flask) -> None:
        """Resolve the appropriate network context for the current request."""
        configs = app.config.get("KCWORKS_NETWORKS", {})
        network_config = configs.get("test_network", None)
        site_url = app.config.get("SITE_UI_URL")
        # protocol = app.config.get("SITE_UI_PROTOCOL", "https")
        current_host = request.host.split(":")[0]
        # blueprint_name = request.blueprint
        page_type = [k for k, v in KCWORKS_PAGE_TYPES.items() if request.endpoint in v]
        resolved_network = NetworkResolver._resolve_page_network(
            request.referrer,
            current_host,
        )

        if network_config:
            new_context = NetworkContext(
                current_hostname=network_config.hostnames[0],
                is_primary=site_url in network_base_urls,
                config=network_config,
            )
        else:
            new_context = NetworkContext(
                current_hostname=network_config.hostnames[0],
                is_primary=site_url in network_base_urls,
                config=network_config,
            )
        g.network = new_context
        pass


def ensure_sso_before_network_resolver(app):
    """Ensure that the silent SSO check runs before network resolution.

    Both the silent SSO check and the network resolution run as app-level middleware at
    the start of each request. Both are registered on the Flask app's before_request
    list of functions.

    Since network resolution depends in part on user account information, the resolver
    must run after the SSO check. But since the network resolution may force a redirect
    onto a different (network-specific) domain, we don't want to wait any longer than
    necessary. So we ensure that the SSO check comes first in the before_request order,
    followed immediately by the network resolver.

    Since we cannot guarantee extension load order, this order check must be run in
    both of the extensions concerned: the one that registers the network resolver *and*
    the one that registers the SSO check.
    """
    before_funcs = app.before_request_funcs.get(None, [])
    try:
        sso_index = before_funcs.index(sso_silent_login_check)
        network_index = before_funcs.index(NetworkResolver.resolve_network_context)
        first, second = min(sso_index, network_index), max(sso_index, network_index)
        a = before_funcs[:first]
        b = before_funcs[first:second]
        c = before_funcs[second:]
        before_funcs = [
            sso_silent_login_check,
            NetworkResolver.resolve_network_context,
            *a,
            *b,
            *c,
        ]
        app.before_request_funcs[None] = before_funcs
    except ValueError:
        # One or the other of the functions hasn't yet been registered.
        # Wait to reorder until they both are in the list.
        pass
