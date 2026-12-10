---
id: FB-wave-sync-output-fails-worker-inspect-scope
title: A wave graph cannot admit a sync output that worker inspect requires on a boundary
scope: repo
kind: friction
category: instruction-conflict
target: devkit spec worker inspect, devkit spec wave check
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-wave-sync-output-fails-worker-inspect-scope] A wave graph cannot admit a sync output that worker inspect requires on a boundary

## 1. Friction / Question (friction, question)

- **Context**: A Development worker ran a two-wave graph whose T-04 edited a spec bundle playbook, so `devkit sync`
  rewrote the tracked `.devkit/installation.json` digest; the Host asked that `devkit spec worker inspect` pass at the
  final head.
- **Expectation**: `spec-tasks` and `waves.md` say a wave graph keeps orchestrator-owned sync outputs off leaf
  `_Boundary:` lines and records them in handoff item 1; the development-worker contract admits `(sync output)` as an
  independent path class. Inspect should then accept the recorded output.
- **Actual**: `devkit spec wave check` refuses `.devkit/installation.json` (sync output) on a boundary with
  `SPEC_WAVE_RESERVED_OUTPUT`, while `devkit spec worker inspect` derives scope only from the unit and boundaries and
  fails with `SPEC_WORKER_SCOPE_OUTSIDE` on the same path. No tasks.md form satisfies both.
- **Workaround (or Interpretation Chosen)**: The output is recorded in Wave 1 handoff item 1 and in the worker
  envelope summary; the Host passes `--scope-file` with the derived scope plus `.devkit/installation.json`.
- **Suggestion**: Let inspect admit the tracked sync outputs a wave handoff's item 1 records (or the worker envelope's
  `(sync output)` list), or let wave check accept a `(sync output)` annotation on the final wave.

## Evidence

```text
devkit spec wave check: (SPEC_WAVE_RESERVED_OUTPUT) T-04 boundary '.devkit/installation.json' intersects reserved '.devkit'
devkit spec worker inspect: [CHANGED: .devkit/installation.json outside=yes] (SPEC_WORKER_SCOPE_OUTSIDE)
```

## Disposition

Resolved by `SPEC-worker-inspect-scope-add`: `devkit spec worker inspect` gains the additive `--scope-add <path>`
input (source `host-added`), and the `spec-delegate` worker validation reference tells the Host to verify each
orchestrator-owned sync output by its provenance checks, then pass it as `--scope-add` while keeping it off leaf
`_Boundary:` declarations. The suggested automatic admission of handoff or summary sync paths was rejected by the
user; the Host keeps the provenance checks. Verified by the worker inspection integration tests (additive scope,
partial admission, input errors, not-run derivation) and the wave dispatch guidance test, which inspects a reserved
receipt with `scope_add`.
