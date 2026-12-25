---
id: TASKS-orchestrate-fewer-limits
spec: SPEC-orchestrate-fewer-limits
plan: PLAN-orchestrate-fewer-limits
---

# Task Breakdown: `SPEC-orchestrate-fewer-limits` Recommendations instead of fixed limits in orchestrate

## Phase 1: Implementation

- [x] **Task 1**: Stance, orchestrate and product-review text with tests, rules and decision record
  - **_Boundary**: `bundles/devkit-essential/`, `docs/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py bundles/devkit-essential/tests/integration/bundles/essential/test_product_review_skill.py`
