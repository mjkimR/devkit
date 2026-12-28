---
id: FB-consolidated-viewer-promoted
title: Viewer feedback, promoted
summary: Viewer server shutdown under different caller signal settings.
target: docs/behavior/capabilities/viewer/
status: promoted
created_at: 2026-12-28
aliases:
  - FB-viewer-serve-test-inherits-ignored-sigint
---

# [FB-consolidated-viewer-promoted] Viewer feedback, promoted

## FB-viewer-serve-test-inherits-ignored-sigint

- **Symptom**: The viewer serve test fails when its caller ignores SIGINT
- **Response**: `SPEC-viewer-sigint-test` set the child process's interrupt handler and verified shutdown under both caller configurations.
- **Reason**: The test outcome depended on the signal disposition inherited from the caller.
