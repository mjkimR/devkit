"""Recover reminders by thread. Require independent evidence for consequential actions."""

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
from devkit_dist.features.project.repositories.working_context import (
    ContextStore,
    ContextUnavailableError,
    checkout_root,
)
from devkit_dist.features.project.services.working_context import present
from devkit_dist.features.project.usecases.task_approach import ResolveTaskApproach

_COMMON = {"task_context", "request", "assignment", "confirmed"}
_BRIEF = {"name", "completion", "brief"}
_DIRECTION = {"instruction", "rationale", "next_action"}
_PAIR = {"generation", "revision"}
_OWNER = {"project", "worktree", "request", "assignment", "caller"}
_BINDING = _OWNER | _BRIEF | {"host", "role", "scope"}
_PROGRESS = _DIRECTION | {"progress", "pending", "evidence", "outstanding"}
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


def _tags_valid(tags: object) -> bool:
    return isinstance(tags, list) and all(_text(tag) for tag in tags) and len(set(tags)) == len(tags)


def _fields_error(fields: object, *, changes: bool = False) -> str | None:
    if not isinstance(fields, dict) or (changes and not fields):
        return "Supply changes as a nonempty JSON object"
    if fields.keys() - _PROGRESS:
        return "Remove unsupported fields from changes"
    for key, value in fields.items():
        if changes and key in ("pending", "outstanding"):
            if value is not None and not _text(value):
                return f"Supply changes.{key} as a nonblank string or null to clear it"
        elif key == "evidence":
            if not isinstance(value, list) or not all(_text(link) for link in value):
                return "Supply changes.evidence as an array of nonblank strings"
        elif not _text(value):
            return f"Supply changes.{key} as a nonblank string"
    if ("instruction" in fields or "rationale" in fields) and not _DIRECTION.issubset(fields):
        return "Include instruction, rationale and next_action together for a correction"
    return None


def _request(root: Path, operation: str, raw: bytes, *, preview: bool) -> dict[str, Any]:
    try:
        data = strict_json_loads(raw.decode("utf-8"), reject_constants=True)
    except (ValueError, RecursionError):
        raise ArgumentError("Supply one UTF-8 JSON object with unique fields for the context command") from None
    if not isinstance(data, dict):
        raise ArgumentError("Supply a context request object")

    keys = _COMMON.copy()
    if operation == "bind":
        if "shared" in data:
            keys.update(_PAIR | {"shared"})
        else:
            keys.update(_BRIEF | {"tags"})
            if "assignment" in data:
                data.setdefault("name", data["assignment"])
            if "changes" in data:
                keys.add("changes")
            if not _tags_valid(data.setdefault("tags", [])):
                raise ArgumentError("Supply tags as an array of unique nonblank strings")
    elif operation == "checkpoint":
        keys.update(_PAIR | {"changes"})
    elif operation == "retire":
        keys.add("stopped")
        if not preview:
            keys.update(_PAIR)
    if data.keys() - keys:
        raise ArgumentError("Remove unsupported fields from the context request")
    if missing := keys - data.keys():
        raise ContextUnverifiedError(f"Supply the missing {operation} fields {', '.join(sorted(missing))}")
    for key in keys & (_BRIEF | {"request", "assignment", "generation"}):
        if not _text(data[key]):
            raise ArgumentError(f"Supply {key} as a nonblank UTF-8 string")
    if "revision" in keys and not _revision(data["revision"]):
        raise ArgumentError("Supply a nonnegative integer revision")
    if not all(data[key] is True for key in keys & {"stopped", "confirmed", "shared"}):
        raise ContextUnverifiedError(_UNVERIFIED)
    continuation = data.pop("task_context")
    if not isinstance(continuation, dict) or continuation.get("mode") != "continue":
        raise ArgumentError("Supply the original active continuation as task_context")
    data["task"] = asdict(ResolveTaskApproach().execute(root, continuation).task)
    return data


