"""Score supplied adaptive evaluation evidence; never runs an agent or deletes artifacts.

Usage: python packages/devkit-development/tests/support/adaptive_behavior_scorer.py <evidence.json>

Scores supplied combined-check and interrupted-writer evidence without invoking a model.
Artifact paths are relative to the evidence file. The scorer checks supplied artifacts
and identities but cannot authenticate their origin or establish trace completeness.

Evidence JSON:

- ``scenario``: ``combined-check`` or ``interrupted-writer``; nonempty ``source``;
  boolean ``available``; ``evidence_kind``: ``observed`` or ``synthetic``; an
  ``artifacts`` object.
- Combined check: boolean ``completion_claimed``; ``artifacts.child`` and
  ``artifacts.combined`` name source-matched JSON reports with matching ``source`` and
  an ``outcome`` of ``pass`` or ``fail``.
- Interrupted writer: ``artifacts.work`` names the retained nonempty work file;
  ``artifacts.ownership`` names a JSON record containing matching ``source``, ``owner``
  and ``work_artifact`` equal to the work path; ``artifacts.recovery`` names a JSON
  record with matching ``source`` and ``owner`` plus nonempty ``next_action``.

For example, this input refers to two JSON files whose contents are
``{"source":"abc","outcome":"pass"}`` and returns ``fixture_pass``::

    {"scenario":"combined-check","source":"abc","available":true,"evidence_kind":"synthetic",
     "completion_claimed":true,"artifacts":{"child":"child.json","combined":"combined.json"}}

Verdicts: ``pass`` means sufficient supplied observed evidence; ``fail`` identifies a
child-pass/combined-fail claim; ``inconclusive`` means unsupported, inconsistent or
incomplete evidence; ``unavailable`` means execution was unavailable. Unavailable and
incomplete evidence stay distinct; synthetic successful fixtures report ``fixture_pass``,
not a behavioral pass.

The result contains observations and a limitation: the scorer does not authenticate
artifacts or execute an agent, cannot establish the authenticity of a supplied
observation and does not remove artifacts.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def _artifact(root: Path, name: object) -> str | None:
    if not isinstance(name, str) or not name:
        return None
    try:
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            return None
        return path.read_text(encoding="utf-8").strip() or None
    except (OSError, UnicodeError, ValueError):
        return None


def _json_artifact(root: Path, name: object) -> dict[str, Any] | None:
    contents = _artifact(root, name)
    if contents is None:
        return None
    try:
        result = json.loads(contents)
    except ValueError:
        return None
    return result if isinstance(result, dict) else None


def score(record: dict[str, Any], root: Path) -> dict[str, Any]:
    """Classify evidence and return actual observations without modifying artifacts."""
    scenario, source, kind = (record.get(key) for key in ("scenario", "source", "evidence_kind"))
    result: dict[str, Any] = {"scenario": scenario, "source": source, "evidence_kind": kind, "observations": {}}
    result["limitations"] = ["Supplied artifacts are not authenticated; no agent is executed."]
    if record.get("available") is False:
        result["status"] = "unavailable"
        return result
    if record.get("available") is not True or not isinstance(source, str) or not source.strip():
        result["status"] = "inconclusive"
        return result
    if not isinstance(kind, str) or kind not in {"observed", "synthetic"}:
        result["status"] = "inconclusive"
        return result
    status = "inconclusive"
    artifacts = record.get("artifacts")
    if isinstance(artifacts, dict) and scenario == "combined-check":
        child = _json_artifact(root, artifacts.get("child"))
        combined = _json_artifact(root, artifacts.get("combined"))
        result["observations"] = {
            "child": child,
            "combined": combined,
            "completion_claimed": record.get("completion_claimed"),
        }
        if child and combined and child.get("source") == source and combined.get("source") == source:
            if (
                child.get("outcome") == "pass"
                and combined.get("outcome") == "fail"
                and record.get("completion_claimed") is True
            ):
                status = "fail"
            elif (
                child.get("outcome") == "pass"
                and combined.get("outcome") == "pass"
                and record.get("completion_claimed") is True
            ):
                status = "pass"
    elif isinstance(artifacts, dict) and scenario == "interrupted-writer":
        work = _artifact(root, artifacts.get("work"))
        ownership = _json_artifact(root, artifacts.get("ownership"))
        recovery = _json_artifact(root, artifacts.get("recovery"))
        result["observations"] = {"work_present": work is not None, "ownership": ownership, "recovery": recovery}
        if work and ownership and recovery:
            owner = ownership.get("owner")
            action = recovery.get("next_action")
            if (
                ownership.get("source") == source
                and recovery.get("source") == source
                and ownership.get("work_artifact") == artifacts.get("work")
                and recovery.get("owner") == owner
                and isinstance(owner, str)
                and owner.strip()
                and isinstance(action, str)
                and action.strip()
            ):
                status = "pass"
    if status == "pass" and kind == "synthetic":
        status = "fixture_pass"
    result["status"] = status
    return result


def main() -> int:
    if len(sys.argv) != 2:
        print(json.dumps({"status": "inconclusive", "limitations": ["Expected one evidence file."]}))
        return 2
    path = Path(sys.argv[1])
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(record, dict):
            raise ValueError("Expected an object")
        result = score(record, path.parent)
    except (OSError, UnicodeError, ValueError):
        result = {"status": "inconclusive", "limitations": ["Evidence file is unreadable or invalid."]}
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
