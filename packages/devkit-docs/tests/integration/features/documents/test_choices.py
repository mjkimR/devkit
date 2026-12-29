"""Scoped selection against the independent key of MAT-decision-layout-trials."""

from __future__ import annotations

import json
import shlex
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
        "docs/direction/decisions/2026-12/old.md",
        _doc(
            "ADR-choice", f"## Decision Outcome\n\n- The Host chooses. → `{ADAPTIVE}#mixed` (MAY)", "status: accepted\n"
        ),
    )
    args = ["--owner", ADAPTIVE, "--text"]
    (row,) = _json(workspace, *args)["items"]
    assert row["text"] == "Host chooses." and "old.md#L7" in row["basis"]
    later = write(
        "docs/direction/decisions/2026-12/new.md",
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


@pytest.mark.parametrize("extra", ["", "\nApplies: INV-test"])
def test_derived_choice_rechecks_premise_and_typed_adoption(workspace: Path, write: Write, extra: str) -> None:
    premise = write(f"{FEATURE}/delivery/{ADAPTIVE}.md", _doc(ADAPTIVE, "1. **Host**: Host chooses."))
    write(
        f"{FEATURE}/delivery/{EXPLICIT}.md",
        _doc(EXPLICIT, "Subject: acting\nScope: explicit" + extra, "invariants: [INV-test]\n"),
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


@pytest.mark.parametrize(
    "declared", ["", "Subject: acting\nOwning area: none\nScope: all\nChoice: #host\nBasis: `ADR-basis` decides.\n\n"]
)
def test_a_followed_invariant_document_without_a_choice_is_no_gap(workspace: Path, write: Write, declared: str) -> None:
    path = "docs/direction/invariants/delivery/INV-test.md"
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(ADAPTIVE, declared + "1. **Host**: Host chooses.", "invariants: [INV-test]\n"),
    )
    write(path, _doc("INV-test", "1. **One owner**: One owner."))
    before = [notice["message"] for notice in _json(workspace, "--owner", ADAPTIVE)["notices"]]
    assert not [message for message in before if "INV-test" in message]
    (workspace / path).unlink()
    after = [notice["message"] for notice in _json(workspace, "--owner", ADAPTIVE)["notices"]]
    assert [message for message in after if "INV-test" in message]


@pytest.mark.parametrize("fault", ["missing", "narrow", "duplicate", "global-refinement"])
def test_invalid_subject_edges_are_diagnostic(workspace: Path, write: Write, fault: str) -> None:
    declaration = {
        "missing": "",
        "narrow": S.replace("Scope: all", "Scope: explicit"),
        "duplicate": S.replace("Scope: all", "Subject: delegation\nScope: all"),
        "global-refinement": S.replace("Scope: all", "Scope: all\nRefines: CAP-X-bad#missing\nWithin: None"),
    }[fault]
    if declaration:
        write("docs/" + STEERING, declaration)
    write(f"{FEATURE}/delivery/{ADAPTIVE}.md", _doc(ADAPTIVE, "Scope: adaptive\nApplies: global/delegation"))
    args = ["--owner", ADAPTIVE] if fault == "narrow" else ["--subject", "delegation"]
    result = _json(workspace, *args, "--strict", code=1)
    assert not result["items"]
    assert result["notices"][0]["code"] == "DOCS_CHOICES_INCOMPLETE"


def test_overlapping_routes_collapse_but_keep_distinct_modes(workspace: Path, write: Write) -> None:
    write("docs/" + STEERING, S + "\n\nSubject: delegation\nScope: adaptive\nChoice: #value\nBasis: Same value.\n")
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            "Scope: adaptive\nApplies: global/steering/delegation\n\nScope: explicit\nApplies: global/delegation",
        ),
    )
    result = _json(workspace, "--owner", ADAPTIVE)
    assert [(r["owner"], r["applicable_scope"]) for r in result["items"]] == [
        ("global/steering/delegation#value", "global/adaptive"),
        ("global/steering/delegation#value", "global/explicit"),
    ]


def test_unselected_package_refinement_does_not_taint_owner(workspace: Path, write: Write) -> None:
    _trial(write, 0)
    write(
        "docs/packages/mobile/behavior/capabilities/app/CAP-APP-other.md",
        _doc("CAP-APP-other", "Scope: adaptive\nApplies: global/delegation"),
    )
    result = _json(workspace, "--owner", "CAP-APP-other", "--namespace", "mobile", "--strict")
    assert [r["owner"] for r in result["items"]] == ["global/steering/delegation#value"]


@pytest.mark.parametrize("self_reference", [False, True])
def test_circular_premises_never_establish_a_choice(workspace: Path, write: Write, self_reference: bool) -> None:
    for name, other in [(ADAPTIVE, ADAPTIVE if self_reference else EXPLICIT), (EXPLICIT, ADAPTIVE)]:
        write(
            f"{FEATURE}/delivery/{name}.md",
            _doc(
                name,
                "Subject: acting\nScope: adaptive\nChoice: #host\nBasis: derived\n"
                f"Premise: {other}#host | Host chooses.\nReasoning: Another host chose.\n\n"
                "1. **Host**: Host chooses.\n",
            ).replace(
                "Subject: acting\n", "Subject: acting\nOwning area: none\n" if name == ADAPTIVE else "Subject: acting\n"
            ),
        )
    result = _json(workspace, "--owner", ADAPTIVE, "--strict", code=1)
    assert not result["items"]
    assert any("cyclic" in n["message"] for n in result["notices"])


def test_area_free_subject_is_not_an_owned_area(workspace: Path, write: Write) -> None:
    write("docs/" + STEERING, S.replace("Owning area: delivery", "Owning area: none"))
    assert not _json(workspace, "--area", "none")["items"]


def test_invalid_owner_is_an_argument_error(workspace: Path) -> None:
    assert _run(workspace, "--owner", "invalid id").exit_code == 2


def test_package_owner_returns_adopted_project_clause_and_refinement(workspace: Path, write: Write) -> None:
    _trial(write, 0)
    data = _json(workspace, "--namespace", "mobile", "--owner", "mobile/steering/delegation", "--strict")
    assert {r["owner"] for r in data["items"]} >= {
        "global/steering/delegation#value",
        "mobile/steering/delegation#review",
    }
    assert {r["applicable_scope"] for r in data["items"]} == {"mobile/explicit"}


@pytest.mark.parametrize("basis", ["Preserve choice in each mode.", "Disputed."])
def test_exact_overlapping_fragment_keeps_one_choice(workspace: Path, write: Write, basis: str) -> None:
    write("docs/" + STEERING, S + f"\n\nSubject: delegation\nScope: adaptive\nChoice: #value\nBasis: {basis}\n")
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(ADAPTIVE, "Scope: adaptive\nApplies: global/steering/delegation#value"),
    )
    result = _json(workspace, "--owner", ADAPTIVE, "--strict", code=int(basis == "Disputed."))
    assert [r["owner"] for r in result["items"]] == ["global/steering/delegation#value"]
    if basis == "Disputed.":
        assert any("conflicting" in n["message"] for n in result["notices"])


@pytest.mark.parametrize(
    "premise, overlaps",
    [("Host chooses. Everyone follows.", True), ("chooses. Everyone", True), ("Everyone follows.", False)],
)
def test_derived_premise_checks_actual_overlap(workspace: Path, write: Write, premise: str, overlaps: bool) -> None:
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            "Subject: acting\nOwning area: none\nScope: adaptive\nChoice: #host | Host chooses.\nBasis: derived\n"
            f"Premise: {ADAPTIVE}#host | {premise}\nReasoning: A follower implies a host.\n\n"
            "1. **Host**: Host chooses. Everyone follows.",
        ),
    )
    result = _json(workspace, "--owner", ADAPTIVE, "--strict", code=int(overlaps))
    assert bool(result["items"]) is not overlaps
    if overlaps:
        assert any("cyclic" in n["message"] for n in result["notices"])


def test_owner_diagnoses_its_own_invalid_refinement(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write("docs/" + STEERING, S)
    write(
        "docs/packages/mobile/behavior/capabilities/app/CAP-APP-mobile.md",
        _doc(
            "CAP-APP-mobile",
            P.replace("#value", "#missing").replace("Scope: explicit", "Scope: explicit\nApplies: global/delegation"),
        ),
    )
    result = _json(workspace, "--owner", "CAP-APP-mobile", "--namespace", "mobile", "--strict", code=1)
    assert [r["owner"] for r in result["items"]] == ["global/steering/delegation#value"]
    assert any("#missing" in n["message"] for n in result["notices"])


@pytest.mark.parametrize("premise", ["Host chooses.", "Host chooses. Everyone follows."])
def test_heading_premise_cannot_certify_its_nested_rule(workspace: Path, write: Write, premise: str) -> None:
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            "Subject: acting\nOwning area: none\nScope: adaptive\nChoice: #host | Host chooses.\nBasis: derived\n"
            f"Premise: {ADAPTIVE}#authority | {premise}\nReasoning: See above.\n\n"
            "## Authority\n\nPreceding text.\n\n1. **Host**: Host chooses. Everyone follows.",
        ),
    )
    result = _json(workspace, "--owner", ADAPTIVE, "--strict", code=1)
    assert not result["items"]
    assert any("cyclic" in n["message"] for n in result["notices"])


@pytest.mark.parametrize("mode", ["adaptive", "all"])
def test_equivalent_locators_share_declaration_checks(workspace: Path, write: Write, mode: str) -> None:
    write(
        "docs/" + STEERING,
        S + f"\n\nSubject: delegation\nScope: {mode}\nChoice: #value | {PASSAGES['S']}\nBasis: Disputed.\n",
    )
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(ADAPTIVE, "Scope: adaptive\nApplies: global/steering/delegation#value"),
    )
    result = _json(workspace, "--owner", ADAPTIVE, "--strict", code=1)
    if mode == "all":
        assert any("duplicate declaration" in n["message"] for n in result["notices"])
    else:
        assert [r["owner"] for r in result["items"]] == ["global/steering/delegation#value"]
        assert any("conflicting" in n["message"] for n in result["notices"])


