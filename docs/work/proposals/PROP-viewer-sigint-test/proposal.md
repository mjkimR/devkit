---
id: PROP-viewer-sigint-test
title: "Make the Viewer shutdown test independent of inherited SIGINT handling"
summary: "Exercise clean Viewer shutdown even when the test runner ignores SIGINT."
status: accepted
workflow: sdd-proposal
created_at: 2026-12-26
task_kind: bugfix
planning_effort: medium
dev_effort: medium
---

# [PROP-viewer-sigint-test] Make the Viewer shutdown test independent of inherited SIGINT handling

**Purpose.** The Viewer shutdown test exercises keyboard interruption even under a background runner.

## Request

Give the test child in `extensions/devkit-viewer/tests/integration/features/browse/test_cli.py` the normal Python interrupt handler before it runs the Viewer CLI. Check the same clean shutdown and zero exit status from a regular caller and from a caller that ignores SIGINT. Preserve the timeout, parent signal disposition and production CLI behavior.

## Rationale

An ignored interrupt can survive process launch. A background test runner can therefore time out even when the Viewer handles an ordinary keyboard interrupt correctly. The test should exercise the intended shutdown path in either environment.

## Acceptance Criteria

### [AC-01] Observe the same shutdown from both callers

- **Given** a regular caller and one ignoring SIGINT
- **When** each runs the Viewer serve test
- **Then** the child handles SIGINT and exits cleanly with status zero within the existing timeout. Leave the caller's signal disposition and production code unchanged.

## Source feedback

- `FB-viewer-serve-test-inherits-ignored-sigint`
