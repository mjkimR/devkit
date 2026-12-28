---
id: FB-consolidated-harness-promoted
title: Harness feedback, promoted
summary: Temporary project locations for isolated verification runs.
target: docs/behavior/capabilities/harness/
status: promoted
created_at: 2026-12-28
aliases:
  - FB-exec-nested-pytest-projects
---

# [FB-consolidated-harness-promoted] Harness feedback, promoted

## FB-exec-nested-pytest-projects

- **Symptom**: Temporary pytest projects under devkit exec find the enclosing repository
- **Response**: `SPEC-verification-environment` placed root-sensitive test projects outside the repository for isolated verification.
- **Reason**: A nested project can discover the enclosing repository and use the wrong root.
