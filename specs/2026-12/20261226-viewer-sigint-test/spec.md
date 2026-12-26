---
id: SPEC-viewer-sigint-test
title: Make the Viewer shutdown test independent of inherited SIGINT handling
summary: Exercise clean Viewer shutdown even when the test runner ignores SIGINT.
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-VIEW-repository-viewer]
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-viewer-sigint-test] Make the Viewer shutdown test independent of inherited SIGINT handling

## 1. Problem Statement & Motivation

**Purpose.** The Viewer shutdown test exercises keyboard interruption even under a background runner.

## 2. Defect Characterization

- **Current behavior**. Under an ignored SIGINT, the test reaches the repository endpoint and sends SIGINT,
  then `process.communicate(timeout=10)` raises `subprocess.TimeoutExpired` on Python 3.12.8 at df80e2ffb.
- **Expected behavior and its basis**. `CAP-VIEW-repository-viewer` requires the foreground server to exit
  with status zero on keyboard interrupt. The test child needs Python's normal interrupt handler to exercise it.
- **Behavior to preserve**. `test_serve_prints_one_line_and_stops_cleanly` verifies the startup line, repository
  order and quiet exit. `test_sigterm_stops_cleanly` exercises the separate SIGTERM path. Neither checks that
  the caller retains its interrupt handler.
- **Reproduction conditions**. In a configured POSIX checkout, run
  `(trap '' INT; .venv/bin/python -m pytest -q extensions/devkit-viewer/tests/integration/features/browse/test_cli.py::test_serve_prints_one_line_and_stops_cleanly)`.
  The test registers two temporary repositories on an ephemeral loopback port.

## 3. Non-Goals

**Scope Excluded**. Production signal handling, the Viewer frontend, process-wide test runner settings and timeout changes.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Observe the same shutdown from both callers

- **Given** a regular caller and one ignoring SIGINT
- **When** each runs the Viewer serve test
- **Then** the child handles SIGINT and exits cleanly with status zero within the existing timeout. Leave the caller's signal disposition and production code unchanged.

### [AC-02] Preserve the serving checks

- **Given** the two temporary repositories
- **When** the test requests `/api/repos` before sending SIGINT
- **Then** stdout contains only the startup line with count two and the API lists alpha then beta.

### [AC-03] Preserve SIGTERM shutdown

- **Given** the test child has printed the startup line
- **When** the test sends SIGTERM
- **Then** the child exits with status zero within ten seconds.

## 5. Source feedback

- `FB-viewer-serve-test-inherits-ignored-sigint` covers the integration test child only.