@pytest.mark.parametrize("target", ["#value", "#missing"])
def test_explicit_adoption_checks_reached_refinement(workspace: Path, write: Write, target: str) -> None:
    _trial(write, 0)
    write("docs/packages/mobile/" + STEERING, P.replace("#value", target))
    write(
        "docs/packages/mobile/behavior/capabilities/app/CAP-APP-mobile.md",
        _doc(
            "CAP-APP-mobile", "Scope: explicit\nApplies: global/delegation\nApplies: mobile/steering/delegation#review"
        ),
    )
    result = _json(
        workspace, "--owner", "CAP-APP-mobile", "--namespace", "mobile", "--strict", code=int(target == "#missing")
    )
    owners = [r["owner"] for r in result["items"]]
    assert owners == ["global/steering/delegation#value"] + (
        ["mobile/steering/delegation#review"] if target == "#value" else []
    )
    if target == "#missing":
        assert any("#missing" in n["message"] for n in result["notices"])


def test_refinement_requires_choice_but_preserves_adoption(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write("docs/" + STEERING, S)
    write(
        "docs/packages/mobile/behavior/capabilities/app/CAP-APP-mobile.md",
        _doc("CAP-APP-mobile", P.replace("Choice: #review", "Applies: global/delegation")),
    )
    result = _json(workspace, "--owner", "CAP-APP-mobile", "--namespace", "mobile", "--strict", code=1)
    assert [r["owner"] for r in result["items"]] == ["global/steering/delegation#value"]
    assert any("Choice" in n["message"] for n in result["notices"])


@pytest.mark.parametrize(
    "field", ["Choice: #review", "Basis: Mobile addition", "Within: Show an estimate without restricting dispatch."]
)
def test_incomplete_refinement_keeps_valid_adoption(workspace: Path, write: Write, field: str) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write("docs/" + STEERING, S)
    body = P.replace("Scope: explicit", "Scope: explicit\nApplies: global/delegation").replace(
        field, field.partition(":")[0] + ":"
    )
    write("docs/packages/mobile/behavior/capabilities/app/CAP-APP-mobile.md", _doc("CAP-APP-mobile", body))
    result = _json(workspace, "--owner", "CAP-APP-mobile", "--namespace", "mobile", "--strict", code=1)
    assert [r["owner"] for r in result["items"]] == ["global/steering/delegation#value"]
    assert any(field.partition(":")[0] in n["message"] for n in result["notices"])


def test_shared_refinement_expands_per_project_adoption(workspace: Path, write: Write) -> None:
    _trial(write, 0)
    write("docs/packages/mobile/" + STEERING, P.replace("Scope: explicit", "Scope: all"))
    write(
        "docs/packages/mobile/behavior/capabilities/app/CAP-APP-mobile.md",
        _doc(
            "CAP-APP-mobile",
            "Scope: explicit\nApplies: global/delegation\n\nScope: adaptive\nApplies: global/delegation",
        ),
    )
    result = _json(workspace, "--owner", "CAP-APP-mobile", "--namespace", "mobile", "--strict")
    assert [(r["source_scope"], r["applicable_scope"]) for r in result["items"]] == [
        (source, mode) for source in ["global", "mobile"] for mode in ["mobile/adaptive", "mobile/explicit"]
    ]


@pytest.mark.parametrize("link", ["", "#host", "#authority"])
@pytest.mark.parametrize("scope,basis", [("all", "Disputed."), ("all", "Same."), ("adaptive", "Same.")])
def test_nested_clause_has_one_physical_identity(
    workspace: Path, write: Write, link: str, scope: str, basis: str
) -> None:
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            "Subject: acting\nOwning area: none\nScope: adaptive\nChoice: #host | Host chooses.\nBasis: Same.\n\n"
            f"Subject: acting\nScope: {scope}\nChoice: #authority | Host chooses.\nBasis: {basis}\n\n"
            "## Authority\n\nIntro.\n\n1. **Host**: Host chooses.",
        ),
    )
    write(f"{FEATURE}/delivery/{EXPLICIT}.md", _doc(EXPLICIT, f"Scope: adaptive\nApplies: {ADAPTIVE}{link}"))
    duplicate = scope == "adaptive"
    conflict = basis == "Disputed."
    result = _json(workspace, "--owner", EXPLICIT, "--strict", code=int(duplicate or conflict))
    assert [r["owner"] for r in result["items"]] == ([] if duplicate else [ADAPTIVE + "#host"])
    if duplicate or conflict:
        reason = "duplicate declaration" if duplicate else "conflicting"
        assert any(reason in n["message"] for n in result["notices"])


@pytest.mark.parametrize("fragment", ["#authority", "#host"])
@pytest.mark.parametrize("status", ["active", "partial", "planned"])
def test_rule_status_survives_direct_and_derived_selection(
    workspace: Path, write: Write, fragment: str, status: str
) -> None:
    marker = "" if status == "active" else f"[{status}] "
    locator = fragment + " | Host chooses."
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            f"Subject: acting\nOwning area: none\nScope: adaptive\nChoice: {locator}\nBasis: Original.\n\n"
            f"## Authority\n\nIntro.\n\n1. **Host**: {marker}Host chooses.",
        ),
    )
    write(
        f"{FEATURE}/delivery/{EXPLICIT}.md",
        _doc(
            EXPLICIT,
            "Subject: result\nOwning area: none\nScope: explicit\nChoice: #result\nBasis: derived\n"
            f"Premise: {ADAPTIVE}{locator}\nReasoning: It follows.\n\n1. **Result**: Host may choose.",
        ),
    )
    derived = _json(workspace, "--owner", EXPLICIT, "--strict", code=int(status == "planned"))
    assert bool(derived["items"]) == (status != "planned")
    if status == "planned":
        assert "planned premise" in derived["notices"][0]["message"]
    (row,) = _json(workspace, "--owner", ADAPTIVE, "--strict")["items"]
    assert (row["owner"], row["status"]) == (ADAPTIVE + "#host", status)


@pytest.mark.parametrize("other", ["Intro.", "1. **Current**: Always."])
def test_mixed_heading_requires_a_narrow_choice(workspace: Path, write: Write, other: str) -> None:
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            "Subject: acting\nOwning area: none\nScope: adaptive\nChoice: #authority\nBasis: Original.\n\n"
            f"## Authority\n\n{other}\n\n2. **Host**: [planned] Host chooses.",
        ),
    )
    result = _json(workspace, "--owner", ADAPTIVE, "--strict", code=1)
    assert not result["items"] and "mixed" in result["notices"][0]["message"]


@pytest.mark.parametrize("target", ["#value", "#missing"])
@pytest.mark.parametrize("mode", ["explicit", "all"])
def test_only_explicit_consumers_of_valid_refinements(workspace: Path, write: Write, target: str, mode: str) -> None:
    _trial(write, 0)
    write("docs/packages/mobile/" + STEERING, P.replace("#value", target).replace("Scope: explicit", f"Scope: {mode}"))
    for feature in ("CAP-APP-mobile", "CAP-APP-other", "CAP-APP-third"):
        adoption = "" if feature == "CAP-APP-other" else "\nApplies: mobile/steering/delegation#review"
        write(
            f"docs/packages/mobile/behavior/capabilities/app/{feature}.md",
            _doc(feature, "Scope: explicit\nApplies: global/delegation" + adoption),
        )
    result = _json(
        workspace, "--subject", "delegation", "--namespace", "mobile", "--strict", code=int(target == "#missing")
    )
    consumers = {
        (c["source_scope"], c["owner"]) for c in result["consumers"] if c["applicable_scope"] == "mobile/explicit"
    }
    expected = {("global", "CAP-APP-mobile"), ("global", "CAP-APP-other"), ("global", "CAP-APP-third")}
    if target == "#value":
        expected.update({("mobile", "CAP-APP-mobile"), ("mobile", "CAP-APP-third")})
    assert consumers == expected


@pytest.mark.parametrize("adopt", ["host", "authority"])
@pytest.mark.parametrize("refine", ["host", "authority"])
def test_rule_and_written_heading_identify_the_same_adopted_parent(
    workspace: Path, write: Write, adopt: str, refine: str
) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            "Subject: delegation\nOwning area: none\nScope: explicit\nChoice: #authority | Host chooses.\n"
            "Basis: Original.\n\n## Authority\n\n1. **Host**: Host chooses.",
        ),
    )
    write(
        "docs/packages/mobile/" + STEERING,
        P.replace("global/steering/delegation#value", f"{ADAPTIVE}#{refine}"),
    )
    write(
        "docs/packages/mobile/behavior/capabilities/app/CAP-APP-mobile.md",
        _doc(
            "CAP-APP-mobile",
            f"Scope: explicit\nApplies: {ADAPTIVE}#{adopt}\nApplies: mobile/steering/delegation#review",
        ),
    )
    result = _json(workspace, "--owner", "CAP-APP-mobile", "--namespace", "mobile", "--strict")
    assert [r["owner"] for r in result["items"]] == [ADAPTIVE + "#host", "mobile/steering/delegation#review"]


def test_heading_cannot_create_an_ambiguous_rule_owner(workspace: Path, write: Write) -> None:
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            "Subject: acting\nOwning area: none\nScope: adaptive\nChoice: #authority | Host chooses.\nBasis: Source.\n\n"
            "## Authority\n\n1. **Host**: Host chooses.\n2. **Host**: Other.",
        ),
    )
    result = _json(workspace, "--owner", ADAPTIVE, "--strict", code=1)
    assert not result["items"] and "ambiguous" in result["notices"][0]["message"]


