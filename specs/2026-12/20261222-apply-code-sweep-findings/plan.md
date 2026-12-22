---
id: PLAN-apply-code-sweep-findings
spec: SPEC-apply-code-sweep-findings
---

# Technical Plan: `SPEC-apply-code-sweep-findings` Apply the remaining agreed code sweep findings

## 1. Constitution & Invariant Review

None. No accepted decision changes. `ADR-essential-delegation-package` forbids recommending `essential:skills` only until the
user-global copies are gone, and `SPEC-dispatch-package` is completed. `ARCH-05-2-components` allows the existing edge from
`devkit-spec` to the documents feature that finding 15 uses. No new feature edge.

## 2. Architecture Overview & Impact

- `devkit-docs`: one membership predicate for the walk, a supplied file list and the comparison capture. Search help.
- `devkit-spec`: one `--task-context` option, one deletion-history helper, feedback statuses derived from the document
  model and a rollback on every interruption.
- Viewer frontend: visible tree errors and shared link, image and label code. The committed build is regenerated.
- Guidance bundles: adaptive-dev, spec, docs and essential.
- Runner: `scripts/affected_tests.py` reports deferred E2E files.
- Dependencies: `pyyaml>=6.0.1` declared where it is imported already. The lock changes metadata only.

Domain identity stays in `DocumentIndex`. No design or operations document describes a changed mechanism. Capability text
follows in the Living Spec stage: membership in `CAP-DOCS-document-model`, rule 43 and landing in
`CAP-DLV-adaptive-development`, task intake in `CAP-HARN-agent-guidance` and `CAP-DLV-project-policy`, and unattended intake
in `CAP-DLV-maintenance-sweep`.

## 3. Component & Interface Design

- **Membership (12)**: a path is a candidate when it lies below a source directory, no component starts with `.`, it is no
  remark store and its name is a document file. The walk may keep pruning directories while it uses the same predicate.
- **Task context (10)**: `devkit_spec/adapters/cli.py` owns the option and the single-value check. `delivery/cli/task_context.py`
  goes away.
- **Statuses (15)**: `TERMINAL_STATUSES[Kind.FEEDBACK]` plus the default status of the kind definition.
- **Runner (26)**: `[TEST_DEFERRED: tier=e2e count=<n> command="just test-affected --base <base> --tier e2e"]` after the
  selection line, only without `--tier` and only for a count above zero.

## 4. Storage & State Management

None.

## 5. Error Handling & Edge Cases

- Rollback on `BaseException` re-raises an interrupt unchanged. Other exceptions keep their current error.
- A failed tree read clears the stale list. A later successful read clears the error.

## 6. Verification & Test Plan

Each task runs its focused tests. The wave ends with `just lint-check`, `just check`, `uv run devkit rules check`,
`just test-affected`, its E2E tier, `just viewer check` and `devkit generated check`. The orchestrator owns `uv.lock`, the
viewer build under `extensions/devkit-viewer/src/devkit_viewer/static/`, `devkit sync` and `AGENTS.md` as its output.
