---
reconcile_id: REC-viewer-sigint-test
status: resolved
targets:
  - file: docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: waived
    rationale: "The test child restores keyboard interruption before starting the existing Viewer. Its foreground exit contract stays the same."
formal_docs:
  design: "none: only the integration test child changes how it starts the existing module."
  domain: "none: repository identities, registration and the response order stay unchanged."
  operations: "none: the production command, signal handling and operator actions stay unchanged."
---

# Reconciliation for `SPEC-viewer-sigint-test`

The change from df80e2ffb to 92a625a69 in
`extensions/devkit-viewer/tests/integration/features/browse/test_cli.py` restores Python's normal interrupt
handler in the child. The same test checks the caller's disposition afterward. The Viewer still serves on
loopback as described in `ARCH-05-1-containers` and catches keyboard interruption in `serve_cmd`.
No production path or documented procedure changes.

Both launches verified one startup line, the same repository IDs and order, and clean exits after SIGINT
and SIGTERM. This matches `CAP-VIEW-repository-viewer`. No screen, planned rule or entrypoint changes.

The promoted source `FB-viewer-serve-test-inherits-ignored-sigint` remains unchanged. No work is deferred.
