"""The deployed ADR checker, evaluated through the real rule engine and snapshot cache."""

from pathlib import Path

import pytest
from devkit_agt.features.rules import Violation, match_path
from devkit_agt.features.rules.services.testing import check, evaluate, load_rule, opened_files

RULE = load_rule(__file__)
OLD = "docs/direction/decisions/old.md"
NEW = "docs/direction/decisions/new.md"


def _found(violations: list[Violation]) -> list[tuple[str, int, str]]:
    """``(file, line, message)`` of every violation, in reported order."""
    return [(v.file, v.line, v.message) for v in violations]


def _doc(name: str, header: str = "", body: str = "", status: str = "accepted") -> str:
    return f"---\nid: {name}\nstatus: {status}\n{header}---\n# {name}\n\n{body}"


def test_valid_whole_and_partial_replacements(tmp_path: Path) -> None:
    files = {
        OLD: _doc("ADR-old", "superseded_by: ADR-new\n", status="superseded"),
        NEW: _doc("ADR-new", "supersedes: [ADR-old, ADR-partial]\n", "Supersedes in part `ADR-partial`: retries.\n"),
        "docs/direction/decisions/partial.md": _doc("ADR-partial", body="Superseded in part by `ADR-new`: retries.\n"),
    }
    assert check(RULE, tmp_path, files) == []


def test_a_comment_after_a_partial_statement_is_not_its_text(tmp_path: Path) -> None:
    files = {
        NEW: _doc(
            "ADR-new", "supersedes: ADR-partial\n", "Supersedes in part `ADR-partial`: retries.\n<!-- note -->\n"
        ),
        "docs/direction/decisions/partial.md": _doc("ADR-partial", body="Superseded in part by `ADR-new`: retries.\n"),
    }
    assert check(RULE, tmp_path, files) == []


@pytest.mark.parametrize(
    "header,status,expected",
    [
        (
            "superseded_by: ADR-new\n",
            "accepted",
            [
                (4, "superseded_by is valid only with status superseded"),
                (4, "superseded_by target ADR-new does not list ADR-old in supersedes"),
            ],
        ),
        ("", "superseded", [(1, "superseded_by must name one ADR when status is superseded")]),
        (
            "superseded_by: [ADR-new]\n",
            "superseded",
            [(4, "superseded_by must name one ADR when status is superseded")],
        ),
        (
            "superseded_by: ADR-missing\n",
            "superseded",
            [(4, "superseded_by target ADR-missing must resolve to one ADR")],
        ),
        ("superseded_by: null\n", "superseded", [(4, "superseded_by must name one ADR when status is superseded")]),
    ],
)
@pytest.mark.contract("CAP-GOV-spec-rules#whole-replacement")
def test_invalid_whole_replacements_report_source(
    tmp_path: Path, header: str, status: str, expected: list[tuple[int, str]]
) -> None:
    found = check(RULE, tmp_path, {OLD: _doc("ADR-old", header, status=status), NEW: _doc("ADR-new")})
    assert _found(found) == [(OLD, line, message) for line, message in expected]
    assert all(v.rule_id == RULE.id and not v.fixable for v in found)
    assert all(v.remediation and v.line >= 1 for v in found)


@pytest.mark.contract("CAP-GOV-spec-rules#reciprocity")
def test_whole_successor_requires_reciprocal_supersedes(tmp_path: Path) -> None:
    found = check(
        RULE,
        tmp_path,
        {
            OLD: _doc("ADR-old", "superseded_by: ADR-new\n", status="superseded"),
            NEW: _doc("ADR-new"),
        },
    )
    assert [(v.file, v.line) for v in found] == [(OLD, 4)]


_SHAPE = "supersedes must be one ADR ID or a list of ADR IDs"


@pytest.mark.parametrize(
    "value,messages",
    [
        ("ADR-missing", ["supersedes target 'ADR-missing' must resolve to one ADR"]),
        ("CAP-A-x", ["supersedes target 'CAP-A-x' must resolve to one ADR"]),
        ("[ADR-old, 3]", [_SHAPE, "supersedes target 'ADR-old' must resolve to one ADR"]),
        ("{x: ADR-old}", [_SHAPE]),
        ("null", [_SHAPE]),
    ],
)
@pytest.mark.contract("CAP-GOV-spec-rules#replacement-targets")
def test_invalid_supersedes_metadata(tmp_path: Path, value: str, messages: list[str]) -> None:
    files = {NEW: _doc("ADR-new", f"supersedes: {value}\n"), "docs/cap.md": _doc("CAP-A-x")}
    assert _found(check(RULE, tmp_path, files)) == [(NEW, 4, message) for message in messages]