@pytest.mark.parametrize(
    "claim, extra, premise, valid",
    [
        ("#authority |", "", "Host chooses.", False),
        ("#authority |", "", "Adjacent.", True),
        ("#authority | Host chooses.", "## Authority\n\nOther.", "Host chooses.", False),
        ("#authority | Host chooses.", "## Authority\n\nOther.", "Everyone follows.", True),
        ("#authority | Host chooses.\nScope: explicit", "", "Host chooses.", False),
        ("#authority | Host chooses.\nScope: explicit", "", "Everyone follows.", True),
        ("#authority", "2. **Review**: [planned] Reviewing.", "Host chooses.", False),
        ("#authority", "2. **Review**: [planned] Reviewing.", "Adjacent.", True),
        ("#authority", "## Authority\n\nOther.", "Host chooses.", False),
        ("#authority | Host chooses.", "2. **Second**: Host chooses.", "Host chooses.", False),
        ("#authority | Host chooses.", "2. **Second**: Host chooses.", "Adjacent.", True),
        ("#authority | Host chooses.", "2. **Second**: Host chooses.", "Everyone follows.", True),
        ("#authority | Host chooses.", "", "Everyone follows.", True),
    ],
)
def test_rejected_claim_preserves_overlap(
    workspace: Path, write: Write, claim: str, extra: str, premise: str, valid: bool
) -> None:
    write(
        f"{FEATURE}/app/CAP-APP-a.md",
        _doc(
            "CAP-APP-a",
            f"Subject: first\nOwning area: none\nScope: explicit\nChoice: {claim}\nBasis: derived\n"
            "Premise: CAP-APP-b#result | User agrees.\nReasoning: Because B.\n\n"
            f"## Authority\n\n1. **Host**: Host chooses. Everyone follows.\n{extra}\n\n## Other\n\nAdjacent.",
            "aliases: [CAP-APP-old]\n",
        ),
    )
    fragment = "other" if premise == "Adjacent." else "host"
    write(
        f"{FEATURE}/app/CAP-APP-b.md",
        _doc(
            "CAP-APP-b",
            "Subject: second\nOwning area: none\nScope: explicit\nChoice: #result\nBasis: derived\n"
            f"Premise: CAP-APP-old#{fragment} | {premise}\nReasoning: Because A.\n\n1. **Result**: User agrees.",
        ),
    )
    result = _json(workspace, "--owner", "CAP-APP-b", "--strict", code=int(not valid))
    assert [r["owner"] for r in result["items"]] == (["CAP-APP-b#result"] if valid else [])
    if not valid:
        reason = "Scope" if "\nScope" in claim else "authority"
        assert any("CAP-APP-a" in n["message"] and reason in n["message"] for n in result["notices"])


@pytest.mark.parametrize("name", ["**Host**{#bad_slug}", "**!!!**", "**!!!**{#host}"])
def test_containing_rule_requires_usable_id(workspace: Path, write: Write, name: str) -> None:
    write(
        f"{FEATURE}/delivery/{ADAPTIVE}.md",
        _doc(
            ADAPTIVE,
            "Subject: acting\nOwning area: none\nScope: adaptive\nChoice: #authority | Host chooses.\n"
            "Choice: #other\nBasis: Source.\n\n"
            f"## Authority\n\n1. {name}: [planned] Host chooses.\n2. **Other**: Other.",
        ),
    )
    valid = name.endswith("{#host}")
    result = _json(workspace, "--owner", ADAPTIVE, "--strict", code=int(not valid))
    assert [r["owner"] for r in result["items"]] == ([ADAPTIVE + "#host"] if valid else []) + [ADAPTIVE + "#other"]
    if not valid:
        assert any("rule" in n["message"] and ADAPTIVE in n["message"] for n in result["notices"])


@pytest.mark.parametrize("mode", ["explicit", "all", "adaptive"])
@pytest.mark.parametrize("refines", ["CAP-APP-p#host", "CAP-APP-old#host", "CAP-APP-p#other"])
def test_ambiguous_parent_relevance(workspace: Path, write: Write, mode: str, refines: str) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write(
        f"{FEATURE}/app/CAP-APP-p.md",
        _doc(
            "CAP-APP-p",
            "Subject: delegation\nOwning area: none\nScope: explicit\nChoice: #host | Host chooses.\n"
            "Choice: #host | Lead observes.\nBasis: Source.\n\n1. **Host**: Host chooses. Lead observes.",
            "aliases: [CAP-APP-old]\n",
        ),
    )
    write(
        "docs/packages/mobile/behavior/capabilities/app/CAP-APP-a.md",
        _doc("CAP-APP-a", "Scope: explicit\nApplies: CAP-APP-p"),
    )
    write(
        "docs/packages/mobile/" + STEERING,
        P.replace("global/steering/delegation#value", refines).replace("Scope: explicit", f"Scope: {mode}"),
    )
    ambiguous = mode != "adaptive" and refines.endswith("#host")
    result = _json(
        workspace, "--owner", "CAP-APP-a", "--namespace", "mobile", "--text", "--strict", code=int(ambiguous)
    )
    assert [row["text"] for row in result["items"]] == ["Host chooses.", "Lead observes."]
    if ambiguous:
        assert any(refines in n["message"] and "ambiguous" in n["message"] for n in result["notices"])


@pytest.mark.parametrize("mode", ["explicit", "all"])
@pytest.mark.parametrize("both", [False, True])
@pytest.mark.parametrize("other_parent", [False, True])
def test_each_refinement_consumer_needs_its_parent(
    workspace: Path, write: Write, mode: str, both: bool, other_parent: bool
) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write("docs/" + STEERING, S)
    write("docs/packages/mobile/" + STEERING, P.replace("Scope: explicit", f"Scope: {mode}"))
    local = "\nApplies: mobile/steering/delegation#review"
    parent = "\nApplies: global/steering/delegation#value"
    sibling = ""
    if other_parent:
        write("docs/direction/intents/delivery/delegation.md", INTENT)
        sibling = "\nApplies: global/intent/delegation#coordinator"
    links = {"CAP-APP-a": local + sibling, "CAP-APP-b": parent}
    if both:
        links["CAP-APP-c"] = local + parent
    for feature, targets in links.items():
        write(
            f"docs/packages/mobile/behavior/capabilities/app/{feature}.md", _doc(feature, "Scope: explicit" + targets)
        )
    result = _json(workspace, "--subject", "delegation", "--namespace", "mobile", "--strict", code=1)
    consumers = {(c["source_scope"], c["owner"]) for c in result["consumers"]}
    expected = {("global", "CAP-APP-b")}
    if other_parent:
        expected.add(("global", "CAP-APP-a"))
    if both:
        expected.update({("mobile", "CAP-APP-c"), ("global", "CAP-APP-c")})
    assert consumers == expected
    assert any("CAP-APP-a" in n["message"] and "#value" in n["message"] for n in result["notices"])
    assert any(r["source_scope"] == "mobile" for r in result["items"])


_MOBILE = "docs/packages/mobile/behavior/capabilities/app"
_LOCAL = "mobile/steering/delegation#review"
_PARENT = "global/steering/delegation#value"
_RESULT = """Subject: second
Owning area: none
Scope: explicit
Choice: #result
Basis: derived
Premise: mobile/steering/delegation#review | Ask reviewer.
Reasoning: Requesting review follows.

1. **Result**: Start review."""


def _mobile_graph(write: Write, project: str = S, local: str = P) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write("docs/" + STEERING, project)
    write("docs/packages/mobile/" + STEERING, local.replace(PASSAGES["P"], "Ask reviewer."))


@pytest.mark.parametrize("area", ["none", "delivery"])
@pytest.mark.parametrize("parent", [_PARENT, "global/delegation", ""])
@pytest.mark.parametrize("reverse", [False, True])
def test_package_area_uses_exact_adoption_before_filtering(
    workspace: Path, write: Write, area: str, parent: str, reverse: bool
) -> None:
    _mobile_graph(write, S.replace("area: delivery", f"area: {area}"), P.replace("area: none", "area: delivery"))
    links = [_LOCAL, parent] if reverse else [parent, _LOCAL]
    body = "Scope: explicit" + "".join(f"\nApplies: {link}" for link in links if link)
    # This same feature also adopts an unrelated, broken subject.
    body += "\n\nSubject: other\nOwning area: none\nScope: explicit\nChoice: #absent\nBasis: Unrelated."
    write(f"{_MOBILE}/CAP-APP-a.md", _doc("CAP-APP-a", body))
    for seed in (("--area", "delivery"), ("--subject", "delegation")):
        data = _json(workspace, *seed, "--namespace", "mobile", "--strict", code=int(not parent))
        if parent:
            assert [(r["owner"], r["applicable_scope"]) for r in data["items"]] == [
                (_PARENT, "mobile/explicit"),
                (_LOCAL, "mobile/explicit"),
            ]
            assert [(c["source_scope"], c["owner"]) for c in data["consumers"]] == [
                ("global", "CAP-APP-a"),
                ("mobile", "CAP-APP-a"),
            ]
            assert not data["notices"]
        else:
            assert not data["consumers"] and all(r["owner"] != _LOCAL for r in data["items"])
            assert any(_PARENT in n["message"] for n in data["notices"])


@pytest.mark.parametrize("seed", [("--owner", "CAP-APP-b"), ("--subject", "second"), (), ("--area", "app")])
@pytest.mark.parametrize("fault", ["", "missing", "within", "scope", "planned", "parent-basis", "cycle"])
def test_refinement_proof_uses_direct_validation(
    workspace: Path, write: Write, seed: tuple[str, ...], fault: str
) -> None:
    local = P
    project = S
    if fault == "missing":
        local = local.replace("#value", "#absent")
    elif fault == "within":
        local = "\n".join(line for line in local.splitlines() if not line.startswith("Within:"))
    elif fault == "scope":
        local = local.replace("Scope: explicit", "Scope: adaptive")
    elif fault == "planned":
        project = "---\nstatus: planned\n---\n" + S
    elif fault == "parent-basis":
        project = project.replace("Preserve choice in each mode.", "derived")
    elif fault == "cycle":
        local = local.replace("Mobile addition", "derived\nPremise: CAP-APP-b#result | Start review.\nReasoning: Loop.")
    _mobile_graph(write, project, local)
    links = f"Scope: explicit\nApplies: {_PARENT}\nApplies: {_LOCAL}"
    write(f"{_MOBILE}/CAP-APP-b.md", _doc("CAP-APP-b", links + "\n\n" + _RESULT))
    data = _json(workspace, *seed, "--namespace", "mobile", "--strict", code=int(bool(fault)))
    proof_only = seed == ("--subject", "second")
    expected = [] if proof_only or fault == "parent-basis" else [_PARENT]
    if not fault:
        if not proof_only:
            expected.append(_LOCAL)
        expected.append("CAP-APP-b#result")
    assert [r["owner"] for r in data["items"]] == expected
    assert len(data["consumers"]) == len(expected)
    assert bool(data["notices"]) == bool(fault)
    if fault:
        assert any("premise" in n["message"] for n in data["notices"])


