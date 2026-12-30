---
id: TASKS-essential-kit-prefix
spec: SPEC-essential-kit-prefix
plan: PLAN-essential-kit-prefix
---

# Task Breakdown: `SPEC-essential-kit-prefix` Prefix essential skill names with kit-

## Phase 1: Implementation
- [ ] **Task 1.1**: Rename the eight assets and verify project and global installation.
  - **_Boundary**: bundles/devkit-essential/
  - _Requirements: AC-01, AC-02_
  - **Verification**: `just test essential`
- [ ] **Task 1.2**: Update consumers, contract references and upgrade instructions.
  - **_Boundary**: packages/, extensions/devkit-dispatch/, docs/, guides/
  - _Requirements: AC-02_
  - **Verification**: `just test-affected` and inspect active skill calls.
