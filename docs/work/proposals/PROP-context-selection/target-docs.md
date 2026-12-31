---
id: PROP-context-selection-target
title: Target Living Spec Structure for PROP-context-selection
status: draft
proposal: PROP-context-selection
created_at: 2026-12-31
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-working-context.md
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/system/designs/distribution/DESIGN-working-context/design.md
  - file: docs/reference/development/reference/distribution.md
  - file: docs/reference/background/glossary.md
---

# Working context selection blueprint

## 1. Capability drafts

### CAP-DIST-working-context

Update the summary, scope and interface. Keep the existing rule IDs on delivery.
`CAP-DIST-working-context#private-refresh` continues to cover confirmed reads.

1. **Bound thread read**: Replaces **Independent proof**. WHEN a supported distinct native caller runs bare refresh in its verified Git project and checkout, the command MUST return only that caller's active native bindings with their current corrections, pending decisions and next checks without any user-supplied lookup input.
   `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
2. **Unavailable identity**: IF a native read lacks a verified checkout, distinct caller or matching active binding, THEN refresh MUST refuse with `CONTEXT_UNVERIFIED` (exit 2) and no private data.
   `packages/devkit-dist/tests/integration/cli/test_context.py`
3. **Concurrent names**: WHEN binding another Host context, the command MUST require a distinct assignment key and unique active Host name within its task.
   `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
4. **Conflicting callers**: IF a proposed native binding would mix Host and child roles or assign a child thread to concurrent assignments in one checkout, THEN the command MUST refuse it without changing any binding.
   `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
5. **Scoped inspection**: WHEN filtering or inspecting notes, refresh MUST narrow only the caller's readable set without setting any write target.
   `packages/devkit-dist/tests/integration/cli/test_context.py`
6. **Exact target**: WHEN saving, replacing or retiring a note, the command MUST require the explicit verified task and assignment even if only one note remains.
   `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
7. **Preserve conclusions**: WHEN retiring an investigation, the Host MUST verify that applicable conclusions, scope, source and evidence survive in a permitted parent note or handoff.
8. **Reported sharing**: WHEN an authorized Host explicitly reports a shared caller against a verified current binding, native refresh MUST withhold all views for that identity in that checkout until the affected bindings are withdrawn.
   `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
9. **Assignment stop**: Replaces **Recovery preview**. WHEN the authorized Host verifies task, ownership, assignment and cessation of the Host's own work on that assignment or independent stop of the former caller, preview MUST return just the matching generation and revision without a receipt.
   `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
10. **Self retirement**: WHEN the retiring Host is the former caller, the command MUST verify the stored Host role, owner and explicit assignment at both preview and apply before accepting assignment-specific stop evidence.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`

### Interface

- Keep `bind [--replace [--preview]]` and existing active evidence on stdin. Accept optional
  `tags` as distinct nonblank strings. Host assignments beside `host` have explicit stable keys.
  The normal new Codex binding supports native recovery. A pre-change binding remains private to
  the confirmed path until verified replacement. Never infer permission from a shared session.
- Reserve a separate bind request with `shared: true` for an explicit collision report. Use the
  existing verified Host, location, task and assignment fields plus the affected caller and
  current generation and revision. Match the binding's Host. Success acknowledges only the
  read hold (exit 0). This request creates no assignment. Reject invalid combinations or stale
  versions without changing access. Ordinary failed binds have no side effects on existing notes
  or eligibility. While held, reject native and confirmed reads for the shared caller before
  applying filters. Keep confirmed recovery available for distinct callers. If the version was
  lost, use the existing stop and preview path before reporting or replacing. With no such
  verification keep both actors on their independent briefs.
- `refresh` without confirmation takes no stdin. One result gives assignment detail and its version.
  Several give a deterministic overview grouped by task. Use `refresh --tag TAG` for a filtered
  overview and `refresh NAME [--task-id ID]` for one detail. An ambiguous name or no match returns
  `CONTEXT_UNVERIFIED` (exit 2). Preserve `refresh --confirm` as a single exact read.
  Allow `--evidence` only on a single detail. Keep invalid combinations on `ARGUMENT_INVALID`.
- Show task, assignment, name, role and the proposed reminders in text and JSON, with an explicit
  verification step. Keep `CONTEXT` and optional `EVIDENCE` sentinels or one JSON object.
  Use the existing advisory boundary. Preserve `CONTEXT_UNAVAILABLE` for invalid records.
- Keep `checkpoint`, `retire [--preview]` and version checks. Show how to close a named
  investigation in command help. Honor the same Host assignment stop check on preview and apply.
  Require independent stop evidence for delegates. Preserve `CONTEXT_STALE` for stale pairs, including after reuse.

## 2. Use case

Update `UC-route-development-intent` extension 2r. Start without a task ID, recover a useful
hint, then obtain independent evidence. Include the case where none is available and action stops.

## 3. Architecture and decisions

`ARCH-05-1-containers` keeps optional notes in distribution. `ARCH-05-2-components` §2 already
assigns the command and recovery guidance to their respective owners. `ARCH-05-3-command-plugins`
already reserves the command. No package, edge, plugin, runtime, published ownership or task
resolution change. No ADR replacement. The read choice stays local to this feature.

## 4. Documentation and guidance

Update the distribution reference's assignment notes, examples and error table, the package
READMEs and development bundle sources for common discovery, working context, Adaptive delegation
and SDD brief payloads. Show one early binding and the exact argument-free path before approach
reconstruction. Preserve all required reads before work. Update integration checks for those
briefs and regenerate managed outputs through sync. Match `ARCH-08-1-agent-output`,
`CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit` for deterministic output and remedies.
Keep the glossary's assignment and binding
rows consistent. Follow `global/intent/release-compatibility`, Priority for any required upgrade
actions in `guides/MIGRATION.md`. Do not silently expose or delete earlier notes.

## 5. Before and after

Today the caller prepares the current assignment to see any saved next step. With a new native
binding, the same checkout and thread can first read the saved check, including when the task
is unknown. The original verification path still governs consequential actions and writes.

## 6. Responsibility and maintenance

| Responsibility | Owner and trigger | Action and evidence |
| --- | --- | --- |
| Domain | `DOMAIN-delivery-relationships`, assignment example | Show two Host assignments in one task. Separate inspection from task continuity, generations and name reuse. Check against AC-03. |
| Design | `DESIGN-working-context`, `WorkingContext.execute` and `ContextStore` | Update key lookup, read eligibility, conflict handling, locking and datasheet, with an example distinguishing new and pre-change records. Test file safety, simultaneous binds and version races. |
| Operations | Existing distribution reference, assignment notes and error table | Distinguish missing caller, shared session, wrong checkout, missing independent evidence and stale mutation. Exercise AC-01/02 and preview after stale apply. No new operational route across systems. Sync and hook dispatch remain outside the command. |
