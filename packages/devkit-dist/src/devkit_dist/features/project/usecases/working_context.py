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

_LOCATION = {"project", "worktree", "request", "assignment"}
_CALLER = {"caller", "role", "scope"}
_BRIEF = {"name", "completion", "brief"}
_DIRECTION = {"instruction", "rationale", "next_action"}
_CORRECTION = _DIRECTION | {"completion"}
_PAIR = {"generation", "revision"}
_BINDING = _LOCATION | _CALLER | _BRIEF | {"host"}
_PROGRESS = _DIRECTION | {"progress", "pending", "evidence"}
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
    return (is_host or data["assignment"] != "host") and (data["caller"] == data["host"]) == is_host


def _tags_valid(tags: object) -> bool:
    return isinstance(tags, list) and all(_text(tag) for tag in tags) and len(set(tags)) == len(tags)


def _fields_valid(fields: object, role: object, *, changes: bool = False) -> bool:
    if not isinstance(fields, dict) or (role == "reader" and fields):
        return False
    allowed = _PROGRESS | {"outstanding"} if role == "host" else _PROGRESS
    if fields.keys() - allowed:
        return False
    if ("instruction" in fields or "rationale" in fields) and not _DIRECTION.issubset(fields):
        return False
    for key, value in fields.items():
        if changes and key in ("pending", "outstanding") and value is None:
            continue
        if key == "evidence":
            if not isinstance(value, list) or not all(_text(link) for link in value):
                return False
        elif not _text(value):
            return False
    return True


def _valid_correction(value: object) -> bool:
    return isinstance(value, dict) and value.keys() == _CORRECTION and all(_text(item) for item in value.values())


def _matches_brief(binding: dict[str, Any], correction: dict[str, str]) -> bool:
    return binding["brief"] == correction["instruction"] and binding["completion"] == correction["completion"]


def _request_keys(operation: str, *, replace: bool, preview: bool) -> set[str]:
    keys = _LOCATION | {"task_context"}
    if operation == "correct":
        keys.update(_CALLER | {"host", "authorized"})
        if not preview:
            keys.update(_PAIR | {"correction"})
    elif operation in ("bind", "retire"):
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
    if operation == "checkpoint":
        caller = os.environ.get("CODEX_THREAD_ID")
        if not _text(caller):
            raise ContextUnverifiedError(_UNVERIFIED)
        data.setdefault("caller", caller)
        data.setdefault("worktree", str(root.resolve()))
        keys -= {"project", "role", "scope"} - data.keys()
    if operation == "bind" and not replace and "shared" in data:
        keys = _LOCATION | _PAIR | {"task_context", "host", "authorized", "caller", "shared"}
    elif operation == "bind" and not preview:
        keys.add("tags")
        if not _tags_valid(data.setdefault("tags", [])):
            raise ArgumentError("Supply tags as an array of unique nonblank strings")
    if replace and not preview and "correction" in data:
        keys.add("correction")
    if "correction" in keys and not _valid_correction(data.get("correction")):
        raise ArgumentError(
            "Supply exactly instruction, rationale, completion and next_action as nonblank text in correction"
        )
    if data.keys() - keys:
        raise ArgumentError("Remove unsupported fields from the context request")
    if missing := keys - data.keys():
        raise ContextUnverifiedError(f"Supply the missing {operation} fields {', '.join(sorted(missing))}")
    for key in keys - {
        "task_context",
        "changes",
        "correction",
        "revision",
        "authorized",
        "stopped",
        "confirmed",
        "tags",
        "shared",
    }:
        if not _text(data[key]):
            raise ArgumentError("Supply nonblank UTF-8 strings for context text fields")
    if "revision" in keys and not _revision(data["revision"]):
        raise ArgumentError("Supply a nonnegative integer revision")
    if not all(data[key] is True for key in keys & {"authorized", "stopped", "confirmed", "shared"}):
        raise ContextUnverifiedError(_UNVERIFIED)
    if operation == "correct" and data["role"] not in ("reader", "writer"):
        raise ContextUnverifiedError(_UNVERIFIED)
    actor = data["host" if "authorized" in keys else "caller"]
    if os.environ.get("CODEX_THREAD_ID") != actor or data["worktree"] != str(root.resolve()):
        raise ContextUnverifiedError(_UNVERIFIED)
    if operation == "bind" and not preview and "shared" not in data and not _binding_valid(data):
        raise ContextUnverifiedError(_UNVERIFIED)
    continuation = data.pop("task_context")
    if not isinstance(continuation, dict) or continuation.get("mode") != "continue":
        raise ArgumentError("Supply the original active continuation as task_context")
    data["task"] = asdict(ResolveTaskApproach().execute(root, continuation).task)
    return data


