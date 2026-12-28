---
id: PLAN-adaptive-reference-priority
spec: SPEC-adaptive-reference-priority
---

# Technical Plan for `SPEC-adaptive-reference-priority`

## 1. Constitution & Invariant Review

- AC-01. The owner in this task chose applicable knowledge over rediscovery. Keep the Host's choice of
  orchestration under `global/intent/adaptive-delegation` §Priority and `ADR-adaptive-host-discretion` §4.
- AC-02 and AC-03. Read `ADR-adaptive-trial-evidence` §4 and
  `CAP-DLV-adaptive-development#upstream-investigation`, `CAP-DLV-adaptive-development#local-prediction`,
  `CAP-DLV-adaptive-development#reuse-eligibility` and `CAP-DLV-adaptive-development#trial-selection`.
  Give references priority at the decision point to avoid paying for a speculative comparison.
- AC-04. Apply `CAP-DLV-adaptive-development#investigation-scope`, `CAP-DLV-adaptive-development#pruning`
  and `CAP-DLV-adaptive-development#investigation-priority` across handoffs.
- AC-05. Keep `ADR-adaptive-trial-evidence` §4, `CAP-DLV-adaptive-development#comparable-gains`,
  `CAP-DLV-adaptive-development#retained-result-check` and `CAP-DLV-adaptive-development#verified-landing`.
  The cost of necessary local verification remains justified.

No conflict or new ADR. Evidence selection leaves request ownership under `INV-request-ownership` intact.

## 2. Architecture Overview & Impact

- US-1. Record the owner's reason and limits in `global/intent/adaptive-evidence`. Adopt the priority in
  `CAP-DLV-adaptive-development`, which owns the behavioral recommendations. Align the decision and handoff
  examples in `UC-advance-an-idea` and any affected usage guidance.
- US-1 and US-2. Edit the development bundle's Adaptive entry and supporting guidance at the points where
  agents choose, delegate, compare and verify. Use the existing evidence reference for local exceptions.
  Prefer this over a separate research phase that would slow known fixes. Keep role and batch guidance
  consistent with the entry and reuse applicable observations across assignments.
- The assets remain in the same bundle with the same roles and no dependency on a research bundle
  (`ARCH-05-1-containers`, `ARCH-05-2-components`, `ARCH-07-deployment`). No new feature edges.
  The skill and role text add no persistence or runtime interfaces for design, no new identities or states
  for domain and no new recovery routes for operations. No migration.
- Use the existing Adaptive bundle tests and their text assertions for delivery. Review the decision
  scenarios against the combined instructions because presence alone cannot prove agent judgment.

## 6. Verification & Test Plan

- AC-01. Run `uv run devkit docs choices --owner CAP-DLV-adaptive-development --mode adaptive` and
  check the adoption and scope against the Intent record.
- AC-02 and AC-03. Contrast a clear edit, an upstream fix matching the installed version, unavailable
  external access and a workload-specific question. Check that only an unresolved choice calls for a probe.
- AC-04 and AC-05. Trace one unchanged result into another batch and one changed workload into a comparison.
  Check that optional duplication stops and that requested trials, required verification and gain evidence remain.
- AC-02 through AC-05. Run `uv run pytest packages/devkit-development/tests/integration/bundles/`
  and `uv run devkit sync --check` after sync. Reuse results for unchanged assets.
- Run `just lint-check`, `just check` and `just test-affected` on the combined work.