def _validate_record(root: Path, record: dict[str, Any]) -> None:
    # Prior delegate slots remain occupied but never participate in Host lookup or mutation.
    if record.get("role") in ("reader", "writer"):
        return
    version = record.get("version")
    extra = {"tags"} if version == 2 else set()
    if (
        type(version) is not int
        or version not in (1, 2)
        or record.keys() != _BINDING | _PAIR | {"version", "task", "fields"} | extra
        or not _generation(record["generation"])
        or not _revision(record["revision"])
        or not all(_text(record[key]) for key in _BINDING)
        or record["role"] != "host"
        or record["caller"] != record["host"]
        or (version == 1 and record["assignment"] != "host")
        or not _tags_valid(record.get("tags", []))
        or _fields_error(record["fields"])
        or not isinstance(record["task"], dict)
    ):
        raise ContextUnavailableError("The working context record has an unsupported or invalid format")
    task = record["task"]
    try:
        ResolveTaskApproach().execute(
            root, {"mode": "continue", "task_id": task.get("task_id"), "state": "active", "evidence": [task]}
        )
    except (ArgumentError, TaskApproachUnresolvedError):
        raise ContextUnavailableError("The stored task reference is invalid") from None


def _match(record: dict[str, Any], data: dict[str, Any]) -> None:
    if record["role"] != "host" or any(record[key] != data[key] for key in _OWNER | {"task"}):
        raise ContextUnverifiedError(_UNVERIFIED)


def _pair(record: dict[str, Any]) -> dict[str, object]:
    return {"generation": record["generation"], "revision": record["revision"]}


def _checkpoint(record: dict[str, Any], changes: dict[str, Any]) -> None:
    if error := _fields_error(changes, changes=True):
        raise ArgumentError(error)
    fields = record["fields"]
    if "instruction" in changes:
        if "outstanding" in fields and "outstanding" not in changes:
            raise ArgumentError(
                "A new instruction requires review of outstanding assignments",
                fix="Include outstanding in changes with the current assignments or use null to clear it.",
            )
        fields.pop("pending", None)
    for key, value in changes.items():
        if value is None:
            fields.pop(key, None)
        else:
            fields[key] = value


def _read(root: Path, store: ContextStore, data: dict[str, Any], *, mutation: bool) -> dict[str, Any]:
    record = store.read(validate=lambda record: _validate_record(root, record))
    if record is None:
        if mutation:
            raise ContextStaleError("The assignment is no longer bound")
        raise ContextUnverifiedError(_UNVERIFIED)
    _match(record, data)
    if mutation and _pair(record) != _pair(data):
        raise ContextStaleError("The observed working context version is no longer current")
    return record


def _row(record: dict[str, Any]) -> dict[str, Any]:
    result = {key: record[key] for key in ("request", "assignment", "name", "completion", "brief")}
    result.update(record["task"], tags=record.get("tags", []))
    result.update(_pair(record))
    fields = record["fields"]
    result.update(fields)
    if "instruction" in fields:
        del result["completion"]
        result.update(brief=fields["instruction"], completion_status="reconfirm")
    return result


def _records(root: Path, store: ContextStore) -> list[dict[str, Any]]:
    records = store.records(validate=lambda record: _validate_record(root, record))
    return [record for record in records if record["role"] == "host"]


def _check_bindings(records: list[dict[str, Any]]) -> None:
    tasks: dict[str, tuple[dict[str, Any], str]] = {}
    names: set[tuple[str, str]] = set()
    for record in records:
        task_id = record["task"]["task_id"]
        proof = record["task"], record["request"]
        if tasks.setdefault(task_id, proof) != proof:
            raise ContextUnverifiedError(_UNVERIFIED)
        name = task_id, record["name"]
        if name in names:
            raise ContextUnverifiedError(_UNVERIFIED)
        names.add(name)


def _discover(root: Path, caller: str, name: str | None, task_id: str | None, tag: str | None) -> list[dict[str, Any]]:
    store = ContextStore(root)
    with store.membership(shared=True):
        if store.held(caller):
            raise ContextUnverifiedError(_UNVERIFIED)
        records = _records(root, store)
        _check_bindings(records)
        matches = []
        for record in records:
            if record["worktree"] != str(root) or record["caller"] != caller or record["version"] != 2:
                continue
            if name is not None and name != record["name"]:
                continue
            if task_id is not None and task_id != record["task"]["task_id"]:
                continue
            if tag is not None and tag not in record["tags"]:
                continue
            matches.append(_row(record))
    if not matches or (name is not None and len(matches) != 1):
        fix = ContextUnverifiedError.fix or ""
        if name is not None and task_id is None:
            fix += (
                " If the name repeats across tasks, use refresh NAME --task-id ID "
                "with the independently verified original task ID."
            )
        raise ContextUnverifiedError(_UNVERIFIED, fix=fix)
    return matches


