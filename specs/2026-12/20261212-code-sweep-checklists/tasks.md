---
id: TASKS-code-sweep-checklists
spec: SPEC-code-sweep-checklists
plan: PLAN-code-sweep-checklists
---

# Task Breakdown: `SPEC-code-sweep-checklists` Expand code-sweep checklists for list-detail separation and sweep findings

## Implementation

- [ ] **Task 1**: Extend performance, MCP, CLI, tests, drift, compression and split prompts with regression checks.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/references/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential` and the contrasting cases in `MAT-code-sweep-checklist-evidence`.
