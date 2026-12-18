# Part of Knowledge Commons Works
# Copyright (C) 2026 MESH Research
#
# KCWorks is free software; you can redistribute it and/or modify it under the
# terms of the MIT License; see LICENSE file for more details.

"""API-app exception transforms.

Unhandled API exceptions that no resource handler converted can be mapped
here to an `HTTPException` before Invenio-REST turns them into a 500.
Themed UI handlers and the shared 5xx logging wrap live elsewhere in
`kcworks.views.error_handlers`.
"""

import functools
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from flask import Flask, request
from flask import current_app as app
from flask_resources import HTTPJSONException
from werkzeug.exceptions import HTTPException

from kcworks.views.error_handlers import _format_stack_frames


@dataclass(frozen=True, slots=True)
class ApiExceptionTransform:
    """One row in the API exception transform table.

    Attributes:
        exc_type: Exception class to match (`isinstance`).
        to_http: Build the `HTTPException` to re-raise.
        endpoint_prefixes: Blueprint/endpoint prefixes this rule applies to
            (e.g. `("iiif",)` matches `iiif` and `iiif.base`). `None` means
            every endpoint. First matching rule wins.
    """

    exc_type: type[BaseException]
    to_http: Callable[[BaseException], HTTPException]
    endpoint_prefixes: tuple[str, ...] | None = None


# Per-rule endpoint scope — same exception type can map differently per
# blueprint (or be ignored outside listed prefixes).
API_EXCEPTION_TRANSFORMS: tuple[ApiExceptionTransform, ...] = (
    ApiExceptionTransform(
        exc_type=ValueError,
        to_http=lambda e: HTTPJSONException(
            code=400,
            description="Bad request.",
        ),
        endpoint_prefixes=("iiif",),
    ),
)


def _endpoint_matches(endpoint: str, prefixes: tuple[str, ...] | None) -> bool:
    """True if `endpoint` is covered by `prefixes` (`None` = all endpoints).

    Args:
        endpoint: Flask endpoint name (e.g. `iiif.base`).
        prefixes: Blueprint/endpoint prefixes, or `None` for all endpoints.

    Returns:
        Whether this endpoint should be considered a match for the rule.
    """
    if prefixes is None:
        return True
    return any(endpoint == p or endpoint.startswith(f"{p}.") for p in prefixes)


def _transform(exc: BaseException, endpoint: str) -> HTTPException | None:
    """Return an HTTPException to re-raise, or None to leave the error alone.

    Walks `API_EXCEPTION_TRANSFORMS` in order; first rule whose `exc_type` and
    `endpoint_prefixes` both match wins.
    """
    for rule in API_EXCEPTION_TRANSFORMS:
        if not isinstance(exc, rule.exc_type):
            continue
        if not _endpoint_matches(endpoint, rule.endpoint_prefixes):
            continue
        return rule.to_http(exc)
    return None


def _wrap_view(view: Callable[..., Any], endpoint: str) -> Callable[..., Any]:
    if getattr(view, "_kcworks_api_error_wrapped", False):
        return view

    @functools.wraps(view)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        try:
            return view(*args, **kwargs)
        except HTTPException:
            raise  # already a proper HTTP response path
        except Exception as exc:
            mapped = _transform(exc, endpoint)
            if mapped is None:
                raise
            app.logger.warning(
                "API error transform %s → HTTP %s for %s %s (endpoint=%s).\n%s",
                type(exc).__name__,
                getattr(mapped, "code", "?"),
                request.method,
                request.path,
                endpoint,
                _format_stack_frames(exc),
            )
            raise mapped from exc

    wrapped._kcworks_api_error_wrapped = True  # ty: ignore[missing-attribute]
    return wrapped


def install_api_error_transforms(target_app: Flask) -> None:
    """Wrap API views so `API_EXCEPTION_TRANSFORMS` can re-raise as HTTPExceptions.

    Complements `wrap_error_handlers_with_logging` (observability for
    errors that already have blueprint handlers). This path covers unhandled
    exceptions that would otherwise become 5xx. Which endpoints a rule applies
    to is decided per row via `ApiExceptionTransform.endpoint_prefixes`.

    Args:
        target_app: The API Flask application.
    """
    for endpoint, view in list(target_app.view_functions.items()):
        target_app.view_functions[endpoint] = _wrap_view(view, endpoint)