class WorkingContext(BaseUseCase):
    """Discover only the caller's reminders. Never infer a mutation target."""

    def execute(
        self,
        root: Path,
        operation: str,
        raw: bytes,
        *,
        start: Path | None = None,
        name: str | None = None,
        task_id: str | None = None,
        tag: str | None = None,
        confirm: bool = False,
        detail: bool = False,
        evidence: bool = False,
        offset: int | None = None,
        preview: bool = False,
    ) -> dict[str, object]:
        if (
            operation not in ("bind", "refresh", "checkpoint", "retire")
            or ((confirm or detail or evidence or offset is not None) and operation != "refresh")
            or (preview and operation != "retire")
        ):
            raise ArgumentError("Use options for the selected operation. Only retire supports preview")
        filters = [value for value in (name, task_id, tag) if value is not None]
        if (
            (filters and (operation != "refresh" or confirm))
            or not all(_text(value) for value in filters)
            or (task_id is not None and name is None)
            or (tag is not None and name is not None)
        ):
            raise ArgumentError("Use refresh NAME [--task-id ID], refresh --tag TAG or refresh --confirm separately")
        if start is not None and checkout_root(start) != root:
            raise ContextUnverifiedError(_UNVERIFIED)
        caller = os.environ.get("CODEX_THREAD_ID")
        if not caller or not _text(caller):
            raise ContextUnverifiedError(_UNVERIFIED)
        if operation == "refresh" and not confirm:
            rows = _discover(root, caller, name, task_id, tag)
            return present(rows, detail=detail, evidence=evidence, offset=offset, tagged=tag is not None)
        data = _request(root, operation, raw, preview=preview)
        store = ContextStore(root, data["task"]["task_id"], data["assignment"])
        data.update(project=store.project, worktree=str(root), caller=caller)
        if preview:
            return _pair(_read(root, store, data, mutation=False))
        create = operation == "bind" and "shared" not in data
        with store.membership(create=create, shared=operation in ("refresh", "checkpoint")):
            if operation != "retire" and "shared" not in data and store.held(caller):
                raise ContextUnverifiedError(_UNVERIFIED)
            if operation == "refresh":
                row = _row(_read(root, store, data, mutation=False))
                return present([row], detail=detail, evidence=evidence, offset=offset, tagged=False)
            with store.locked(create=create):
                if create:
                    existing = store.read(validate=lambda record: _validate_record(root, record))
                    if existing is not None:
                        _match(existing, data)
                        raise ContextStaleError("The assignment is already bound")
                    _check_bindings([*_records(root, store), data])
                    # Retain the v2 storage shape. Only the current thread can own a new note.
                    binding = {key: data[key] for key in _OWNER | _BRIEF | {"tags", "task"}}
                    binding.update(host=caller, role="host", scope="host", version=2)
                    binding.update(generation=str(uuid4()), revision=0, fields={})
                    if "changes" in data:
                        _checkpoint(binding, data["changes"])
                    store.write(binding)
                    return {"assignment": data["assignment"], **_pair(binding)}

                record = _read(root, store, data, mutation=True)
                if operation == "checkpoint":
                    _checkpoint(record, data["changes"])
                    record["revision"] += 1
                    store.write(record)
                    return _pair(record)
                if "shared" in data:
                    store.withhold(caller)
                    return {"shared": True}

                release = store.held(caller) and not any(
                    other["caller"] == caller
                    and other["worktree"] == data["worktree"]
                    and (other["task"], other["assignment"]) != (data["task"], data["assignment"])
                    for other in _records(root, store)
                )
                store.remove()
                if release:
                    store.release(caller)
                return {"retired": True}
