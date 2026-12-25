"""Scoped selection against the independent key of MAT-decision-layout-trials."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from devkit_dist.adapters.cli import fields_line
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

# Frozen numbered passages at 68dcde875, with Markdown and evidence intact.
PASSAGES = {
    "A": """13. **Host discretion**: WHILE pursuing the user's goal, the Host MAY choose any orchestration: the pattern, the roles
    and subagents, their number and nesting, the worktrees, the boundary records, the reviews and the order of work. No
    rule of this capability requires a particular one. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.""",
    "W": """14. **One writer per file**: Two agents MUST NOT edit the same file in one worktree at the same time. The Host runs such tasks
    in sequence or gives each its own worktree. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.""",
    "O": """38. **Active delegation**: `orchestrate` MUST direct the coordinator to hand off every unit of exploration, edits,
    tests and research whatever its size, to hand off when in doubt and to keep only these actions for itself on a host with subagents
    (`ADR-active-orchestrate-delegation`):
    - the plan, decisions, integration of results and talking to the user
    - the quick lookups it needs to split the task
    - a single trivial action whose brief would take longer than the action, unless the workflow requires delegation or
      independent verification; several in a row are handed off together

    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.""",
    "U": """39. **Unit size**: `orchestrate` MUST direct the coordinator to give dependent steps that need no decision of its
    own between them, such as finding a cause, fixing it and running its check, to one subagent as one unit, and
    to hand off the remaining steps of a chain in order.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.""",
    "S": "Preserve the freedom promised to each coordinator.",
    "I": "Keep the coordinator available for decisions during explicit orchestration.",
    "P": "Show the mobile reviewer the estimated duration before dispatch.",
}
ADAPTIVE = "CAP-DLV-adaptive"
EXPLICIT = "CAP-DIST-essential"
FEATURE = "docs/behavior/capabilities"
STEERING = "direction/steering/delegation.md"
S = """Subject: delegation
Owning area: delivery
Scope: all
Choice: #value
Basis: Preserve choice in each mode.

## Value
""" + PASSAGES["S"]
INTENT = """Subject: delegation
Scope: explicit
Choice: #coordinator
Basis: Coordinator availability.

## Coordinator
""" + PASSAGES["I"]
P = """Subject: delegation
Owning area: none
Scope: explicit
Choice: #review
Basis: Mobile addition
Refines: global/steering/delegation#value
Within: Show an estimate without restricting dispatch.