def _validate_record(root: Path, record: dict[str, Any]) -> None:
    version = record.get("version")
    extra = {"tags"} if version == 2 else set()
    if "correction" in record:
        extra.add("correction")
    if (
        type(version) is not int
        or version not in (1, 2)
        or record.keys() != _BINDING | _PAIR | {"version", "task", "fields"} | extra
        or not _generation(record["generation"])
        or not _revision(record["revision"])
        or not all(_text(record[key]) for key in _BINDING)
        or not _binding_valid(record)
        or (version == 1 and record["role"] == "host" and record["assignment"] != "host")
        or not _tags_valid(record.get("tags", []))
        or not _fields_valid(record["fields"], record["role"])
        or (
            "correction" in record
            and (
                record["role"] == "host"
                or not _valid_correction(record["correction"])
                or not _matches_brief(record, record["correction"])
            )
        )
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
    if any(record[key] != data[key] for key in _LOCATION | {"task"}):
        raise ContextUnverifiedError(_UNVERIFIED)


def _pair(record: dict[str, Any]) -> dict[str, object]:
    return {"generation": record["generation"], "revision": record["revision"]}


def _progress(record: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in record["fields"].items() if key in ("progress", "evidence")}


def _local_fields(record: dict[str, Any]) -> dict[str, Any]:
    # Older corrected notes may still have a local action and its obsolete question.
    if "correction" in record and "next_action" in record["fields"]:
        return _progress(record)
    return record["fields"]


def _checkpoint(record: dict[str, Any], changes: dict[str, Any]) -> None:
    # Use the bound permissions only after checking caller, generation and revision under the slot lock.
    role = record["role"]
    if role == "reader" or (isinstance(changes, dict) and "outstanding" in changes and role != "host"):
        raise ContextUnverifiedError(_UNVERIFIED)
    if "correction" in record and isinstance(changes, dict) and _DIRECTION & changes.keys():
        raise ArgumentError(
            "A Host correction controls this assignment's direction",
            fix="Omit instruction, rationale and next_action. Ask the Host to correct the direction if needed.",
        )
    if not changes or not _fields_valid(changes, role, changes=True):
        raise ArgumentError(
            "Supply permitted changes and include instruction, rationale and next_action together for a correction"
        )
    fields = _local_fields(record)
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
    record["fields"] = fields


def _read(root: Path, store: ContextStore, data: dict[str, Any], *, mutation: bool) -> dict[str, Any]:
    record = store.read(validate=lambda record: _validate_record(root, record))
    if record is None:
        if mutation:
            raise ContextStaleError("The assignment is no longer bound")
        raise ContextUnverifiedError(_UNVERIFIED)
    _match(record, data)
    if mutation and _pair(record) != _pair(data):
        raise ContextStaleError("The observed working context version is no longer current")
    if "previous_caller" in data:
        if record["caller"] != data["previous_caller"]:
            raise ContextUnverifiedError(_UNVERIFIED)
        if data["host"] == record["caller"] and (record["role"] != "host" or record["host"] != data["host"]):
            raise ContextUnverifiedError(_UNVERIFIED)
    elif "shared" in data:
        if record["host"] != data["host"] or record["caller"] != data["caller"]:
            raise ContextUnverifiedError(_UNVERIFIED)
    elif ("host" in data and data["host"] != record["host"]) or any(
        record[key] != data[key] for key in _CALLER & data.keys()
    ):
        raise ContextUnverifiedError(_UNVERIFIED)
    return record


def _row(record: dict[str, Any]) -> dict[str, Any]:
    result = {key: record[key] for key in ("request", "assignment", "name", "role", "scope", "completion", "brief")}
    result.update(record["task"], tags=record.get("tags", []))
    result.update(_pair(record))
    fields = _local_fields(record)
    result.update(fields)
    if "correction" in record:
        result.update(record["correction"], direction_source="host", progress_status="unverified")
    elif "instruction" in fields:
        # A local decision changes the reminder, never the Host's binding.
        del result["completion"]
        result.update(brief=fields["instruction"], completion_status="reconfirm")
    return result


def _records(root: Path, store: ContextStore) -> list[dict[str, Any]]:
    return list(store.records(validate=lambda record: _validate_record(root, record)))


def _check_bindings(records: list[dict[str, Any]]) -> None:
    tasks: dict[str, tuple[dict[str, Any], str]] = {}
    names: set[tuple[str, str]] = set()
    callers: dict[tuple[str, str], str] = {}
    for record in records:
        task_id = record["task"]["task_id"]
        proof = record["task"], record["request"]
        if tasks.setdefault(task_id, proof) != proof:
            raise ContextUnverifiedError(_UNVERIFIED)
        role = record["role"]
        if role == "host":
            name = task_id, record["name"]
            if name in names:
                raise ContextUnverifiedError(_UNVERIFIED)
            names.add(name)
        identity = record["worktree"], record["caller"]
        if identity in callers and not callers[identity] == role == "host":
            raise ContextUnverifiedError(_UNVERIFIED)
        callers[identity] = role


def _discover(root: Path, name: str | None, task_id: str | None, tag: str | None) -> list[dict[str, Any]]:
    caller = os.environ.get("CODEX_THREAD_ID")
    if not caller or not _text(caller):
        raise ContextUnverifiedError(_UNVERIFIED)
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
        raise ContextUnverifiedError(_UNVERIFIED)
    return matches


def _new_binding(data: dict[str, Any], previous: dict[str, Any] | None) -> dict[str, Any]:
    binding = {key: data[key] for key in _BINDING | {"tags"}}
    binding.update(version=2, task=data["task"], generation=str(uuid4()), revision=0, fields={})
    if previous and previous["role"] == data["role"] and previous["scope"] == data["scope"]:
        # The Host may restore the original brief after a different local instruction.
        changed = (
            data["brief"] != previous["brief"]
            or data["completion"] != previous["completion"]
            or data["brief"] != previous["fields"].get("instruction", previous["brief"])
            or (data["role"] == "writer" and data["caller"] != previous["caller"])
        )
        binding["fields"] = _progress(previous) if changed else _local_fields(previous)
        if "correction" in previous:
            correction = data.get("correction", previous["correction"])
            if not _matches_brief(data, correction):
                raise ArgumentError(
                    "Verify the current brief and completion. Supply a matching full correction to change them"
                )
            if correction != previous["correction"]:
                binding["fields"] = _progress(previous)
            binding["correction"] = correction
            return binding
    if "correction" in data:
        raise ArgumentError(
            "Supply a replacement correction only for a corrected assignment with unchanged role and scope"
        )
    return binding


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
        replace: bool = False,
        preview: bool = False,
    ) -> dict[str, object]:
        if (
            operation not in ("bind", "refresh", "checkpoint", "correct", "retire")
            or ((confirm or detail or evidence or offset is not None) and operation != "refresh")
            or (replace and operation != "bind")
            or (preview and not (replace or operation in ("correct", "retire")))
        ):
            raise ArgumentError(
                "Use options for the selected operation. Preview requires bind --replace, correct or retire"
            )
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
        if operation == "refresh" and not confirm:
            rows = _discover(root, name, task_id, tag)
            return present(rows, detail=detail, evidence=evidence, offset=offset, tagged=tag is not None)
        data = _request(root, operation, raw, replace=replace, preview=preview)
        store = ContextStore(root, data.get("project"), data["task"]["task_id"], data["assignment"])
        if "project" not in data:
            data["project"] = store.project
        if preview:
            return _pair(_read(root, store, data, mutation=False))
        if operation == "refresh":
            with store.membership(shared=True):
                if store.held(data["caller"]):
                    raise ContextUnverifiedError(_UNVERIFIED)
                row = _row(_read(root, store, data, mutation=False))
            return present([row], detail=detail, evidence=evidence, offset=offset, tagged=False)
        if operation in ("checkpoint", "correct"):
            with store.locked():
                record = _read(root, store, data, mutation=True)
                if operation == "correct":
                    correction = data["correction"]
                    record.update(
                        correction=correction,
                        brief=correction["instruction"],
                        completion=correction["completion"],
                        fields=_progress(record),
                    )
                else:
                    _checkpoint(record, data["changes"])
                record["revision"] += 1
                store.write(record)
                return _pair(record)

        create = operation == "bind" and not replace and "shared" not in data
        with store.membership(create=create), store.locked(create=create):
            if "shared" in data:
                _read(root, store, data, mutation=True)
                store.withhold(data["caller"])
                return {"shared": True}
            previous = None
            if create:
                existing = store.read(validate=lambda record: _validate_record(root, record))
                if existing is not None:
                    _match(existing, data)
                    raise ContextStaleError("The assignment is already bound")
            else:
                previous = _read(root, store, data, mutation=True)
            others = [
                record
                for record in _records(root, store)
                if (record["task"]["task_id"], record["assignment"]) != (data["task"]["task_id"], data["assignment"])
            ]
            # Check the outgoing marker before changing the slot. A refusal
            # must leave the old record available for recovery.
            outgoing = previous["caller"] if previous else None
            release = (
                outgoing
                and store.held(outgoing)
                and not any(other["caller"] == outgoing and other["worktree"] == data["worktree"] for other in others)
            )
            if operation == "retire":
                store.remove()
                result: dict[str, object] = {"retired": True}
            else:
                _check_bindings([*others, data])
                if store.held(data["caller"]):
                    raise ContextUnverifiedError(_UNVERIFIED)
                binding = _new_binding(data, previous)
                store.write(binding)
                result = {"assignment": data["assignment"], **_pair(binding)}
            if release and outgoing:
                store.release(outgoing)
            return result
