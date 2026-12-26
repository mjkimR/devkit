---
id: FB-viewer-serve-test-inherits-ignored-sigint
title: The viewer serve test fails when its caller ignores SIGINT
scope: repo
kind: friction
category: tool-error
target: extensions/devkit-viewer/tests/integration/features/browse/test_cli.py
origin: agent
severity: workaround
recurring: false
status: promoted
created_at: 2026-12-26
---

# [FB-viewer-serve-test-inherits-ignored-sigint] The viewer serve test fails when its caller ignores SIGINT

## 1. Friction / Question (friction, question)

- **Context**: Affected tests were split into parts that one shell ran at the same time with `&`.
- **Expectation**: A part passes the same way as in the foreground.
- **Actual**: A shell without job control starts `&` jobs with SIGINT ignored. The server inherits that, the test stops
  it with SIGINT and fails after 10 seconds. It looks like a failure under load.
- **Workaround (or Interpretation Chosen)**: That part ran again in the foreground and passed.
- **Suggestion**: Restore the default SIGINT handler in the child that the test starts, so that the result does not
  depend on the caller.

## Diagnostic Details

- **Reproduction**: `sh -c "trap '' INT; uv run pytest <target>"`.
- **Expected / Actual**: 7 passed expected; 1 failed, 6 passed.
- **Versions**: Revision d5cc1ddba, macOS.
- **Conditions**: SIGINT ignored in the calling shell. Load makes no difference.
- **Workarounds Attempted**: The foreground run, which passed all 7 tests.
- **Related Assets**: `CAP-VIEW-repository-viewer`.

## Evidence

```text
FAILED test_cli.py::test_serve_prints_one_line_and_stops_cleanly
subprocess.TimeoutExpired: Command '[... viewer serve ...]' timed out after 10 seconds
```

- **Disposition**: `PROP-viewer-sigint-test` — Control the test child's SIGINT handler and verify clean shutdown from both callers.
