---
id: PLAN-context-refresh-reminder
spec: SPEC-context-refresh-reminder
---

# Technical plan for `SPEC-context-refresh-reminder`

## 1. Constitution & Invariant Review

- AC-01. Keep standalone delivery (`global/intent/standalone-distribution`, Priority) and
  `CAP-HOST-lifecycle-observation` §§2–5 ownership and advisory failures. A new bundle avoids
  changing existing all selections. One more inventory entry is the accepted cost.
- AC-02. `global/intent/agent-runtime-ownership`, Priority and Left open, permits uneven
  delivery and explicit recovery. Keep `ADR-reject-adaptive-lifecycle-hooks` §4 intact.
  Native JSON follows `ARCH-08-1-agent-output` §2. No blocking decision or ledger read.
- AC-03. Keep `CAP-DIST-working-context#optional-notes`, `CAP-DIST-working-context#no-authority`
  and `ADR-task-approach` §4. Reissue costs a handoff to preserve user direction
  (`global/intent/orchestration-purpose`, Priority). No conflict or new ADR.

## 2. Architecture Overview & Impact

US-1 uses the existing bundle and handler entry points of devkit-dist. US-2 uses a host service
and the development constitution and permitted delegate briefs. No new edge. Update both
wheel inventories, capability and reference pairs and missing-signal routing per
`PROP-context-refresh-reminder-target`. Check the registration and actual receipt separately.
`DOMAIN-bundle-selection-and-installation` keeps its existing states. `DESIGN-working-context`
keeps its schema because the handler performs no I/O.

- Use `packages/devkit-dist/src/devkit_dist/features/host/usecases/runner.py#DispatchHostHook`
  for validated dispatch and `packages/devkit-dist/src/devkit_dist/features/host/models/hooks/model.py#HookResponse`
  for rendering through the existing adapter.
- Separate from `packages/devkit-dist/src/devkit_dist/features/host/services/observation.py#observe`
  because recording even a timestamp would break statelessness. No shared helper needed.

## 3. Component & Interface Design

```text
Codex SessionStart → receipt-bound dispatch → remind(event: HookEvent) → HookResponse
Recipient → reload guidance → permitted bare refresh → independent brief check
```

Register context-reminder:refresh with matcher ^compact$. Check host, event and exact source
in the service too. Return one fixed instruction or empty context. The hook runs no recovery.
No migration. The integrated reader now supports native discovery. Use exit 2 only for the
unverified case. Without a permitted read keep the ordinary brief.

## 6. Verification & Test Plan

- AC-01. Check CLI sync, defaults, clean receipt replay, foreign state, unsupported agents,
  removal, wheel contents and `just test-dist`. Compare opt-in with the same head disabled.
- AC-02. Verify installed dispatch, malformed sources, private canaries and unchanged state.
  Record the Host's real local Codex matrix against the runnable commit separately from tests.
- AC-03. Exercise recovery with normal guidance, no hint beyond the delivered cue for roots
  or the permitted brief for children. Check absence of authority and both approaches in
  development integration tests and working-context CLI E2E.
- Run `just lint-check`, `just check`, `just test-affected --base 8707c1acf0371c5fb08389aadb28934118d486c6`,
  rules and sync checks. Reuse transport results only while the shipped hook remains identical.
