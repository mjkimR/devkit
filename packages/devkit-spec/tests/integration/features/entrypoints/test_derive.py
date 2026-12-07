from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from devkit_docs.base.errors import EntrypointsPathError
from devkit_docs.features.governance.services.entrypoint_paths import entrypoint_bearing
from devkit_docs.utils.paths import covers, normalize, overlaps
from spec_support.entrypoints import BUNDLE, CAP, documents, fixture
from spec_support.types import Write

from devkit_spec.base.errors import EntrypointsInputInvalidError, EntrypointsInputMissingError
from devkit_spec.features.entrypoints import (
    Target,
    adopt_nested_selectors,
    aggregate,
    classify_boundary,
    derive,
    exclude,
    feedback_file,
    fold_by_directory_selectors,
    load_bundle,
    parse_boundaries,
    select,
    unmatched_selectors,
)
from devkit_spec.features.entrypoints.models.derive import Pair, State


def _find(pairs: list[Pair], doc: str, code: str) -> Pair | None:
    return next((pair for pair in pairs if pair.doc == doc and pair.code == code), None)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("src/", "src"), ("./src/main.go", "src/main.go"), (".", "."), ("a//b/./c", "a/b/c"), ("src dir/", "src dir")],
)
def test_normalize(value: str, expected: str) -> None:
    assert normalize(value) == expected


@pytest.mark.parametrize("value", ["", "  ", "/src", "../src", "a/../b", "src/*", "a?b", "[x]", "C:x", "a\\b", "a\nb"])
def test_normalize_rejects(value: str) -> None:
    with pytest.raises(EntrypointsPathError) as raised:
        normalize(value)
    assert raised.value.code == "DOCS_ENTRYPOINTS_PATH_INVALID"


def test_covers_and_overlaps_compare_whole_segments() -> None:
    assert covers("src", "src/a.py") and covers(".", "x") and covers("src", "src")
    assert not covers("src/a", "src/ab")
    assert overlaps("src/", "src/a/b.py") and overlaps("src/a/b.py", "./src") and not overlaps("src/*", "src")


@pytest.mark.contract("CAP-TRACE-code-entrypoints#entrypoint-bearing-paths")
def test_entrypoint_bearing() -> None:
    assert entrypoint_bearing("docs/capabilities/x/CAP-X-a.md")
    assert entrypoint_bearing("docs/usecases/x/UC-a.md")
    assert entrypoint_bearing("docs/packages/api/capabilities/core/CAP-CORE-a.md")
    assert not entrypoint_bearing("docs/decisions/ADR-x.md")
    assert not entrypoint_bearing("docs/packages/api/decisions/ADR-x.md")
    assert not entrypoint_bearing("docs/capabilities/x/notes.txt")


def test_load_bundle_parses_boundaries(workspace: Path, write: Write) -> None:
    fixture(write)
    bundle = load_bundle(workspace, BUNDLE)
    assert (bundle.spec_id, bundle.status) == ("SPEC-one", "completed")
    assert len(bundle.targets) == 4
    assert [task.values for task in bundle.tasks] == [
        ["src/pkg/", "src/pkg/sub/c.go", "src/declared/a.go"],
        ["docs/capabilities/", "N/A", "src/**/*.go", "src/missing.go"],
    ]
    assert [task.title for task in bundle.tasks] == ["**Task 1**: engine", "**Task 2**: docs"]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#spec-dir")
def test_load_bundle_errors(workspace: Path, write: Write) -> None:
    with pytest.raises(EntrypointsInputMissingError) as missing:
        load_bundle(workspace, "specs/2026-10/missing")
    # A bundle that does not exist names the argument, not a file to write.
    assert missing.value.target_files == ("--spec",) and "Write the file" not in str(missing.value.fix)
    write("specs/2026-10/20261002-bad/tasks.md", "- [ ] t\n")
    with pytest.raises(EntrypointsInputMissingError):
        load_bundle(workspace, "specs/2026-10/20261002-bad")
    for text in ("no frontmatter\n", "---\ntargets: [\n---\n", "---\ntargets: x\n---\n", "---\ntargets: [x]\n---\n"):
        write("specs/2026-10/20261002-bad/reconcile.md", text)
        with pytest.raises(EntrypointsInputInvalidError):
            load_bundle(workspace, "specs/2026-10/20261002-bad")
    write("specs/2026-10/20261002-bad/reconcile.md", "---\nreconcile_id: REC-bad\n---\n")
    bundle = load_bundle(workspace, "specs/2026-10/20261002-bad")
    assert (bundle.spec_id, bundle.targets) == ("20261002-bad", ())


