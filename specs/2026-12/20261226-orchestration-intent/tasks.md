---
id: TASKS-orchestration-intent
spec: SPEC-orchestration-intent
plan: PLAN-orchestration-intent
---

# Task Breakdown: `SPEC-orchestration-intent` Settle the two delegation choices once for every agent

- [x] **Task 1**: Publish both records, their adoption blocks and the directory row
  - **_Boundary**: `docs/direction/intents/delivery/adaptive-delegation.md`, `docs/direction/intents/distribution/explicit-delegation.md`, `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md`, `docs/README.md`
  - _Requirements: AC-01, AC-02, AC-04_
  - **Verification**: the lookups of AC-02 and the comparison with `target-docs.md`
- [x] **Task 2**: Pin the sentence that offers direct work
  - **_Boundary**: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`
  - _Requirements: AC-03, AC-04_
  - **Verification**: `just test packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py` on the source, and the same test on a copy without the sentence
