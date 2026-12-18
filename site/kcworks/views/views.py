# Part of Knowledge Commons Works
# Copyright (C) 2023-2026, MESH Research
#
# Knowledge-Commons-Works is free software; you can redistribute it and/or
# modify it under the terms of the MIT License; see LICENSE file for more details.


"""Additional KCWorks views."""

from flask import Blueprint, jsonify, make_response
from invenio_records_resources.services.errors import PermissionDeniedError
from werkzeug.exceptions import Forbidden, MethodNotAllowed

from kcworks.views.admin_login.admin_login import AdminLogin
from kcworks.views.api.hard_delete import (
    RecordHardDeleteAPI,
    RecordsHardDeleteBulkAPI,
)
from kcworks.views.api.health import HealthReportAPI
from kcworks.views.api.notifications import InternalNotifications
from kcworks.views.dev_ui_gallery import dev_ui_gallery
from kcworks.views.health_ui import health_report_page
from kcworks.views.task_results.task_results import TaskResults


def create_blueprint(app):
    """Register blueprint routes on app.

    Returns:
        Blueprint: The configured blueprint.
    """
    blueprint = Blueprint(
        "kcworks",
        __name__,
        template_folder="../templates",
    )

    task_results_view = TaskResults.as_view("task_results")
    blueprint.add_url_rule(
        "/task_results",
        view_func=task_results_view,
        defaults={"task_id": None},
        methods=["GET"],
    )
    blueprint.add_url_rule(
        "/task_results/<task_id>",
        view_func=task_results_view,
        methods=["GET"],
    )

    blueprint.add_url_rule(
        "/admin_login",
        view_func=AdminLogin.as_view("admin_login"),
    )

    blueprint.add_url_rule(
        "/dev/ui-gallery",
        view_func=dev_ui_gallery,
        methods=["GET"],
    )

    blueprint.add_url_rule(
        "/health",
        view_func=health_report_page,
        methods=["GET"],
    )

    # Register context processor
    # blueprint.app_context_processor(search_app_context)

    return blueprint


def create_api_blueprint(app):
    """Register API blueprint routes on app.

    Returns:
        Blueprint: The configured API blueprint.
    """
    with app.app_context():
        blueprint = Blueprint(
            "kcworks_api",
            __name__,
            # url_prefix="/api",  # NOTE: already registered as api blueprint
        )

        blueprint.add_url_rule(
            "/users/me/notifications/unread/<string:action>",
            view_func=InternalNotifications.as_view("internal_notifications"),
            methods=["GET", "DELETE"],
        )

        blueprint.add_url_rule(
            "/health/report",
            view_func=HealthReportAPI.as_view("health_report_api"),
            methods=["GET"],
        )

        blueprint.add_url_rule(
            "/records/<pid_value>/hard-delete",
            view_func=RecordHardDeleteAPI.as_view("record_hard_delete_api"),
            methods=["DELETE"],
        )
        blueprint.add_url_rule(
            "/records/hard-delete",
            view_func=RecordsHardDeleteBulkAPI.as_view(
                "records_hard_delete_bulk_api"
            ),
            methods=["POST"],
        )

        # Register error handlers
        blueprint.register_error_handler(
            Forbidden,
            lambda e: make_response(
                jsonify({
                    "message": "You are not authorized to perform this action",
                    "status": 403,
                }),
                403,
            ),
        )
        blueprint.register_error_handler(
            MethodNotAllowed,
            lambda e: make_response(
                jsonify({"message": "Method not allowed", "status": 405}), 405
            ),
        )
        blueprint.register_error_handler(
            PermissionDeniedError,
            lambda e: make_response(
                jsonify({
                    "message": "You are not authorized to perform this action",
                    "status": 403,
                }),
                403,
            ),
        )

    return blueprint