@pytest.mark.parametrize("other", ["feature", "mode", "clause", "valid"])
@pytest.mark.parametrize("nested", [True, False])
def test_refinement_proof_is_specific_to_feature_mode_and_clause(
    workspace: Path, write: Write, other: str, nested: bool
) -> None:
    parent = "CAP-APP-old#host"
    local = P.replace(_PARENT, parent).replace("Scope: explicit", "Scope: all")
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write("docs/packages/mobile/" + STEERING, local.replace(PASSAGES["P"], "Ask reviewer."))
    write(
        f"{FEATURE}/app/CAP-APP-p.md",
        _doc(
            "CAP-APP-p",
            "Subject: delegation\nOwning area: none\nScope: all\nChoice: #authority | Host chooses.\n"
            "Choice: #sibling\nBasis: Source.\n\n## Authority\n\n1. **Host**: Host chooses. Extra.\n"
            "2. **Sibling**: Other.",
            "aliases: [CAP-APP-old]\n",
        ),
    )
    links = f"Scope: explicit\nApplies: {_LOCAL}\n"
    if other == "feature":
        write(f"{_MOBILE}/CAP-APP-a.md", _doc("CAP-APP-a", f"Scope: explicit\nApplies: {parent}"))
    elif other == "mode":
        links += f"\nScope: adaptive\nApplies: {parent}"
    elif other == "clause":
        links += "Applies: CAP-APP-p#sibling"
    else:
        links += "Applies: CAP-APP-p#authority"
    result = _RESULT
    if nested:
        write(
            "docs/packages/mobile/direction/steering/middle.md",
            _RESULT.replace("second", "middle").replace("1. **Result**: Start review.", "## Result\nStart review."),
        )
        result = _RESULT.replace(f"{_LOCAL} | Ask reviewer.", "mobile/steering/middle#result | Start review.")
    write(f"{_MOBILE}/CAP-APP-b.md", _doc("CAP-APP-b", result + "\n\n" + links))
    data = _json(workspace, "--subject", "second", "--namespace", "mobile", "--strict", code=int(other != "valid"))
    assert [r["owner"] for r in data["items"]] == (["CAP-APP-b#result"] if other == "valid" else [])
    assert [c["owner"] for c in data["consumers"]] == (["CAP-APP-b"] if other == "valid" else [])
    if other != "valid":
        assert any(parent in n["message"] for n in data["notices"])


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize(
    "preferred, other, premise, issue",
    [
        ("First.\nChoice: #host | Second.", "First. Second.", "First. Second.", ""),
        ("Second.\nChoice: #host | First.", "First. Second.", "First. Second.", ""),
        ("First.\nChoice: #host | Secon", "First. Second.", "First. Second.", "cyclic"),
        ("First.\nChoice: #host | Second.", "First. Second.", "First.", ""),
        ("First.\nChoice: #host | Second.", "First. Second.", "Second.", ""),
        ("First.", "Second.", "First. Second.", "cyclic"),
        ("First.", "Second.", "First.", ""),
        ("First.", "Second.", "Second.", "cyclic"),
        ("First. Sec", "Second.", "First. Second.", "cyclic"),
        ("First.", "First. Second.", "First. Second.", "cyclic"),
        ("First.", "First. Second.", "First.", ""),
        ("Second.", "Second.", "First. Second.", ""),
        ("First. Sec\nChoice: #host | Second.", "First. Second.", "First. Second.", ""),
        ("First.", "ond.", "First. Second. Beyond.", "ambiguous"),
        ("First.", "ond.", "First.", ""),
    ],
)
def test_premise_coverage_by_mode(
    workspace: Path, write: Write, preferred: str, other: str, premise: str, issue: str, reverse: bool
) -> None:
    direct = f"Subject: delegation\nScope: explicit\nChoice: #host | {preferred}\nBasis: Observation."
    derived = (
        f"Subject: delegation\nOwning area: none\nScope: adaptive\nChoice: #host | {other}\nBasis: derived\n"
        "Premise: CAP-APP-b#result | Start review.\nReasoning: The review establishes discretion."
    )
    blocks = [direct, derived] if reverse else [derived, direct]
    body = "\n\n".join([*blocks, "1. **Host**: First. Second. Beyond."])
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", body))
    target = f"CAP-APP-a#host | {premise}"
    if reverse:
        middle = _RESULT.replace(f"{_LOCAL} | Ask reviewer.", target).replace("second", "middle")
        write(f"{FEATURE}/app/CAP-APP-c.md", _doc("CAP-APP-c", middle))
        target = "CAP-APP-c#result | Start review."
    write(f"{FEATURE}/app/CAP-APP-b.md", _doc("CAP-APP-b", _RESULT.replace(f"{_LOCAL} | Ask reviewer.", target)))
    data = _json(workspace, "--owner", "CAP-APP-b", "--strict", code=int(bool(issue)))
    assert [row["owner"] for row in data["items"]] == ([] if issue else ["CAP-APP-b#result"])
    assert len(data["consumers"]) == int(not issue)
    if issue:
        assert any(issue in notice["message"] and "CAP-APP-a" in notice["message"] for notice in data["notices"])


@pytest.mark.parametrize(
    "fields, issue",
    [
        ("", ""),
        (f"Refines: {_PARENT}\nWithin: Ask first.", "Choice"),
        (f"Subject: delegation\nOwning area: none\nRefines: {_PARENT}\nWithin: Ask first.", "Choice"),
        (f"Subject: bad subject\nRefines: {_PARENT}\nWithin: Ask first.\nChoice: #review\nBasis: Test.", "Subject"),
        (f"Refines: {_PARENT}\nWithin: Ask first.\nChoice: #review\nBasis: Test.", "Subject"),
        ("Subject: invalid subject", "Subject"),
        ("Subject:\nSubject: other", "Subject"),
        ("Choice: #review\nBasis: Test.", "Subject"),
        ("Choice:", "Choice"),
        ("Applies:", "Applies"),
        ("Applies: global/unknown", "global/unknown"),
    ],
)
def test_reached_declaration_keeps_independent_adoptions(
    workspace: Path, write: Write, fields: str, issue: str
) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write("docs/" + STEERING, S)
    body = f"Scope: explicit\nApplies: global/delegation\n{fields}\n\n1. **Review**: Ask reviewer."
    write(f"{_MOBILE}/CAP-APP-a.md", _doc("CAP-APP-a", body))
    data = _json(workspace, "--owner", "CAP-APP-a", "--namespace", "mobile", "--strict", code=int(bool(issue)))
    assert [row["owner"] for row in data["items"]] == [_PARENT]
    if issue:
        assert any(issue in n["message"] and "CAP-APP-a.md:4" in n["message"] for n in data["notices"])
    clean = _json(workspace, "--subject", "unrelated", "--namespace", "mobile", "--strict")
    assert not clean["items"] and not clean["notices"]


@pytest.mark.parametrize("scope", ["", "Scope: bad mode", "Scope: explicit\nScope: adaptive"])
def test_invalid_scope_never_adopts_a_shared_passage(workspace: Path, write: Write, scope: str) -> None:
    write("docs/" + STEERING, S)
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", f"{scope}\nApplies: global/delegation"))
    data = _json(workspace, "--owner", "CAP-APP-a", "--strict", code=1)
    assert not data["items"] and any("Scope" in n["message"] for n in data["notices"])


@pytest.mark.parametrize("ownership", ["missing", "duplicate", "none"])
@pytest.mark.parametrize("seed", [("--owner", "CAP-APP-a"), ("--area", "delivery")])
def test_displayed_parent_checks_its_own_area(
    workspace: Path, write: Write, ownership: str, seed: tuple[str, ...]
) -> None:
    field = "" if ownership == "missing" else "Owning area: none\n"
    _mobile_graph(write, S.replace("Owning area: delivery\n", field), P.replace("area: none", "area: delivery"))
    if ownership == "duplicate":
        write("docs/direction/steering/other.md", S.replace("area: delivery", "area: other"))
    links = f"Scope: explicit\nApplies: {_PARENT}\nApplies: {_LOCAL}"
    write(f"{_MOBILE}/CAP-APP-a.md", _doc("CAP-APP-a", links + "\n\n" + _RESULT))
    data = _json(workspace, *seed, "--namespace", "mobile", "--strict", code=int(ownership != "none"))
    expected = [_PARENT, _LOCAL] + (["CAP-APP-a#result"] if seed[0] == "--owner" else [])
    assert [row["owner"] for row in data["items"]] == expected
    messages = [n["message"] for n in data["notices"]]
    assert len(messages) == {"none": 0, "missing": 1, "duplicate": 2}[ownership]
    assert all("docs/direction/steering/" in m and "Owning area" in m for m in messages)
    proof = _json(workspace, "--subject", "second", "--namespace", "mobile", "--strict")
    assert [row["owner"] for row in proof["items"]] == ["CAP-APP-a#result"]


@pytest.mark.parametrize("seed", [("--owner", "mobile/steering/delegation"), ()])
@pytest.mark.parametrize("fields", ["Choice: #review\nBasis: Observation.", f"Refines: {_PARENT}\nWithin: Ask first."])
def test_standalone_declaration_before_subject_index(
    workspace: Path, write: Write, seed: tuple[str, ...], fields: str
) -> None:
    _mobile_graph(write, local=f"Scope: explicit\n{fields}\n\n## Review\nAsk first.")
    data = _json(workspace, *seed, "--namespace", "mobile", "--strict", code=1)
    assert not data["items"]
    assert any("docs/packages/mobile/" + STEERING in notice["message"] for notice in data["notices"])
    other = _json(workspace, "--subject", "unrelated", "--namespace", "mobile", "--strict")
    assert not other["items"] and not other["notices"]


@pytest.mark.parametrize("field", ["Applies:", "Choice:"])
def test_one_empty_link_keeps_other_passages(workspace: Path, write: Write, field: str) -> None:
    write("docs/" + STEERING, S)
    body = (
        "Subject: second\nOwning area: none\nScope: explicit\nChoice: #review\nBasis: Observation.\n"
        f"Applies: global/delegation\n{field}\n\n1. **Review**: Ask reviewer."
    )
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", body))
    data = _json(workspace, "--owner", "CAP-APP-a", "--strict", code=1)
    assert [row["owner"] for row in data["items"]] == [_PARENT, "CAP-APP-a#review"]
    assert any(field[:-1] in notice["message"] for notice in data["notices"])


