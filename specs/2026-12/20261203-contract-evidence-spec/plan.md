---
id: PLAN-contract-evidence-spec
spec: SPEC-contract-evidence-spec
---

# Technical Plan: `SPEC-contract-evidence-spec` Contract evidence backfill for devkit-spec and devkit-adaptive tests

## 1. Constitution & Invariant Review

None. The change adds `contract` markers to existing tests in the owned paths; it changes no source, CLI, data model,
architecture constraint or capability text. The marker form, its collection-time validation and the report are those
`SPEC-contract-test-marker` delivered (`CAP-DOCS-contract-evidence`), and rule IDs are those of
`SPEC-capability-rule-ids`.

## 2. Architecture Overview & Impact

- Target area: test modules only, in the owned paths:
  - `packages/devkit-spec/tests/`
  - `packages/devkit-adaptive/tests/`
  - the five in-source rule test directories under
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/` (`proposal_boundaries`, `reconcile_contract`,
    `spec_lifecycle`, `spec_progress`, `task_coverage`)
- Marker form: `@pytest.mark.contract("CAP-X#slug", ...)` on a test function or method; a class or module
  `pytestmark` only when every covered test verifies the rule. A file that has no `import pytest` gains one.
- The in-source rule test directories are bundle sources; when one changes, `devkit sync` runs and every tracked file
  it writes is committed and listed as `(sync output)` on the owning task.
- Excluded: `docs/` (Living Spec unchanged), `docs/decisions/`, source code and `.devkit/managed/`.

Design, domain and operations: unaffected. No design, domain or operations document describes test markers; the
change adds no entity, lifecycle, procedure or routing (source: the diff touches test modules only).

## 3. Execution

The tagging is reading work split by test file into five disjoint groups, run by parallel nested workers. Each group
reads the rules of the capabilities its files exercise, decides each candidate by the backfill criteria of
`SPEC-contract-evidence-spec` section 5 and records its decisions (tagged pairs with a one-line reason, and rules it
examined without a qualifying test) in an ignored scratch file for the report and the review.

| Group | Test files |
| --- | --- |
| G1 | `packages/devkit-adaptive/tests/` (all), the five in-source rule test directories, `packages/devkit-spec/tests/integration/features/governance/`, `packages/devkit-spec/tests/integration/package/`, `packages/devkit-spec/tests/unit/` |
| G2 | `packages/devkit-spec/tests/integration/bundles/spec/` |
| G3 | `packages/devkit-spec/tests/integration/features/proposals/` |
| G4 | `packages/devkit-spec/tests/e2e/`, `packages/devkit-spec/tests/integration/features/delivery/`, `packages/devkit-spec/tests/integration/features/policy/` |
| G5 | `packages/devkit-spec/tests/integration/features/scope/`, `packages/devkit-spec/tests/integration/features/worker/`, `packages/devkit-spec/tests/integration/features/entrypoints/` |

Choice: split by directory groups of similar size (about 4k lines each) rather than by capability, because one file
often verifies rules of several capabilities (proposal Development shape).

## 4. Error Handling & Edge Cases

- An unknown or malformed rule ID fails collection (`CAP-DOCS-contract-evidence` validation at collection): caught by
  the collect-only run before commit.
- A parametrized test whose cases do not all verify a rule stays unmarked for that rule (a `pytest.param(...,
  marks=...)` edit would change the test body and is out of scope).
- A rule whose only candidate tests merely exercise the code path or assert exit `0` stays uncovered and is reported
  unverified.

## 5. Verification & Test Plan

| Scenario | Check |
| --- | --- |
| AC-01 | `uv run pytest --collect-only -q` exits `0` with no collection error |
| AC-02 | a diff scan over `git diff 0073a5806 -- <owned paths>` allowing only marker, `pytestmark` and `import pytest` lines; `just test-affected --base 0073a5806` (full fallback kept); `uv run ruff check` and `uv run ruff format --check` on the touched files |
| AC-03 | `code-reviewer` samples at least one tagged pair per tagged capability and at least ten overall |
| AC-04 | `uv run devkit docs evidence --area delivery -n 0 --format json` and `--area governance` at the handoff commit and the final head |

Also `uv run devkit rules check --ci --base 0073a5806`, `git diff --check` and `uv run devkit sync --check`.
