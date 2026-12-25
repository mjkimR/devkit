from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from devkit_docs.base.errors import EntrypointsPathError
from devkit_docs.features.governance.services.entrypoint_paths import entrypoint_bearing
from spec_support.entrypoints import BUNDLE, CAP, documents, fixture
from spec_support.types import Write

from devkit_spec.base.errors import EntrypointsInputInvalidError, EntrypointsInputMissingError
from devkit_spec.features.entrypoints import (
    Target,
    adopt_nested_selectors,
    derive,
    fold_by_directory_selectors,
    load_bundle,
)
from devkit_spec.features.entrypoints.models.derive import Pair, State


def _find(pairs: list[Pair], doc: str, code: str) -> Pair | None:
    return next((pair for pair in pairs if pair.doc == doc and pair.code == code), None)


@pytest.mark.contract("CAP-TRACE-code-entrypoints#entrypoint-bearing-paths")
def test_entrypoint_bearing() -> None:
    assert entrypoint_bearing("docs/behavior/capabilities/x/CAP-X-a.md")
    assert entrypoint_bearing("docs/behavior/usecases/x/UC-a.md")
    assert entrypoint_bearing("docs/packages/api/behavior/capabilities/core/CAP-CORE-a.md")
    assert not entrypoint_bearing("docs/decisions/ADR-x.md")
    assert not entrypoint_bearing("docs/packages/api/decisions/ADR-x.md")
    assert not entrypoint_bearing("docs/behavior/capabilities/x/notes.txt")


def test_load_bundle_parses_boundaries(workspace: Path, write: Write) -> None:
    fixture(write)
    bundle = load_bundle(workspace, BUNDLE)
    assert (bundle.spec_id, bundle.status) == ("SPEC-one", "completed")
    assert len(bundle.targets) == 4
    assert [task.values for task in bundle.tasks] == [
        ["src/pkg/", "src/pkg/sub/c.go", "src/declared/a.go"],
        ["docs/behavior/capabilities/", "N/A", "src/**/*.go", "src/missing.go"],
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
        "docs/behavior/capabilities/x/CAP-X-gone.md": "waived",
        "docs/behavior/capabilities/": "excluded-tree",
        "N/A": "not-a-path",
        "src/**/*.go": "invalid-path",
    }
    assert _find(pairs, "CAP-X-one", "src/fenced") is None
    assert [pair.doc_path for pair in pairs] == sorted(pair.doc_path for pair in pairs)


@pytest.mark.contract("CAP-TRACE-code-entrypoints#reconcile-document-side")
def test_derive_reports_targets_that_are_not_documents(workspace: Path, write: Write) -> None:
    fixture(write)
    write("docs/behavior/capabilities/x/CAP-X-noid.md", "---\ntitle: no id\n---\n")
    bundle = load_bundle(workspace, BUNDLE)
    targets = (
        Target("docs/behavior/capabilities/x/CAP-X-noid.md", "modified"),
        Target("docs/behavior/capabilities/x/CAP-X-absent.md", "modified"),
        Target(f"./{CAP}", "modified"),
        Target(CAP, "modified"),
    )
    pairs, skipped = derive(workspace, replace(bundle, targets=targets), documents(workspace))
    assert [(item.value, str(item.reason)) for item in skipped if item.kind == "target"] == [
        ("docs/behavior/capabilities/x/CAP-X-noid.md", "not-a-document"),
        ("docs/behavior/capabilities/x/CAP-X-absent.md", "missing-doc"),
    ]
    assert {pair.doc_path for pair in pairs} == {CAP}


def test_package_targets_carry_entrypoints(workspace: Path, write: Write) -> None:
    fixture(write)
    target = "docs/packages/a/behavior/capabilities/core/CAP-CORE-alpha.md"
    write(target, "---\nid: CAP-CORE-alpha\nstatus: active\n---\n")
    bundle = load_bundle(workspace, BUNDLE)
    bundle = replace(bundle, targets=(Target(target, "modified"),))
    pairs, _ = derive(workspace, bundle, documents(workspace))
    assert pairs[0].doc_path == target
    assert _find(pairs, "CAP-CORE-alpha", "src/pkg") is not None