@pytest.mark.parametrize("gap", ["  ", "\t", " \t ", " / ", " and "])
def test_only_significant_gaps_require_alternative_evidence(workspace: Path, write: Write, gap: str) -> None:
    text = f"First.{gap}Second."
    source = (
        "Subject: delegation\nScope: explicit\nChoice: #host | First.\nChoice: #host | Second.\nBasis: Observation.\n\n"
        f"Subject: delegation\nOwning area: none\nScope: adaptive\nChoice: #host | {text}\nBasis: derived\n"
        f"Premise: CAP-APP-b#result | Start review.\nReasoning: Depends on review.\n\n1. **Host**: {text}"
    )
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", source))
    target = f"CAP-APP-a#host | {text}"
    write(f"{FEATURE}/app/CAP-APP-b.md", _doc("CAP-APP-b", _RESULT.replace(f"{_LOCAL} | Ask reviewer.", target)))
    data = _json(workspace, "--owner", "CAP-APP-b", "--strict", code=int(bool(gap.strip())))
    if gap.strip():
        assert not data["items"] and any("cyclic" in n["message"] for n in data["notices"])
    else:
        assert target in data["items"][0]["basis"]


@pytest.mark.parametrize("target", ["global/delegation", _PARENT])
@pytest.mark.parametrize(
    "scope, extra, issue",
    [
        ("bad mode", "", "Scope"),
        ("explicit", "Applies:", "Applies"),
        ("explicit", f"Refines: {_PARENT}\nWithin: Ask first.", "Choice"),
        ("explicit", "Applies: global/unknown", ""),
        ("explicit", "", ""),
    ],
)
def test_reverse_queries_check_the_declared_target(
    workspace: Path, write: Write, target: str, scope: str, extra: str, issue: str
) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    write("docs/" + STEERING, S)
    write(f"{_MOBILE}/CAP-APP-a.md", _doc("CAP-APP-a", f"Scope: {scope}\nApplies: {target}\n{extra}"))
    for seed in [("--subject", "delegation"), ("--area", "delivery"), ("--owner", "global/steering/delegation")]:
        data = _json(workspace, *seed, "--namespace", "mobile", "--strict", code=int(bool(issue)))
        expected = "global/all" if issue == "Scope" else "mobile/explicit"
        assert [(r["owner"], r["applicable_scope"]) for r in data["items"]] == [(_PARENT, expected)]
        assert [c["owner"] for c in data["consumers"]] == ([] if issue == "Scope" else ["CAP-APP-a"])
        if issue:
            assert any(issue in n["message"] and "CAP-APP-a.md:4" in n["message"] for n in data["notices"])
    clean = _json(workspace, "--subject", "unrelated", "--namespace", "mobile", "--strict")
    assert not clean["items"] and not clean["notices"]
    global_only = _json(workspace, "--subject", "delegation", "--namespace", "global", "--strict")
    assert not global_only["consumers"] and not global_only["notices"]


@pytest.mark.parametrize(
    "link, issue",
    [
        ("Scope: bad mode\nApplies: CAP-APP-old#host", "Scope"),
        ("Scope: explicit\nApplies: CAP-APP-old#host", "incompatible"),
        ("Scope: explicit\nApplies: CAP-APP-old#other", ""),
        ("Scope: bad mode\nApplies: CAP-APP-old#other", ""),
        ("Scope: explicit\nApplies: CAP-APP-old", ""),
        ("Scope: explicit\nRefines: CAP-APP-old#host", "Choice"),
        ("Scope: bad mode\nApplies: CAP-APP-old#unknown", ""),
        ("Scope: bad mode\nApplies: global/delegation#", "Scope"),
        ("Scope: explicit\nApplies: global/delegation#", "fragment"),
        ("Scope: bad mode\nBasis: CAP-APP-old#host\nApplies: global/unrelated", ""),
    ],
)
def test_reverse_diagnostics_respect_fragments_and_modes(workspace: Path, write: Write, link: str, issue: str) -> None:
    body = (
        "Subject: delegation\nOwning area: delivery\nScope: adaptive\nChoice: #host\nBasis: Observation.\n\n"
        "Subject: separate\nOwning area: none\nScope: explicit\nChoice: #other\nBasis: Observation.\n\n"
        "1. **Host**: Ask first.\n2. **Other**: Independent."
    )
    write(f"{FEATURE}/app/CAP-APP-p.md", _doc("CAP-APP-p", body, "aliases: [CAP-APP-old]\n"))
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", link))
    data = _json(workspace, "--area", "delivery", "--strict", code=int(bool(issue)))
    assert [r["owner"] for r in data["items"]] == ["CAP-APP-p#host"]
    assert [c["owner"] for c in data["consumers"]] == ["CAP-APP-p"]
    if issue:
        assert any(issue in n["message"] and "CAP-APP-a.md:4" in n["message"] for n in data["notices"])


@pytest.mark.parametrize("cycle", [True, False])
@pytest.mark.parametrize("scope", ["bad mode", "explicit"])
def test_reverse_diagnostics_through_forward_adoptions(workspace: Path, write: Write, cycle: bool, scope: str) -> None:
    write("docs/" + STEERING, S)
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", f"Scope: {scope}\nApplies: CAP-APP-old\nApplies:"))
    body = "Scope: explicit\nApplies: global/delegation" + ("\nApplies: CAP-APP-old" if cycle else "")
    write(f"{FEATURE}/app/CAP-APP-b.md", _doc("CAP-APP-b", body, "aliases: [CAP-APP-old]\n"))
    data = _json(workspace, "--subject", "delegation", "--strict", code=1)
    assert [r["owner"] for r in data["items"]] == [_PARENT]
    assert [c["owner"] for c in data["consumers"]] == (
        ["CAP-APP-b"] if scope == "bad mode" else ["CAP-APP-a", "CAP-APP-b"]
    )
    assert any("CAP-APP-a.md:4" in n["message"] for n in data["notices"])
    assert any("cyclic adoption" in n["message"] for n in data["notices"]) == cycle
    clean = _json(workspace, "--subject", "unrelated", "--strict")
    assert not clean["items"] and not clean["notices"]


@pytest.mark.parametrize("target", ["global/steering/delegation#absent", "global/steering/delegation#"])
def test_broken_fragment_keeps_an_unambiguous_subject_diagnostic(workspace: Path, write: Write, target: str) -> None:
    write("docs/" + STEERING, S)
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", f"Scope: explicit\nApplies: {target}"))
    data = _json(workspace, "--subject", "delegation", "--strict", code=1)
    assert [row["owner"] for row in data["items"]] == [_PARENT]
    assert not data["consumers"] and any(target in n["message"] for n in data["notices"])


@pytest.mark.parametrize("relation", ["Refines", "Applies"])
def test_malformed_direction_names_an_explicit_target(workspace: Path, write: Write, relation: str) -> None:
    _mobile_graph(write, local=f"Scope: bad mode\n{relation}: {_PARENT}")
    data = _json(workspace, "--area", "delivery", "--namespace", "mobile", "--strict", code=1)
    assert [row["owner"] for row in data["items"]] == [_PARENT]
    assert not data["consumers"] and any("Scope" in n["message"] for n in data["notices"])


_REVERSE = [("--subject", "delegation"), ("--area", "delivery")]
_PACKAGES = (
    '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n'
    '[[tool.docs.namespaces]]\nname="web"\npath="apps/web"\n'
)


@pytest.mark.parametrize("link", ["mobile/delegation", "mobile/steering/delegation#value"])
def test_visible_cross_package_conflict(workspace: Path, write: Write, link: str) -> None:
    write(".devkit/config.toml", _PACKAGES)
    write("docs/packages/mobile/" + STEERING, S)
    path = _MOBILE.replace("/mobile/", "/web/") + "/CAP-APP-a.md"
    write(path, _doc("CAP-APP-a", f"Scope: explicit\nApplies: {link}"))
    for seed in [*_REVERSE, ("--owner", "CAP-APP-a")]:
        data = _json(workspace, *seed, "--all-namespaces", "--strict", code=1)
        assert any(path + ":4" in n["message"] and link in n["message"] for n in data["notices"])
        assert not data["consumers"]
        expected = [] if seed[0] == "--owner" else [("mobile/steering/delegation#value", "mobile/all")]
        assert [(r["owner"], r["applicable_scope"]) for r in data["items"]] == expected
    for namespace in ["mobile", "web"]:
        data = _json(workspace, "--subject", "delegation", "--namespace", namespace, "--strict")
        assert not data["notices"] and not data["consumers"]
        assert len(data["items"]) == int(namespace == "mobile")
    assert not _json(workspace, "--subject", "unrelated", "--all-namespaces", "--strict")["notices"]


@pytest.mark.parametrize("duplicate", [True, False])
def test_duplicate_identity_on_an_adoption(workspace: Path, write: Write, duplicate: bool) -> None:
    write(".devkit/config.toml", _PACKAGES)
    write("docs/" + STEERING, S)
    paths = [f"{_MOBILE}/CAP-APP-a.md", _MOBILE.replace("/app", "/other") + "/CAP-APP-a.md"]
    for path in paths if duplicate else paths[:1]:
        write(path, _doc("CAP-APP-a", "Scope: explicit\nApplies: global/delegation"))
    for seed in [*_REVERSE, ("--owner", "CAP-APP-a")]:
        data = _json(workspace, *seed, "--namespace", "mobile", "--strict", code=int(duplicate))
        if duplicate:
            assert any(all(p in n["message"] for p in paths) for n in data["notices"])
        expected = [] if duplicate and seed[0] == "--owner" else ["global/all" if duplicate else "mobile/explicit"]
        assert [r["applicable_scope"] for r in data["items"]] == expected
        assert [c["owner"] for c in data["consumers"]] == ([] if duplicate else ["CAP-APP-a"])
    assert not _json(workspace, "--subject", "unrelated", "--namespace", "mobile", "--strict")["notices"]
    assert not _json(workspace, "--subject", "delegation", "--namespace", "web", "--strict")["notices"]


