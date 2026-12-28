"""Ownership is explicit and independent of prose, current approach and optional companions."""

from pathlib import Path

import pytest

from devkit_docs.features.documents.services.workspace import classify_workspace, neutral_sections

_SPEC = "specs/2026-12/20261222-cancel/spec.md"
_PROPOSAL = "docs/work/proposals/PROP-cancel/proposal.md"
_HEADER = "---\nid: SPEC-cancel\ntitle: Cancel import\napproach: adaptive-dev\nstatus: active\n---\n"
_QUEUED = """---
id: PROP-cancel
title: Cancel import
summary: Allow cancellation.
created_at: 2026-12-22
approach: unassigned
status: queued
---
## Request
Cancel import.
## Rationale
Imports take too long.
"""


@pytest.mark.parametrize("status", ["active", "paused", "completed", "returned"])
def test_four_field_empty_workspace(status: str) -> None:
    result = classify_workspace(Path(), _SPEC, text=_HEADER.replace("active", status), files=[_SPEC])
    assert result.kind == "adaptive" and result.problem is None


@pytest.mark.parametrize(
    "field",
    [
        "workflow: null",
        "workflow_history: [{workflow: sdd-spec-feature}]",
        "task_kind: feature",
        "dev_effort: medium",
        "summary: null",
        "summary: 잘못",
        "aliases: [PROP-old]",
        "namespace: []",
        "milestone: MS-first",
        "milestone: PROP-not-a-milestone",
        "depends_on: [MS-bad]",
    ],
)
def test_conflicting_or_malformed_optional_field(field: str) -> None:
    text = _HEADER.replace("status:", f"{field}\nstatus:")
    assert classify_workspace(Path(), _SPEC, text=text, files=[]).problem


@pytest.mark.parametrize(
    "companion",
    ["decisions/01-gate-plan-accept.yaml", "envelopes/01.yml", "plan.md", "tasks.md", "target-docs.md", "reconcile.md"],
)
def test_conflicting_snapshot_artifact(companion: str) -> None:
    files = [_SPEC, _SPEC.replace("spec.md", companion)]
    assert classify_workspace(Path(), _SPEC, text=_HEADER, files=files).kind == "invalid"


@pytest.mark.parametrize(
    ("path", "text"),
    [
        (_SPEC.replace("2026-12", "2026-11"), _HEADER),
        (_SPEC.replace("20261222", "20261232"), _HEADER),
        (_SPEC.replace("-cancel", "-other"), _HEADER),
        (_SPEC, _HEADER.replace("active", "draft")),
        (_SPEC, _HEADER.replace("adaptive-dev", "unknown")),
        (_SPEC, _HEADER.replace("status: active", "")),
        (_SPEC, _HEADER.replace("Cancel import", "' '")),
        (_SPEC, _HEADER.replace("id: SPEC-cancel", "")),
        (_PROPOSAL, _QUEUED.replace("unassigned", "adaptive-dev")),
        (_PROPOSAL, _QUEUED.replace("approach: unassigned", "")),
        (_PROPOSAL, _QUEUED.replace("queued", "draft")),
        (_PROPOSAL, _QUEUED.replace("Imports take too long.", "<!-- later -->")),
        (_PROPOSAL, _QUEUED.replace("created_at: 2026-12-22", "")),
        ("docs/work/proposals/PROP-cancel.md", _QUEUED),
    ],
)
def test_ambiguous_claim_is_never_formal_or_lightweight(path: str, text: str) -> None:
    assert classify_workspace(Path(), path, text=text, files=[]).kind == "invalid"


def test_neutral_and_legacy_routes() -> None:
    assert neutral_sections(_QUEUED) == {"Request": "Cancel import.", "Rationale": "Imports take too long."}
    assert classify_workspace(Path(), _PROPOSAL, text=_QUEUED, files=[]).kind == "neutral"
    legacy = _QUEUED.replace("approach: unassigned", "").replace("queued", "draft")
    assert classify_workspace(Path(), "docs/work/proposals/PROP-cancel.md", text=legacy, files=[]).kind == "formal"
    spec = _HEADER.replace("approach: adaptive-dev", "") + "approach: adaptive-dev"
    assert classify_workspace(Path(), _SPEC, text=spec, files=[]).kind == "formal"
