"""Wave admission and boundary extraction on snapshots of three completed Units with recorded Planning sizes."""

from __future__ import annotations

from pathlib import Path

import pytest

from devkit_spec.base.errors import WaveGraphInvalidError, WaveOverlapError, WaveReservedOutputError
from devkit_spec.features.entrypoints.repositories.bundle import parse_acceptance_ids, parse_boundaries
from devkit_spec.features.worker.services.wave_paths import check_wave_paths
from devkit_spec.features.worker.usecases.check_wave import CheckWaveUseCase

# Trimmed snapshots of specs/2026-11 Units (S: proposal-scaffold-and-handoff-pointers, M: namespace-steering,
# L: partial-adr-supersession-statements). They keep each file's shape: frontmatter, phases, wrapped boundary
# values, boundary notes and verification lines. Each pairs with its spec's acceptance-criterion count.
SMALL = """\
---
id: TASKS-proposal-scaffold-and-handoff-pointers
spec: SPEC-proposal-scaffold-and-handoff-pointers
---

# Task Breakdown: `SPEC-proposal-scaffold-and-handoff-pointers` Lean proposal scaffold

## Phase 1: Scaffold

- [x] **Task 1**: `new` writes no empty directory; the module docstring and the proposal template comment name
  on-demand creation
  - **_Boundary**: `src/proposals/usecases/scaffold.py`,
    `tests/proposals/test_proposal_scaffold.py`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `just test tests/proposals/test_proposal_scaffold.py`

## Phase 2: Handoff pointers

- [x] **Task 2**: pointer planning, writing and roll-back in the handoff use case
  - **_Boundary**: `src/proposals/usecases/handoff.py`,
    `tests/proposals/test_proposal_handoff.py`
  - _Requirements: AC-02, AC-03, AC-04_
  - **Verification**: `just test tests/proposals/test_proposal_handoff.py`
- [x] **Task 3**: the `[SUPERSEDED_IN_PART: ...]` text line and the CLI docstring
  - **_Boundary**: `src/delivery/cli/proposals.py`, `tests/proposals/test_proposal_cli.py`
  - _Requirements: AC-03, AC-05_
  - **Verification**: `just test tests/proposals/test_proposal_cli.py`
"""
MEDIUM = """\
---
id: TASKS-namespace-steering
spec: SPEC-namespace-steering
---

# Task Breakdown: `SPEC-namespace-steering` Namespace steering documents

## Phase 1: Rules (devkit-docs)

- [x] **Task 1.1**: `RULE-steering-documents` checks every registered namespace steering directory
  - **_Boundary**: `src/governance/usecases/steering_documents.py`,
    `src/rules/steering_documents/guide.md`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run devkit sync && just rules-test RULE-steering-documents`

## Phase 2: Context assembly (devkit-dist)

- [x] **Task 2.1**: Provider loading, merged listing, `documents_elsewhere`, `notices` and `--for`
  - **_Boundary**: `src/distribution/usecases/context.py`,
    `tests/distribution/test_context.py`,
    `tests/distribution/test_playbook_get.py` (its fixture asserts the exact
    `ContextResult.to_dict()` shape, so it gains the new keys)
  - _Requirements: AC-03, AC-04_
  - **Verification**: `just test tests/distribution/test_context.py && just test-dist`

## Phase 3: Provider and guidance (devkit-docs)

- [x] **Task 3.1**: The `docs` bundle guidance names the namespace directory
  - **_Boundary**: `src/bundle/AGENTS.md`, `tests/bundles/`
  - _Requirements: AC-05_
  - **Verification**: `just test tests/bundles`
"""
LARGE = """\
---
id: TASKS-partial-adr-supersession-statements
spec: SPEC-partial-adr-supersession-statements
---

# Task Breakdown: `SPEC-partial-adr-supersession-statements` Structured partial-supersession statements

## Phase 1: Implementation
- [x] **Task 1.1**: Shared statement reader, rule, handoff, lookup, guidance and ledger migration with focused tests
  - **_Boundary**: .devkit/installation.json (sync output), src/docs/cli.py, src/rules/decision_supersession/, \
src/documents/, tests/, docs/decisions/
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `just test-affected --base 2999c21d4e2bc26e4c6633124afc11c4e50e9144`, `just rules-check`
"""
SNAPSHOTS = {
    "S": (
        SMALL,
        5,
        {
            1: (
                ["AC-01", "AC-02"],
                ["src/proposals/usecases/scaffold.py", "tests/proposals/test_proposal_scaffold.py"],
            ),
            2: (
                ["AC-02", "AC-03", "AC-04"],
                ["src/proposals/usecases/handoff.py", "tests/proposals/test_proposal_handoff.py"],
            ),
            3: (["AC-03", "AC-05"], ["src/delivery/cli/proposals.py", "tests/proposals/test_proposal_cli.py"]),
        },
    ),
    "M": (
        MEDIUM,
        5,
        {
            1: (
                ["AC-01", "AC-02"],
                ["src/governance/usecases/steering_documents.py", "src/rules/steering_documents/guide.md"],
            ),
            2: (
                ["AC-03", "AC-04"],
                [
                    "src/distribution/usecases/context.py",
                    "tests/distribution/test_context.py",
                    "tests/distribution/test_playbook_get.py",
                ],
            ),
            3: (["AC-05"], ["src/bundle/AGENTS.md", "tests/bundles/"]),
        },
    ),
    "L": (
        LARGE,
        4,
        {
            1: (
                ["AC-01", "AC-02", "AC-03", "AC-04"],
                [
                    ".devkit/installation.json",
                    "src/docs/cli.py",
                    "src/rules/decision_supersession/",
                    "src/documents/",
                    "tests/",
                    "docs/decisions/",
                ],
            )
        },
    ),
}


