---
id: PLAN-pi-ui-review-feasibility
spec: SPEC-pi-ui-review-feasibility
---

# Technical plan for `SPEC-pi-ui-review-feasibility`

## 1. Constitution & Invariant Review

None. The offline report changes neither `ADR-global-tool-dispatch-invocation` nor
`ADR-uiux-task-approved-run`. The architecture search for acpx, pi-acp, pi-ai, Pi SDK, UI review,
imagegen and Nano Banana found no normative constraint on this experiment.

## 2. Architecture Overview & Impact

The sole deliverable is the Pi review results material. No package, dependency, deployed process or
persisted protocol changes under `ARCH-05-2-components` or `ARCH-07-deployment`. The simulated peers
introduce no domain identity in the OSS agent dispatch milestone. Recovery observations change no operating
procedure in `CAP-DLV-codex-dispatch` or `CAP-DLV-uiux-improvement`. Compare the final file range
to the handoff to confirm that only materials and Unit records changed.

For US-1 use independent exec processes and injected transports for fresh Pi sessions and model
calls. The same script assignments isolate delivery from visual quality. Make the Pi adapter face
a stand-in RPC executable so its conversion can be measured without an account. For US-2 trace the
real CLI boundary in source and replay known image bytes to isolate transport from execution.
Retain only the recipe and measurements. Use the historical controls because the prior study
already measured serial comparison and parallel exec with the same input design.

## 6. Verification & Test Plan

- AC-01 and AC-02. Compare decoded input, timing and per-attempt ledgers for success, failure,
  timeout and retry on each route. Inspect actual wire requests and verify the input trees.
- AC-03. Compare hashes and event shapes in four ACP cases and six API cases against pinned source.
- AC-04. Check every recommendation against the measured boundary, account owner and upgrade burden.
- Run `git diff --check`, `uv run devkit sync --check`, `just lint-check`, `just check`,
  `uv run devkit rules check --ci --base main`, `just test-affected --base main` and its
  `--tier e2e` variant. No production or test file changes.