@pytest.mark.parametrize("target", ["CAP-APP-old#value", "CAP-APP-old"])
@pytest.mark.parametrize("case", ["collision", "unique", "canonical", "different", "sibling", "transitive"])
def test_reverse_alias_candidates(workspace: Path, write: Write, target: str, case: str) -> None:
    write("docs/" + STEERING, S)
    names = ["CAP-APP-p", "CAP-APP-q"]
    paths = [f"{FEATURE}/app/{name}.md" for name in names]
    for name, path in zip(names, paths, strict=True):
        alias = "" if case == "unique" and name == names[1] else "aliases: [CAP-APP-old]\n"
        body = "Subject: delegation\nScope: explicit\nChoice: #value\nBasis: Observation.\n\n1. **Value**: Observe."
        if case == "different" and name == names[1]:
            body = body.replace("delegation", "different\nOwning area: none")
        write(path, _doc(name, body, alias))
    if case == "canonical":
        write(
            f"{FEATURE}/app/CAP-APP-old.md",
            _doc("CAP-APP-old", S.replace("delegation", "different").replace("delivery", "none")),
        )
    if case == "transitive":
        write(f"{FEATURE}/app/CAP-APP-b.md", _doc("CAP-APP-b", f"Scope: explicit\nApplies: {target}"))
        target = "CAP-APP-b"
    extra = "\nApplies: global/delegation" if case == "sibling" else ""
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", f"Scope: explicit\nApplies: {target}{extra}"))
    ambiguous = case not in {"unique", "canonical"}
    for seed in _REVERSE:
        data = _json(workspace, *seed, "--strict", code=int(ambiguous))
        if ambiguous:
            assert any(all(p in n["message"] for p in paths) for n in data["notices"])
        expected = names[:1] if case == "different" else names
        assert {r["owner"] for r in data["items"]} == {_PARENT, *(name + "#value" for name in expected)}
        credited = ["CAP-APP-a"] if case in {"unique", "sibling"} else []
        assert [c["owner"] for c in data["consumers"]] == credited + expected
    if ambiguous:
        direct = _json(workspace, "--owner", "CAP-APP-a", "--strict", code=1)
        assert any("CAP-APP-old" in n["message"] for n in direct["notices"])
    assert not _json(workspace, "--subject", "unrelated", "--strict")["notices"]


@pytest.mark.parametrize("fragment", ["value", "absent"])
def test_ambiguous_alias_only_traces_visible_candidates(workspace: Path, write: Write, fragment: str) -> None:
    write(".devkit/config.toml", _PACKAGES)
    for package in ("mobile", "web"):
        name = "CAP-APP-" + package
        path = _MOBILE.replace("/mobile/", f"/{package}/") + f"/{name}.md"
        write(path, _doc(name, S, "aliases: [CAP-APP-old]\n"))
    body = "Scope: explicit\nApplies: CAP-APP-old#" + fragment
    write(f"{FEATURE}/app/CAP-APP-a.md", _doc("CAP-APP-a", body))
    for scope, matches in [
        (("--namespace", "mobile"), ["CAP-APP-mobile"]),
        (("--all-namespaces",), ["CAP-APP-mobile", "CAP-APP-web"]),
    ]:
        data = _json(workspace, "--subject", "delegation", *scope, "--strict", code=1)
        assert any("CAP-APP-a.md:4" in n["message"] for n in data["notices"])
        assert [c["owner"] for c in data["consumers"]] == matches
    hidden = _json(workspace, "--subject", "delegation", "--namespace", "global", "--strict")
    assert not hidden["items"] and not hidden["notices"]


@pytest.mark.contract("CAP-DOCS-document-model#followed-invariants", "CAP-DOCS-document-lookup#partial-selection")
@pytest.mark.parametrize(
    ("owner", "links", "expected", "problems"),
    [
        (ADAPTIVE, "[CAP-DIST-essential]", [], ["CAP-DIST-essential"]),
        ("UC-demo", "[INV-right]", [], ["capabilit"]),
        (ADAPTIVE, "[INV-right, 42, false, CAP-DIST-essential]", ["INV-right"], ["[1]", "[2]", "CAP-DIST-essential"]),
        (ADAPTIVE, "INV-right", [], ["list"]),
        (ADAPTIVE, "['INV-right#host', 'global/acting']", [], ["INV-right#host", "global/acting"]),
        (ADAPTIVE, "[INV-old, INV-right]", ["INV-right"], []),
    ],
)
def test_typed_invariant_links(
    workspace: Path, write: Write, owner: str, links: str, expected: list[str], problems: list[str]
) -> None:
    body = "Scope: all\nChoice: #host\nBasis: Local discretion\n\n1. **Host**: Host chooses."
    write(
        "docs/direction/invariants/delivery/INV-right.md",
        _doc("INV-right", "Subject: acting\nOwning area: none\n" + body, "aliases: [INV-old]\nstatus: active\n"),
    )
    write(f"{FEATURE}/delivery/{EXPLICIT}.md", _doc(EXPLICIT, "Subject: other\nOwning area: none\n" + body))
    folder = FEATURE if owner == ADAPTIVE else "docs/behavior/usecases"
    path = f"{folder}/delivery/{owner}.md"
    write(path, _doc(owner, "", f"invariants: {links}\n"))

    shown = CliRunner().invoke(devkit_cli, ["docs", "show", owner, "--format", "json", "-w", str(workspace)])
    assert shown.exit_code == 0, shown.output
    followed = json.loads(shown.stdout)["invariants"]
    assert [row["document"] for row in followed if row["status"] != "unresolved"] == expected
    result = _json(workspace, "--owner", owner, "--strict", code=int(bool(problems)))
    assert [row["owner"] for row in result["items"]] == [f"{name}#host" for name in expected]
    assert len(result["notices"]) == len(problems)
    for issue, reason in zip(result["notices"], problems, strict=True):
        assert issue["code"] == "DOCS_CHOICES_INCOMPLETE" and issue["advisory"]["fix"]
        assert path in issue["message"] and "invariants" in issue["message"] and reason in issue["message"]


def test_explicit_adoption_and_path_only_invariant_survive_a_bad_typed_link(workspace: Path, write: Write) -> None:
    body = "Owning area: none\nScope: all\nChoice: #host\nBasis: Local discretion\n\n1. **Host**: Host chooses."
    write("docs/direction/invariants/delivery/INV-right.md", "Subject: acting\n" + body)
    write(f"{FEATURE}/delivery/{EXPLICIT}.md", _doc(EXPLICIT, "Subject: other\n" + body))
    path = f"{FEATURE}/delivery/{ADAPTIVE}.md"
    for links in ["INV-right", f"INV-right, {EXPLICIT}"]:
        write(path, _doc(ADAPTIVE, f"Scope: all\nApplies: {EXPLICIT}", f"invariants: [{links}]\n"))
        data = _json(workspace, "--owner", ADAPTIVE, "--strict", code=int(EXPLICIT in links))
        assert {item["owner"] for item in data["items"]} == {"INV-right#host", f"{EXPLICIT}#host"}
        assert data["total"] == 2


@pytest.mark.parametrize(
    ("stem", "declared"),
    [("INV-wrong", "CAP-X-other"), ("INV-wrong", "INV-other"), ("INV-1001", None)],
)
@pytest.mark.contract("CAP-DOCS-document-lookup#partial-selection")
def test_typed_links_check_the_document_behind_the_filename(
    workspace: Path, write: Write, stem: str, declared: str | None
) -> None:
    body = "Owning area: none\nScope: all\nChoice: #host\nBasis: Local discretion\n\n1. **Host**: Host chooses."
    folder = "docs/direction/invariants/delivery"
    bad = "Subject: other\n" + body
    write(f"{folder}/{stem}.md", _doc(declared, bad) if declared else bad)
    write(f"{folder}/INV-right.md", "Subject: acting\n" + body)
    write(f"{FEATURE}/delivery/{ADAPTIVE}.md", _doc(ADAPTIVE, "", f"invariants: [{stem}, INV-right]\n"))
    shown = CliRunner().invoke(devkit_cli, ["docs", "show", ADAPTIVE, "--format", "json", "-w", str(workspace)])
    assert shown.exit_code == 0, shown.output
    followed = json.loads(shown.stdout)["invariants"]
    assert [(row["document"], row["status"]) for row in followed] == [(stem, "unresolved"), ("INV-right", "unresolved")]
    data = _json(workspace, "--owner", ADAPTIVE, "--strict", code=1)
    assert [item["owner"] for item in data["items"]] == ["INV-right#host"]
    (issue,) = data["notices"]
    assert issue["code"] == "DOCS_CHOICES_INCOMPLETE" and stem in issue["message"]


@pytest.mark.parametrize("broken", [False, True])
def test_project_goals_leave_scoped_choices_intact(workspace: Path, write: Write, broken: bool) -> None:
    write(".devkit/config.toml", _PACKAGES)
    write("docs/" + STEERING, S)
    write("docs/packages/mobile/" + STEERING, P)
    area = "direction/steering/delivery/local.md"
    write("docs/" + area, S.replace("delegation", "local"))
    child = P.replace("delegation", "local")
    write("docs/packages/mobile/" + area, child.replace("#value", "#missing") if broken else child)
    write(
        f"{_MOBILE}/CAP-APP-a.md",
        _doc("CAP-APP-a", "Scope: explicit\nApplies: global/delegation\nApplies: global/local"),
    )
    queries = [
        ("--owner", "global/steering/delegation"),
        ("--area", "delivery"),
        ("--subject", "delegation"),
        ("--subject", "local"),
    ]
    before = [_json(workspace, *q, "--namespace", "mobile", "--text") for q in queries]
    assert before[1]["items"]
    expected = {
        "docs/" + STEERING,
        "docs/packages/mobile/" + STEERING,
        "docs/" + area,
        "docs/packages/mobile/" + area,
    }
    if broken:
        expected.remove("docs/packages/mobile/" + area)
        assert any("#missing" in notice["message"] for notice in before[-1]["notices"])
    else:
        assert all(not query["notices"] for query in before)
    assert {row["path"] for query in before[2:] for row in query["items"]} == expected
    write("docs/direction/steering/access.md", "Keep checkout usable with a keyboard.")
    assert [_json(workspace, *q, "--namespace", "mobile", "--text") for q in queries] == before


_CART = "CAP-SHOP-cart"
_SHOP = "docs/packages/shop"
_SOURCE = "packages/shop/src/cart/total.py"
_TEST = "packages/shop/tests/cart/total.py"
_MODE = ("--mode", "adaptive")
_FILES = ("--path", _SOURCE, "--path", _TEST, "--path", _SOURCE)
_OWNER = ("--owner", _CART, "--namespace", "shop")