@pytest.mark.contract("CAP-TRACE-code-entrypoints#code-side")
def test_parse_boundaries_keeps_globs_and_strips_only_wrapping_bold() -> None:
    tasks = parse_boundaries("- [ ] t\n  - **_Boundary**: **src/a/**, src/**, `src/b/` (note), **src/c/**, N/A\n")
    assert [task.values for task in tasks] == [["src/a/", "src/**", "src/b/", "src/c/", "N/A"]]
    assert classify_boundary("src/**") == (None, "invalid-path")
    before = parse_boundaries("_Boundary: src/x\n- [ ] t\n")
    assert [(task.index, task.values) for task in before] == [(0, ["src/x"]), (1, [])]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#code-side")
def test_indented_continuation_lines_join_the_boundary() -> None:
    # AC-01: the value continues on lines indented deeper than its label line.
    wrapped = "- [ ] t\n  - **_Boundary**: src/a.py,\n    src/b.py,\n    src/c.py\n  - _Requirements: AC-01_\n"
    assert [task.values for task in parse_boundaries(wrapped)] == [["src/a.py", "src/b.py", "src/c.py"]]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#code-side")
def test_a_boundary_ends_at_a_list_item_blank_line_fence_or_shallower_line() -> None:
    # AC-02
    text = (
        "- [ ] one\n  - _Boundary: src/a.py\n    - _Requirements: AC-01_\n"
        "- [ ] two\n  - _Boundary: src/b.py\n\n    src/not-b.py\n"
        "- [ ] three\n  - _Boundary: src/c.py\n  src/not-c.py\n"
        "- [ ] four\n  - _Boundary: src/d.py\n    ```\n    src/not-d.py\n    ```\n"
        "- [ ] five\n  - _Boundary: src/e.py\n    1. step one\n"
        "- [ ] six\n  - _Boundary: src/f.py,\n    _Boundary: src/g.py\n"
    )
    # A deeper _Boundary line opens a boundary of its own (same task), never a continuation.
    assert [task.values for task in parse_boundaries(text)] == [
        ["src/a.py"],
        ["src/b.py"],
        ["src/c.py"],
        ["src/d.py"],
        ["src/e.py"],
        ["src/f.py", "src/g.py"],
    ]


def test_a_fence_closes_only_on_its_own_marker_of_at_least_its_length() -> None:
    text = (
        "````\n```\n_Boundary: src/inside-a.py\n````\n"
        "~~~\n```\n_Boundary: src/inside-b.py\n~~~\n"
        "- [ ] one\n  - _Boundary: src/a.py\n"
    )
    assert [task.values for task in parse_boundaries(text)] == [["src/a.py"]]


def test_notes_with_commas_are_removed_before_splitting() -> None:
    assert parse_boundaries("- [ ] t\n  - _Boundary: src/a.py (new, tests), src/b.py\n")[0].values == [
        "src/a.py",
        "src/b.py",
    ]


