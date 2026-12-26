---
id: PROP-viewer-sigint-test
title: "Make the Viewer shutdown test independent of inherited SIGINT handling"
summary: "Exercise clean Viewer shutdown even when the test runner ignores SIGINT."
status: draft
workflow: sdd-proposal
created_at: 2026-12-26
task_kind: bugfix
planning_effort: medium
dev_effort: medium
---

# [PROP-viewer-sigint-test] Make the Viewer shutdown test independent of inherited SIGINT handling

## Request

Give the test child in `extensions/devkit-viewer/tests/integration/features/browse/test_cli.py` the normal Python interrupt handler before it runs the Viewer CLI. Check the same clean shutdown and zero exit status from a regular caller and from a caller that ignores SIGINT. Preserve the timeout, parent signal disposition and production CLI behavior.

## Rationale

An ignored interrupt can survive process launch. A background test runner can therefore time out even when the Viewer handles an ordinary keyboard interrupt correctly. The test should exercise the intended shutdown path in either environment.

## Source feedback

- `FB-viewer-serve-test-inherits-ignored-sigint`
