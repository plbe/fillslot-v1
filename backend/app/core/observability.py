from __future__ import annotations

from contextvars import ContextVar, Token
from typing import Any

from sentry_sdk import configure_scope

_request_id_ctx: ContextVar[str | None] = ContextVar("fillslot_request_id", default=None)
_task_id_ctx: ContextVar[str | None] = ContextVar("fillslot_task_id", default=None)


def set_request_id(request_id: str | None) -> Token[str | None]:
    return _request_id_ctx.set(request_id)


def reset_request_id(token: Token[str | None]) -> None:
    _request_id_ctx.reset(token)


def set_task_id(task_id: str | None) -> Token[str | None]:
    return _task_id_ctx.set(task_id)


def reset_task_id(token: Token[str | None]) -> None:
    _task_id_ctx.reset(token)


def get_request_id(default: str | None = None) -> str | None:
    value = _request_id_ctx.get()
    if value:
        return value
    return default


def get_task_id(default: str | None = None) -> str | None:
    value = _task_id_ctx.get()
    if value:
        return value
    return default


def current_correlation_fields() -> dict[str, str]:
    payload: dict[str, str] = {}
    request_id = get_request_id()
    task_id = get_task_id()
    if request_id:
        payload["request_id"] = request_id
    if task_id:
        payload["task_id"] = task_id
    return payload


def merge_correlation_metadata(metadata_json: dict[str, Any] | list[Any] | None) -> dict[str, Any] | list[Any] | None:
    correlation = current_correlation_fields()
    if not correlation:
        return metadata_json

    if metadata_json is None:
        return dict(correlation)
    if isinstance(metadata_json, dict):
        merged = dict(metadata_json)
        merged.update({key: value for key, value in correlation.items() if key not in merged})
        return merged
    return metadata_json


def set_sentry_correlation_tags(*, endpoint: str | None = None, practice_id: str | None = None) -> None:
    with configure_scope() as scope:
        request_id = get_request_id()
        task_id = get_task_id()
        if request_id:
            scope.set_tag("request_id", request_id)
        if task_id:
            scope.set_tag("task_id", task_id)
        if endpoint:
            scope.set_tag("endpoint", endpoint)
        if practice_id:
            scope.set_tag("practice_id", practice_id)