@pytest.mark.parametrize(
    ("raw", "reason"),
    [
        ("", "not-a-path"),
        ("N/A", "not-a-path"),
        ("None", "not-a-path"),
        (".", "excluded-tree"),
        ("docs", "excluded-tree"),
        ("specs/2026-10/20261001-x/feedback/y.md", "excluded-tree"),  # never an entrypoint, only a scope path
    ],
)
@pytest.mark.contract("CAP-TRACE-code-entrypoints#skipped-entries")
def test_classify_boundary_skips(raw: str, reason: str) -> None:
    assert classify_boundary(raw) == (None, reason)


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("specs/2026-10/20261001-x/feedback/y.md", True),
        ("specs/x/feedback/nested.md", True),
        ("specs/2026-10/20261001-x/feedback", False),
        ("specs/2026-10/20261001-x/feedback/y.txt", False),
        ("specs/2026-10/20261001-x/spec.md", False),
        ("specs/feedback/y.md", False),
        ("docs/x/feedback/y.md", False),
        ("src/specs/x/feedback/y.md", False),
    ],
)
def test_feedback_file(code: str, expected: bool) -> None:
    assert feedback_file(code) is expected


# SPEC-feedback-guidance-and-scope AC-06: scope collects another bundle's feedback file; derivation never pairs it.
def test_derive_skips_a_declared_feedback_file(workspace: Path, write: Write) -> None:
    fixture(write)
    feedback = "specs/2026-09/20260901-other/feedback/observation.md"
    write(feedback, "---\nid: FB-observation\nstatus: open\n---\n")
    tasks = workspace / BUNDLE / "tasks.md"
    text = tasks.read_text(encoding="utf-8").replace("src/missing.go", f"src/missing.go, {feedback}", 1)
    tasks.write_text(text, encoding="utf-8")
    pairs, skipped = derive(workspace, load_bundle(workspace, BUNDLE), documents(workspace))
    assert all(pair.code != feedback for pair in pairs)
    assert {item.value: str(item.reason) for item in skipped}[feedback] == "excluded-tree"


@pytest.mark.contract(
    "CAP-TRACE-code-entrypoints#skipped-entries",
    "CAP-TRACE-code-entrypoints#candidates",
    "CAP-TRACE-code-entrypoints#reconcile-document-side",
    "CAP-TRACE-code-entrypoints#pairs",
)
def test_derive_states_folding_and_skips(workspace: Path, write: Write) -> None:
    fixture(write)
    pairs, skipped = derive(workspace, load_bundle(workspace, BUNDLE), documents(workspace))
    # 2 bearing documents x 4 candidates (src/pkg, src/pkg/sub/c.go, src/declared/a.go, src/missing.go)
    assert len(pairs) == 8
    declared = _find(pairs, "CAP-X-one", "src/declared/a.go")
    assert declared is not None
    assert (declared.state, declared.exists, declared.task, declared.spec) == (State.DECLARED, True, 1, "SPEC-one")
    new = _find(pairs, "UC-two", "src/pkg")
    assert new is not None and new.state is State.NEW and new.folded_into is None
    folded = _find(pairs, "UC-two", "src/pkg/sub/c.go")
    assert folded is not None and folded.folded_into == "src/pkg"
    missing = _find(pairs, "CAP-X-one", "src/missing.go")
    assert missing is not None and not missing.exists and missing.task == 2
    assert {item.value: str(item.reason) for item in skipped} == {
        "docs/decisions/ADR-x.md": "not-entrypoint-bearing",
        "docs/capabilities/x/CAP-X-gone.md": "waived",
        "docs/capabilities/": "excluded-tree",
        "N/A": "not-a-path",
        "src/**/*.go": "invalid-path",
    }
    assert _find(pairs, "CAP-X-one", "src/fenced") is None
    assert [pair.doc_path for pair in pairs] == sorted(pair.doc_path for pair in pairs)


@pytest.mark.contract("CAP-TRACE-code-entrypoints#reconcile-document-side")
def test_derive_reports_targets_that_are_not_documents(workspace: Path, write: Write) -> None:
    fixture(write)
    write("docs/capabilities/x/CAP-X-noid.md", "---\ntitle: no id\n---\n")
    bundle = load_bundle(workspace, BUNDLE)
    targets = (
        Target("docs/capabilities/x/CAP-X-noid.md", "modified"),
        Target("docs/capabilities/x/CAP-X-absent.md", "modified"),
        Target(f"./{CAP}", "modified"),
        Target(CAP, "modified"),
    )
    pairs, skipped = derive(workspace, replace(bundle, targets=targets), documents(workspace))
    assert [(item.value, str(item.reason)) for item in skipped if item.kind == "target"] == [
        ("docs/capabilities/x/CAP-X-noid.md", "not-a-document"),
        ("docs/capabilities/x/CAP-X-absent.md", "missing-doc"),
    ]
    assert {pair.doc_path for pair in pairs} == {CAP}


