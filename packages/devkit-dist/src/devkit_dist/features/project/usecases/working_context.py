"""Verify independent handoff evidence before reading or updating an assignment's note."""

import os
from dataclasses import asdict
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_dist.features.project.models.strict_json import strict_json_loads
from devkit_dist.features.project.models.task_approach import TaskApproachUnresolvedError
from devkit_dist.features.project.models.working_context import ContextStaleError, ContextUnverifiedError
from devkit_dist.features.project.repositories.working_context import ContextStore, ContextUnavailableError
from devkit_dist.features.project.usecases.task_approach import ResolveTaskApproach

_LOCATION = {"project", "worktree", "request", "assignment"}
_CALLER = {"caller", "role", "scope"}
_BRIEF = {"name", "completion", "brief"}
_PAIR = {"generation", "revision"}
_BINDING = _LOCATION | _CALLER | _BRIEF | {"host"}
_PROGRESS = {"progress", "pending", "next_action", "instruction", "rationale", "evidence"}
_UNVERIFIED = "The current assignment could not be verified"


def _text(value: object) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        value.encode("utf-8")
    except UnicodeError:
        return False
    return True


def _revision(value: object) -> bool:
    return type(value) is int and value >= 0


def _generation(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return str(UUID(value, version=4)) == value
    except ValueError:
        return False


def _binding_valid(data: dict[str, Any]) -> bool:
    if data["role"] not in ("host", "writer", "reader"):
        return False
    is_host = data["role"] == "host"
    return (data["assignment"] == "host") == is_host and (data["caller"] == data["host"]) == is_host


def _fields_valid(fields: object, role: object) -> bool:
    if not isinstance(fields, dict) or (role == "reader" and fields):
        return False
    allowed = _PROGRESS | {"outstanding"} if role == "host" else _PROGRESS
    if fields.keys() - allowed:
        return False
    if ("instruction" in fields or "rationale" in fields) and not {
        "instruction",
        "rationale",
        "next_action",
    } <= fields.keys():
        return False
    for key, value in fields.items():
        if key == "evidence":
            if not isinstance(value, list) or not all(_text(link) for link in value):
                return False
        elif not _text(value):
            return False
    return True


def _request_keys(operation: str, *, replace: bool, preview: bool) -> set[str]:
    keys = _LOCATION | {"task_context"}
    if operation in ("bind", "retire"):
        keys.update({"host", "authorized"})
        if replace or operation == "retire":
            keys.update({"previous_caller", "stopped"})
            if not preview:
                keys.update(_PAIR)
        if operation == "bind" and not preview:
            keys.update(_CALLER | _BRIEF)
    else:
        keys.update(_CALLER | {"confirmed"})
        if operation == "checkpoint":
            keys.update(_PAIR | {"changes"})
    return keys


def _request(root: Path, operation: str, raw: bytes, *, replace: bool, preview: bool) -> dict[str, Any]:
    try:
        data = strict_json_loads(raw.decode("utf-8"), reject_constants=True)
    except (ValueError, RecursionError):
        raise ArgumentError("Supply one UTF-8 JSON object with unique fields for the context command") from None
    if not isinstance(data, dict):
        raise ArgumentError("Supply a context request object")

    keys = _request_keys(operation, replace=replace, preview=preview)
    if data.keys() - keys:
        raise ArgumentError("Remove unsupported fields from the context request")
    if keys - data.keys():
        raise ContextUnverifiedError(_UNVERIFIED)
    for key in keys - {"task_context", "changes", "revision", "authorized", "stopped", "confirmed"}:
        if not _text(data[key]):
            raise ArgumentError("Supply nonblank UTF-8 strings for context text fields")
    if "revision" in keys and not _revision(data["revision"]):
        raise ArgumentError("Supply a nonnegative integer revision")
    if not all(data[key] is True for key in keys & {"authorized", "stopped", "confirmed"}):
        raise ContextUnverifiedError(_UNVERIFIED)
    actor = data["host" if operation in ("bind", "retire") else "caller"]
    if os.environ.get("CODEX_THREAD_ID") != actor or data["worktree"] != str(root.resolve()):
        raise ContextUnverifiedError(_UNVERIFIED)
    # A running delegate cannot be the independent Host confirming its own stop.
    if "previous_caller" in data and data["assignment"] != "host" and actor == data["previous_caller"]:
        raise ContextUnverifiedError(_UNVERIFIED)
    if operation == "bind" and not preview and not _binding_valid(data):
        raise ContextUnverifiedError(_UNVERIFIED)
    if operation == "checkpoint":
        changes = data["changes"]
        if data["role"] == "reader" or (
            isinstance(changes, dict) and "outstanding" in changes and data["role"] != "host"
        ):
            raise ContextUnverifiedError(_UNVERIFIED)
        if not changes or not _fields_valid(changes, data["role"]):
            raise ArgumentError(
                "Supply permitted changes and include instruction, rationale and next_action together for a correction"
            )

    continuation = data.pop("task_context")
    if not isinstance(continuation, dict) or continuation.get("mode") != "continue":
        raise ArgumentError("Supply the original active continuation as task_context")
    data["task"] = asdict(ResolveTaskApproach().execute(root, continuation).task)
    return data


def _validate_record(root: Path, record: dict[str, Any], data: dict[str, Any]) -> None:
    if (
        record.keys() != _BINDING | _PAIR | {"version", "task", "fields"}
        or type(record["version"]) is not int
        or record["version"] != 1
        or not _generation(record["generation"])
        or not _revision(record["revision"])
        or not all(_text(record[key]) for key in _BINDING)
        or not _binding_valid(record)
        or not _fields_valid(record["fields"], record["role"])
    ):
        raise ContextUnavailableError("The working context record has an unsupported or invalid format")
    # Exact equality covers the task schema. On mismatch ask the resolver to
    # distinguish malformed evidence from another valid original task.
    if record["task"] != data["task"]:
        try:
            ResolveTaskApproach().execute(
                root,
                {
                    "mode": "continue",
                    "task_id": data["task"]["task_id"],
                    "state": "active",
                    "evidence": [data["task"], record["task"]],
                },
            )
        except ArgumentError:
            raise ContextUnavailableError("The stored task reference is invalid") from None
        except TaskApproachUnresolvedError:
            pass
        raise ContextUnverifiedError(_UNVERIFIED)
    if any(record[key] != data[key] for key in _LOCATION):
        raise ContextUnverifiedError(_UNVERIFIED)


def _pair(record: dict[str, Any]) -> dict[str, object]:
    return {"generation": record["generation"], "revision": record["revision"]}


def _read(root: Path, store: ContextStore, data: dict[str, Any], *, mutation: bool) -> dict[str, Any]:
    record = store.read()
    if record is None:
        if mutation:
            raise ContextStaleError("The assignment is no longer bound")
        raise ContextUnverifiedError(_UNVERIFIED)
    _validate_record(root, record, data)
    if mutation and _pair(record) != _pair(data):
        raise ContextStaleError("The observed working context version is no longer current")
    if "previous_caller" in data:
        if record["caller"] != data["previous_caller"]:
            raise ContextUnverifiedError(_UNVERIFIED)
    elif any(record[key] != data[key] for key in _CALLER):
        raise ContextUnverifiedError(_UNVERIFIED)
    return record


class WorkingContext(BaseUseCase):
    """Operate on one disposable note. A thread match alone never selects an assignment."""

    def execute(
        self,
        root: Path,
        operation: str,
        raw: bytes,
        *,
        confirm: bool = False,
        evidence: bool = False,
        replace: bool = False,
        preview: bool = False,
    ) -> dict[str, object]:
        if (
            operation not in ("bind", "refresh", "checkpoint", "retire")
            or ((confirm or evidence) and operation != "refresh")
            or (replace and operation != "bind")
            or (preview and not (replace or operation == "retire"))
        ):
            raise ArgumentError("Use options for the selected operation. Preview requires bind --replace or retire")
        if operation == "refresh" and not confirm:
            raise ContextUnverifiedError(_UNVERIFIED)
        data = _request(root, operation, raw, replace=replace, preview=preview)
        store = ContextStore(root, data["project"], data["task"]["task_id"], data["assignment"])
        if preview or operation == "refresh":
            record = _read(root, store, data, mutation=False)
            if preview:
                return _pair(record)
            result = {key: record[key] for key in ("assignment", "name", "role", "scope", "completion", "brief")}
            result.update(_pair(record))
            result.update(record["fields"])
            if not evidence:
                result.pop("evidence", None)
            return result

        create = operation == "bind" and not replace
        with store.locked(create=create):
            fields = {}
            if create:
                existing = store.read()
                if existing is not None:
                    _validate_record(root, existing, data)
                    raise ContextStaleError("The assignment is already bound")
            else:
                record = _read(root, store, data, mutation=True)
                if operation == "retire":
                    store.remove()
                    return {"retired": True}
                if operation == "checkpoint":
                    record["fields"].update(data["changes"])
                    record["revision"] += 1
                    store.write(record)
                    return _pair(record)
                if record["role"] == data["role"] and record["scope"] == data["scope"]:
                    fields = record["fields"]

            binding = {key: data[key] for key in _BINDING}
            binding.update(version=1, task=data["task"], generation=str(uuid4()), revision=0, fields=fields)
            store.write(binding)
            return {"assignment": data["assignment"], **_pair(binding)}
