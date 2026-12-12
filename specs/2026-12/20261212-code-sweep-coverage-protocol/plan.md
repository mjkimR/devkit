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

## 7. Synthetic walkthrough results

I followed the router and protocol with the inputs below. All decisions and finder returns are simulated.
The paths are fictitious. No live sweep, temporary file deletion or recall measurement took place.
A numbered group refers to the corresponding checklist heading. These are observed outcomes of following
the instructions by hand, not evidence that every host or model follows them.

Planning's 11,207-byte router required no group rows. At the implementation check it was 9,899 bytes
and the required protocol was 9,752 bytes. Counting the selected references' headings with a Markdown
heading scan gave 40 level-two headings. Substituting the four children of Cleanup 1 produced 43 expected
rows for one batch in each of the eight areas. One missing child now prevents a complete result.

| Case | Intake plan and sanitized return | Reconciliation and report compared with the expected result |
| --- | --- | --- |
| 1 | Docs split, single batch guide.md, groups 1–4. Read guide.md and its constraints. Groups 1–3 clean, 4 N/A because no split proposed. | All four accounted for. No digest or comparison. Complete, decided, zero pending. |
| 2 | Cleanup, A/a.py, B/b.py and root CI config. Initial assignment missed CI and then duplicated it under A and B. A returned K1 with duplicate parsing cost, omitting one code check. B never returned. | Assigned CI once to a shared slice. Kept K1 on a Code gap. Marked B's eight rows and the unavailable comparisons as gaps. K1 appeared once after the gaps. |
| 3 | Performance, hot.py and cold.py, six groups. Only hot.py read. A wrong-result example supported P1 K2. No safe timer. | Measurement gap and unsampled cold.py, no measured cost claim. Simulated fix decision for K2 gave decided, zero pending, incomplete coverage. |
| 4 | Docs drift, two clean returns. Client docs guide.md:8 promised timeout 30, server config.py:9 defaulted to 5. Both repeated a required legal notice. A ninth signal in extra.md exceeded the cap. | Reviewer and main agent read both defaults. Misleading timeout guidance produced one finding. Dropped the intentional notice duplication for lack of cost. Unread extra.md left a comparison gap. |
| 5 | Reused case 4 inputs with a temporary parent resolving into the checkout and no reviewer. One batch incomplete after returning its default. | Used a disclosed inline plan without creating files. Compared defaults locally and named the unfinished paths. No reply gave stopped at decision round with one pending. |
| 6 | Dirty defaults.py:3 at A moved to line 4 at B. Rechecked the claim against B, recorded B's fingerprint and location for K3, and simulated Keep. | On return to A, B was stale. Preserved Keep, marked K3 for revalidation and coverage incomplete. The checkout matched intake apart from the report. |
| 7 | Same presentation as case 6, with B unchanged at exit. | K3 remained current. The independent checkout comparison failed on A to B. Reported the unmet check and left B untouched. |
| 8 | CLI, one batch. Groups 1–4 verified Low removal K4 for tool old. Group 5 required exit 2 and tool new doing the same job. | Attached both proofs to the contract change. Group 5 checked 1 (K4) for requirements, execution outside sweep because tool old still exists. No duplicate finding. |
| 9 | Private directory verified outside the checkout, plan and b01 notes owned by this run. Decisions complete. Intake dirty set empty. | Removed only the simulated owned files and empty directory, without consulting prior state. Report alone in the status delta. No scratch path, secret or log in the report. |

All nine outcomes matched the expected observations in `MAT-code-sweep-coverage-evidence`.