def test_package_targets_carry_entrypoints(workspace: Path, write: Write) -> None:
    fixture(write)
    target = "docs/packages/a/capabilities/core/CAP-CORE-alpha.md"
    write(target, "---\nid: CAP-CORE-alpha\nstatus: active\n---\n")
    bundle = load_bundle(workspace, BUNDLE)
    bundle = replace(bundle, targets=(Target(target, "modified"),))
    pairs, _ = derive(workspace, bundle, documents(workspace))
    assert pairs[0].doc_path == target
    assert _find(pairs, "CAP-CORE-alpha", "src/pkg") is not None


ARCHIVED_CAP = "docs/_archive/capabilities/x/CAP-X-one.md"
RECONCILE_SIDE = "CAP-TRACE-code-entrypoints#reconcile-document-side"


def _move(workspace: Path, source: str, destination: str) -> None:
    (workspace / destination).parent.mkdir(parents=True, exist_ok=True)
    (workspace / source).rename(workspace / destination)


def _bundle_bytes(workspace: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted((workspace / BUNDLE).iterdir())}


@pytest.mark.contract(RECONCILE_SIDE)
def test_derive_binds_a_target_archived_after_completion(workspace: Path, write: Write) -> None:
    fixture(write)
    _move(workspace, CAP, ARCHIVED_CAP)
    before = _bundle_bytes(workspace)
    pairs, skipped = derive(workspace, load_bundle(workspace, BUNDLE), documents(workspace))
    archived = _find(pairs, "CAP-X-one", "src/declared/a.go")
    assert archived is not None and archived.doc_path == ARCHIVED_CAP and archived.state is State.DECLARED
    assert CAP not in {item.value for item in skipped}
    assert _bundle_bytes(workspace) == before


@pytest.mark.contract(RECONCILE_SIDE)
def test_derive_binds_a_document_listed_at_both_paths_once(workspace: Path, write: Write) -> None:
    fixture(write)
    _move(workspace, CAP, ARCHIVED_CAP)
    bundle = load_bundle(workspace, BUNDLE)
    targets = (Target(CAP, "modified"), Target(ARCHIVED_CAP, "modified"))
    pairs, skipped = derive(workspace, replace(bundle, targets=targets), documents(workspace))
    assert len(pairs) == 4 and {pair.doc_path for pair in pairs} == {ARCHIVED_CAP}
    assert [item for item in skipped if item.kind == "target"] == []


@pytest.mark.contract(RECONCILE_SIDE)
def test_derive_binds_a_returned_document_from_its_archive_path(workspace: Path, write: Write) -> None:
    fixture(write)
    bundle = load_bundle(workspace, BUNDLE)
    pairs, _ = derive(workspace, replace(bundle, targets=(Target(ARCHIVED_CAP, "modified"),)), documents(workspace))
    assert {(pair.doc, pair.doc_path) for pair in pairs} == {("CAP-X-one", CAP)}


@pytest.mark.contract(RECONCILE_SIDE)
def test_derive_binds_an_archived_namespace_document(workspace: Path, write: Write) -> None:
    fixture(write)
    target = "docs/packages/a/capabilities/core/CAP-CORE-alpha.md"
    archived = "docs/packages/a/_archive/capabilities/core/CAP-CORE-alpha.md"
    write(archived, "---\nid: CAP-CORE-alpha\nstatus: active\n---\n")
    bundle = load_bundle(workspace, BUNDLE)
    pairs, _ = derive(workspace, replace(bundle, targets=(Target(target, "modified"),)), documents(workspace))
    assert {pair.doc_path for pair in pairs} == {archived}
    assert _find(pairs, "CAP-CORE-alpha", "src/pkg") is not None


