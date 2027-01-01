---
id: PLAN-host-note-polish
spec: SPEC-host-note-polish
---

# Technical plan for `SPEC-host-note-polish`

## 1. Constitution & Invariant Review

Read the user's nine refinements in `SPEC-host-note-polish` §4 and these original clauses.

- AC-01, AC-03, AC-09 — `CAP-DIST-working-context#preserve-conclusions`, `CAP-DIST-working-context#conditional-mutation`, `ADR-host-working-notes` §4 and `DESIGN-working-context` §From assignment to file.
- AC-02, AC-08 — `CAP-HARN-agent-guidance#manual-progress`, `CAP-HARN-agent-guidance#working-context-discovery` and `CAP-DIST-working-context#correction`.
- AC-04, AC-07 — `CAP-DIST-working-context#bounded-reminders` and `ARCH-08-1-agent-output`.
- AC-05, AC-06 — `CAP-DIST-working-context#binding` and `CAP-DIST-working-context#concurrent-names`.

No conflicting MUST or ADR change. Keep external runtime ownership and delegate autonomy.
Task evidence and publication under `INV-request-ownership` remain independent of notes.

## 2. Architecture Overview & Impact

US-1 uses the existing project adapter and use case. Use `usecases/working_context.py#_checkpoint`
on the in-memory candidate to share validation and clearing. Use `_check_bindings` after defaulting name.
Use `services/working_context.py#_summary` for clipping and `adapters/cli.py#echo_page` for text.
No new imports or shared abstractions. US-2 changes Host procedures and stale advice.
US-3 updates the migration guide against devkit-dist metadata.

Update `DESIGN-working-context` from the use case and projection for initialization and visibility,
`DOMAIN-delivery-relationships` for binding and handoff examples, both capabilities and
`UC-route-development-intent` for observable behavior. Check references against CLI tests.
No hook event or dispatch changes in `OPS-host-hook-dispatch-routing`. No new operational symptom.
Architecture mentions of Host notes in `ARCH-05-1-containers` and `ARCH-05-2-components` keep project
ownership and separation from sync. `ARCH-05-4-distribution-components` keeps the same bundles.

## 3. Component & Interface Design

```text
Host → context bind → validated candidate → locked write
Host ← summary or detail ← context refresh ← verified checkout and caller
Host → preserved version → context retire → conditional removal
```

`bind` takes the common proof plus `brief`, `completion`, optional `name`, `tags` and `changes`.
After a correction the summary uses `instruction` alone so the stale brief cannot reappear.
Preserve full detail. Indicate hidden progress with a short route to --detail.
Page continuation uses the absolute end offset. Keep the existing output and advisory boundary.

## 4. Storage & State Management

Use the version 2 shape and the same lock and generation. Do not persist changes as a new field.
The Host keeps independent evidence and the exact preserved generation and revision.
Temporary direct work targets the retained checkout explicitly. Paths remain absolute.

## 5. Error Handling & Edge Cases

Keep existing exits in §4 of `SPEC-host-note-polish`. Use a verified handoff on ambiguous identity,
unavailable evidence or a moved store. Preview gives no assurance of handoff coverage.
No new required input or automatic merge. Advise summary consumers about the corrected field.

## 6. Verification & Test Plan

- AC-01, AC-03 — real linked Git worktrees and delayed updates in dist E2E, installed retirement order.
- AC-02, AC-08 — installed examples and successive full corrections, plus missing fields in unit tests.
- AC-04, AC-07 — CLI JSON and text pages, clipping and progress. Compare default JSON byte counts
  from test_context.py at 464e05c9c (2,988 for 50 notes with 2 KiB rationales and 417 for one 32 KiB
  report) with the same fixtures after edits. Measure one bind versus bind plus checkpoint.
- AC-05, AC-06 — count writes with a slot double, check invalid input, duplicate names and revision.
- AC-09 — compare advice with store path derivation and entry points in devkit-dist pyproject.toml.
- Run `just lint-check`, `just check`, `just test-affected --base 3afadb4a4` and the same with
  `--tier e2e`, sync and rules checks. Recheck affected comparisons after any fix.
