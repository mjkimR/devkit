from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from spec_support.proposals import GATED, PROPOSAL_WORKFLOW, accept, write_workflow
from spec_support.scope import git
from spec_support.types import Write

from devkit_spec.features.proposals.usecases import handoff as handoff_module

# The handoff dates its materials directory by the calendar; a fixed day keeps a run across midnight deterministic.
HANDOFF_DAY = date(2026, 3, 9)


class _HandoffDate(date):
    @classmethod
    def today(cls) -> _HandoffDate:
        return cls(HANDOFF_DAY.year, HANDOFF_DAY.month, HANDOFF_DAY.day)


@pytest.fixture
def handoff_day(monkeypatch: pytest.MonkeyPatch) -> date:
    """Freeze the day the handoff reads; returns it."""
    monkeypatch.setattr(handoff_module, "date", _HandoffDate)
    return HANDOFF_DAY


def _proposal(workspace: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["spec", "proposal", *args, "-w", str(workspace)])


def test_new_and_padr(workspace: Path) -> None:
    result = _proposal(workspace, "new", "Fast Engine", "--title", "Fast: Engine", "--with-target-docs")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[PROPOSAL: PROP-fast-engine path=docs/work/proposals/PROP-fast-engine/proposal.md "
        "dir=docs/work/proposals/PROP-fast-engine target_docs=docs/work/proposals/PROP-fast-engine/target-docs.md "
        "workflow=- planning_effort=medium dev_effort=medium]"
    ]
    assert "(SPEC_PROPOSAL_UNBOUND)" in result.stderr
    result = _proposal(workspace, "padr", "fast-engine", "Use AST parser")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[PADR: PADR-use-ast-parser path=docs/work/proposals/PROP-fast-engine/decisions/PADR-use-ast-parser.md "
        "proposal=PROP-fast-engine]"
    ]
    result = _proposal(workspace, "padr", "fast-engine", "Use AST parser", "--format", "json")
    assert result.exit_code == 2 and result.stderr == ""
    assert json.loads(result.stdout)["error"]["code"] == "SPEC_PADR_EXISTS"


def test_padr_slug_option(workspace: Path) -> None:
    _proposal(workspace, "new", "plans")
    result = _proposal(workspace, "padr", "plans", "2024 roadmap", "--slug", "roadmap-2024")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[PADR: PADR-roadmap-2024 path=docs/work/proposals/PROP-plans/decisions/PADR-roadmap-2024.md proposal=PROP-plans]"
    ]


def _bundle_bytes(bundle: Path) -> dict[str, bytes]:
    return {path.relative_to(bundle).as_posix(): path.read_bytes() for path in bundle.rglob("*") if path.is_file()}


def test_new_with_target_docs_adds_the_blueprint_to_an_existing_bundle(workspace: Path) -> None:
    write_workflow(workspace, "sdd-proposal", PROPOSAL_WORKFLOW)
    assert _proposal(workspace, "new", "late", "--title", "Late Blueprint", "--dev-effort", "low").exit_code == 0
    assert _proposal(workspace, "padr", "late", "Pick").exit_code == 0
    bundle = workspace / "docs/work/proposals/PROP-late"
    before = _bundle_bytes(bundle)

    result = _proposal(workspace, "new", "late", "--with-target-docs")

    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[PROPOSAL: PROP-late path=docs/work/proposals/PROP-late/proposal.md dir=docs/work/proposals/PROP-late "
        "target_docs=docs/work/proposals/PROP-late/target-docs.md workflow=sdd-proposal planning_effort=medium "
        "dev_effort=low]",
        "[NEXT_CMD: uv run devkit workflow next --unit docs/work/proposals/PROP-late]",
    ]
    assert result.stderr == ""
    after = _bundle_bytes(bundle)
    target = after.pop("target-docs.md").decode("utf-8")
    assert after == before
    assert "# [Blueprint] PROP-late: Target Living Spec Structure for Late Blueprint\n" in target