@pytest.mark.contract(RECONCILE_SIDE)
def test_derive_reports_a_target_absent_on_both_sides(workspace: Path, write: Write) -> None:
    fixture(write)
    absent = "docs/capabilities/x/CAP-X-absent.md"
    bundle = load_bundle(workspace, BUNDLE)
    pairs, skipped = derive(workspace, replace(bundle, targets=(Target(absent, "modified"),)), documents(workspace))
    assert pairs == []
    assert [(item.value, str(item.reason)) for item in skipped if item.kind == "target"] == [(absent, "missing-doc")]


@pytest.mark.contract(RECONCILE_SIDE)
def test_derive_reports_an_archived_counterpart_that_is_no_document(workspace: Path, write: Write) -> None:
    fixture(write)
    written = "docs/capabilities/x/CAP-X-broken.md"
    write("docs/_archive/capabilities/x/CAP-X-broken.md", "no frontmatter\n")
    bundle = load_bundle(workspace, BUNDLE)
    pairs, skipped = derive(workspace, replace(bundle, targets=(Target(written, "modified"),)), documents(workspace))
    assert pairs == []
    assert [(item.value, str(item.reason)) for item in skipped if item.kind == "target"] == [
        (written, "not-a-document")
    ]


def _pair(code: str, spec: str, **fields: object) -> Pair:
    defaults: dict[str, object] = {"doc": "D", "doc_path": "docs/capabilities/x/D.md", "state": State.NEW}
    return Pair(code=code, spec=spec, exists=True, **(defaults | fields))  # type: ignore[arg-type]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#all")
def test_aggregate_counts_specs_and_min_count() -> None:
    first = [_pair("src/a", "SPEC-1", task=1), _pair("src/a/x.go", "SPEC-1", folded_into="src/a")]
    second = [_pair("src/a", "SPEC-2", task=3), _pair("src/b", "SPEC-2")]
    merged = aggregate([first, second], 1)
    assert [(pair.code, pair.count, pair.specs, pair.spec, pair.task) for pair in merged] == [
        ("src/a", 2, ("SPEC-1", "SPEC-2"), None, None),
        ("src/b", 1, ("SPEC-2",), None, None),
    ]
    assert [pair.code for pair in aggregate([first, second], 2)] == ["src/a"]
    assert merged[0].to_dict() == {
        "doc": "D",
        "doc_path": "docs/capabilities/x/D.md",
        "code": "src/a",
        "count": 2,
        "specs": ["SPEC-1", "SPEC-2"],
        "state": "new",
        "exists": True,
    }


@pytest.mark.contract("CAP-TRACE-code-entrypoints#exclude-path")
def test_exclude_and_select() -> None:
    pairs = [
        _pair("AGENTS.md", "S"),
        _pair("cli/workflow/a.go", "S"),
        _pair("cli/workflow/a_test.go", "S"),
        _pair("template/x", "S"),
    ]
    kept, skipped = exclude(pairs, ["AGENTS.md", "cli/workflow/a_test.go"])
    assert [pair.code for pair in kept] == ["cli/workflow/a.go", "template/x"]
    assert [(item.value, str(item.reason), str(item.kind)) for item in skipped] == [
        ("AGENTS.md", "excluded", "boundary"),
        ("cli/workflow/a_test.go", "excluded", "boundary"),
    ]
    assert len(select(pairs, ["cli/workflow/"])) == 2
    assert len(select(pairs, [])) == 4
    with pytest.raises(EntrypointsPathError):
        exclude(pairs, ["../x"])
    with pytest.raises(EntrypointsPathError):
        select(pairs, ["src/*"])