def graph(second: str = "boundaries.json") -> str:
    tasks = [
        (1, "T-01", "interface.json", "none"),
        (2, "T-02", "coverage.json", "T-01"),
        (2, "T-03", second, "T-01"),
    ]
    lines = []
    wave = 0
    for number, task, path, requires in tasks:
        if number != wave:
            lines.append(f"## Wave {number}")
            wave = number
        lines.extend(
            [
                f"- [ ] [{task}] Produce {path}",
                f"  - **_Boundary**: {path}",
                "  - _Requirements: AC-01_",
                f"  - _Depends-On: {requires}_",
                "  - _Exit-Check: validate combined reports_",
            ]
        )
    return "\n".join(lines) + "\n"


@pytest.mark.parametrize("size", list(SNAPSHOTS))
def test_completed_unit_snapshots_stay_sequential_and_cover_their_spec(tmp_path: Path, size: str) -> None:
    task_text, criteria, expected = SNAPSHOTS[size]
    unit = tmp_path / "unit"
    unit.mkdir()
    (unit / "tasks.md").write_text(task_text)
    spec = "".join(f"### [AC-{number:02}] Criterion\n" for number in range(1, criteria + 1))
    assert CheckWaveUseCase().execute(tmp_path, Path("unit")) == "sequential"
    tasks = parse_boundaries(task_text)
    assert {task.index: (task.requirements, task.values) for task in tasks} == expected
    assert {ac for task in tasks for ac in task.requirements} == parse_acceptance_ids(spec)
    # The matched two-consumer graph over the same Unit is admitted as a wave schedule.
    (unit / "tasks.md").write_text(graph())
    assert CheckWaveUseCase().execute(tmp_path, Path("unit")) == "valid"


def test_dispatch_refusals_on_consumer_assignments(tmp_path: Path) -> None:
    unit = tmp_path / "unit"
    unit.mkdir()
    manifest = unit / "tasks.md"
    check = CheckWaveUseCase()
    (tmp_path / "alias").symlink_to(tmp_path, target_is_directory=True)
    for second, error in [("alias/coverage.json", WaveOverlapError), ("unit/tasks.md", WaveReservedOutputError)]:
        manifest.write_text(graph(second))
        with pytest.raises(error):
            check.execute(tmp_path, unit)
    prefix = graph() + "\n## Wave handoffs\n"
    manifest.write_text(prefix + "- [ ] stray task\n")
    with pytest.raises(WaveGraphInvalidError):
        check.execute(tmp_path, unit)
    manifest.write_text(prefix + "```markdown\n- [ ] stray task\n```\n")
    assert check.execute(tmp_path, unit) == "valid"
    # After static admission, the proposed tool configuration adds one shared output to both writers.
    with pytest.raises(WaveOverlapError):
        check_wave_paths(
            tmp_path,
            unit,
            [
                (2, "T-02", "coverage.json"),
                (2, "T-02", "generated/index"),
                (2, "T-03", "boundaries.json"),
                (2, "T-03", "generated/index"),
            ],
        )