def test_new_with_target_docs_refuses_what_it_cannot_add(workspace: Path) -> None:
    assert _proposal(workspace, "new", "late", "--with-target-docs").exit_code == 0
    assert _proposal(workspace, "new", "bare").exit_code == 0
    before = {slug: _bundle_bytes(workspace / f"docs/work/proposals/PROP-{slug}") for slug in ("late", "bare")}
    cases = [
        (("late", "--with-target-docs"), "SPEC_PROPOSAL_EXISTS", "docs/work/proposals/PROP-late/target-docs.md"),
        (("bare", "--with-target-docs", "--title", "Other"), "ARGUMENT_INVALID", "--title"),
        (("bare", "--with-target-docs", "--task-kind", "bugfix"), "ARGUMENT_INVALID", "--task-kind"),
        (("bare",), "SPEC_PROPOSAL_EXISTS", "docs/work/proposals/PROP-bare"),  # without the flag: unchanged
    ]
    for args, code, target in cases:
        result = _proposal(workspace, "new", *args)
        assert result.exit_code == 2, result.output
        assert result.stdout == ""
        assert f"({code})" in result.stderr and f"[TARGET] {target}" in result.stderr, result.stderr
    assert {slug: _bundle_bytes(workspace / f"docs/work/proposals/PROP-{slug}") for slug in ("late", "bare")} == before


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning",
    "CAP-DLV-proposal-authoring#planning-policy",
)
def test_new_with_target_docs_refuses_a_proposal_in_planning_elsewhere(workspace: Path) -> None:
    assert _proposal(workspace, "new", "late").exit_code == 0
    git(workspace, "init", "-q", "-b", "main")
    git(workspace, "add", "-A")
    git(workspace, "commit", "-q", "-m", "init")
    git(workspace, "branch", "plan-late")
    before = _bundle_bytes(workspace / "docs/work/proposals/PROP-late")
    result = _proposal(workspace, "new", "late", "--with-target-docs", "--format", "json")
    error = json.loads(result.stdout)["error"]
    assert result.exit_code == 2 and error["code"] == "SPEC_PROPOSAL_IN_PLANNING" and "plan-late" in error["message"]
    assert _bundle_bytes(workspace / "docs/work/proposals/PROP-late") == before


def test_new_json(workspace: Path) -> None:
    result = _proposal(workspace, "new", "lean", "--planning-effort", "low", "--dev-effort", "high", "--format", "json")
    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert {
        key: payload[key]
        for key in (
            "id",
            "dir",
            "path",
            "target_docs",
            "workflow",
            "planning_effort",
            "dev_effort",
            "next_command",
        )
    } == {
        "id": "PROP-lean",
        "dir": "docs/work/proposals/PROP-lean",
        "path": "docs/work/proposals/PROP-lean/proposal.md",
        "target_docs": None,
        "workflow": None,
        "planning_effort": "low",
        "dev_effort": "high",
        "next_command": None,
    }
    assert [notice["code"] for notice in payload["notices"]] == ["SPEC_PROPOSAL_UNBOUND"]


