---
id: PLAN-working-context-host-only
spec: SPEC-working-context-host-only
---

# Technical Plan for `SPEC-working-context-host-only`

## 1. Constitution & Invariant Review

- AC-01, AC-02, AC-03 revise `CAP-DIST-working-context` binding, private refresh, scoped update, retirement and child rules. Record the narrower contract in `ADR-host-working-notes` before implementation.
- AC-04 narrows `CAP-HARN-agent-guidance` working context discovery and `CAP-HOST-lifecycle-observation` compact cue. Preserve ordinary brief verification and `INV-request-ownership`. Respect the coordination priority and `ADR-adaptive-kernel-recast` exclusion of a shared ledger.

## 2. Architecture Overview & Impact

Keep the project feature in `ARCH-05-2-components` and `ARCH-05-1-containers`. Update note ownership there and in `DESIGN-working-context`, `DOMAIN-delivery-relationships`, `UC-route-development-intent` and `OPS-host-hook-dispatch-routing` from the CLI, stored record and installed guidance. The capability owns behavior, design owns storage, domain owns roles, operations owns recovery. Check the distribution references, milestone, automation draft, glossary, migration and package guides against help. No new dependencies.
Reuse project/models/strict_json.py#strict_json_loads, project/repositories/working_context.py#ContextStore for atomic writes, Git and locking, project/usecases/task_approach.py#ResolveTaskApproach for evidence and adapters/cli.py#echo_page for paging. Keep `ARCH-08-1-agent-output` output and advisory boundaries.

## 3. Component & Interface Design

Host → context CLI → WorkingContext → ContextStore. Delegates use briefs and reports.

Only Host, explicit independent evidence. All stdin requests common {task_context (same continue object),request,assignment,confirmed:true}. No client role,scope,caller,host,authorized,previous_caller,worktree,project; derive canonical Git location + nonblank CODEX_THREAD_ID on every command; reject extra fields. bind adds name,brief,completion and optional tags, returns assignment/generation/revision. checkpoint adds generation,revision,changes, unchanged Host fields/rules (outstanding explicit carry or null on correction, pending reset, completion_status=reconfirm). retire adds stopped:true and generation/revision (omit pair with --preview). Keep bind with common+shared:true+pair as existing sharing hold on own note only, no new bind or read/checkpoint on held identity, owner retire works. Bare refresh same filters as before. refresh --confirm common only explicit Host read incl existing v1 (v1 never bare). No correct or bind --replace. Keep existing v2 Host records usable, preserve old delegate files inert without allowing reads, overwrite, retire, promotion, or blocking unrelated Host work. No migration/deletion. No automatic role detection or promise of authentication. No new edges. Host task notes stay in Host checkout. No agent assignment lookup for children.

## 4. Storage & State Management

Keep the private Git store and generation checks. Treat explicit Host use as a workflow rule. A thread ID cannot prove a runtime role.

## 5. Error Handling & Edge Cases

Keep CONTEXT_UNVERIFIED for uncertain lookup, CONTEXT_STALE for stale versions, CONTEXT_UNAVAILABLE for unsafe storage and ARGUMENT_INVALID for unsupported inputs. Keep independent verification and ordinary handoff when no safe lookup exists.

## 6. Verification & Test Plan

AC-01 and AC-02 use CLI tests for two notes, compact recovery, corrections and stale mutations. AC-03 uses mixed stored fixtures, unsafe store, shared IDs and cross-checkout refusal. AC-04 checks the installed development bundle and hook. Run the wave checks, affected E2E and document checks on the combined change.