@pytest.mark.parametrize(
    "args",
    [
        ("--path", _SOURCE),
        _MODE,
        ("--mode", "all", "--owner", _CART),
        ("--mode", "two words", "--all-namespaces"),
        (*_MODE, "--mode", "explicit", "--all-namespaces"),
        (*_MODE, *_FILES, "--area", "sales"),
        (*_MODE, *_FILES, "--subject", "cart"),
        (*_MODE, *_FILES, "--owner", "INV-sales"),
        (*_MODE, *_FILES, "--owner", "INV-sales", "--owner", _CART),
        (*_MODE, *_FILES, "--owner", _CART, "--owner", "CAP-SHOP-other"),
        (*_MODE, *_FILES, "--owner", "ADR-cart"),
        (*_MODE, *_FILES, "--owner", "shop/intent/cart"),
        *((*_MODE, "--path", path) for path in ("", "/src/x", "a//b", "../cart", "src/*", "a?b", "a\\b")),
    ],
)
def test_invalid_explanation_before_snapshot(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, args: tuple[str, ...]
) -> None:
    def unexpected(root: Path) -> None:
        pytest.fail(f"read documents under {root} for invalid arguments")

    monkeypatch.setattr("devkit_docs.features.documents.usecases.choices.snapshot", unexpected)
    assert _json(workspace, *args, code=2)["error"]["code"] == "ARGUMENT_INVALID"


def _checkout_intent(
    write: Write, name: str, priority: str, *patterns: str, root: str = _SHOP, mode: str = "all"
) -> Path:
    paths = f"paths: {json.dumps(patterns)}\n" if patterns else ""
    write(
        f"{root}/direction/decisions/2026-12/20261226-{name}.md",
        _doc(f"ADR-{name}", f"## 4. Decision Outcome\n{priority}", "status: accepted\n"),
    )
    return write(
        f"{root}/direction/intents/sales/{name}.md",
        f"---\ntitle: {name}\nsummary: Customer checkout\n{paths}---\n"
        f"Subject: {name}\nOwning area: none\nScope: {mode}\nChoice: #priority\nBasis: ADR-{name}\n\n"
        f"## Situation\nCustomer checkout, excluding staff exports.\n\n## Priority\n{priority}\n\n"
        "## Left open\nWording\n\n## Ask first\nExceptions\n\n## Examples\nCustomer payment\n",
    )


def _checkout(write: Write) -> Path:
    write(
        ".devkit/config.toml",
        '[[tool.docs.namespaces]]\nname="shop"\npath="packages/shop"\n'
        '[[tool.docs.namespaces]]\nname="books"\npath="packages/books"\n',
    )
    write(
        f"{_SHOP}/behavior/capabilities/sales/{_CART}.md",
        _doc(_CART, "Scope: adaptive\nApplies: shop/intent/cart", f"entrypoints: [{_SOURCE}]\n"),
    )
    _checkout_intent(write, "base", "Keep checkout keyboard accessible.", "**", root="docs")
    _checkout_intent(write, "shop", "Show the total before payment.", "packages/shop/**")
    _checkout_intent(write, "control", "Verify the price.", "**", mode="explicit")
    return _checkout_intent(
        write,
        "cart",
        "Place the total above the payment button.",
        "packages/shop/src/cart/**",
        "packages/shop/tests/cart/**",
        mode="adaptive",
    )


def test_checkout_explains_the_union_and_replays_the_page(workspace: Path, write: Write) -> None:
    _checkout(write)
    legacy = _json(workspace, *_OWNER)
    assert _json(workspace, "--owner", "INV-sales", *_OWNER) == legacy
    (adopted,) = legacy["items"]
    assert adopted["owner"] == "shop/intent/cart#priority"
    assert "reasons" not in adopted and "purposes" not in legacy
    args = (*_OWNER, *_MODE, *_FILES)
    result = _json(workspace, *args)
    assert result["total"] == 3 and not result["notices"] and not result["purposes"]
    assert result["consumers"] == legacy["consumers"]
    assert [row["subject"] for row in result["items"]] == ["base", "cart", "shop"]
    for row in result["items"]:
        assert row["applicable_scope"] == "shop/adaptive" and "text" not in row
        reasons = row["reasons"]
        if row["subject"] == "cart":
            adoption, *reasons = reasons
            assert adoption["kind"] == "adoption" and _CART in adoption["route"]
            assert adoption["line"] == 6
        assert [reason["file"] for reason in reasons] == [_SOURCE, _TEST]
        assert [reason["index"] for reason in reasons] == ([0, 1] if row["subject"] == "cart" else [0, 0])
        for reason in reasons:
            assert reason["kind"] == "path" and reason["path"] == row["path"]
            assert reason["pattern"] and reason["basis"] == row["basis"] and "ADR-" in reason["basis"]
    text = _run(workspace, *args, "--limit", "2")
    assert text.exit_code == 0 and not text.stderr
    assert "Place the total" not in text.stdout and "reasons=" not in text.stdout
    assert [line for line in text.stdout.splitlines() if line.startswith("[MATCH:")] == [
        fields_line("MATCH", row=position, **reason)
        for position, row in enumerate(result["items"][:2], 1)
        for reason in row["reasons"]
    ]
    command = shlex.split(text.stdout.splitlines()[-1].removeprefix("[NEXT_CMD: ").removesuffix("]"))
    assert command.count("--path") == 3 and "--mode" in command and "--owner" in command and "--namespace" in command
    replay = CliRunner().invoke(devkit_cli, [*command[command.index("docs") :], "--format", "json"])
    assert json.loads(replay.stdout)["items"] == result["items"][2:]
    assert {r["subject"] for r in _json(workspace, "--mode", "explicit", *_FILES)["items"]} == {
        "base",
        "shop",
        "control",
    }
    assert {r["subject"] for r in _json(workspace, *_MODE, "--path", _SOURCE.replace("cart", "stock"))["items"]} == {
        "base",
        "shop",
    }
    listed = ["docs", "list", "-w", str(workspace), "--format", "json", "--file"]
    literal = CliRunner().invoke(devkit_cli, [*listed, _SOURCE])
    assert [doc["id"] for doc in json.loads(literal.stdout)["documents"]] == [_CART]
    glob = CliRunner().invoke(devkit_cli, [*listed, "packages/shop/src/cart/**"])
    assert glob.exit_code == 2 and json.loads(glob.stdout)["error"]["code"] == "DOCS_ENTRYPOINTS_PATH_INVALID"


def test_no_file_discovery_includes_only_the_requested_mode(workspace: Path, write: Write) -> None:
    _checkout(write)
    _checkout_intent(write, "checkout", "Read the total aloud.")
    _checkout_intent(write, "receipt", "Offer a receipt.")
    write(
        f"{_SHOP}/behavior/capabilities/sales/{_CART}.md",
        _doc(_CART, "Scope: all\nApplies: shop/intent/receipt"),
    )
    for args, subjects in (
        (_OWNER, {"receipt"}),
        (("--subject", "checkout", "--namespace", "shop"), {"checkout"}),
        (("--namespace", "shop"), {"cart", "checkout", "receipt", "shop"}),
    ):
        old = _json(workspace, *args)
        explained = _json(workspace, *args, *_MODE, "--text")
        assert not old["notices"] and not explained["notices"]
        assert "purposes" not in old and explained["purposes"] == []
        assert all("reasons" not in item and "text" not in item for item in old["items"])
        legacy_subjects = subjects | {"control"} if args == ("--namespace", "shop") else subjects
        assert {row["subject"] for row in old["items"]} == legacy_subjects
        assert {row["subject"] for row in explained["items"]} == subjects
        assert all(row["applicable_scope"] == "shop/adaptive" for row in explained["items"])
        if args == _OWNER:
            assert explained["items"][0]["reasons"][0]["kind"] == "adoption"
        if "checkout" in subjects:
            choice = next(row for row in explained["items"] if row["subject"] == "checkout")
            assert choice["text"] == "Read the total aloud." and choice["reasons"][0]["kind"] == "selector"
            assert all(item["subject"] != "checkout" for item in explained["consumers"])


def test_steering_explanations_keep_shared_area_and_package_values(workspace: Path, write: Write) -> None:
    _trial(write, 0)
    write("docs/direction/steering/delivery/local.md", S.replace("delegation", "local"))
    write("docs/reference/background/other.md", S.replace("delegation", "background"))
    data = _json(workspace, "--area", "delivery", "--namespace", "mobile", "--mode", "explicit", "--text")
    assert not data["notices"]
    assert {row["owner"] for row in data["items"] if "/steering/" in row["owner"]} == {
        "global/steering/delegation#value",
        "global/steering/local#value",
        "mobile/steering/delegation#review",
    }
    assert all(row["reasons"] and row["subject"] != "background" for row in data["items"])


def test_explanation_warnings_survive_partial_reads_and_empty_pages(workspace: Path, write: Write) -> None:
    _checkout(write)
    broken = "docs/direction/intents/sales/invalid.md"
    unreadable = f"{_SHOP}/direction/intents/sales/corrupt.md"
    anchor = "specs/2026-12/20261226-cart/spec.md"
    write(broken, "---\npaths: [\n---\n")
    write(unreadable, "").write_bytes(b"\xff")
    write(anchor, "").write_bytes(b"\xff")
    write("docs/packages/books/direction/intents/sales/hidden.md", "").write_bytes(b"\xff")
    write("specs/2026-12/20261226-other/spec.md", "").write_bytes(b"\xff")
    invalid = _checkout_intent(write, "lost", "Unavailable", "**")
    invalid.write_text(invalid.read_text().replace("Basis: ADR-lost", "Basis:"))
    args = (*_OWNER, *_MODE, *_FILES, "--path", anchor.replace("spec.md", "notes.txt"))
    result = _json(workspace, *args)
    assert {row["subject"] for row in result["items"]} == {"base", "cart", "shop"}
    notices = result["notices"]
    assert len(notices) == 4
    assert all(item["code"] == "DOCS_CHOICES_INCOMPLETE" and item["advisory"]["fix"] for item in notices)
    for path in (broken, unreadable, anchor, "lost.md"):
        assert any(path in item["message"] for item in notices)
    empty = _json(workspace, *args, "--offset", "99", "--strict", code=1)
    assert not empty["items"] and not empty["purposes"] and empty["notices"] == notices


