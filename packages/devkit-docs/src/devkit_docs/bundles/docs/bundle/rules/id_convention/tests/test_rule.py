"""``RULE-id-convention``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules import RuleContext, RulesRunError, Violation, evaluate_rules
from devkit_agt.features.rules.services.testing import check, load_rule, write_files

RULE = load_rule(__file__)


def _found(violations: list[Violation]) -> list[tuple[str, int, str]]:
    """``(file, line, message)`` of the violations that remain (not fixed)."""
    return [(v.file, v.line, v.message) for v in violations if not v.fixed]


def _namespaces(*names: str) -> str:
    """``.devkit/config.toml`` registering a namespace per name, with source path ``packages/<name>``."""
    return "".join(f'[[tool.docs.namespaces]]\nname = "{name}"\npath = "packages/{name}"\n\n' for name in names)


def _has(violations: list[Violation], file: str, fragment: str) -> bool:
    return any(v.file == file and fragment in v.message for v in violations)


def _missing(violations: list[Violation], expected: dict[str, str]) -> list[tuple[str, str]]:
    return [(file, fragment) for file, fragment in expected.items() if not _has(violations, file, fragment)]


def _read(tmp_path: Path, path: str) -> str:
    return (tmp_path / path).read_bytes().decode("utf-8")


@pytest.mark.parametrize(
    ("text", "line"),
    [
        ("Example `UC-010` and ``ADR-0006 ` quoted``.\n", 0),
        ("Example `UC-010\nADR-0006` ends.\n", 0),
        ("````md\nUS-010\n```\nADR-0006\n````\nSee UC-010\n", 6),
        ("~~~md\nUS-010\n~~~\nSee UC-010\n", 4),
        ("<!-- UC-010\nADR-0006 -->\n", 0),
        ("    UC-010\n", 0),
        ("Example `UC-010`\nSee ADR-0006\n", 2),
        ("Example `UC-010`\n[old](UC-010.md)\n", 2),
        ("[UC-010](old.md)\n", 1),
        ("---\nrelated_usecases:\n    - UC-010\n---\n`ADR-0006`\n", 3),
        ("Unclosed `UC-010\n", 1),
        ("~~~md\r\nUS-010\r\n~~~\r\nSee ADR-0006\r\n", 4),
    ],
    ids=[
        "inline",
        "multiline-inline",
        "backtick-fence",
        "tilde-fence",
        "comment",
        "indented-code",
        "prose",
        "link",
        "link-label",
        "frontmatter",
        "unclosed-inline",
        "crlf",
    ],
)
def test_references_skip_examples(tmp_path: Path, text: str, line: int) -> None:
    write_files(tmp_path, {"specs/2026-10/20261006-example-notes/notes.md": text})
    assert [v.line for v in check(RULE, tmp_path)] == ([line] if line else [])


def test_adaptive_body_is_free_form_and_fix_never_establishes_ownership(tmp_path: Path) -> None:
    path = "specs/2026-10/20261001-now/spec.md"
    text = "---\nid: SPEC-now\ntitle: Now\nstatus: active\napproach: adaptive-dev\n---\n# Compare [SPEC-other]\n"
    assert check(RULE, tmp_path, {path: text}, fix=True) == []
    assert _read(tmp_path, path) == text
    for broken in (text.replace("SPEC-now", "SPEC-wrong"), text.replace("id: SPEC-now\n", "")):
        findings = check(RULE, tmp_path, {path: broken}, fix=True)
        assert _has(findings, path, "path requires") and not any(v.fixable for v in findings)
        assert _read(tmp_path, path) == broken


def _fixture() -> dict[str, str]:
    files: dict[str, str] = {}
    files["docs/direction/decisions/README.md"] = "# ADR ledger\nREADME files are not identifier targets.\n"
    files["docs/direction/decisions/2026-10/20261003-alpha.md"] = (
        "---\nid: ADR-alpha\nstatus: accepted\n---\n\n# [ADR-alpha] A\n"
    )
    files["docs/direction/decisions/2026-11/20261101-alpha.md"] = (
        "---\nid: ADR-alpha\nstatus: accepted\n---\n\n# Alpha again\n"
    )
    files["docs/direction/decisions/ADR-0001-legacy.md"] = "---\nid: ADR-legacy\nstatus: accepted\n---\n\n# Legacy\n"
    files["docs/direction/decisions/2026-10/20261004-beta.md"] = (
        "---\nid: ADR-wrong\nstatus: accepted\n---\n\n# [ADR-beta-old] Beta\n"
    )
    files["docs/direction/decisions/2026-09/20261005-gamma.md"] = (
        "---\nid: ADR-gamma\nstatus: accepted\n---\n\n# Gamma\n"
    )
    files["specs/2026-10/20261005-delta/spec.md"] = (
        "---\nid: SPEC-20261005-delta\nstatus: planned\n---\n\n# [SPEC-20261005] D\n"
    )
    files["specs/2026-10/20261005-delta/plan.md"] = (
        "---\nid: PLAN-delta\nspec: SPEC-delta\nstatus: draft\n---\n\n# Technical Plan: [SPEC-delta] Delta\n"
    )
    files["specs/2026-10/20261005-delta/tasks.md"] = (
        "---\nid: TASKS-delta\n---\n\n# Task Breakdown: [TASKS-delta] Delta\n"
    )
    files["specs/2026-10/20261005-delta/reconcile.md"] = (
        "---\nreconcile_id: REC-other\nfeature: 2026-10/20261005-delta\nstatus: resolved\n---\n\n# Reconcile\n"
    )
    files["specs/2026-10/20261007-epsilon/reconcile.md"] = (
        "---\nfeature: 2026-10/20261007-epsilon\nstatus: resolved\n---\n\n# Reconcile without reconcile_id\n"
    )
    files["specs/2026-10/20261005-delta/notes.md"] = "ADR-0002 in a file that is not an identifier target\n"
    files["docs/behavior/capabilities/x/CAP-X-alpha.md"] = (
        "---\nid: CAP-X-alpha\narea: x\nstatus: active\n---\n\n# [CAP-X-alpha] X\n\n"
        "See ADR-0006 and SPEC-20261006-foo and PADR-0001.\n"
    )
    files["docs/reference/materials/2026-10/old.md"] = "ADR-0001 historical material is ignored\n"
    return files


def test_dated_partitions(tmp_path: Path) -> None:
    write_files(tmp_path, _fixture())
    violations = check(RULE, tmp_path)
    assert not _missing(
        violations,
        {
            "docs/direction/decisions/ADR-0001-legacy.md": "Invalid partition path",
            "docs/direction/decisions/2026-10/20261003-alpha.md": "duplicated across",
            "docs/direction/decisions/2026-11/20261101-alpha.md": "duplicated across",
            "docs/direction/decisions/2026-10/20261004-beta.md": 'Frontmatter id is "ADR-wrong"',
            "docs/direction/decisions/2026-09/20261005-gamma.md": "month partition",
            "specs/2026-10/20261005-delta/spec.md": 'Frontmatter id is "SPEC-20261005-delta"',
            "specs/2026-10/20261005-delta/reconcile.md": 'Frontmatter reconcile_id is "REC-other"',
            "specs/2026-10/20261007-epsilon/reconcile.md": 'Frontmatter reconcile_id is ""',
            "specs/2026-10/20261005-delta/notes.md": '"ADR-0002"',
        },
    )
    assert _has(violations, "docs/direction/decisions/2026-10/20261004-beta.md", "Heading token [ADR-beta-old]")
    assert _has(violations, "specs/2026-10/20261005-delta/spec.md", "Heading token [SPEC-20261005]")
    capability = [
        (line, message) for file, line, message in _found(violations) if file.startswith("docs/behavior/capabilities/")
    ]
    assert capability == [
        (9, 'Date- or number-based identifier reference "ADR-0006"'),
        (9, 'Date- or number-based identifier reference "SPEC-20261006-foo"'),
        (9, 'Date- or number-based identifier reference "PADR-0001"'),
    ]
    flagged = {v.file for v in violations}
    assert not flagged & {
        "docs/direction/decisions/README.md",
        "docs/reference/materials/2026-10/old.md",
        "specs/2026-10/20261005-delta/plan.md",
        "specs/2026-10/20261005-delta/tasks.md",
    }


@pytest.mark.contract("CAP-GOV-spec-rules#targeting")
def test_only_targets_are_reported(tmp_path: Path) -> None:
    write_files(tmp_path, _fixture())
    violations = check(RULE, tmp_path, targets=["docs/behavior/capabilities/x/CAP-X-alpha.md"])
    assert {v.file for v in violations} == {"docs/behavior/capabilities/x/CAP-X-alpha.md"} and len(violations) == 3


@pytest.mark.contract("CAP-GOV-spec-rules#fixes")
def test_fix_is_idempotent_and_honours_dry_run(tmp_path: Path) -> None:
    write_files(tmp_path, _fixture())
    ctx = RuleContext(workspace_root=tmp_path, fix=True, dry_run=True)
    assert evaluate_rules(ctx, [RULE]).errors == []
    assert "id: SPEC-20261005-delta" in _read(tmp_path, "specs/2026-10/20261005-delta/spec.md")

    check(RULE, tmp_path, fix=True)
    spec = _read(tmp_path, "specs/2026-10/20261005-delta/spec.md")
    assert "id: SPEC-delta\n" in spec and "# [SPEC-delta] D" in spec
    beta = _read(tmp_path, "docs/direction/decisions/2026-10/20261004-beta.md")
    assert "id: ADR-beta\n" in beta and "# [ADR-beta] Beta" in beta
    assert "reconcile_id: REC-delta\n" in _read(tmp_path, "specs/2026-10/20261005-delta/reconcile.md")
    epsilon = _read(tmp_path, "specs/2026-10/20261007-epsilon/reconcile.md")
    assert epsilon.startswith("---\nreconcile_id: REC-epsilon\nfeature:")

    files = [p for p in sorted(tmp_path.rglob("*.md")) if ".devkit" not in p.parts]
    before = {p: p.read_text() for p in files}
    violations = check(RULE, tmp_path, fix=True)
    assert {p: p.read_text() for p in files} == before
    assert [v for v in violations if v.fixable] == []


def _feedback_fixture() -> dict[str, str]:
    files: dict[str, str] = {}

    def fb(document_id: str, heading: str) -> str:
        return f"---\nid: {document_id}\nstatus: open\n---\n\n# {heading}\n"

    files["specs/2026-10/20261005-delta/spec.md"] = "---\nid: SPEC-delta\nstatus: planned\n---\n\n# [SPEC-delta] D\n"
    files["specs/2026-10/20261005-delta/feedback/good-one.md"] = fb("FB-good-one", "[FB-good-one] ok")
    files["specs/2026-10/feedback/20261006-lane-one.md"] = fb("FB-lane-one", "[FB-lane-one] ok")
    files["specs/2026-10/20261005-delta/feedback/wrong-id.md"] = fb("FB-other", "[FB-wrong-id] bad")
    files["specs/2026-10/20261005-delta/feedback/bad-h1.md"] = fb("FB-bad-h1", "[SPEC-delta] bad heading")
    files["specs/2026-10/20261005-delta/feedback/20261005-dated.md"] = fb("FB-dated", "[FB-dated] bad")
    files["specs/2026-10/feedback/nodate.md"] = fb("FB-nodate", "[FB-nodate] bad")
    files["specs/feedback/root-level.md"] = fb("FB-root-level", "[FB-root-level] bad")
    files["specs/2026-10/20261005-delta/notes.md"] = "see FB-20261006-dated-ref in prose\n"
    # The same feedback slug in another bundle is fine: feedback IDs are unique per bundle.
    files["specs/2026-10/20261008-eta/spec.md"] = "---\nid: SPEC-eta\nstatus: planned\n---\n\n# [SPEC-eta] Eta\n"
    files["specs/2026-10/20261008-eta/feedback/good-one.md"] = fb("FB-good-one", "[FB-good-one] ok")
    return files


def test_feedback(tmp_path: Path) -> None:
    write_files(tmp_path, _feedback_fixture())
    violations = check(RULE, tmp_path)
    flagged = {v.file for v in violations}
    assert not flagged & {
        "specs/2026-10/20261005-delta/feedback/good-one.md",
        "specs/2026-10/feedback/20261006-lane-one.md",
        "specs/2026-10/20261008-eta/feedback/good-one.md",
    }
    assert not _missing(
        violations,
        {
            "specs/2026-10/20261005-delta/feedback/wrong-id.md": 'Frontmatter id is "FB-other"',
            "specs/2026-10/20261005-delta/feedback/bad-h1.md": "Heading token [SPEC-delta]",
            "specs/2026-10/20261005-delta/feedback/20261005-dated.md": "without a date",
            "specs/2026-10/feedback/nodate.md": "{YYYYMMDD}-{slug}",
            "specs/feedback/root-level.md": "Feedback must be stored at",
            "specs/2026-10/20261005-delta/notes.md": "FB-20261006-dated-ref",
        },
    )

    check(RULE, tmp_path, fix=True)
    assert "id: FB-wrong-id\n" in _read(tmp_path, "specs/2026-10/20261005-delta/feedback/wrong-id.md")
    assert "# [FB-bad-h1] bad heading" in _read(tmp_path, "specs/2026-10/20261005-delta/feedback/bad-h1.md")


def _living_spec_fixture() -> dict[str, str]:
    files: dict[str, str] = {}

    def doc(document_id: str, heading: str, *, area: str | None = None, body: str = "") -> str:
        area_line = f"area: {area}\n" if area is not None else ""
        return f"---\nid: {document_id}\ntitle: T\n{area_line}status: active\n---\n\n# {heading}\n{body}"

    # valid documents
    files["docs/behavior/capabilities/README.md"] = "# Capabilities\n"
    files["docs/behavior/capabilities/harness/CAP-HARN-context-pack-slicing.md"] = doc(
        "CAP-HARN-context-pack-slicing",
        "[CAP-HARN-context-pack-slicing] Pack",
        area="harness",
        body="\nSee UC-010 and ARCH-06-runtime-view and UC-init-project-docs and CAP-GOV-rule-verification.\n",
    )
    files["docs/behavior/usecases/README.md"] = "# Use Cases\n"
    files["docs/behavior/usecases/delivery/UC-reconcile-feature.md"] = doc(
        "UC-reconcile-feature", "[UC-reconcile-feature] Reconcile", area="delivery"
    )
    files["docs/system/architecture/README.md"] = "# Architecture\n"
    files["docs/system/architecture/ARCH-01-introduction-and-goals.md"] = doc(
        "ARCH-01-introduction-and-goals",
        "[ARCH-01-introduction-and-goals] Intro",
        body="\nARCH-05-1-containers and ARCH-11-risks are fine.\n",
    )
    files["docs/system/architecture/ARCH-05-1-containers.md"] = doc("ARCH-05-1-containers", "[ARCH-05-1-containers] C")
    files["docs/system/architecture/ARCH-search-pipeline.md"] = doc(
        "ARCH-search-pipeline", "Search", body="\nSee ARCH-06 for the runtime view.\n"
    )
    # invalid documents
    files["docs/behavior/capabilities/harness/CAP-HARN-001-legacy.md"] = doc("CAP-HARN-001", "Legacy", area="harness")
    files["docs/behavior/capabilities/harness/CAP-HARN-wrong-area.md"] = doc(
        "CAP-HARN-wrong-area", "Wrong", area="governance"
    )
    files["docs/behavior/capabilities/harness/CAP-HARN-wrong-id.md"] = doc(
        "CAP-HARN-other", "[CAP-HARN-other] Wrong id", area="harness"
    )
    files["docs/behavior/capabilities/CAP-FLAT-no-area.md"] = doc("CAP-FLAT-no-area", "Flat")
    files["docs/behavior/usecases/UC-flat-usecase.md"] = doc("UC-flat-usecase", "Flat")
    files["docs/behavior/usecases/governance/UC-deterministic-rule-verification.md"] = (
        "---\nid: UC-003\ntitle: Rules\nactor: agent\nstatus: active\n---\n\n# [UC-003] Rules\n"
    )
    files["docs/behavior/usecases/a/UC-same-slug.md"] = doc("UC-same-slug", "A", area="a")
    files["docs/behavior/usecases/b/UC-same-slug.md"] = doc("UC-same-slug", "B", area="b")
    files["docs/system/architecture/ARCH-13-extra.md"] = doc("ARCH-13-extra", "Extra")
    files["docs/system/architecture/ARCH-09-decisions.md"] = doc("ARCH-09-decisions", "Decisions")
    files["docs/system/architecture/ARCH-07.md"] = doc("ARCH-07", "Bare")
    files["docs/system/architecture/ARCH-07-deployment.md"] = "# [ARCH-07-deployment] No frontmatter\n"
    # references
    files["specs/2026-10/20261005-delta/reconcile.md"] = (
        "---\nreconcile_id: REC-delta\nstatus: resolved\n---\n\n# Reconcile\n\n"
        "Touched CAP-HARN-007 and usecases/UC-002-reconcile.md.\n"
    )
    files["docs/reference/materials/2026-10/old.md"] = "UC-010 CAP-HARN-007 ARCH-06 are ignored in materials\n"
    return files


def test_living_spec(tmp_path: Path) -> None:
    write_files(tmp_path, _living_spec_fixture())
    violations = check(RULE, tmp_path)
    usecase = "docs/behavior/usecases/governance/UC-deterministic-rule-verification.md"
    assert not _missing(
        violations,
        {
            "docs/behavior/capabilities/harness/CAP-HARN-001-legacy.md": "not a sequence number",
            "docs/behavior/capabilities/harness/CAP-HARN-wrong-area.md": (
                'Frontmatter area is "governance" but the directory requires "harness"'
            ),
            "docs/behavior/capabilities/harness/CAP-HARN-wrong-id.md": (
                'Frontmatter id is "CAP-HARN-other" but the path requires "CAP-HARN-wrong-id"'
            ),
            "docs/behavior/capabilities/CAP-FLAT-no-area.md": "docs/behavior/capabilities/{area}/CAP-{AREA}-{slug}.md",
            "docs/behavior/usecases/UC-flat-usecase.md": "docs/behavior/usecases/{area}/UC-{slug}.md",
            usecase: 'Frontmatter id is "UC-003"',
            "docs/behavior/usecases/a/UC-same-slug.md": "duplicated across",
            "docs/behavior/usecases/b/UC-same-slug.md": "duplicated across",
            "docs/system/architecture/ARCH-13-extra.md": 'arc42 chapter "13"',
            "docs/system/architecture/ARCH-09-decisions.md": 'arc42 chapter "09"',
            "docs/system/architecture/ARCH-07.md": "kebab-case slug",
            "docs/system/architecture/ARCH-07-deployment.md": "Missing YAML frontmatter; expected id: ARCH-07-deployment",
            "specs/2026-10/20261005-delta/reconcile.md": '"CAP-HARN-007"',
            "docs/system/architecture/ARCH-search-pipeline.md": '"ARCH-06"',
        },
    )
    assert _has(violations, usecase, 'Frontmatter area is "" but the directory requires "governance"')
    assert _has(violations, usecase, "Heading token [UC-003]")
    assert _has(violations, "specs/2026-10/20261005-delta/reconcile.md", '"UC-002"')
    slicing = [
        v.message for v in violations if v.file == "docs/behavior/capabilities/harness/CAP-HARN-context-pack-slicing.md"
    ]
    assert slicing == ['Date- or number-based identifier reference "UC-010"']
    flagged = {v.file for v in violations}
    assert not flagged & {
        "docs/behavior/usecases/delivery/UC-reconcile-feature.md",
        "docs/system/architecture/ARCH-01-introduction-and-goals.md",
        "docs/system/architecture/ARCH-05-1-containers.md",
        "docs/behavior/capabilities/README.md",
        "docs/behavior/usecases/README.md",
        "docs/system/architecture/README.md",
        "docs/reference/materials/2026-10/old.md",
    }
    for v in violations:
        if v.file in ("docs/behavior/capabilities/harness/CAP-HARN-wrong-area.md", usecase):
            assert v.fixable == v.message.startswith(("Frontmatter", "Heading token")), v.message


def test_living_spec_fix(tmp_path: Path) -> None:
    write_files(tmp_path, _living_spec_fixture())
    untouched = [
        "docs/behavior/usecases/UC-flat-usecase.md",
        "docs/behavior/usecases/a/UC-same-slug.md",
        "docs/behavior/usecases/b/UC-same-slug.md",
        "docs/system/architecture/ARCH-07-deployment.md",
    ]
    before = {path: _read(tmp_path, path) for path in untouched}
    violations = check(RULE, tmp_path, fix=True)
    usecase = _read(tmp_path, "docs/behavior/usecases/governance/UC-deterministic-rule-verification.md")
    assert usecase.startswith("---\nid: UC-deterministic-rule-verification\narea: governance\ntitle: Rules\n")
    assert "# [UC-deterministic-rule-verification] Rules" in usecase
    area = _read(tmp_path, "docs/behavior/capabilities/harness/CAP-HARN-wrong-area.md")
    assert "\narea: harness\n" in area and "governance" not in area
    assert "id: CAP-HARN-wrong-id\n" in _read(tmp_path, "docs/behavior/capabilities/harness/CAP-HARN-wrong-id.md")
    assert {path: _read(tmp_path, path) for path in untouched} == before
    assert [v for v in violations if v.fixable and not v.fixed] == []


def test_fix_keeps_crlf_and_quoted_values(tmp_path: Path) -> None:
    path = "docs/direction/decisions/2026-10/20261004-beta.md"
    check(
        RULE, tmp_path, {path: '---\r\nid: "ADR-old"\r\nstatus: accepted\r\n---\r\n\r\n# `ADR-old` Beta\r\n'}, fix=True
    )
    assert _read(tmp_path, path) == "---\r\nid: ADR-beta\r\nstatus: accepted\r\n---\r\n\r\n# `ADR-beta` Beta\r\n"
    assert check(RULE, tmp_path) == []


@pytest.mark.contract("CAP-GOV-spec-rules#history", "CAP-DOCS-document-model#historical-documents")
def test_completed_bundles_are_checked_only_when_targeted(tmp_path: Path) -> None:
    spec = "specs/2026-10/20261001-done/spec.md"
    files = {
        spec: "---\nid: SPEC-old\nstatus: completed\n---\n\n# Done\n\nSee ADR-0001.\n",
        "specs/2026-10/20261001-done/notes.md": "See UC-001.\n",
    }
    assert check(RULE, tmp_path, files) == []
    assert check(RULE, tmp_path, fix=True) == []
    assert "id: SPEC-old" in _read(tmp_path, spec)
    assert [v.message for v in check(RULE, tmp_path, targets=[spec])] == [
        'Frontmatter id is "SPEC-old" but the path requires "SPEC-done"',
        'Date- or number-based identifier reference "ADR-0001"',
    ]


def _living(document_id: str, area: str = "") -> str:
    area_line = f"area: {area}\n" if area else ""
    return f"---\nid: {document_id}\n{area_line}title: T\nstatus: active\n---\n# T\n"


@pytest.mark.contract("CAP-GOV-spec-rules#namespaces")
def test_namespace_docs_roots_follow_the_living_spec_conventions(tmp_path: Path) -> None:
    root = "docs/packages/api"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        f"{root}/behavior/capabilities/auth/CAP-AUTH-login.md": _living("CAP-AUTH-login", "auth"),
        f"{root}/behavior/usecases/auth/UC-sign-in.md": _living("UC-sign-in", "billing"),
        f"{root}/system/architecture/ARCH-05-building-blocks.md": _living("ARCH-05-other"),
        f"{root}/behavior/capabilities/CAP-AUTH-flat.md": _living("CAP-AUTH-flat", "auth"),
        f"{root}/behavior/capabilities/auth/README.md": "# Capabilities\n",
        "docs/behavior/capabilities/auth/CAP-AUTH-login.md": _living("CAP-AUTH-login", "auth"),
        "docs/packages/web/behavior/capabilities/CAP-WEB-unregistered.md": "# not a namespace root\n",
        f"{root}/reference/materials/notes.md": "Old UC-010 survey\n",
        f"{root}/notes.md": "See UC-010\n",
    }
    violations = check(RULE, tmp_path, files)
    assert sorted((v.file, v.message) for v in violations if not v.fixed) == sorted(
        [
            (
                "docs/behavior/capabilities/auth/CAP-AUTH-login.md",
                f"Identifier CAP-AUTH-login is duplicated across docs/behavior/capabilities/auth/CAP-AUTH-login.md,"
                f" {root}/behavior/capabilities/auth/CAP-AUTH-login.md",
            ),
            (
                f"{root}/system/architecture/ARCH-05-building-blocks.md",
                'Frontmatter id is "ARCH-05-other" but the path requires "ARCH-05-building-blocks"',
            ),
            (
                f"{root}/behavior/capabilities/CAP-AUTH-flat.md",
                "Invalid partition path: Capability must be stored at"
                f" {root}/behavior/capabilities/{{area}}/CAP-{{AREA}}-{{slug}}.md",
            ),
            (
                f"{root}/behavior/capabilities/auth/CAP-AUTH-login.md",
                f"Identifier CAP-AUTH-login is duplicated across docs/behavior/capabilities/auth/CAP-AUTH-login.md,"
                f" {root}/behavior/capabilities/auth/CAP-AUTH-login.md",
            ),
            (f"{root}/notes.md", 'Date- or number-based identifier reference "UC-010"'),
            (
                f"{root}/behavior/usecases/auth/UC-sign-in.md",
                'Frontmatter area is "billing" but the directory requires "auth"',
            ),
        ]
    )
    area = next(v for v in violations if v.message.startswith("Frontmatter area"))
    assert f"move the file to {root}/behavior/usecases/billing/" in area.remediation

    fixed = check(RULE, tmp_path, targets=[f"{root}/behavior/usecases/auth/UC-sign-in.md"], fix=True)
    assert _found(fixed) == [] and "area: auth\n" in _read(tmp_path, f"{root}/behavior/usecases/auth/UC-sign-in.md")


def test_namespace_docs_roots_need_registration(tmp_path: Path) -> None:
    assert check(RULE, tmp_path, {"docs/packages/api/behavior/capabilities/CAP-AUTH-flat.md": "# flat\n"}) == []
    assert [v.file for v in check(RULE, tmp_path, {".devkit/config.toml": _namespaces("api")})] == [
        "docs/packages/api/behavior/capabilities/CAP-AUTH-flat.md"
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#malformed-tool-docs")
def test_malformed_namespace_config_fails_the_run(tmp_path: Path) -> None:
    write_files(tmp_path, {".devkit/config.toml": '[[tool.docs.namespaces]]\nname = "global"\npath = "x"\n'})
    result = evaluate_rules(RuleContext(workspace_root=tmp_path), [RULE])
    assert [(error.code, error.rule_id) for error in result.errors] == [("DOCS_CONFIG_INVALID", RULE.id)]
    assert "tool.docs.namespaces[0]" in str(result.errors[0])


@pytest.mark.contract("CAP-GOV-spec-rules#history", "CAP-DOCS-document-model#historical-documents")
def test_feedback_of_a_completed_bundle_is_checked_like_current_documents(tmp_path: Path) -> None:
    # Feedback stays current after its bundle completes; the bundle's other files are history.
    base = "specs/2026-10/20261005-done"
    write_files(
        tmp_path,
        {
            f"{base}/spec.md": "---\nid: SPEC-done\nstatus: completed\n---\n\n# [SPEC-done] D\n",
            f"{base}/plan.md": "---\nid: PLAN-other\nspec: SPEC-done\n---\n\n# Plan\n",
            f"{base}/feedback/wrong-id.md": "---\nid: FB-other\nstatus: open\n---\n\n# [FB-wrong-id] bad\n",
        },
    )
    flagged = {v.file for v in check(RULE, tmp_path)}
    assert f"{base}/feedback/wrong-id.md" in flagged and f"{base}/plan.md" not in flagged


def test_only_a_leading_heading_token_is_the_documents_own_id(tmp_path: Path) -> None:
    def doc(document_id: str, heading: str) -> str:
        return f"---\nid: {document_id}\ntitle: T\nstatus: active\n---\n\n# {heading}\n"

    files = {
        "docs/direction/decisions/2026-10/20261014-new-cache.md": doc(
            "ADR-new-cache", "Supersede `ADR-old-cache` with Redis"
        ),
        "docs/direction/decisions/2026-10/20261014-old-cache.md": doc("ADR-old-cache", "[ADR-old-cache] Old cache"),
        "docs/direction/decisions/2026-10/20261014-wrong.md": doc(
            "ADR-wrong", "`ADR-other` Wrong, see `ADR-old-cache`"
        ),
        "specs/2026-10/20261014-gamma/plan.md": doc("PLAN-gamma", "Technical Plan: `SPEC-other` Gamma"),
        "specs/2026-10/20261014-gamma/tasks.md": doc("TASKS-gamma", "Task Breakdown: `SPEC-gamma` Gamma"),
        "specs/2026-10/20261014-gamma/spec.md": doc("SPEC-gamma", "Gamma replaces [SPEC-old-gamma]"),
    }
    violations = check(RULE, tmp_path, files)
    assert [(v.file, v.message) for v in violations if "Heading token" in v.message] == [
        (
            "docs/direction/decisions/2026-10/20261014-wrong.md",
            "Heading token [ADR-other] does not match identifier ADR-wrong",
        ),
        (
            "specs/2026-10/20261014-gamma/plan.md",
            "Heading token [SPEC-other] does not match identifier SPEC-gamma or PLAN-gamma",
        ),
    ]
    # An ADR heading that names another ADR but not its own ID is reported, never rewritten.
    assert [(v.file, v.message, v.fixable) for v in violations if v.message.startswith("Heading does not")] == [
        (
            "docs/direction/decisions/2026-10/20261014-new-cache.md",
            "Heading does not open with the document's own ID ADR-new-cache but names [ADR-old-cache]",
            False,
        )
    ]
    check(RULE, tmp_path, fix=True)
    for path in ("docs/direction/decisions/2026-10/20261014-new-cache.md", "specs/2026-10/20261014-gamma/spec.md"):
        assert _read(tmp_path, path) == files[path]
    assert "# `ADR-wrong` Wrong, see `ADR-old-cache`\n" in _read(
        tmp_path, "docs/direction/decisions/2026-10/20261014-wrong.md"
    )
    assert "# Technical Plan: `SPEC-gamma` Gamma\n" in _read(tmp_path, "specs/2026-10/20261014-gamma/plan.md")


def test_a_heading_must_open_with_its_own_id(tmp_path: Path) -> None:
    def doc(document_id: str, heading: str, area: str = "x") -> str:
        return f"---\nid: {document_id}\ntitle: T\narea: {area}\nstatus: active\n---\n\n# {heading}\n"

    files = {
        "docs/behavior/capabilities/x/CAP-X-new.md": doc("CAP-X-new", "Capability [CAP-X-old] Title"),
        "docs/behavior/capabilities/x/CAP-X-own.md": doc("CAP-X-own", "Capability `CAP-X-own` later"),
        "docs/behavior/capabilities/x/CAP-X-ref.md": doc("CAP-X-ref", "Uses [UC-login] only"),
        "docs/behavior/usecases/x/UC-login.md": doc("UC-login", "[UC-login] Login, see [UC-other]"),
    }
    violations = check(RULE, tmp_path, files)
    assert [(v.file, v.message, v.fixable) for v in violations] == [
        (
            "docs/behavior/capabilities/x/CAP-X-new.md",
            "Heading does not open with the document's own ID CAP-X-new but names [CAP-X-old]",
            False,
        ),
        (
            "docs/behavior/capabilities/x/CAP-X-own.md",
            "Heading does not open with the document's own ID CAP-X-own but names [CAP-X-own]",
            False,
        ),
    ]
    check(RULE, tmp_path, fix=True)
    assert all(_read(tmp_path, path) == text for path, text in files.items())


def test_feedback_headings_must_open_with_their_own_id_inside_a_bundle_too(tmp_path: Path) -> None:
    def doc(document_id: str, heading: str) -> str:
        return f"---\nid: {document_id}\nstatus: open\n---\n\n# {heading}\n"

    files = {
        "specs/2026-10/20261014-zeta/spec.md": doc("SPEC-zeta", "Zeta replaces [SPEC-old-zeta]"),
        "specs/2026-10/20261014-zeta/feedback/late.md": doc("FB-late", "Friction [FB-late] late token"),
        "specs/2026-10/20261014-zeta/feedback/fine.md": doc("FB-fine", "[FB-fine] Fine, unlike [FB-late]"),
        "specs/2026-10/feedback/20261014-lane.md": doc("FB-lane", "Friction: `FB-lane` labelled"),
    }
    violations = check(RULE, tmp_path, files)
    assert [(v.file, v.message, v.fixable) for v in violations] == [
        (
            "specs/2026-10/20261014-zeta/feedback/late.md",
            "Heading does not open with the document's own ID FB-late but names [FB-late]",
            False,
        ),
        (
            "specs/2026-10/feedback/20261014-lane.md",
            "Heading does not open with the document's own ID FB-lane but names [FB-lane]",
            False,
        ),
    ], "only spec bundle files (spec, plan, tasks, reconcile) may label their heading or name another ID of their kind"


def test_dated_slugs_need_a_letter_in_their_first_segment(tmp_path: Path) -> None:
    def doc(document_id: str) -> str:
        return f"---\nid: {document_id}\ntitle: T\nstatus: draft\n---\n"

    files = {
        "docs/direction/decisions/2026-10/20261014-2024-budget.md": doc("ADR-2024-budget"),
        "docs/direction/decisions/2026-10/20261014-budget-2024.md": doc("ADR-budget-2024"),
        "specs/2026-10/20261014-20261006-foo/spec.md": doc("SPEC-20261006-foo"),
        "specs/2026-10/20261014-q4-plan/spec.md": doc("SPEC-q4-plan"),
        "specs/2026-10/20261014-q4-plan/feedback/2024-notes.md": doc("FB-2024-notes"),
        "specs/2026-10/feedback/20261014-001-review.md": doc("FB-001-review"),
    }
    violations = check(RULE, tmp_path, files)
    paths = sorted({v.file for v in violations if v.message.startswith("Invalid partition path")})
    assert paths == [
        "docs/direction/decisions/2026-10/20261014-2024-budget.md",
        "specs/2026-10/20261014-20261006-foo/spec.md",
        "specs/2026-10/20261014-q4-plan/feedback/2024-notes.md",
        "specs/2026-10/feedback/20261014-001-review.md",
    ]
    assert not any(
        v.file in ("docs/direction/decisions/2026-10/20261014-budget-2024.md", "specs/2026-10/20261014-q4-plan/spec.md")
        for v in violations
    )


def test_proposal_feedback_paths_identity_and_heading(tmp_path: Path) -> None:
    base = "docs/work/proposals/PROP-inspect/feedback"

    def fb(name: str, heading: str) -> str:
        return f"---\nid: FB-{name}\nstatus: open\n---\n# {heading}\n"

    write_files(
        tmp_path,
        {
            f"{base}/valid.md": fb("valid", "[FB-valid] Valid"),
            f"{base}/wrong.md": fb("other", "[FB-other] Wrong"),
            f"{base}/20261016-dated.md": fb("dated", "[FB-dated] Dated"),
            f"{base}/nested/deep.md": fb("deep", "[FB-deep] Deep"),
        },
    )
    violations = check(RULE, tmp_path)
    assert f"{base}/valid.md" not in {v.file for v in violations}
    assert _has(violations, f"{base}/wrong.md", 'Frontmatter id is "FB-other"')
    assert _has(violations, f"{base}/20261016-dated.md", "without a date")
    assert _has(violations, f"{base}/nested/deep.md", "Feedback must be stored at")
    check(RULE, tmp_path, fix=True)
    fixed = (tmp_path / base / "wrong.md").read_text()
    assert "id: FB-wrong" in fixed and "# [FB-wrong]" in fixed


_MILESTONE_PATH = (
    "Invalid partition path: Milestone needs a word-led slug at MS-{slug}.md under docs/work/roadmap/ or"
    " docs/packages/<name>/work/roadmap/ of a registered namespace (planned/active), or under docs/_archive/work/roadmap/ or"
    " docs/packages/<name>/_archive/work/roadmap/ (done/dropped)"
)


def _duplicated(document_id: str, *paths: str) -> str:
    return f"Identifier {document_id} is duplicated across {', '.join(paths)}"


def test_global_milestone_path_and_word_led_slug(tmp_path: Path) -> None:
    from devkit_agt.features.rules.services.testing import check

    files = {
        "docs/work/roadmap/MS-release-1-0.md": "---\nid: MS-release-1-0\n---\n# [MS-release-1-0] Release\n",
        "docs/work/roadmap/MS-2026-q4.md": "---\nid: MS-2026-q4\n---\n# [MS-2026-q4] Invalid\n",
        "docs/misplaced.md": "---\nid: MS-misplaced\n---\n# [MS-misplaced] Invalid\n",
    }
    assert _found(check(RULE, tmp_path, files)) == [
        ("docs/misplaced.md", 1, _MILESTONE_PATH),
        ("docs/work/roadmap/MS-2026-q4.md", 1, _MILESTONE_PATH),
    ]


def test_misplaced_path_remediation_names_each_kinds_location(tmp_path: Path) -> None:
    files = {
        "docs/misplaced.md": "---\nid: MS-misplaced\n---\n# [MS-misplaced] Invalid\n",
        "docs/work/roadmap/MS-2026-q4.md": "---\nid: MS-2026-q4\n---\n# [MS-2026-q4] Invalid\n",
        "docs/direction/decisions/ADR-0001-legacy.md": "---\nid: ADR-legacy\n---\n# [ADR-legacy] Legacy\n",
        "specs/feedback/loose.md": "---\nid: FB-loose\n---\n# [FB-loose] Loose\n",
        "docs/behavior/capabilities/CAP-AUTH-flat.md": "---\nid: CAP-AUTH-flat\n---\n# [CAP-AUTH-flat] Flat\n",
    }
    violations = check(RULE, tmp_path, files)
    remediations = {v.file: v.remediation for v in violations if v.message.startswith("Invalid partition path")}
    milestone = (
        "Rename or move the file to MS-{slug}.md under docs/work/roadmap/ or docs/packages/<name>/work/roadmap/ of a registered"
        " namespace for planned/active, or under docs/_archive/work/roadmap/ or docs/packages/<name>/_archive/work/roadmap/ for"
        " done/dropped (the ID is the file stem), then run `uv run devkit rules fix`"
    )
    dated = "Move the file to {YYYY-MM}/{YYYYMMDD}-{slug} with the decision or start date, then run `uv run devkit rules fix`"
    living = (
        "Rename or move the file to the required path (the ID is the file stem), then run `uv run devkit rules fix`"
    )
    assert remediations == {
        "docs/misplaced.md": milestone,
        "docs/work/roadmap/MS-2026-q4.md": milestone,
        "docs/direction/decisions/ADR-0001-legacy.md": dated,
        "specs/feedback/loose.md": dated,
        "docs/behavior/capabilities/CAP-AUTH-flat.md": living,
    }


@pytest.mark.contract("CAP-DOCS-document-model#historical-documents")
def test_historical_milestone_ids_require_explicit_target(tmp_path: Path) -> None:
    path = "docs/_archive/work/roadmap/MS-old.md"
    assert check(RULE, tmp_path, {path: "---\nid: MS-wrong\nstatus: done\n---\n# [MS-wrong] Old\n"}) == []
    assert _found(check(RULE, tmp_path, targets=[path])) == [
        (path, 1, 'Frontmatter id is "MS-wrong" but the path requires "MS-old"'),
        (path, 5, "Heading token [MS-wrong] does not match identifier MS-old"),
    ]


def test_fix_preserves_historical_milestones_when_current_ids_need_repair(tmp_path: Path) -> None:
    old = "docs/work/roadmap/MS-old.md"
    original = "---\nid: MS-retired\nstatus: done\n---\n# [MS-retired] Original\n"
    files = {
        old: original,
        "docs/work/roadmap/MS-live.md": "---\nid: MS-wrong\nstatus: active\n---\n# [MS-wrong] Live\n",
    }
    check(RULE, tmp_path, files, fix=True)
    assert (tmp_path / old).read_text() == original
    assert "id: MS-live" in (tmp_path / "docs/work/roadmap/MS-live.md").read_text()


def test_ux_documents_follow_the_living_spec_conventions(tmp_path: Path) -> None:
    root = "docs/packages/api"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        "docs/behavior/ux/account/UX-login.md": _living("UX-login", "account"),
        f"{root}/behavior/ux/account/UX-pick.md": _living("UX-pick", "account"),
        "docs/behavior/ux/UX-flat.md": _living("UX-flat"),
        "docs/behavior/ux/account/screen-login.md": _living("UX-screen-login", "account"),
        "docs/behavior/ux/account/UX-001.md": _living("UX-001", "account"),
        "docs/behavior/ux/billing/UX-pay.md": _living("UX-pay", "account"),
        "docs/behavior/ux/README.md": "# UX\n",
    }
    violations = check(RULE, tmp_path, files)
    assert sorted((v.file, v.message) for v in violations if not v.fixed) == [
        (
            "docs/behavior/ux/UX-flat.md",
            "Invalid partition path: UX document must be stored at docs/behavior/ux/{area}/UX-{slug}.md",
        ),
        (
            "docs/behavior/ux/account/UX-001.md",
            "Invalid partition path: file name must be UX-{slug} with a kebab-case slug that is not a sequence number:"
            " UX-001",
        ),
        (
            "docs/behavior/ux/account/screen-login.md",
            "Invalid partition path: file name must be UX-{slug} with a kebab-case slug that is not a sequence number:"
            " screen-login",
        ),
        ("docs/behavior/ux/billing/UX-pay.md", 'Frontmatter area is "account" but the directory requires "billing"'),
    ]
    area = next(v for v in violations if v.message.startswith("Frontmatter area"))
    assert area.fixable and "move the file to docs/behavior/ux/account/" in area.remediation
    assert _found(check(RULE, tmp_path, targets=["docs/behavior/ux/billing/UX-pay.md"], fix=True)) == []
    assert "area: billing\n" in _read(tmp_path, "docs/behavior/ux/billing/UX-pay.md")


def test_trailing_comments_are_not_part_of_header_values(tmp_path: Path) -> None:
    path = "docs/behavior/capabilities/core/CAP-CORE-login.md"
    text = (
        "---\nid: CAP-CORE-login  # stable id\ntitle: Login\nstatus: draft\n"
        "area: core              # Must match parent directory docs/behavior/capabilities/<area>/\n"
        "summary: Login.\n---\n# [CAP-CORE-login] Login\n"
    )
    assert check(RULE, tmp_path, {path: text}) == []


def test_fix_keeps_trailing_comments(tmp_path: Path) -> None:
    path = "docs/behavior/capabilities/core/CAP-CORE-login.md"
    text = (
        "---\r\nid: CAP-CORE-old  # stable id\r\ntitle: Login\r\n"
        "area: billing   # Must match parent directory\r\nsummary: '#1 # quoted'\r\n---\r\n# [CAP-CORE-login] Login\r\n"
    )
    check(RULE, tmp_path, {path: text}, fix=True)
    assert _read(tmp_path, path) == (
        "---\r\nid: CAP-CORE-login  # stable id\r\ntitle: Login\r\n"
        "area: core   # Must match parent directory\r\nsummary: '#1 # quoted'\r\n---\r\n# [CAP-CORE-login] Login\r\n"
    )
    assert check(RULE, tmp_path) == []


@pytest.mark.parametrize(
    ("directory", "status", "valid"),
    [
        ("docs/work/roadmap", "planned", True),
        ("docs/work/roadmap", "active", True),
        ("docs/_archive/work/roadmap", "done", True),
        ("docs/_archive/work/roadmap", "dropped", True),
        ("docs/_archive/work/roadmap", "active", False),
        ("docs/_archive/work/roadmap", "planned", False),
        ("docs/work/roadmap/_archive", "done", False),
        ("docs/work/roadmap/_archive", "dropped", False),
        ("docs/work/roadmap/_archive", "active", False),
        ("docs/work/roadmap/_archive", "planned", False),
        ("docs/work/roadmap", "done", False),
        ("docs/work/roadmap", "dropped", False),
        ("docs/work/roadmap/2026", "done", False),
        ("docs/work/roadmap/_archive/2026", "done", False),
        ("docs/_archive/work/roadmap/2026", "done", False),
        ("docs/packages/api/work/roadmap", "planned", True),
        ("docs/packages/api/work/roadmap", "active", True),
        ("docs/packages/api/work/roadmap", "done", False),
        ("docs/packages/api/work/roadmap", "dropped", False),
        ("docs/packages/api/_archive/work/roadmap", "done", True),
        ("docs/packages/api/_archive/work/roadmap", "dropped", True),
        ("docs/packages/api/_archive/work/roadmap", "planned", False),
        ("docs/packages/api/_archive/work/roadmap", "active", False),
        ("docs/packages/api/work/roadmap/_archive", "done", False),
        ("docs/packages/api/work/roadmap/_archive", "dropped", False),
        ("docs/packages/api/work/roadmap/_archive", "planned", False),
        ("docs/packages/api/work/roadmap/_archive", "active", False),
        ("docs/packages/api/work/roadmap/2026", "done", False),
        ("docs/packages/web/work/roadmap", "planned", False),
        ("docs/packages/web/_archive/work/roadmap", "done", False),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_milestone_status_location_pairs(tmp_path: Path, directory: str, status: str, valid: bool) -> None:
    path = f"{directory}/MS-example.md"
    original = f"---\nid: MS-example\nstatus: {status}\n---\n# [MS-example] Example\n"
    files = {path: original, ".devkit/config.toml": _namespaces("api")}
    if "roadmap/_archive" in directory:
        with pytest.raises(RulesRunError, match="Old document path"):
            check(RULE, tmp_path, files, targets=[path], fix=True)
        violations = check(RULE, tmp_path, targets=[path])
    else:
        violations = check(RULE, tmp_path, files, targets=[path], fix=True)
    assert bool([v for v in violations if not v.fixed]) is not valid
    assert not any(v.fixable for v in violations)
    assert (tmp_path / path).read_text() == original
    assert len(list((tmp_path / "docs").rglob("MS-*.md"))) == 1


def test_archived_metadata_repair_and_cross_location_identity_collision(tmp_path: Path) -> None:
    archive = "docs/_archive/work/roadmap/MS-example.md"
    check(
        RULE,
        tmp_path,
        {archive: "---\nid: MS-wrong\nstatus: done\n---\n# [MS-wrong] Example\n"},
        targets=[archive],
        fix=True,
    )
    assert "id: MS-wrong" in (tmp_path / archive).read_text()  # Existing historical fix exclusion remains.
    (tmp_path / archive).write_text("---\nid: MS-example\nstatus: done\n---\n# [MS-example] Example\n")
    root = "docs/work/roadmap/MS-example.md"
    violations = check(
        RULE,
        tmp_path,
        {root: "---\nid: MS-example\nstatus: active\n---\n# [MS-example] Example\n"},
        targets=[root, archive],
    )
    message = _duplicated("MS-example", root, archive)
    assert _found(violations) == [(archive, 1, message), (root, 1, message)]


@pytest.mark.parametrize(
    "path",
    [
        "docs/packages/api/work/roadmap/2026/MS-example.md",
        "docs/packages/api/_archive/work/roadmap/2026/MS-example.md",
        "docs/packages/web/work/roadmap/MS-example.md",
        "docs/packages/web/_archive/work/roadmap/MS-example.md",
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_misplaced_namespace_milestone_names_both_roots(tmp_path: Path, path: str) -> None:
    original = "---\nid: MS-example\nstatus: active\n---\n# [MS-example] Example\n"
    files = {path: original, ".devkit/config.toml": _namespaces("api")}
    violations = [v for v in check(RULE, tmp_path, files, targets=[path], fix=True) if not v.fixed]
    assert [v.file for v in violations] == [path]
    assert violations[0].message.startswith("Invalid partition path")
    for text in (violations[0].message, violations[0].remediation):
        assert "docs/work/roadmap/" in text and "docs/packages/<name>/work/roadmap/" in text
        assert "docs/_archive/work/roadmap/" in text and "docs/packages/<name>/_archive/work/roadmap/" in text
    assert violations[0].message == (
        "Invalid partition path: Milestone needs a word-led slug at MS-{slug}.md under docs/work/roadmap/ or"
        " docs/packages/<name>/work/roadmap/ of a registered namespace (planned/active), or under docs/_archive/work/roadmap/ or"
        " docs/packages/<name>/_archive/work/roadmap/ (done/dropped)"
    )
    assert violations[0].remediation == (
        "Rename or move the file to MS-{slug}.md under docs/work/roadmap/ or docs/packages/<name>/work/roadmap/ of a registered"
        " namespace for planned/active, or under docs/_archive/work/roadmap/ or docs/packages/<name>/_archive/work/roadmap/ for"
        " done/dropped (the ID is the file stem), then run `uv run devkit rules fix`"
    )
    assert (tmp_path / path).read_text() == original


def test_namespace_archived_metadata_repair_and_cross_location_identity_collision(tmp_path: Path) -> None:
    config = {".devkit/config.toml": _namespaces("api")}
    archive = "docs/packages/api/_archive/work/roadmap/MS-example.md"
    check(
        RULE,
        tmp_path,
        config | {archive: "---\nid: MS-wrong\nstatus: done\n---\n# [MS-wrong] Example\n"},
        targets=[archive],
        fix=True,
    )
    assert "id: MS-wrong" in (tmp_path / archive).read_text()  # Historical fix exclusion holds in a namespace.
    (tmp_path / archive).write_text("---\nid: MS-example\nstatus: done\n---\n# [MS-example] Example\n")
    root = "docs/work/roadmap/MS-example.md"
    violations = check(
        RULE,
        tmp_path,
        {root: "---\nid: MS-example\nstatus: active\n---\n# [MS-example] Example\n"},
        targets=[root, archive],
    )
    message = _duplicated("MS-example", root, archive)
    assert _found(violations) == [(archive, 1, message), (root, 1, message)]


def _milestone(document_id: str, status: str, header: str = "") -> str:
    return (
        f"---\nid: {document_id}\ntitle: {document_id}\nstatus: {status}\ncreated_at: 2026-11-04\n"
        f"summary: An English summary of {document_id}.\n{header}---\n# [{document_id}] {document_id}\n"
    )


def test_monorepo_namespace_milestones_pass_with_a_cross_namespace_edge(tmp_path: Path) -> None:
    files = {
        ".devkit/config.toml": _namespaces("api"),
        "docs/packages/api/work/roadmap/MS-api-launch.md": _milestone("MS-api-launch", "planned"),
        "docs/packages/api/_archive/work/roadmap/MS-api-done.md": _milestone("MS-api-done", "done"),
        "docs/work/roadmap/MS-foundation.md": _milestone("MS-foundation", "planned", "depends_on: [MS-api-launch]\n"),
    }
    assert check(RULE, tmp_path, files) == []
    assert check(RULE, tmp_path, targets=list(files)) == []


def _role(identifier: str, area: str | None = "core", extra: str = "", body: str = "") -> str:
    """A formal role document with ``area: <area>`` (none when ``area`` is ``None``)."""
    area_line = f"area: {area}\n" if area is not None else ""
    return (
        f'---\nid: {identifier}\ntitle: Sample\nstatus: active\nsummary: "Sample."\n{area_line}{extra}---\n'
        f"# [{identifier}] Sample\n{body}"
    )


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
def test_design_bundles_and_domain_areas_pass_in_every_docs_root(tmp_path: Path, root: str) -> None:
    files = {
        ".devkit/config.toml": _namespaces("api"),
        f"{root}/system/designs/README.md": "# Designs\n",
        f"{root}/system/designs/core/README.md": "# Core designs\n",
        f"{root}/system/designs/core/DESIGN-x/design.md": _role("DESIGN-x", body="[Data](data.csv)\n"),
        f"{root}/system/designs/core/DESIGN-x/README.md": "# Bundle readme without a parent name\n",
        f"{root}/system/designs/core/DESIGN-x/data.csv": "a,b\n",
        f"{root}/system/designs/core/DESIGN-x/notes.md": "# Notes\nSupport for `DESIGN-x`.\n",
        f"{root}/system/designs/core/DESIGN-x/examples/deep/example.md": "# Example\nDESIGN-x worked example.\n",
        f"{root}/system/designs/core/DESIGN-x/examples/deep/image.png": "png",
        f"{root}/system/domain/README.md": "# Domain\n",
        f"{root}/system/domain/delivery/README.md": "# Delivery\n",
        f"{root}/system/domain/delivery/DOMAIN-y.md": _role("DOMAIN-y", area="delivery"),
        f"{root}/system/domain/delivery/DOMAIN-y/artifacts/table.csv": "a,b\n",
        f"{root}/system/domain/delivery/DOMAIN-y/artifacts/table.md": "# Table\nSupport for `DOMAIN-y`.\n",
        f"{root}/reference/operations/OPS-z.md": _role("OPS-z", area=None),
    }
    assert _found(check(RULE, tmp_path, files)) == []


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
@pytest.mark.contract("CAP-DOCS-documentation-ownership#formal-standing")
def test_design_and_domain_path_errors(tmp_path: Path, root: str) -> None:
    write_files(tmp_path, {".devkit/config.toml": _namespaces("api")})
    design_issue = f"Invalid partition path: Design must be stored at {root}/system/designs/{{area}}/DESIGN-{{word-led-slug}}/design.md"
    domain_issue = (
        f"Invalid partition path: Domain must be stored at {root}/system/domain/{{area}}/DOMAIN-{{word-led-slug}}.md"
    )
    cases = {
        f"{root}/system/designs/DESIGN-flat.md": (_role("DESIGN-flat"), design_issue),
        f"{root}/system/designs/core/DESIGN-file.md": (_role("DESIGN-file"), design_issue),
        f"{root}/system/designs/DESIGN-noarea/design.md": (_role("DESIGN-noarea"), design_issue),
        f"{root}/system/designs/core/DESIGN-Bad/design.md": (_role("DESIGN-Bad"), design_issue),
        f"{root}/system/domain/DOMAIN-flat.md": (_role("DOMAIN-flat"), domain_issue),
    }
    for path, (text, message) in cases.items():
        assert _found(check(RULE, tmp_path, {path: text})) == [(path, 1, message)], path
        (tmp_path / path).unlink()
    # A bundle whose directory and id differ, and an area other than the area directory, are fixable.
    anchor = f"{root}/system/designs/core/DESIGN-x/design.md"
    domain = f"{root}/system/domain/delivery/DOMAIN-y.md"
    files = {anchor: _role("DESIGN-other", area="elsewhere"), domain: _role("DOMAIN-y", area="core")}
    found = check(RULE, tmp_path, files)
    assert _found(found) == [
        (anchor, 1, 'Frontmatter id is "DESIGN-other" but the path requires "DESIGN-x"'),
        (anchor, 1, 'Frontmatter area is "elsewhere" but the directory requires "core"'),
        (anchor, 8, "Heading token [DESIGN-other] does not match identifier DESIGN-x"),
        (anchor, 8, "Role heading must be # [ID] title matching frontmatter"),
        (domain, 1, 'Frontmatter area is "core" but the directory requires "delivery"'),
    ]
    remediation = next(v.remediation for v in found if v.file == anchor and "area" in v.message)
    assert remediation.endswith(f"(or move the bundle directory to {root}/system/designs/elsewhere/)")


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
@pytest.mark.contract("CAP-DOCS-documentation-ownership#supporting-artifacts")
def test_bundle_strays_and_orphans(tmp_path: Path, root: str) -> None:
    bundle = f"{root}/system/designs/core/DESIGN-x"
    write_files(tmp_path, {".devkit/config.toml": _namespaces("api"), f"{bundle}/design.md": _role("DESIGN-x")})
    stray = "Invalid partition path: identified Markdown inside a DESIGN bundle is a stray; only its design.md anchor carries an ID"
    for path, text in {
        f"{bundle}/detail.md": _role("DESIGN-detail"),
        f"{bundle}/nested/DESIGN-inner/design.md": _role("DESIGN-inner"),
        f"{bundle}/deep/er/note.md": "# [DESIGN-note] Note\nDESIGN-x\n",
        f"{bundle}/record.md": "---\nreconcile_id: REC-x\n---\n# Record\nDESIGN-x\n",
    }.items():
        found = [v for v in check(RULE, tmp_path, {path: text}) if v.file == path]
        assert [(v.message, v.remediation) for v in found] == [
            (
                stray,
                f"Promote it to a peer bundle {root}/system/designs/{{area}}/DESIGN-{{slug}}/design.md with its own ID, or"
                " remove its ID and name the parent DESIGN-x in its text",
            )
        ], path
        (tmp_path / path).unlink()
    unnamed = f"{bundle}/sub/plain.md"
    assert _found(check(RULE, tmp_path, {unnamed: "# Plain\n"})) == [
        (unnamed, 1, "Invalid partition path: role artifact must name its canonical parent in its text")
    ]
    (tmp_path / unnamed).unlink()
    orphan = "Invalid partition path: bundle has no eligible design.md anchor whose ID is the bundle directory name"
    files = {
        f"{root}/system/designs/core/DESIGN-orphan/data.csv": "a,b\n",
        f"{root}/system/designs/core/DESIGN-orphan/notes.md": "# Notes\nDESIGN-orphan\n",
        f"{root}/system/designs/core/DESIGN-orphan/README.md": "# Readme\n",
    }
    assert sorted(_found(check(RULE, tmp_path, files))) == [(path, 1, orphan) for path in sorted(files)]


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
@pytest.mark.contract("CAP-DOCS-documentation-ownership#supporting-artifacts")
def test_a_readme_under_domain_artifacts_is_supporting_markdown(tmp_path: Path, root: str) -> None:
    artifacts = f"{root}/system/domain/core/DOMAIN-x/artifacts"
    write_files(
        tmp_path,
        {".devkit/config.toml": _namespaces("api"), f"{root}/system/domain/core/DOMAIN-x.md": _role("DOMAIN-x")},
    )
    readme = f"{artifacts}/README.md"
    assert _found(check(RULE, tmp_path, {readme: "---\nid: DOMAIN-zz\n---\n# Readme\nDOMAIN-x\n"})) == [
        (
            readme,
            1,
            "Invalid partition path: role artifact must be ID-free; promote independent Markdown to a canonical peer",
        )
    ]
    assert _found(check(RULE, tmp_path, {readme: "# Readme\n"})) == [
        (readme, 1, "Invalid partition path: role artifact must name its canonical parent in its text")
    ]
    assert _found(check(RULE, tmp_path, {readme: "# Readme\nSupport for `DOMAIN-x`.\n"})) == []
    # Under a misnamed owner directory the parent-naming problem is reported, as at any other support file.
    misnamed = f"{root}/system/domain/core/notes/artifacts/README.md"
    assert _found(check(RULE, tmp_path, {misnamed: "# Readme\n"})) == [
        (misnamed, 1, "Invalid partition path: role artifact needs a same-kind canonical parent ID directory")
    ]


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
@pytest.mark.contract("CAP-DOCS-documentation-ownership#supporting-artifacts")
def test_binary_files_off_the_role_grammar_are_reported(tmp_path: Path, root: str) -> None:
    accepted = {
        ".devkit/config.toml": _namespaces("api"),
        f"{root}/system/designs/core/DESIGN-x/design.md": _role("DESIGN-x", body="[Data](data.csv)\n"),
        f"{root}/system/designs/core/DESIGN-x/data.csv": "a,b\n",
        f"{root}/system/domain/core/DOMAIN-y.md": _role("DOMAIN-y"),
        f"{root}/system/domain/core/DOMAIN-y/artifacts/a.png": "png",
        f"{root}/reference/operations/OPS-z.md": _role("OPS-z", area=None),
        f"{root}/reference/operations/OPS-z/artifacts/b.png": "png",
        f"{root}/system/designs/.gitkeep": "",
        f"{root}/system/domain/core/.gitkeep": "",
        f"{root}/reference/operations/.gitkeep": "",
    }
    assert _found(check(RULE, tmp_path, accepted)) == []
    flat = f"{root}/system/domain/DOMAIN-y/artifacts/a.png"
    found = [v for v in check(RULE, tmp_path, {flat: "png"}) if v.file == flat]
    assert [(v.message, v.remediation) for v in found] == [
        (
            f"Invalid partition path: file under {root}/system/domain/ fits no DOMAIN document or support path",
            f"Move it to {root}/system/domain/{{area}}/DOMAIN-y/artifacts/ beside {root}/system/domain/{{area}}/DOMAIN-y.md, or"
            " remove it",
        )
    ]
    (tmp_path / flat).unlink()
    loose = {
        f"{root}/system/designs/loose.png": "DESIGN",
        f"{root}/system/designs/core/loose.png": "DESIGN",
        f"{root}/system/domain/core/loose.png": "DOMAIN",
        f"{root}/system/domain/core/DOMAIN-y/other/c.png": "DOMAIN",
        f"{root}/reference/operations/OPS-z/other/b.png": "OPS",
    }
    found = check(RULE, tmp_path, dict.fromkeys(loose, "png"))
    directories = {"DESIGN": "system/designs", "DOMAIN": "system/domain", "OPS": "reference/operations"}
    assert sorted(_found(found)) == sorted(
        (
            path,
            1,
            f"Invalid partition path: file under {root}/{directories[prefix]}/ fits no {prefix} document or support path",
        )
        for path, prefix in loose.items()
    )


def test_bundle_fix_writes_the_directory_id_and_area_without_moving_files(tmp_path: Path) -> None:
    anchor = "docs/system/designs/core/DESIGN-x/design.md"
    domain = "docs/system/domain/delivery/DOMAIN-y.md"
    files = {
        anchor: '---\nid: DESIGN-old\ntitle: Sample\nstatus: active\nsummary: "S."\narea: stale\n---\n# [DESIGN-old] Sample\n',
        domain: '---\nid: DOMAIN-y\ntitle: Sample\nstatus: active\nsummary: "S."\n---\n# [DOMAIN-y] Sample\n',
    }
    assert _found(check(RULE, tmp_path, files, fix=True)) == []
    assert _read(tmp_path, anchor).startswith(
        '---\nid: DESIGN-x\ntitle: Sample\nstatus: active\nsummary: "S."\narea: core\n'
    )
    assert "# [DESIGN-x] Sample" in _read(tmp_path, anchor)
    assert _read(tmp_path, domain).startswith("---\nid: DOMAIN-y\narea: delivery\n")
    assert sorted(p.relative_to(tmp_path).as_posix() for p in (tmp_path / "docs").rglob("*.md")) == sorted(files)


ROOTS = ["docs", "docs/packages/api"]
_DIRECTORIES = "behavior/capabilities/, behavior/usecases/, behavior/ux/, system/architecture/, work/roadmap/, system/designs/, system/domain/, reference/operations/, direction/invariants/"


def _capability(identifier: str, status: str, area: str = "a") -> str:
    return f"---\nid: {identifier}\ntitle: X\narea: {area}\nstatus: {status}\n---\n# [CAP-A-x] X\n"


def _placement_free(violations: list[Violation]) -> list[tuple[int, str, bool]]:
    """``(line, message, fixable)`` of every remaining finding but placement; remediations name the location."""
    return sorted(
        (v.line, v.message, v.fixable) for v in violations if not v.message.startswith("Status ") and not v.fixed
    )


def _placements(violations: list[Violation]) -> list[Violation]:
    return [v for v in violations if not v.fixed and v.message.startswith("Status ")]


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract("CAP-GOV-spec-rules#archive-scope", "CAP-DOCS-document-model#logical-path")
def test_an_archived_document_gets_the_in_place_findings_and_fixes(tmp_path: Path, root: str) -> None:
    config = {".devkit/config.toml": _namespaces("api")}
    current = f"{root}/behavior/capabilities/a/CAP-A-x.md"
    archived = f"{root}/_archive/behavior/capabilities/a/CAP-A-x.md"
    text = _capability("CAP-A-wrong", "retired", area="b")
    in_place = check(RULE, tmp_path, config | {current: text})
    (tmp_path / current).unlink()
    found = check(RULE, tmp_path, {archived: text})
    assert {v.file for v in found} == {archived}
    assert not any(v.message.startswith("Status ") for v in found)
    assert _placement_free(found) == _placement_free(in_place)
    assert [(v.message, v.fixable) for v in found if "id is" in v.message] == [
        ('Frontmatter id is "CAP-A-wrong" but the path requires "CAP-A-x"', True)
    ]
    area = next(v for v in found if v.message.startswith("Frontmatter area"))
    assert area.remediation.endswith(f"(or move the file to {root}/_archive/behavior/capabilities/b/)")
    assert _found(check(RULE, tmp_path, fix=True)) == []
    assert _read(tmp_path, archived).startswith("---\nid: CAP-A-x\ntitle: X\narea: a\nstatus: retired\n")
    assert sorted(p.relative_to(tmp_path).as_posix() for p in (tmp_path / "docs").rglob("*.md")) == [archived]


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract("CAP-GOV-spec-rules#archive-scope")
def test_an_archived_path_off_the_grammar_names_its_archive_location(tmp_path: Path, root: str) -> None:
    flat = f"{root}/_archive/behavior/capabilities/CAP-A-flat.md"
    files = {".devkit/config.toml": _namespaces("api"), flat: _capability("CAP-A-flat", "retired")}
    assert _found(check(RULE, tmp_path, files)) == [
        (
            flat,
            1,
            f"Invalid partition path: Capability must be stored at {root}/_archive/behavior/capabilities/{{area}}/"
            "CAP-{AREA}-{slug}.md",
        )
    ]


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract("CAP-GOV-spec-rules#archive-scope", "CAP-DOCS-document-model#logical-path")
def test_archived_role_support_stays_owned_by_its_anchor(tmp_path: Path, root: str) -> None:
    archive = f"{root}/_archive"
    bundle = f"{archive}/system/designs/core/DESIGN-x"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        f"{bundle}/design.md": _role("DESIGN-x", body="[Data](data.csv)\n").replace("active", "retired"),
        f"{bundle}/data.csv": "a,b\n",
        f"{bundle}/notes.md": "# Notes\nSupport for `DESIGN-x`.\n",
        f"{bundle}/README.md": "# Bundle readme\n",
        f"{archive}/system/domain/core/DOMAIN-y.md": _role("DOMAIN-y").replace("active", "retired"),
        f"{archive}/system/domain/core/DOMAIN-y/artifacts/table.csv": "a,b\n",
        f"{archive}/system/domain/core/DOMAIN-y/artifacts/table.md": "# Table\nSupport for `DOMAIN-y`.\n",
        f"{archive}/reference/operations/OPS-z.md": _role("OPS-z", area=None).replace("active", "retired"),
        f"{archive}/reference/operations/OPS-z/artifacts/b.png": "png",
    }
    assert _found(check(RULE, tmp_path, files)) == []
    stray = f"{bundle}/detail.md"
    found = [v for v in check(RULE, tmp_path, {stray: _role("DESIGN-detail")}) if v.file == stray]
    assert [v.remediation for v in found] == [
        f"Promote it to a peer bundle {archive}/system/designs/{{area}}/DESIGN-{{slug}}/design.md with its own ID, or"
        " remove its ID and name the parent DESIGN-x in its text"
    ]
    (tmp_path / stray).unlink()
    orphan = f"{archive}/system/designs/core/DESIGN-gone/data.csv"
    assert _found(check(RULE, tmp_path, {orphan: "a,b\n"})) == [
        (
            orphan,
            1,
            "Invalid partition path: bundle has no eligible design.md anchor whose ID is the bundle directory name",
        )
    ]
    (tmp_path / orphan).unlink()
    loose = f"{archive}/system/domain/core/loose.png"
    assert _found(check(RULE, tmp_path, {loose: "png"})) == [
        (
            loose,
            1,
            f"Invalid partition path: file under {archive}/system/domain/ fits no DOMAIN document or support path",
        )
    ]


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract("CAP-GOV-spec-rules#archive-scope")
def test_an_id_shared_across_the_archive_boundary_is_a_duplicate(tmp_path: Path, root: str) -> None:
    current = f"{root}/behavior/capabilities/a/CAP-A-x.md"
    archived = f"{root}/_archive/behavior/capabilities/a/CAP-A-x.md"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        current: _capability("CAP-A-x", "active"),
        archived: _capability("CAP-A-x", "retired"),
    }
    duplicate = f"Identifier CAP-A-x is duplicated across {current}, {archived}"
    assert sorted(_found(check(RULE, tmp_path, files))) == sorted([(current, 1, duplicate), (archived, 1, duplicate)])


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract(
    "CAP-GOV-spec-rules#placement-by-status",
    "CAP-DOCS-document-model#archive-placement",
    "CAP-DOCS-document-model#current-placement",
)
def test_placement_disagreeing_with_status_is_reported_in_both_directions(tmp_path: Path, root: str) -> None:
    retired = f"{root}/behavior/capabilities/a/CAP-A-old.md"
    active = f"{root}/_archive/behavior/capabilities/a/CAP-A-live.md"
    milestone = f"{root}/_archive/work/roadmap/MS-next.md"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        retired: _capability("CAP-A-old", " Retired").replace("[CAP-A-x]", "[CAP-A-old]"),
        active: _capability("CAP-A-live", "active", area="b").replace("[CAP-A-x]", "[CAP-A-live]"),
        milestone: "---\nid: MS-next\nstatus: planned\n---\n# [MS-next] Next\n",
    }
    found = check(RULE, tmp_path, files)
    placements = {v.file: v for v in found if v.message.startswith("Status ")}
    assert {file: v.message for file, v in placements.items()} == {
        retired: f'Status "retired" requires the archive: expected {root}/_archive/behavior/capabilities/a/CAP-A-old.md',
        active: f'Status "active" requires a location outside the archive: expected {root}/behavior/capabilities/a/CAP-A-live.md',
        milestone: f'Status "planned" requires a location outside the archive: expected {root}/work/roadmap/MS-next.md',
    }
    assert not any(v.fixable for v in placements.values())
    assert placements[retired].remediation == (
        f"Move the file to {root}/_archive/behavior/capabilities/a/CAP-A-old.md with `git mv` in the change that sets the"
        " status, repairing its links there, or correct the status; `uv run devkit rules fix` never moves a file"
    )
    # The file's other findings are still reported: the area of the active capability. The milestone is on the
    # milestone layout, so its placement is its only finding.
    assert _has(found, active, 'Frontmatter area is "b" but the directory requires "a"')
    assert [v.message for v in found if v.file == milestone] == [placements[milestone].message]
    check(RULE, tmp_path, fix=True)
    assert sorted(p.relative_to(tmp_path).as_posix() for p in (tmp_path / "docs").rglob("*.md")) == sorted(
        [retired, active, milestone]
    )
    assert "area: a\n" in _read(tmp_path, active)
    assert sorted(v.file for v in _placements(check(RULE, tmp_path))) == sorted([retired, active, milestone])


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract("CAP-GOV-spec-rules#placement-by-status", "CAP-DOCS-document-model#archive-placement")
def test_a_design_bundle_is_placed_by_its_anchor(tmp_path: Path, root: str) -> None:
    bundle = f"{root}/system/designs/core/DESIGN-x"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        f"{bundle}/design.md": _role("DESIGN-x").replace("active", "retired"),
        f"{bundle}/data.csv": "a,b\n",
        f"{root}/system/domain/core/DOMAIN-y.md": _role("DOMAIN-y").replace("active", "retired"),
    }
    found = check(RULE, tmp_path, files)
    assert [(v.file, v.message, v.remediation) for v in found] == [
        (
            f"{bundle}/design.md",
            f'Status "retired" requires the archive: expected {root}/_archive/system/designs/core/DESIGN-x/design.md',
            f"Move the bundle directory to {root}/_archive/system/designs/core/DESIGN-x/ with `git mv` in the change that"
            " sets the status, repairing its links there, or correct the status; `uv run devkit rules fix` never"
            " moves a file",
        ),
        (
            f"{root}/system/domain/core/DOMAIN-y.md",
            f'Status "retired" requires the archive: expected {root}/_archive/system/domain/core/DOMAIN-y.md',
            f"Move the file and any DOMAIN-y/artifacts/ subtree to {root}/_archive/system/domain/core/DOMAIN-y.md with"
            " `git mv` in the change that sets the status, repairing its links there, or correct the status;"
            " `uv run devkit rules fix` never moves a file",
        ),
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#placement-by-status", "CAP-DOCS-document-model#archive-placement")
def test_placement_is_reported_beside_a_path_issue(tmp_path: Path) -> None:
    flat = "docs/behavior/capabilities/CAP-A-flat.md"
    found = _found(check(RULE, tmp_path, {flat: _capability("CAP-A-flat", "retired")}))
    assert found == [
        (flat, 1, 'Status "retired" requires the archive: expected docs/_archive/behavior/capabilities/CAP-A-flat.md'),
        (
            flat,
            1,
            "Invalid partition path: Capability must be stored at docs/behavior/capabilities/{area}/CAP-{AREA}-{slug}.md",
        ),
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#placement-by-status", "CAP-DOCS-document-model#archive-directories")
def test_documents_outside_the_archivable_directories_are_misplaced(tmp_path: Path) -> None:
    decision = "docs/_archive/direction/decisions/2026-12/20261207-x.md"
    package = "docs/_archive/packages/pkg/capabilities/a/CAP-A-x.md"
    namespaced = "docs/packages/pkg/_archive/notes/CAP-A-y.md"
    files = {
        ".devkit/config.toml": _namespaces("pkg"),
        decision: "---\nid: ADR-x\nstatus: accepted\n---\n# [ADR-x] X\n",
        package: _capability("CAP-A-x", "retired"),
        namespaced: _capability("CAP-A-y", "retired").replace("[CAP-A-x]", "[CAP-A-y]"),
    }
    found = check(RULE, tmp_path, files)
    issue = (
        "Invalid partition path: document is misplaced under the archive {archive}/, which holds only " + _DIRECTORIES
    )
    assert sorted((v.file, v.message, v.fixable) for v in found) == sorted(
        [
            (decision, issue.format(archive="docs/_archive"), False),
            (package, issue.format(archive="docs/_archive"), False),
            (namespaced, issue.format(archive="docs/packages/pkg/_archive"), False),
        ]
    )
    remediation = next(v.remediation for v in found if v.file == namespaced)
    assert remediation == (
        "Move the file with `git mv` to its kind's location under docs/packages/pkg/ (a retired Living Spec document"
        " to docs/packages/pkg/_archive/<kind directory>/), or remove it; `uv run devkit rules fix` never moves a file"
    )
    check(RULE, tmp_path, fix=True)
    assert all((tmp_path / path).is_file() for path in (decision, package, namespaced))


@pytest.mark.contract("CAP-GOV-spec-rules#archive-scope")
def test_an_unregistered_package_archive_stays_a_plain_directory(tmp_path: Path) -> None:
    path = "docs/packages/web/_archive/behavior/capabilities/a/CAP-A-x.md"
    assert (
        check(RULE, tmp_path, {".devkit/config.toml": _namespaces("api"), path: _capability("CAP-A-x", "active")}) == []
    )


def _milestone_heading(document_id: str, status: str, heading: str) -> str:
    """A milestone whose first H1 token names ``heading`` instead of its ID."""
    return _milestone(document_id, status).replace(f"# [{document_id}]", f"# [{heading}]")


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract(
    "CAP-GOV-spec-rules#milestone-placement-errors", "CAP-DOCS-document-model#milestone-archive-placement"
)
def test_milestone_placement_errors_are_reported_whenever_targeted(tmp_path: Path, root: str) -> None:
    from devkit_docs.features.documents import DocumentIndex

    archived = f"{root}/_archive/work/roadmap/MS-archived.md"
    legacy = f"{root}/work/roadmap/_archive/MS-legacy.md"
    left = f"{root}/work/roadmap/MS-left.md"
    active = f"{root}/work/roadmap/MS-live.md"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        archived: _milestone_heading("MS-archived", "done", "MS-stale"),
        legacy: _milestone_heading("MS-legacy", "dropped", "MS-stale"),
        left: _milestone("MS-left", "done"),
        active: _milestone_heading("MS-live", "active", "MS-other"),
    }
    found = check(RULE, tmp_path, files)
    assert sorted((v.file, v.message, v.fixable) for v in found) == sorted(
        [
            (legacy, "Invalid partition path: milestone is under the previous archive", False),
            (left, f'Status "done" requires the archive: expected {root}/_archive/work/roadmap/MS-left.md', False),
            (active, "Heading token [MS-other] does not match identifier MS-live", True),
        ]
    )
    assert f"{root}/_archive/work/roadmap/MS-legacy.md" in next(v.remediation for v in found if v.file == legacy)
    indexed = {document.path for document in DocumentIndex.load(tmp_path).documents}
    assert {archived, left, active} <= indexed
    assert legacy not in indexed
    # A run touching only the active milestone reports only its finding.
    assert _found(check(RULE, tmp_path, targets=[active])) == [
        (active, 8, "Heading token [MS-other] does not match identifier MS-live")
    ]
    assert [v.message for v in check(RULE, tmp_path, targets=[legacy])] == [
        "Invalid partition path: milestone is under the previous archive"
    ]
    assert "Heading token [MS-stale] does not match identifier MS-archived" in [
        v.message for v in check(RULE, tmp_path, targets=[archived])
    ]
    with pytest.raises(RulesRunError, match="Old document path"):
        check(RULE, tmp_path, fix=True)
    assert all((tmp_path / path).read_text() == files[path] for path in files)
    moved = f"{root}/_archive/work/roadmap/MS-legacy.md"
    (tmp_path / legacy).rename(tmp_path / moved)
    check(RULE, tmp_path, fix=True)
    assert all((tmp_path / path).read_text() == files[path] for path in (archived, left))
    assert (tmp_path / moved).read_text() == files[legacy]
    assert "# [MS-live] " in _read(tmp_path, active)
    assert sorted(p.relative_to(tmp_path).as_posix() for p in (tmp_path / "docs").rglob("MS-*.md")) == sorted(
        [archived, moved, left, active]
    )


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract("CAP-GOV-spec-rules#milestone-placement-errors")
def test_a_done_milestone_sharing_an_id_across_the_archive_boundary_is_a_duplicate(tmp_path: Path, root: str) -> None:
    current = f"{root}/work/roadmap/MS-dup.md"
    archived = f"{root}/_archive/work/roadmap/MS-dup.md"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        current: _milestone("MS-dup", "active"),
        archived: _milestone("MS-dup", "done"),
    }
    duplicate = f"Identifier MS-dup is duplicated across {current}, {archived}"
    assert sorted(_found(check(RULE, tmp_path, files))) == sorted([(current, 1, duplicate), (archived, 1, duplicate)])
    assert _found(check(RULE, tmp_path, targets=[current])) == [(current, 1, duplicate)]


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.parametrize("archive", ["_archive/work/roadmap", "work/roadmap/_archive"])
@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_a_planned_milestone_under_an_archive_names_its_roadmap(tmp_path: Path, root: str, archive: str) -> None:
    path = f"{root}/{archive}/MS-next.md"
    files = {".devkit/config.toml": _namespaces("api"), path: _milestone("MS-next", "planned")}
    found = check(RULE, tmp_path, files)
    if archive == "work/roadmap/_archive":
        [issue] = found
        assert issue.file == path and not issue.fixable
        assert f"{root}/work/roadmap/MS-next.md" in issue.remediation
        return
    assert [(v.file, v.message, v.fixable) for v in found] == [
        (
            path,
            f'Status "planned" requires a location outside the archive: expected {root}/work/roadmap/MS-next.md',
            False,
        )
    ]


@pytest.mark.parametrize("root", ROOTS)
@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_reopening_moves_a_milestone_back_and_passes(tmp_path: Path, root: str) -> None:
    archived = f"{root}/_archive/work/roadmap/MS-again.md"
    reopened = f"{root}/work/roadmap/MS-again.md"
    files = {
        ".devkit/config.toml": _namespaces("api"),
        archived: _milestone("MS-again", "done"),
        "docs/work/roadmap/MS-next.md": _milestone("MS-next", "planned", "depends_on: [MS-again]\n"),
    }
    assert check(RULE, tmp_path, files) == []
    (tmp_path / reopened).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / archived).rename(tmp_path / reopened)
    (tmp_path / reopened).write_text(_milestone("MS-again", "active"))
    assert check(RULE, tmp_path) == []
    assert check(RULE, tmp_path, targets=[reopened]) == []


def test_hidden_files_and_directories_are_ignored(tmp_path: Path) -> None:
    files = {
        "docs/behavior/capabilities/core/.CAP-CORE-ghost.md": "---\nid: CAP-CORE-other\n---\n# Draft\nSee UC-010\n",
        "docs/behavior/capabilities/core/.drafts/CAP-CORE-phantom.md": "# Draft\nSee ADR-0006\n",
    }
    assert check(RULE, tmp_path, files) == []