@pytest.mark.contract("CAP-GOV-spec-rules#reciprocity", "CAP-GOV-spec-rules#replacement-targets")
def test_missing_partial_counterparts_are_reported_on_both_sides(tmp_path: Path) -> None:
    files = {OLD: _doc("ADR-old"), NEW: _doc("ADR-new", "supersedes: ADR-old\n")}
    assert [v.file for v in check(RULE, tmp_path, files)] == [NEW, NEW]
    files[OLD] = _doc("ADR-old", body="Superseded in part by `ADR-new`: retries.\n")
    files[NEW] = _doc("ADR-new")
    assert [v.file for v in check(RULE, tmp_path, files)] == [OLD]


@pytest.mark.contract("CAP-GOV-spec-rules#partial-history")
def test_partial_pointer_must_resolve_and_target_stays_accepted(tmp_path: Path) -> None:
    files = {OLD: _doc("ADR-old", body="Superseded in part by `ADR-missing`: retries.\n", status="deprecated")}
    assert _found(check(RULE, tmp_path, files)) == [
        (OLD, 7, "an ADR with a partial replacement pointer must be accepted or wholly superseded"),
        (OLD, 7, "partial superseder ADR-missing must resolve to one ADR"),
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#canonical-identity")
def test_aliases_on_both_sides_resolve_canonically(tmp_path: Path) -> None:
    files = {
        OLD: _doc("ADR-old", "aliases: [ADR-old-alias]\n", "Superseded in part by `ADR-new-alias`: retries.\n"),
        NEW: _doc(
            "ADR-new",
            "aliases: [ADR-new-alias]\nsupersedes: ADR-old-alias\n",
            "Supersedes in part `ADR-old-alias`: retries.\n",
        ),
    }
    assert check(RULE, tmp_path, files) == []
    files[OLD] = _doc("ADR-old", "aliases: [ADR-old-alias]\nsuperseded_by: ADR-new-alias\n", status="superseded")
    assert check(RULE, tmp_path, files) == []


@pytest.mark.contract("CAP-GOV-spec-rules#canonical-identity")
def test_ambiguous_aliases_are_not_guessed(tmp_path: Path) -> None:
    files = {
        OLD: _doc("ADR-old", "aliases: [ADR-retired]\n"),
        "docs/direction/decisions/other.md": _doc("ADR-other", "aliases: [ADR-retired]\n"),
        NEW: _doc("ADR-new", "supersedes: ADR-retired\n"),
    }
    assert [v.file for v in check(RULE, tmp_path, files)] == [NEW]


@pytest.mark.contract("CAP-GOV-spec-rules#evaluation-boundaries", "CAP-GOV-spec-rules#partial-history")
def test_masked_examples_and_padrs_are_outside_scope(tmp_path: Path) -> None:
    pointer = "Superseded in part by `ADR-missing`: retries."
    body = f"```markdown\n{pointer}\n```\n\n    {pointer}\n\n<!-- {pointer} -->\n\n~~{pointer}~~\n"
    files = {
        OLD: _doc("ADR-old", body=body),
        "docs/work/proposals/p/decision.md": _doc("PADR-draft", "supersedes: ADR-missing\n"),
    }
    assert check(RULE, tmp_path, files) == []


@pytest.mark.contract("CAP-GOV-spec-rules#evaluation-boundaries")
def test_targeting_exclusions_and_fix_immutability(tmp_path: Path) -> None:
    files = {OLD: _doc("ADR-old", status="superseded"), NEW: _doc("ADR-new", "supersedes: ADR-missing\n")}
    found = check(RULE, tmp_path, files, targets=[OLD], fix=True)
    assert [v.file for v in found] == [OLD]
    assert (tmp_path / OLD).read_text() == files[OLD]
    assert [v.file for v in check(RULE, tmp_path, exclude=[OLD])] == [NEW]
    assert [v.file for v in check(RULE, tmp_path, targets=[OLD], fix=True)] == [OLD]


def test_declared_inputs_cover_snapshot_reads(tmp_path: Path) -> None:
    files = {
        OLD: _doc("ADR-old"),
        NEW: _doc("ADR-new", "supersedes: ADR-old\n"),
        "specs/x/spec.md": _doc("SPEC-x"),
        "src/a.py": "x = 1\n",
    }
    check(RULE, tmp_path, files)
    assert evaluate(RULE, tmp_path, targets=["src/a.py"]).skipped == [RULE.id]
    for target in [OLD, "specs/x/spec.md"]:
        # Either declared input activates this cross-document checker.
        assert RULE.id not in evaluate(RULE, tmp_path, targets=[target]).skipped
    with opened_files(tmp_path) as opened:
        check(RULE, tmp_path)
    assert all(any(match_path(pattern, name) for pattern in (getattr(RULE, "inputs", None) or ())) for name in opened)


@pytest.mark.contract("CAP-GOV-spec-rules#partial-history")
def test_historical_partial_pointer_survives_later_whole_replacement(tmp_path: Path) -> None:
    files = {
        OLD: _doc(
            "ADR-old", "superseded_by: ADR-final\n", "Superseded in part by `ADR-new`: retries.\n", status="superseded"
        ),
        NEW: _doc("ADR-new", "supersedes: ADR-old\n"),
        "docs/direction/decisions/final.md": _doc("ADR-final", "supersedes: ADR-old\n"),
    }
    assert check(RULE, tmp_path, files) == []
    files[NEW] = _doc("ADR-new")
    assert [v.file for v in check(RULE, tmp_path, files)] == [OLD]


@pytest.mark.contract("CAP-GOV-spec-rules#evaluation-boundaries", "CAP-GOV-spec-rules#materials")
def test_root_and_nested_materials_are_free_form(tmp_path: Path) -> None:
    files = {
        "docs/reference/materials/example.md": _doc("ADR-example", status="superseded"),
        "specs/x/materials/example.md": _doc("ADR-nested", "supersedes: ADR-missing\n"),
    }
    assert check(RULE, tmp_path, files) == []


@pytest.mark.parametrize("kind", ["ADR", "PADR"])
@pytest.mark.contract("CAP-GOV-spec-rules#statement-presence")
def test_missing_statement_and_padr_pointer_exemption(tmp_path: Path, kind: str) -> None:
    path = NEW if kind == "ADR" else "docs/work/proposals/p/decisions/PADR-new.md"
    name = f"{kind}-new"
    files = {
        OLD: _doc("ADR-old", body=f"Superseded in part by `{name}`: retries.\n"),
        path: _doc(name, "supersedes: ADR-old\n"),
    }
    found = check(RULE, tmp_path, files, targets=[path])
    assert len(found) == 1 and "needs a partial statement" in found[0].message and found[0].line == 4
    files[path] = _doc(name, "supersedes: ADR-old\n", "Supersedes in part `ADR-old`: retries.\n")
    assert check(RULE, tmp_path, files, targets=[path]) == []


@pytest.mark.parametrize(
    "body,fragment",
    [
        ("Supersedes in part `ADR-other`: retries.\n", "stray"),
        ("Supersedes in part `ADR-old`:\n", "empty"),
        ("Supersedes in part `ADR-old`: retries.\n\nSupersedes in part `ADR-old`: retries.\n", "duplicated"),
    ],
)
@pytest.mark.contract("CAP-GOV-spec-rules#statement-shape")
def test_statement_shape_errors(tmp_path: Path, body: str, fragment: str) -> None:
    files = {
        OLD: _doc("ADR-old", body="Superseded in part by `ADR-new`: retries.\n"),
        NEW: _doc("ADR-new", "supersedes: ADR-old\n", body),
    }
    found = check(RULE, tmp_path, files)
    assert sum(fragment in v.message for v in found) == 1
    assert all(not v.fixable for v in found)


@pytest.mark.parametrize("targets", [[OLD], [NEW], [OLD, NEW]])
@pytest.mark.contract("CAP-GOV-spec-rules#pointer-text")
def test_pointer_text_targeting_and_source_comparison(tmp_path: Path, targets: list[str]) -> None:
    files = {
        OLD: _doc("ADR-old", body="Superseded in part by `ADR-new`: the `old` mode.\n"),
        NEW: _doc("ADR-new", "supersedes: ADR-old\n", "Supersedes in part `ADR-old`: the `new` mode.\n"),
    }
    found = check(RULE, tmp_path, files, targets=targets)
    assert len(found) == 1 and "repeat the statement" in found[0].message
    assert found[0].file == (OLD if OLD in targets else NEW)
    files[OLD] = _doc(
        "ADR-old",
        body="Superseded in part by `ADR-new`: the\n `new` mode.\n\nSuperseded in part by `ADR-new`: other.\n",
    )
    assert check(RULE, tmp_path, files, targets=targets) == []


@pytest.mark.contract("CAP-GOV-spec-rules#statement-presence")
def test_frontmatter_statement_does_not_satisfy_padr_body(tmp_path: Path) -> None:
    path = "docs/work/proposals/p/decisions/PADR-new.md"
    files = {
        OLD: _doc("ADR-old"),
        path: _doc("PADR-new", "supersedes: ADR-old\nsummary: |\n  Supersedes in part `ADR-old`: retries.\n"),
    }
    found = check(RULE, tmp_path, files, targets=[path])
    assert len(found) == 1 and "needs a partial statement" in found[0].message
