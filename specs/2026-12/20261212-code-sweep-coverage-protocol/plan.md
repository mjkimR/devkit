---
id: PLAN-code-sweep-coverage-protocol
spec: SPEC-code-sweep-coverage-protocol
---

# Technical Plan for `SPEC-code-sweep-coverage-protocol`

## 1. Constitution & Invariant Review

`ADR-code-sweep-coverage` permits private notes alongside the report. Retain the invocation, single
decision round and caller-owned application in `ADR-maintenance-sweep` and
`ADR-essential-delegation-package`. Follow `PROP-code-sweep-coverage-protocol-target` at reconciliation.
At e6adbd0a9 the seven changes from `SPEC-code-sweep-checklists` already landed, including the
separate CLI output row. Preserve these checks and use the current headings to avoid a second registry.

## 2. Architecture Overview & Impact

The essential skill and its text tests own this change. Searches for code sweep, maintenance sweep,
scratchpad, mktemp, checklist coverage and cross-batch found only caller routing, skill distribution and
stale planned direction in `ARCH-04-delivery-strategy`, `ARCH-05-1-containers` and `ARCH-05-2-components`.
All three stay intact. No dependency, public command, screen, migration or runtime changes.

- Design (US-2, AC-01–04). Keep invocation, constraints, ordered routing and decisions in `SKILL.md`.
  Use one mandatory `references/run-protocol.md` for planning, finder inputs and returns, shared probes,
  comparison and report steps. This keeps the execution order consistent across areas.
- Domain (US-1, AC-03–06). Extend the report in `CAP-DLV-maintenance-sweep` and the scenarios in
  `UC-run-a-maintenance-sweep`. Coverage describes the reviewed scope independently of decisions.
  Finding keys remain report-local. No identity or lifecycle crosses a run.
- Operations (AC-02, AC-04–06). The same agent handles fallback, blocked checks and stale evidence.
  Reproduce gaps and concurrent edits in the synthetic walkthrough. No service or recovery owner changes.

## 4. Storage & State Management

Record intake and one plan in a verified temporary directory or inline. Use separate intake and
presentation versions so a change followed by a reversal cannot appear current. No interprocess format.

## 5. Error Handling & Edge Cases

Complete missing work when possible. Keep unresolved scope visible as reasoned gaps, even on a decided
run. If storage fails, reconstruct inline. On cleanup failure disclose residue without its path.

## 6. Verification & Test Plan

- AC-01–06. Run `uv run pytest bundles/devkit-essential/tests/integration` including explicit invocation
  and global eligibility. Run `uv run devkit sync` and check drift with `uv run devkit sync --check`.
- AC-02–06. Walk all nine synthetic cases in `MAT-code-sweep-coverage-evidence` against the instructions.
  Compare the observed group accountability and router bytes with Planning. No live sweep or recall estimate.
- Run `just lint-check`, `just check`, `just test-affected --base main`, its `--tier e2e` selection and
  `uv run devkit rules check --ci --base main`. Reuse only results for the same source and test inputs.