ARCHIVED_CAP = "docs/_archive/behavior/capabilities/x/CAP-X-one.md"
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
    target = "docs/packages/a/behavior/capabilities/core/CAP-CORE-alpha.md"
    archived = "docs/packages/a/_archive/behavior/capabilities/core/CAP-CORE-alpha.md"
    write(archived, "---\nid: CAP-CORE-alpha\nstatus: active\n---\n")
    bundle = load_bundle(workspace, BUNDLE)
    pairs, _ = derive(workspace, replace(bundle, targets=(Target(target, "modified"),)), documents(workspace))
    assert {pair.doc_path for pair in pairs} == {archived}
    assert _find(pairs, "CAP-CORE-alpha", "src/pkg") is not None


@pytest.mark.contract(RECONCILE_SIDE)
def test_derive_reports_a_target_absent_on_both_sides(workspace: Path, write: Write) -> None:
    fixture(write)
    absent = "docs/behavior/capabilities/x/CAP-X-absent.md"
    bundle = load_bundle(workspace, BUNDLE)
    pairs, skipped = derive(workspace, replace(bundle, targets=(Target(absent, "modified"),)), documents(workspace))
    assert pairs == []
    assert [(item.value, str(item.reason)) for item in skipped if item.kind == "target"] == [(absent, "missing-doc")]


@pytest.mark.contract(RECONCILE_SIDE)
def test_derive_reports_an_archived_counterpart_that_is_no_document(workspace: Path, write: Write) -> None:
    fixture(write)
    written = "docs/behavior/capabilities/x/CAP-X-broken.md"
    write("docs/_archive/behavior/capabilities/x/CAP-X-broken.md", "no frontmatter\n")
    bundle = load_bundle(workspace, BUNDLE)
    pairs, skipped = derive(workspace, replace(bundle, targets=(Target(written, "modified"),)), documents(workspace))
    assert pairs == []
    assert [(item.value, str(item.reason)) for item in skipped if item.kind == "target"] == [
        (written, "not-a-document")
    ]


@pytest.mark.parametrize("archive", ["", "_archive/"])
def test_historical_target_resolves_only_one_physical_owner(workspace: Path, write: Write, archive: str) -> None:
    fixture(write)
    destination = f"docs/{archive}behavior/capabilities/x/CAP-X-one.md"
    if archive:
        _move(workspace, CAP, destination)
    old = "docs/capabilities/x/CAP-X-one.md"
    write(old, "---\nid: CAP-X-old\n---\n")
    bundle = replace(load_bundle(workspace, BUNDLE), targets=(Target(old, "modified"),))
    before = _bundle_bytes(workspace)
    pairs, skipped = derive(workspace, bundle, documents(workspace))
    assert {pair.doc_path for pair in pairs} == {destination}
    assert not [skip for skip in skipped if skip.kind == "target"]
    other = CAP if archive else "docs/_archive/behavior/capabilities/x/CAP-X-one.md"
    write(other, "---\nid: CAP-X-competitor\n---\n")
    pairs, skipped = derive(workspace, bundle, documents(workspace))
    assert not pairs
    assert {skip.value for skip in skipped if skip.reason == "conflicting-documents"} == {other, destination}
    assert _bundle_bytes(workspace) == before


def _pair(code: str, spec: str, **fields: object) -> Pair:
    defaults: dict[str, object] = {"doc": "D", "doc_path": "docs/behavior/capabilities/x/D.md", "state": State.NEW}
    return Pair(code=code, spec=spec, exists=True, **(defaults | fields))  # type: ignore[arg-type]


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
        workspace, aggregated, ["src/pkg/a.go"], {"docs/behavior/capabilities/x/D.md": documents(workspace)[CAP]}
    )
    adopted_pair = next(pair for pair in nested if pair.code == "src/pkg/a.go")
    assert (adopted_pair.count, adopted_pair.specs, adopted_pair.state) == (2, ("SPEC-1", "SPEC-2"), State.DECLARED)
    with pytest.raises(EntrypointsPathError):
        adopt_nested_selectors(workspace, pairs, ["src/*"], {})
