---
id: PLAN-code-sweep-checklists
spec: SPEC-code-sweep-checklists
---

# Technical Plan: `SPEC-code-sweep-checklists` Expand code-sweep checklists for list-detail separation and sweep findings

## 1. Constitution & Invariant Review

No conflict. At `58dbc3b`, the references and shared test match the Planning revision of
`MAT-code-sweep-checklist-evidence`. Its byte trial supplies the baseline. The checklist approach of
`ADR-maintenance-sweep` and caller control in `ADR-essential-delegation-package` remain intact.

## 2. Architecture Overview & Impact

The existing references own the prompts. Keep them local because users can select just one area.
Use a sequential task because all seven references share one test file.

| Story and criteria | Change and evidence |
| --- | --- |
| US-1, AC-01–03 | Trace consumed fields through query and serializer in performance, distinguish forced and optional gets in MCP, and separate output rows from removal ratings in CLI. Apply existing migration and redesign deferrals. |
| US-2, AC-04 | Require a counterexample for a weak guard, a binding trace for a patch, and setup measurements or concrete lost coverage for placement. |
| US-3, AC-05–06 | Trace guidance to behavior in general drift checks. Inspect dependency matches before compressing transition prose or pointer sections and before moving a section. |
| All, AC-07 | Add short decision cues to `test_code_sweep.py`. Review the contrasting cases separately because text checks cannot establish judgment. |

The unchanged router owns finding fields, priorities and decision records. No design format, domain identity,
lifecycle or operational recovery changes. Review the path diff against
`CAP-DLV-maintenance-sweep` and `UC-run-a-maintenance-sweep` steps 3–5.
The architecture search for sweep references found routing in `ARCH-04-delivery-strategy`, ownership in
`ARCH-05-1-containers` and preset and stale direction handling in `ARCH-05-2-components`.
None changes. Branch hygiene in `ARCH-04-2-delivery-policy` is unrelated.
No runtime command output under `ARCH-08-1-agent-output`, dependency, deployment or migration changes.

## 6. Verification & Test Plan

- Run `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential` for AC-01–07, including
  explicit invocation and global eligibility. Compare byte counts and review each evidence case with its prompt.
- Run `uv run devkit sync --check`, `uv run devkit rules check`, `just lint-check`, `just check`,
  `just test-affected --base main` and `just test-affected --base main --tier e2e`.
- Check the committed range with `uv run devkit rules check --ci --base main`.
  Reuse scenario evidence only while the reviewed references remain identical.

### Scenario review

Manual comparison with `MAT-code-sweep-checklist-evidence`. The figures compare UTF-8 file bytes at the
Planning baseline and the delivered references. They measure reading cost only, without a runtime speed claim.

| Prompt and bytes before → after | Disposition for the example and counterexample |
| --- | --- |
| `performance.md:64–72`, 9,042 → 9,828 | Project hidden logs only with identical effects. For selection by status, compare summary and keyed detail against any concise mode. Retain full export and count requests before claiming a gain. |
| `mcp-surface.md:34–35,59–63`, 5,965 → 6,533 | A get per row to filter is fragmentation. A keyed read after choosing one row is legitimate. An effective concise response removes the need for another tool. |
| `cli-surface.md:22–27,66–68,78`, 4,421 → 5,286 | Keep the High command in the count. Report unused bytes in an output row. A P1 output issue precedes a P2 removal. A changed default affects scripts even with a flag restoring full output. |
| `tests.md:77–80`, 8,223 → 9,163 | A patch missing an imported binding and a fallback accepting a missing required result lose protection. Reject these claims for a patched module lookup or intentionally empty output. |
| `tests.md:81–86`, same file | Count and time repeated builds. Trace inherited Git state to a wrong repository and show which contract selection skips. Keep isolation fixtures, real-process smoke tests and distinct integration coverage. |
| `docs-drift.md:21–26`, 5,130 → 5,675 | Cite a recovery command missing a required argument, a wrong label on a working link or a promised state lost by a filter. Exclude historical text, supported aliases and code-only disagreements. |
| `docs-compress.md:32–41`, 2,705 → 3,376 | Retain a compatibility promise or useful index. Keep the paragraph a test depends on or present the specific conflict. |
| `docs-split.md:30–34,46–47`, 2,348 → 2,805 | Inspect pins on the moved heading before recommending extraction. Withhold preservation without evidence. Keep the source together if extraction leaves stubs. |
