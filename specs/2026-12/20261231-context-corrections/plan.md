---
id: PLAN-context-corrections
spec: SPEC-context-corrections
---

# Technical plan for `SPEC-context-corrections`

## 1. Constitution & Invariant Review

No conflicts or decision changes. Read the originals before changing the indicated behavior.

- AC-01. `global/intent/agent-runtime-ownership` and `global/intent/orchestration-purpose` Priority and Left open,
  `ADR-task-approach` §4 and `CAP-DIST-working-context#no-authority`. The base includes
  `SPEC-context-selection`. Keep its native read before reconstruction and its independent action checks.
- AC-02. `CAP-DIST-working-context#private-refresh`, `CAP-DIST-working-context#scoped-update`,
  `CAP-DIST-working-context#correction` and `global/intent/deterministic-checks` Priority.
- AC-03. `ADR-devkit-local-concurrency` §4, `CAP-DIST-working-context#conditional-mutation`,
  `CAP-DIST-working-context#retirement` and `SPEC-agent-working-context` §5 Assignment lifecycle.
- AC-04. `global/intent/orchestration-purpose` Priority and Examples and `ADR-delegated-work-control` §4.
- AC-05. `CAP-HARN-agent-guidance#durable-handoff`, `CAP-DLV-adaptive-development#host-scratchpad`,
  `CAP-DLV-adaptive-development#current-context-record`, `global/intent/adaptive-delegation` Priority and Left open.

## 2. Architecture Overview & Impact

US-1 and US-2 stay in the existing project feature and development guidance. The architecture
search for assignment notes, working context and context commands found `ARCH-05-1-containers` and
`ARCH-05-2-components`. Keep project-local notes separate from sync and workflow state. No new edge.
Keep `ARCH-08-1-agent-output`, `CAP-CLI-agent-cli-toolkit` and `CAP-ADV-agent-advisory-protocol` output.

- Use `project/models/strict_json.py#strict_json_loads` for exact inputs,
  `project/usecases/working_context.py#_read` for identity and version and
  `project/repositories/working_context.py#ContextStore` for locked atomic writes.
  Use `adapters/cli.py#sentinel` and the existing format boundary. Separate validation for a full
  Host correction because its required fields differ from optional progress changes.
- Update `DESIGN-working-context` from WorkingContext and ContextStore for the record and projection,
  `DOMAIN-delivery-relationships` for revision meaning and the two-agent example. Verify both with AC-03.
  Existing stale and unavailable remedies in the distribution reference still suffice (AC-01/02).
  No new runtime symptom, hook, sync, search or wave recovery, so no operations change.
- Keep result reuse in shared guidance reached by both approaches and describe it in
  `CAP-HARN-agent-guidance` and `UC-route-development-intent`. The Host chooses delivery and verifies effects.

## 3. Component & Interface Design

```text
Host -> context correct [--preview] [--format text|json] -> WorkingContext -> ContextStore
Delegate -> refresh [--confirm] or native inspection -> effective brief and required check
```

`CAP-DIST-working-context` owns admissibility. Distribution reference owns syntax. One strict UTF-8
object with task_context, project, worktree, request, assignment, host, authorized true, caller, role and
scope. Apply adds generation, revision and correction with exactly four nonblank strings
(instruction, rationale, completion, next_action). Return only the version on success (exit 0).
A stopped same-access replacement can supply a full matching correction to supersede the old one.

## 4. Storage & State Management

Preserve v1 confirmed-only and v2 native eligibility. Put the optional validated correction outside
fields, align brief and completion, retain progress and project only the Host direction as current.
Use the same slot lock as checkpoint to serialize only one assignment. Keep generation, advance revision.
On unchanged access preserve direction across replacement. Drop private state on any role or scope change.

## 5. Error Handling & Edge Cases

Exit 2 without private values for ARGUMENT_INVALID (invalid change or implicit override),
CONTEXT_UNVERIFIED (identity), CONTEXT_STALE (missing or changed on apply) and existing task or store
refusals. Recheck before retry. A successful write proves neither delivery nor authorization.

## 6. Verification & Test Plan

- AC-01/02. Unit, CLI integration and linked checkout E2E. Compare unchanged X without correction
  with Y after correction on the same head. Check first no-input read, confirmed and tag views, refusal privacy and versions.
- AC-03. Race two processes, replay both orders, retire, reuse and replace with preserved or reduced access.
- AC-04/05. Check shipped guidance, no-note continuity across approach and workspace variants,
  and publication and stale claim examples. The Host owns matched live trials for AC-01/04/05 and
  timing and token comparisons. Scripted tests establish no actual message delivery or agent judgment.
- Run devkit sync and rules checks, just lint-check, just check, just test-affected against the retained
  milestone and just test-dist. Rerun affected checks on repairs.