def test_fold_by_directory_selectors(workspace: Path, write: Write) -> None:
    write("src/pkg/a.go", "package a\n")
    write("src/pkg/b.go", "package b\n")
    pairs = [
        _pair("src/pkg/a.go", "SPEC-1", task=1),
        _pair("src/pkg/b.go", "SPEC-1", task=2),
        _pair("other/file.go", "SPEC-1", task=3),
    ]

    # Without trailing slash, pairs are unchanged
    unmodified = fold_by_directory_selectors(workspace, pairs, ["src/pkg"], {})
    assert len(unmodified) == 3
    assert all(p.folded_into is None for p in unmodified)

    # With trailing slash on an existing directory, directory pair is synthesized and children folded
    folded = fold_by_directory_selectors(workspace, pairs, ["src/pkg/"], {})
    assert len(folded) == 4
    dir_pair = next(p for p in folded if p.code == "src/pkg")
    assert dir_pair.folded_into is None and dir_pair.exists is True
    child_a = next(p for p in folded if p.code == "src/pkg/a.go")
    assert child_a.folded_into == "src/pkg"
    child_b = next(p for p in folded if p.code == "src/pkg/b.go")
    assert child_b.folded_into == "src/pkg"

    # Non-existent directory with trailing slash raises EntrypointsPathError
    with pytest.raises(EntrypointsPathError):
        fold_by_directory_selectors(workspace, pairs, ["src/nonexistent/"], {})

    # Regular file with trailing slash raises EntrypointsPathError
    with pytest.raises(EntrypointsPathError):
        fold_by_directory_selectors(workspace, pairs, ["src/pkg/a.go/"], {})


def test_adopt_nested_selectors(workspace: Path, write: Write) -> None:
    write("src/pkg/a.go", "package a\n")
    pairs = [
        _pair("src/pkg", "SPEC-1", task=1),
        _pair("src/pkg/sub/c.go", "SPEC-1", task=2, folded_into="src/pkg"),
        _pair("other", "SPEC-1", task=3),
    ]
    assert adopt_nested_selectors(workspace, pairs, [], {}) == pairs

    adopted = adopt_nested_selectors(workspace, pairs, ["src/pkg/a.go", "src/pkg/gone.go", "./src/pkg/sub/c.go"], {})
    by_code = {pair.code: pair for pair in adopted}
    assert by_code["src/pkg/a.go"] == replace(pairs[0], code="src/pkg/a.go")
    assert by_code["src/pkg/gone.go"].exists is False and by_code["src/pkg/gone.go"].task == 1
    assert by_code["src/pkg/sub/c.go"].folded_into is None
    assert len(adopted) == 5

    # A code containing pairs, or under no candidate, adds nothing.
    assert adopt_nested_selectors(workspace, pairs, ["src", "elsewhere/x.go"], {}) == sorted(
        pairs, key=lambda pair: pair.code
    )

    # The nearest ancestor supplies the provenance, and declared entrypoints decide the state.
    aggregated = [
        _pair("src", "S", count=1, specs=("SPEC-1",)),
        _pair("src/pkg", "S", count=2, specs=("SPEC-1", "SPEC-2")),
    ]
    write(CAP, "---\nid: CAP-X-one\nstatus: active\nentrypoints:\n  - src/pkg/\n---\n")
    nested = adopt_nested_selectors(
        workspace, aggregated, ["src/pkg/a.go"], {"docs/capabilities/x/D.md": documents(workspace)[CAP]}
    )
    adopted_pair = next(pair for pair in nested if pair.code == "src/pkg/a.go")
    assert (adopted_pair.count, adopted_pair.specs, adopted_pair.state) == (2, ("SPEC-1", "SPEC-2"), State.DECLARED)
    with pytest.raises(EntrypointsPathError):
        adopt_nested_selectors(workspace, pairs, ["src/*"], {})


def test_unmatched_selectors() -> None:
    pairs = [_pair("src/pkg/a.go", "S"), _pair("other", "S", doc_path="docs/usecases/x/U.md")]
    assert unmatched_selectors(pairs, []) == []
    assert unmatched_selectors(pairs, ["src", "src/pkg/a.go", "other/", "nowhere", "nowhere"]) == ["nowhere"]
    assert unmatched_selectors(pairs, ["other"], {"docs/capabilities/x/D.md"}) == ["other"]
    with pytest.raises(EntrypointsPathError):
        unmatched_selectors(pairs, ["../x"])
