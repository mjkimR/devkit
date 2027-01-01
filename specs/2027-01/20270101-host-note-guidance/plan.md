---
id: PLAN-host-note-guidance
spec: SPEC-host-note-guidance
---

# Technical Plan: `SPEC-host-note-guidance` Guide Hosts through note corrections and recovery

## 1. Constitution & Invariant Review

No conflict. The user in this task fixed all five outcomes. Check the following original clauses.

- AC-01, AC-02: `CAP-DIST-working-context#initial-changes`, `CAP-DIST-working-context#correction`,
  `CAP-DIST-working-context#ambiguous-lookup`, `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit` on errors.
- AC-03, AC-04: `ADR-host-working-notes` §4, `CAP-HARN-agent-guidance#working-context-discovery`,
  `CAP-HARN-agent-guidance#affected-assignments`, `CAP-DIST-working-context#unsafe-storage`,
  global/intent/orchestration-purpose and global/intent/agent-runtime-ownership Priority.
- AC-05: `CAP-HOST-lifecycle-observation` on exact receipt ownership and foreign groups.

## 2. Architecture Overview & Impact

US-1 uses the existing project CLI and use case. Reuse usecases/working_context.py#_text and
the fields validator for requests and records. Return a diagnostic for the first bad change instead of
a boolean so both paths agree, keeping stored errors generic. Leave private validation unmarked as
only that use case needs it. Share help text locally. Choose conditional advice by supplied filter
so the result cannot distinguish no matches from duplicate names. Keep the installed recovery path
short by grouping the preconditions and retry check with recovery. Review the two routing inventory
digests against the same model. Remove only the two historical EOF blank lines requested.

US-2 uses the host reference for exact local removal and verification. Compare the runtime at
58ccd394a with integration fixtures. No dependency, migration or layout change. `ARCH-05-2-components`
keeps notes outside sync. Architecture mentions of context-reminder in `ARCH-05-1-containers` and
`ARCH-05-4-distribution-components` still describe the same bundle.
Reflect Host behavior in the capabilities and use case above, command usage in the distribution and
working-context references and partial restore behavior in `DESIGN-working-context` against ContextStore._read.
`DOMAIN-delivery-relationships` retains the same assignment and revision meanings.
`OPS-host-hook-dispatch-routing` still routes missing cues to the host reference. No dispatch change.

## 5. Error Handling & Edge Cases

Keep the shared advisory boundary. Print only schema identifiers. Preserve unknown-field refusal,
strict JSON, null clearing only on input, explicit confirmation for v1 and version checks.

## 6. Verification & Test Plan

- AC-01, AC-02: compare actual text and JSON advisories with the pre-change pending-array and missing-note cases at 58ccd394a. Exercise both writers, correction and name filters through test_context.py.
- AC-03, AC-04: run installed test_working_context.py, source and wheel routing checks and exercise missing and unsafe locks through test_context.py. Compare delegate text and historical EOF diffs.
- AC-05: test_reminder.py simulates two checkouts and checks foreign entries before and after receipt replacement.
- Run sync checks, just lint-check, just check, devkit rules check --ci and just test-affected for unit/integration then e2e against 75a13d385. Reuse unchanged source results across workflow-only commits.