## Review
""" + PASSAGES["P"]


def _run(root: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "choices", *args, "-w", str(root)])


def _json(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    result = _run(root, *args, "--format", "json")
    assert result.exit_code == code and not result.stderr, result.output
    return json.loads(result.stdout)


def _doc(name: str, body: str, extra: str = "") -> str:
    return f"---\nid: {name}\n{extra}---\n{body}\n"


def _trial(write: Write, transfer: int) -> None:
    write(
        ".devkit/config.toml",
        '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n'
        '[[tool.docs.namespaces]]\nname="web"\npath="apps/web"\n',
    )
    write("docs/" + STEERING, S)
    write("docs/direction/intents/delivery/delegation.md", INTENT)
    write("docs/packages/mobile/" + STEERING, P)
    for package in ("mobile", "web"):
        name = f"CAP-APP-{package}"
        write(
            f"docs/packages/{package}/behavior/capabilities/app/{name}.md",
            _doc(name, "Scope: explicit\nApplies: CAP-DIST-essential"),
        )
    adaptive = "Scope: adaptive\nApplies: global/delegation\nApplies: global/delegation"
    explicit = "Scope: explicit\nApplies: global/delegation\nApplies: global/intent/delegation#coordinator"
    a = "Subject: delegation\nScope: adaptive\nChoice: #host-discretion\nBasis: Host discretion"
    o = "Subject: delegation\nScope: explicit\nChoice: #active-delegation\nChoice: #unit-size\nBasis: Explicit only"
    w = "Subject: writing\nOwning area: delivery\nScope: adaptive\nChoice: #one-writer-per-file\nBasis: File safety"
    if transfer:
        write(
            "docs/direction/invariants/delivery/INV-writing.md",
            _doc("INV-writing", w + "\n\n" + PASSAGES["W"]),
        )
        adaptive += "\nApplies: INV-writing"
    else:
        adaptive += "\n\n" + w + "\n\n" + PASSAGES["W"]
    if transfer == 2:
        write(
            "docs/direction/invariants/delivery/INV-delegation.md",
            _doc("INV-delegation", "\n\n".join([a, o, PASSAGES["A"], PASSAGES["O"], PASSAGES["U"]])),
        )
        adaptive = "Scope: adaptive\nApplies: INV-delegation\n\n" + adaptive
        explicit += "\nApplies: INV-delegation"
    else:
        adaptive += "\n\n" + a + "\n\n" + PASSAGES["A"]
        explicit += "\n\n" + o + "\n\n" + PASSAGES["O"] + "\n" + PASSAGES["U"]
    write(f"{FEATURE}/delivery/{ADAPTIVE}.md", _doc(ADAPTIVE, adaptive, "aliases: [CAP-DLV-old]\n"))
    write(f"{FEATURE}/distribution/{EXPLICIT}.md", _doc(EXPLICIT, explicit))


def _assert_trial(
    root: Path,
    args: list[str],
    adaptive: str,
    explicit: str,
    words: int,
    files: int,
    namespace: str = "global",
) -> None:
    args.extend(["--namespace", namespace, "--text"])
    data = _json(root, *args)
    assert not data["notices"], data
    # Compare every (passage, application) before projecting to distinct files or words.
    expected = {(PASSAGES[key], f"{namespace}/adaptive") for key in adaptive}
    expected.update((PASSAGES[key], f"{namespace}/explicit") for key in explicit)
    items = data["items"]
    assert {(row["text"], row["applicable_scope"]) for row in items} == expected
    assert len(items) == len(expected) == data["total"]
    order = ("subject", "source_scope", "applicable_scope", "owner", "start_line", "end_line")
    assert items == sorted(items, key=lambda row: tuple(row[key] for key in order))
    result = _run(root, *args)
    assert result.exit_code == 0 and not result.stderr
    assert [line for line in result.stdout.splitlines() if line.startswith("[CHOICE:")] == [
        fields_line("CHOICE", **row) for row in items
    ]
    for row in items:
        path, first, last = row["path"], row["start_line"], row["end_line"]
        assert row["source_link"] == f"{path}#L{first}-L{last}"
        assert row["text"] == "\n".join((root / path).read_text().splitlines()[first - 1 : last])
        assert row["status"] == "active" and f"{path}#L" in row["basis"]
        assert row["source_scope"] == ("mobile" if row["text"] == PASSAGES["P"] else "global")
    assert len({row["path"] for row in items}) == files
    assert sum(len(text.split()) for text in {row["text"] for row in items}) == words


@pytest.mark.parametrize("state", [0, 1, 2])
@pytest.mark.contract("CAP-DOCS-document-lookup#choice-selection", "CAP-DOCS-document-lookup#separate-scopes")
def test_twelve_trials_before_and_after_transfer(workspace: Path, write: Write, state: int) -> None:
    _trial(write, state)
    adaptive_files = [2, 3, 3][state]
    delivery_files = [4, 5, 4][state]
    _assert_trial(workspace, ["--owner", "CAP-DLV-old"], "SAW", "", 89, adaptive_files)
    _assert_trial(workspace, ["--area", "delivery"], "SAW", "SIOU", 245, delivery_files)
    _assert_trial(workspace, ["--subject", "writing"], "W", "", 35, 1)
    _assert_trial(workspace, ["--owner", EXPLICIT], "", "SIOU", 163, 3)
    _assert_trial(workspace, ["--area", "distribution"], "", "SIOU", 163, 3)
    _assert_trial(workspace, ["--subject", "delegation"], "SA", "SIOU", 210, [4, 4, 3][state])
    _assert_trial(workspace, [], "", "SIOUP", 172, 4, "mobile")
    _assert_trial(workspace, [], "", "SIOU", 163, 3, "web")
    third = write(f"{FEATURE}/other/CAP-C-third.md", _doc("CAP-C-third", "Scope: adaptive\nApplies: CAP-DLV-old"))
    _assert_trial(workspace, ["--owner", "CAP-C-third"], "SAW", "", 89, adaptive_files)
    before = _json(workspace, "--subject", "writing", "--namespace", "global")
    assert {item["owner"] for item in before["consumers"]} == {ADAPTIVE, "CAP-C-third"}
    third.write_text(_doc("CAP-C-third", "Example: `CAP-DLV-old`."))
    after = _json(workspace, "--subject", "writing", "--namespace", "global")
    assert not after["notices"] and after["items"] == before["items"]
    assert [item["owner"] for item in after["consumers"]] == [ADAPTIVE]
    moved = workspace / FEATURE / "collaboration" / f"{EXPLICIT}.md"
    moved.parent.mkdir()
    (workspace / FEATURE / "distribution" / moved.name).rename(moved)
    _assert_trial(workspace, ["--area", "collaboration"], "", "SIOU", 163, 3)
    _assert_trial(workspace, ["--area", "distribution"], "", "", 0, 0)
    _assert_trial(workspace, ["--area", "delivery"], "SAW", "SIOU", 245, delivery_files)


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["--owner", ADAPTIVE, "--subject", "delegation"],
        ["--area", "delivery", "--owner", EXPLICIT],
        ["--namespace", "missing"],
        ["--namespace", "global", "--all-namespaces"],
        ["--limit", "-1", "--namespace", "global"],
        ["--area", ""],
        ["--subject", "two words"],
        ["--offset", "-1", "--area", "delivery"],
    ],
)
def test_invalid_options(workspace: Path, args: list[str]) -> None:
    data = _json(workspace, *args, code=2)
    assert data["error"]["code"] == "ARGUMENT_INVALID"


@pytest.mark.contract("CAP-DOCS-document-lookup#bounded-reading")
def test_paging_and_default_package(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> None:
    _trial(write, 1)
    args = ["--area", "delivery", "--namespace", "global"]
    full = _json(workspace, *args, "--limit", "0")
    assert full["total"] == 7 and all("text" not in row for row in full["items"])
    assert _json(workspace, *args, "--limit", "2", "--offset", "2")["items"] == full["items"][2:4]
    result = _run(workspace, *args, "--limit", "2", "--text")
    assert "[PAGE: total=7 offset=0 limit=2 count=2 next=2]" in result.stdout
    assert "[NEXT_CMD:" in result.stdout and "--text --offset 2]" in result.stdout
    monkeypatch.chdir(workspace / "docs/packages/mobile")
    mobile = _json(workspace, "--subject", "delegation")
    assert {r["applicable_scope"] for r in mobile["items"]} == {"mobile/explicit", "global/explicit", "global/adaptive"}
    every = _json(workspace, "--subject", "delegation", "--all-namespaces")
    assert {r["applicable_scope"] for r in every["items"]} == {
        "mobile/explicit",
        "web/explicit",
        "global/explicit",
        "global/adaptive",
    }
    assert _json(workspace, "--subject", "nothing")["total"] == 0


@pytest.mark.contract("CAP-DOCS-document-lookup#current-evidence")
def test_move_ownership_split_subject_and_refresh(workspace: Path, write: Write) -> None:
    _trial(write, 2)
    path = workspace / "docs/direction/invariants/delivery/INV-writing.md"
    source = path.read_text()
    path.write_text(source.replace("Owning area: delivery", "Owning area: shared"))
    _assert_trial(workspace, ["--area", "shared"], "W", "", 35, 1)
    _assert_trial(workspace, ["--area", "delivery"], "SAW", "SIOU", 245, 4)
    before = _json(workspace, "--owner", EXPLICIT, "--namespace", "global")
    path.write_text(source.replace("Subject: writing", "Subject: concurrency").replace("14. **", "\n\n14. **"))
    assert not _json(workspace, "--subject", "writing")["total"]
    _assert_trial(workspace, ["--subject", "concurrency"], "W", "", 35, 1)
    assert before == _json(workspace, "--owner", EXPLICIT, "--namespace", "global")
    _assert_trial(workspace, ["--owner", "INV-delegation"], "SA", "SIOU", 210, 3)
    path.write_text(source.replace("id: INV-writing", "id: INV-writing\nstatus: retired"))
    assert not _json(workspace, "--subject", "writing")["items"]


@pytest.mark.parametrize(
    "fault",
    ["cycle", "missing", "duplicate", "ambiguous", "scope", "unreadable", "area", "duplicate-area", "alias"],
)
@pytest.mark.contract("CAP-DOCS-document-lookup#partial-selection")
def test_bounded_warning_preserves_other_rows(workspace: Path, write: Write, fault: str) -> None:
    _trial(write, 1)
    steering = workspace / "docs" / STEERING
    if fault == "cycle":
        write(f"{FEATURE}/delivery/CAP-D-loop.md", _doc("CAP-D-loop", "Scope: adaptive\nApplies: CAP-DLV-old"))
        path = workspace / FEATURE / "delivery" / f"{ADAPTIVE}.md"
        path.write_text(path.read_text().replace("Applies: INV-writing", "Applies: CAP-D-loop\nApplies: INV-writing"))
    elif fault == "missing":
        steering.unlink()
    elif fault == "duplicate":
        write("docs/direction/steering/other/delegation.md", S)
    elif fault == "ambiguous":
        steering.write_text(S + "\n\n## Value\nDiscretionary.\n")
    elif fault == "scope":
        write("docs/direction/intents/delivery/delegation.md", INTENT.replace("Scope: explicit\n", ""))
    elif fault == "unreadable":
        steering.write_bytes(b"\xff")
    elif fault == "area":
        steering.write_text(S.replace("Owning area: delivery\n", ""))
    elif fault == "duplicate-area":
        write("docs/direction/intents/delivery/delegation.md", "Owning area: other\n" + INTENT)
    else:
        write(
            "docs/packages/web/behavior/capabilities/app/CAP-APP-alias.md",
            _doc("CAP-APP-alias", "", "aliases: [CAP-DLV-old]\n"),
        )
    args = ["--owner", "CAP-DLV-old" if fault == "alias" else ADAPTIVE, "--namespace", "global"]
    result = _run(workspace, *args)
    assert result.exit_code == 0 and "DOCS_CHOICES_INCOMPLETE" in result.stderr
    data = _json(workspace, *args, "--strict", code=1)
    assert all(issue["code"] == "DOCS_CHOICES_INCOMPLETE" for issue in data["notices"])
    assert data["notices"][0]["advisory"]["fix"]
    if fault != "alias":
        assert f"{ADAPTIVE}#host-discretion" in [row["owner"] for row in data["items"]]
    else:
        assert not data["items"]


def test_package_conflict_keeps_project_discretion(workspace: Path, write: Write) -> None:
    _trial(write, 0)
    write("docs/packages/mobile/" + STEERING, P.replace("Scope: explicit", "Scope: adaptive"))
    data = _json(workspace, "--namespace", "mobile", "--strict", code=1)
    assert all(row["source_scope"] == "global" for row in data["items"])
    assert data["total"] == 4 and "incompatible" in data["notices"][0]["message"]
    _assert_trial(workspace, [], "", "SIOU", 163, 3, "web")


def test_duplicate_declaration_affects_only_its_subject(workspace: Path, write: Write) -> None:
    _trial(write, 1)
    write("docs/" + STEERING, S.replace("Choice: #value", "Choice: #value\nChoice: #value"))
    data = _json(workspace, "--subject", "delegation", "--namespace", "global", "--strict", code=1)
    assert "duplicate declaration" in data["notices"][0]["message"]
    assert all(row["owner"] != "global/steering/delegation#value" for row in data["items"])
    _assert_trial(workspace, ["--subject", "writing"], "W", "", 35, 1)


def test_decision_authority_clause_and_partial_supersession(workspace: Path, write: Write) -> None:
    body = (
        "Subject: writing\nOwning area: none\nScope: adaptive\nChoice: #mixed | Host chooses.\n"
        "Basis: `ADR-choice` protects discretion.\n\n1. **Mixed**: Host chooses. Example only.\n"
    )
    write(f"{FEATURE}/delivery/{ADAPTIVE}.md", _doc(ADAPTIVE, body))
    earlier = write(
        "docs/decisions/records/2026-12/old.md",
        _doc(
            "ADR-choice", f"## Decision Outcome\n\n- The Host chooses. → `{ADAPTIVE}#mixed` (MAY)", "status: accepted\n"
        ),
    )
    args = ["--owner", ADAPTIVE, "--text"]
    (row,) = _json(workspace, *args)["items"]
    assert row["text"] == "Host chooses." and "old.md#L7" in row["basis"]
    later = write(
        "docs/decisions/records/2026-12/new.md",
        _doc(
            "ADR-new",
            "Supersedes in part `ADR-choice`: only the example.",
            "status: accepted\nsupersedes: ADR-choice\n",
        ),
    )
    data = _json(workspace, *args, "--strict", code=1)
    assert not data["items"] and "partial supersession" in data["notices"][0]["message"]
    earlier.write_text(earlier.read_text() + "\nSuperseded in part by `ADR-new`: only the example.\n")
    assert "new.md#L" in _json(workspace, *args)["items"][0]["basis"]
    earlier.write_text(earlier.read_text().replace("status: accepted", "status: superseded\nsuperseded_by: ADR-new"))
    assert not _json(workspace, *args, "--strict", code=1)["items"]
    assert later.exists()


def test_derived_choice_rechecks_premise_and_typed_adoption(workspace: Path, write: Write) -> None:
    premise = write(f"{FEATURE}/delivery/{ADAPTIVE}.md", _doc(ADAPTIVE, "1. **Host**: Host chooses."))
    write(
        f"{FEATURE}/delivery/{EXPLICIT}.md",
        _doc(EXPLICIT, "Scope: explicit\nApplies: INV-test", "invariants: [INV-test]\n"),
    )
    derived = write(
        "docs/direction/invariants/delivery/INV-test.md",
        _doc(
            "INV-test",
            "Subject: acting\nOwning area: none\nScope: explicit\nChoice: #derived\nBasis: derived\n"
            f"Premise: {ADAPTIVE}#host | Host chooses.\nReasoning: Choice permits either route.\n\n"
            "1. **Derived**: [planned] Either route may be chosen.",
        ),
    )
    args = ["--owner", EXPLICIT]
    (row,) = _json(workspace, *args)["items"]
    assert row["status"] == "planned" and "Choice permits" in row["basis"]
    premise.write_text(premise.read_text().replace("Host chooses.", "Host delegates."))
    assert not _json(workspace, *args, "--strict", code=1)["items"]
    derived.write_text(derived.read_text().replace("Reasoning: Choice permits either route.\n", ""))
    assert "unsupported inference" in _json(workspace, *args)["notices"][0]["message"]