def test_purpose_ancestry_tracks_page_and_current_sources(workspace: Path, write: Write) -> None:
    cart = _checkout(write)
    args = (*_OWNER, *_MODE, *_FILES, "--limit", "1", "--text")
    before = _json(workspace, *args, "--offset", "1")
    (original,) = before["items"]
    assert original["owner"] == "shop/intent/cart#priority" and not before["purposes"]
    graph = {
        "cart": ("access", "price"),
        "access": ("common",),
        "price": ("common",),
        "common": ("d",),
        "d": ("e",),
        "e": ("f",),
        "f": (),
    }
    for name, targets in graph.items():
        record = cart if name == "cart" else _checkout_intent(write, name, f"Goal {name}", mode="explicit")
        links = "".join(f"Advances: shop/intent/{target}\n" for target in targets)
        if links:
            record.write_text(record.read_text().replace("## Priority", f"## Purpose\n{links}\n## Priority"))
    full = _json(workspace, *args, "--offset", "1")
    assert not full["notices"] and full["consumers"] == before["consumers"]
    assert not _json(workspace, *args)["purposes"] and not _json(workspace, *args, "--offset", "2")["purposes"]
    assert [(edge["child"], edge["parent"]) for edge in full["purposes"]] == sorted(
        (f"shop/intent/{child}", f"shop/intent/{parent}") for child, targets in graph.items() for parent in targets
    )
    for edge in full["purposes"]:
        assert (workspace / edge["path"]).read_text().splitlines()[edge["line"] - 1] == f"Advances: {edge['parent']}"
        assert (workspace / edge["parent_path"]).is_file() and edge["status"] == "active"
    text = _run(workspace, *args, "--offset", "1")
    assert [line for line in text.stdout.splitlines() if line.startswith("[PURPOSE:")] == [
        fields_line("PURPOSE", **edge) for edge in full["purposes"]
    ]
    (shifted,) = full["items"]
    assert shifted["start_line"] == original["start_line"] + 4
    stable = ("owner", "subject", "text", "source_scope", "applicable_scope", "status")
    assert all(shifted[key] == original[key] for key in stable)
    moved = cart.parent.parent / "checkout" / cart.name
    moved.parent.mkdir()
    cart.rename(moved)
    moved.write_text(moved.read_text() + "\nSee shop/intent/other.\n")
    refreshed = _json(workspace, *args, "--offset", "1")
    (current,) = refreshed["items"]
    assert all(current[key] == original[key] for key in stable)
    assert current["path"] == moved.relative_to(workspace).as_posix()
    assert len(refreshed["purposes"]) == 7 and refreshed["consumers"] == before["consumers"]
    assert all(edge["path"] == current["path"] for edge in refreshed["purposes"] if edge["child"] == "shop/intent/cart")
    moved.write_text(
        moved.read_text()
        .replace(original["text"], "New wording.")
        .replace("Advances: shop/intent/price", "Advances: shop/intent/missing")
    )
    broken = _json(workspace, *args, "--offset", "1")
    assert broken["items"][0]["text"] == "New wording." and len(broken["purposes"]) == 5
    (notice,) = broken["notices"]
    assert notice["code"] == "DOCS_CHOICES_INCOMPLETE" and "shop/intent/missing" in notice["message"]
    empty = _json(workspace, *args, "--offset", "99", "--strict", code=1)
    assert not empty["purposes"] and empty["notices"] == broken["notices"]


def test_batch_preserves_complete_choice_blocks_and_reads_once(workspace: Path, write: Write) -> None:
    from unittest.mock import patch

    from devkit_docs.features.documents.usecases import choices

    cart = _checkout(write)
    cart.write_text(cart.read_text() + "\n## Purpose\nAdvances: shop/intent/shop\n")
    selection = {
        "mode": "adaptive",
        "paths": [_SOURCE, _TEST, _SOURCE],
        "owner": _CART,
        "namespace": "shop",
        "text": True,
    }
    flags = (*_MODE, *_FILES, *_OWNER, "--text")
    pairs = [
        (selection, flags),
        ({"paths": [_SOURCE], "mode": "explicit"}, ("--path", _SOURCE, "--mode", "explicit")),
        ({**selection, "limit": 1, "offset": 1}, (*flags, "--limit", "1", "--offset", "1")),
        ({"area": "sales", "namespace": "global"}, ("--area", "sales", "--namespace", "global")),
        (
            {"subject": "cart", "all_namespaces": True, "offset": 99},
            ("--subject", "cart", "--all-namespaces", "--offset", "99"),
        ),
        (selection, flags),
    ]
    raw = json.dumps([row for row, _ in pairs])
    with patch.object(choices, "snapshot", wraps=choices.snapshot) as capture:
        batch = _json(workspace, "--batch", raw)
        capture.assert_called_once()
    assert not batch["notices"] and not batch["errors"]
    assert batch["results"][0]["data"]["purposes"]
    text = ""
    for position, (_, args) in enumerate(pairs, 1):
        expected = _json(workspace, *args)
        assert not expected.pop("notices")
        assert batch["results"][position - 1] == {"position": position, "exit_code": 0, "data": expected}
        text += f"[REQUEST: position={position}]\n" + _run(workspace, *args).stdout
    actual = _run(workspace, "--batch", raw)
    assert actual.exit_code == 0 and not actual.stderr and actual.stdout == text
    assert "[MATCH:" in text and "[NEXT_CMD:" in text
    cart.write_text(cart.read_text().replace("Place the total", 'Show "@1" and the amount'))
    updated = _json(workspace, "--batch", raw)["results"][0]["data"]
    assert updated != batch["results"][0]["data"]
    assert updated["items"] == _json(workspace, *flags)["items"]


@pytest.mark.contract("CAP-DOCS-document-lookup#partial-selection")
def test_batch_scans_visible_sources_once_and_resolves_invariants_per_selection(workspace: Path, write: Write) -> None:
    from unittest.mock import patch

    from devkit_docs.features.documents.usecases import choices

    write(".devkit/config.toml", _PACKAGES)
    feature = f"{FEATURE}/delivery/{ADAPTIVE}.md"
    write(feature, _doc(ADAPTIVE, "", "invariants: [INV-right, INV-mobile]\n"))
    folder = "direction/invariants/delivery"
    body = "Subject: acting\nOwning area: none\nScope: all\nChoice: #host\nBasis: Local\n\n1. **Host**: Host chooses."
    write(f"docs/{folder}/INV-right.md", body)
    write(f"docs/packages/mobile/{folder}/INV-mobile.md", body)
    write(f"docs/packages/web/{folder}/INV-web.md", body)
    scopes = ["global", "mobile", "global", "mobile"]
    raw = json.dumps([{"owner": ADAPTIVE, "namespace": scope, "mode": "adaptive"} for scope in scopes])
    with patch.object(choices, "source", wraps=choices.source) as scan:
        batch = _json(workspace, "--batch", raw, "--strict", code=1)
    assert sorted(call.args[0] for call in scan.call_args_list) == sorted(
        [feature, f"docs/{folder}/INV-right.md", f"docs/packages/mobile/{folder}/INV-mobile.md"]
    )
    assert not batch["errors"]
    for position, scope in enumerate(scopes, 1):
        alone = _json(workspace, "--owner", ADAPTIVE, "--namespace", scope, *_MODE, "--strict", code=1)
        (notice,) = alone.pop("notices")
        assert [row["owner"] for row in alone["items"]] == ["INV-right#host"]
        assert batch["results"][position - 1] == {"position": position, "exit_code": 1, "data": alone}
        assert {"positions": [i for i, name in enumerate(scopes, 1) if name == scope], **notice} in batch["notices"]
    assert len(batch["notices"]) == 2


def test_choice_batch_applies_scan_visibility_before_grouping(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    import os

    _trial(write, 0)
    blocked = workspace / "docs/packages/web"
    scan = os.scandir

    def faulty(path: str | Path) -> Any:
        if Path(path) == blocked:
            raise PermissionError(13, "Permission denied")
        return scan(path)

    monkeypatch.setattr(os, "scandir", faulty)
    raw = json.dumps(
        [
            {"namespace": "web", "subject": "delegation"},
            {"owner": "CAP-DLV-old", "namespace": "mobile"},
            {"all_namespaces": True},
            {"namespace": "missing"},
        ]
    )
    result = _json(workspace, "--batch", raw, "--strict", code=2)
    assert [item["exit_code"] for item in result["results"]] == [1, 0, 1, 2]
    assert result["results"][3]["data"] is None
    assert result["errors"][0]["positions"] == [4]
    assert result["errors"][0]["code"] == "ARGUMENT_INVALID"
    assert (
        result["results"][1]["data"]["items"] == _json(workspace, "--owner", ADAPTIVE, "--namespace", "mobile")["items"]
    )
    assert result["results"][0]["data"]["items"]
    (warning,) = result["notices"]
    assert warning.pop("positions") == [1, 3]
    assert [warning] == _json(workspace, "--namespace", "web", "--subject", "delegation")["notices"]
    assert warning["advisory"]["fix"]
    text = _run(workspace, "--batch", raw, "--strict", "-q")
    assert text.exit_code == 2 and text.stderr.count("[WARN]") == 1
    assert text.stderr.index("requests=1,3") < text.stderr.index("requests=4")


@pytest.mark.parametrize(
    "invalid",
    [
        {"mode": "all", "subject": "x"},
        {"paths": ["src/x"]},
        {"paths": [".."], "mode": "sdd"},
        {"namespace": "global", "all_namespaces": True},
        {"area": "a", "owner": ADAPTIVE},
        {"offset": -1, "area": "a"},
    ],
)
def test_bad_last_choice_never_reads(workspace: Path, invalid: dict[str, Any]) -> None:
    from unittest.mock import patch

    raw = json.dumps([{"owner": ADAPTIVE}, invalid])
    with patch("devkit_docs.features.documents.usecases.choices.snapshot") as capture:
        error = _json(workspace, "--batch", raw, code=2)["error"]
        assert error["code"] == "ARGUMENT_INVALID" and "position=2" in error["message"]
        for extra in (("--offset", "0"), ("--limit", "20"), ("--batch", raw), ("--text",)):
            assert _json(workspace, "--batch", '[{"area":"a"}]', *extra, code=2)["error"]["code"] == "ARGUMENT_INVALID"
        capture.assert_not_called()