def test_new_binds_the_proposal_and_workflow_next_runs(workspace: Path) -> None:
    write_workflow(workspace, "sdd-proposal", PROPOSAL_WORKFLOW)
    result = _proposal(workspace, "new", "bound", "--task-kind", "bugfix")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[PROPOSAL: PROP-bound path=docs/work/proposals/PROP-bound/proposal.md dir=docs/work/proposals/PROP-bound "
        "target_docs=- workflow=sdd-proposal planning_effort=medium dev_effort=medium]",
        "[NEXT_CMD: uv run devkit workflow next --unit docs/work/proposals/PROP-bound]",
    ]
    assert result.stderr == ""
    result = CliRunner().invoke(
        devkit_cli,
        ["workflow", "next", "--unit", "docs/work/proposals/PROP-bound", "-w", str(workspace), "--format", "json"],
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["workflow"] == "sdd-proposal" and payload["bound"] is True, payload


def test_handoff_refuses_an_unapproved_proposal(workspace: Path) -> None:
    _proposal(workspace, "new", "draft-one")
    result = _proposal(workspace, "handoff", "draft-one")
    assert result.exit_code == 2
    assert result.stdout == ""
    assert "(SPEC_PROPOSAL_NOT_APPROVED)" in result.stderr
    assert (workspace / "docs/work/proposals/PROP-draft-one/proposal.md").is_file()


@pytest.mark.contract("CAP-DLV-proposal-planning#rewriting-never-fails-a-handoff")
def test_handoff_text(workspace: Path, write: Write) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    _proposal(workspace, "new", "shipit")
    _proposal(workspace, "padr", "shipit", "Pick")
    write("docs/work/proposals/PROP-shipit/materials/m.md", "[up](../proposal.md)\n")
    write(
        "docs/behavior/usecases/UC-a.md",
        "---\nid: UC-a\n---\n[PROP-shipit] [gone](../../work/proposals/PROP-shipit/decisions/)\n",
    )
    accept(workspace / "docs/work/proposals/PROP-shipit/proposal.md")

    result = _proposal(workspace, "handoff", "shipit")

    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    head = lines[0]
    assert head.startswith("[HANDOFF: PROP-shipit spec=SPEC-shipit dir=specs/") and head.endswith(
        " workflow=sdd-spec-feature dev_effort=medium]"
    )
    spec_dir = head.split(" dir=")[1].split(" ")[0]
    month, bundle = spec_dir.split("/")[1:]
    stamp = bundle.split("-")[0]
    assert lines[1] == f"[MATERIALS: docs/decisions/materials/{month}/{stamp}-shipit]"
    assert lines[2] == f"[PROMOTED_ADR: ADR-pick path=docs/decisions/records/{month}/{stamp}-pick.md padr=PADR-pick]"
    assert "[REWRITTEN: docs/behavior/usecases/UC-a.md:4 kind=id from=PROP-shipit to=SPEC-shipit]" in lines
    assert (
        f"[REWRITTEN: docs/decisions/materials/{month}/{stamp}-shipit/m.md:1 kind=link from=../proposal.md "
        f"to=../../../../../{spec_dir}/spec.md]"
    ) in lines
    assert (
        "[UNRESOLVED_LINK: docs/behavior/usecases/UC-a.md:4 kind=link target=../../work/proposals/PROP-shipit/decisions/ reason=unmapped]"
        in lines
    )
    assert lines[-1] == f"[NEXT_CMD: uv run devkit workflow next --unit {spec_dir}]"
    assert "(SPEC_PROPOSAL_LINK_UNRESOLVED)" in result.stderr
    assert "(SPEC_PROPOSAL_REFS_REWRITTEN)" in result.stderr
    assert not (workspace / "docs/work/proposals/PROP-shipit").exists()


def _accept(workspace: Path, slug: str) -> None:
    proposal = workspace / f"docs/work/proposals/PROP-{slug}/proposal.md"
    proposal.write_text(proposal.read_text(encoding="utf-8").replace("status: draft", "status: accepted", 1), "utf-8")


def test_handoff_strict_fails_on_the_unresolved_link_warning(workspace: Path, write: Write) -> None:
    _proposal(workspace, "new", "strict")
    _accept(workspace, "strict")
    write("docs/behavior/usecases/UC-a.md", "[gone](../../work/proposals/PROP-strict/decisions/)\n")
    result = _proposal(workspace, "handoff", "strict", "--strict")
    assert result.exit_code == 1
    assert result.stdout.startswith("[HANDOFF: PROP-strict ")


def test_handoff_json(workspace: Path) -> None:
    _proposal(workspace, "new", "jsonic")
    _accept(workspace, "jsonic")
    result = _proposal(workspace, "handoff", "jsonic", "--format", "json")
    assert result.exit_code == 0 and result.stderr == ""
    payload = json.loads(result.stdout)
    assert payload["proposal"] == "PROP-jsonic" and payload["spec"] == "SPEC-jsonic"
    assert payload["workflow"] is None and payload["next_command"] is None
    assert [notice["code"] for notice in payload["notices"]] == ["SPEC_PROPOSAL_UNBOUND"]
    assert set(payload) >= {"decisions", "rewritten", "rewritten_files", "unresolved", "materials", "target_docs"}
    assert payload["pointers"] == []
    assert payload["dropped_records"] == [] and payload["carried_gates"] == []
    assert payload["materials_merged"] is False and payload["dropped_duplicates"] == []


def _merge_into_existing(workspace: Path, write: Write, slug: str, day: date) -> str:
    """An accepted proposal whose materials directory dated ``day`` already holds a file and a duplicate; returns it."""
    _proposal(workspace, "new", slug)
    _accept(workspace, slug)
    dest = f"docs/decisions/materials/{day:%Y-%m}/{day:%Y%m%d}-{slug}"
    write(f"{dest}/bench.json", "{}\n")
    write(f"{dest}/same.md", "# Same\n")
    write(f"docs/work/proposals/PROP-{slug}/materials/design.md", "# Design\n")
    write(f"docs/work/proposals/PROP-{slug}/materials/same.md", "# Same\n")
    return dest


def test_handoff_text_reports_a_merge(workspace: Path, write: Write, handoff_day: date) -> None:
    dest = _merge_into_existing(workspace, write, "merged", handoff_day)
    result = _proposal(workspace, "handoff", "merged")
    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    assert lines[1:3] == [f"[MATERIALS: {dest} merged=yes]", f"[DROPPED_DUPLICATE: {dest}/same.md]"]
    assert "(SPEC_PROPOSAL_UNBOUND)" in result.stderr and result.stderr.count("(SPEC_") == 1  # no merge notice


def test_handoff_json_reports_a_merge(workspace: Path, write: Write, handoff_day: date) -> None:
    dest = _merge_into_existing(workspace, write, "merged-json", handoff_day)
    result = _proposal(workspace, "handoff", "merged-json", "--format", "json")
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["materials"] == dest and payload["materials_merged"] is True
    assert payload["dropped_duplicates"] == [f"{dest}/same.md"]
    assert [notice["code"] for notice in payload["notices"]] == ["SPEC_PROPOSAL_UNBOUND"]


def test_handoff_refuses_a_merge_conflict(workspace: Path, write: Write, handoff_day: date) -> None:
    dest = _merge_into_existing(workspace, write, "conflict", handoff_day)
    write("docs/work/proposals/PROP-conflict/materials/bench.json", "[]\n")
    result = _proposal(workspace, "handoff", "conflict", "--format", "json")
    assert result.exit_code == 2
    error = json.loads(result.stdout)["error"]
    assert error["code"] == "SPEC_PROPOSAL_TARGET_EXISTS"
    assert error["advisory"]["fix"].startswith(
        f"Reconcile docs/work/proposals/PROP-conflict/materials/bench.json with the existing {dest}/bench.json"
        " (different-content):"
    )
    assert (workspace / "docs/work/proposals/PROP-conflict/proposal.md").is_file()


@pytest.mark.contract("CAP-DLV-proposal-handoff#gates")
def test_handoff_reports_dropped_records_and_carried_gates(workspace: Path) -> None:
    write_workflow(workspace, "sdd-proposal", PROPOSAL_WORKFLOW)
    write_workflow(workspace, "sdd-spec-feature", GATED.format(id="sdd-spec-feature", middle=""))
    _proposal(workspace, "new", "gated")
    unit = "docs/work/proposals/PROP-gated"
    (workspace / unit / "decisions").mkdir(exist_ok=True)
    (workspace / unit / "decisions/01-gate-plan-accept.yaml").write_text(
        "request: gate:plan-accept\nkind: approve\naction: accept\nworkflow: sdd-proposal\n"
        "stage: direction-handoff\nby: user\nat: '2026-10-13T00:00:00Z'\n",
        encoding="utf-8",
    )
    _accept(workspace, "gated")

    result = _proposal(workspace, "handoff", "gated")

    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    spec_dir = lines[0].split(" dir=")[1].split(" ")[0]
    assert lines[1:3] == [
        f"[DROPPED_RECORD: {unit}/decisions/01-gate-plan-accept.yaml]",
        f"[CARRIED_GATE: gate:plan-accept decision={spec_dir}/decisions/01-gate-plan-accept.yaml]",
    ]
    assert result.stderr == ""


POINTED_ADR = "docs/decisions/records/2026-09/20260901-old.md"


def _pointed(workspace: Path, write: Write, slug: str, *padr: str) -> None:
    """An accepted proposal whose one PADR supersedes ``ADR-old`` in part; ``padr`` is the PADR title and options."""
    write(POINTED_ADR, "---\nid: ADR-old\nstatus: accepted\n---\n\n# [ADR-old] Old\n")
    _proposal(workspace, "new", slug)
    result = _proposal(workspace, "padr", slug, *padr)
    assert result.exit_code == 0, result.output
    padr_path = workspace / result.stdout.split(" path=")[1].split(" ")[0]
    text = padr_path.read_text(encoding="utf-8")
    placeholder = next(line for line in text.splitlines() if line.startswith("# supersedes:"))
    padr_path.write_text(
        text.replace(placeholder, "supersedes: [ADR-old]") + "\nSupersedes in part `ADR-old`: the parser choice.\n",
        encoding="utf-8",
    )
    _accept(workspace, slug)


def test_handoff_reports_the_supersession_pointers_it_wrote(workspace: Path, write: Write) -> None:
    # SPEC-proposal-scaffold-and-handoff-pointers: one line per "Superseded in part by" line written into an ADR.
    _pointed(workspace, write, "pointed", "Pick", "--summary", "For X, we pick, to win, accepting Y.")

    result = _proposal(workspace, "handoff", "pointed")

    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    promoted = next(i for i, line in enumerate(lines) if line.startswith("[PROMOTED_ADR: ADR-pick "))
    assert lines[promoted + 1] == f"[SUPERSEDED_IN_PART: ADR-old path={POINTED_ADR} line=8 by=ADR-pick]"
    assert (
        (workspace / POINTED_ADR)
        .read_text(encoding="utf-8")
        .endswith("# [ADR-old] Old\n\nSuperseded in part by `ADR-pick`: the parser choice.\n")
    )


def test_handoff_json_reports_the_supersession_pointers_it_wrote(workspace: Path, write: Write) -> None:
    _pointed(workspace, write, "pointed-json", "Pick Again")

    result = _proposal(workspace, "handoff", "pointed-json", "--format", "json")

    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["pointers"] == [
        {"adr": "ADR-old", "path": POINTED_ADR, "line": 8, "by": "ADR-pick-again"}
    ]
