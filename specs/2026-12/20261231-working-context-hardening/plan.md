---
id: PLAN-working-context-hardening
spec: SPEC-working-context-hardening
---

# Technical Plan for `SPEC-working-context-hardening`

## 1. Constitution & Invariant Review

Read the user's hardening scenarios in §4, global/intent/orchestration-purpose and
global/intent/agent-runtime-ownership §Priority before every task. No ADR conflict. Preserve
`INV-request-ownership` and `CAP-DIST-sync-and-transactions` active task resolution.
Apply these original clauses of `CAP-DIST-working-context`.

- AC-01, AC-02. Rules 8–10 and 26–32. Keep correction precedence and conditional mutation.
- AC-03. Rules 6, 7, 15 and 24. Fail closed and keep collision holds.
- AC-04. Rules 1–3, 8, 17, 21 and 22. No authority from notes.
- AC-05. Rules 4–7 and 18–21. Apply `ARCH-08-1-agent-output` paging,
  `CAP-CLI-agent-cli-toolkit` and `CAP-ADV-agent-advisory-protocol` at the adapter.
- AC-06, AC-07. Rules 11–17 and 23–25, `CAP-HARN-agent-guidance` rules 50–57 and
  `UC-route-development-intent` step 2r. Keep rechecks even without notes.
- AC-05, AC-06. global/intent/release-compatibility §Priority allows direct changes with migration help.

## 2. Architecture Overview & Impact

At cb1badbc2 the assignment-note architecture entries found by searching for working context,
assignment notes and devkit context are `ARCH-05-1-containers` and `ARCH-05-2-components`.
Keep the project feature and resolver boundary. Update `DESIGN-working-context` for lock and direction
transitions, distribution reference for syntax, migration guide for changed reads, and capability and use case
contracts for new checks. `DOMAIN-delivery-relationships` keeps assignment and revision identities.
`OPS-host-hook-dispatch-routing` covers missing reminders and no hook changes.
Verify by comparing implementation, instructions and examples during reconciliation.

Reuse under packages/devkit-dist/src/devkit_dist:
- adapters/cli.py#sentinel, adapters/cli.py#echo_page and adapters/cli.py#echo_json for output.
- features/project/repositories/working_context.py#ContextStore and #checkout_root for Git and locks.
  Use libs/devkit-core/src/devkit_core/core/locks.py#flock_fd on existing directories.
- features/project/usecases/task_approach.py#ResolveTaskApproach and features/project/models/strict_json.py#strict_json_loads
  for original evidence and decoding. Keep projection separate from unrelated distribution guidance lookup.
  New helpers local to this feature need no shared marker.

## 3. Component & Interface Design

```text
context CLI → WorkingContext → ContextStore
                 ↓
            reminder projection
```

One wave shares this fixed interface. Pass authorized full flat rows (including task fields, request, tags,
version and effective fields) to `features.project.services.working_context.present(rows, *, detail, evidence, offset, tagged)`.
Sort by task ID then name. Boolean detail and evidence default false, integer offset defaults to None.
Refresh accepts --detail, --evidence (implies detail), --offset N and existing filters. Single results
stay flat except tag lists. Lists use contexts and page metadata. Explicit --detail with --offset N
can inspect one listed row even when names are clipped. No offset selects a mutation. Retain a reminder
to verify originals. Bound summary strings to 120 characters, mark truncated fields and omit long
progress, evidence and tag lists. Advertise more decisions and required inspection.
Checkpoint retains confirmed, task_context, request, assignment, generation, revision and changes.
Derive omitted project, worktree and caller only for checkpoint. Use bound role and scope under the exact
generation lock since changing either requires replacement. Reject supplied conflicts. Show an installed example.

## 4. Storage & State Management

Retain private formats and keys. On changed brief or completion retain only eligible progress and evidence from
old local fields. A checkpoint with instruction uses it as effective brief, replaces completion with next_action
and drops pending unless renewed. Keep live Host correction controlling. Clear pending or Host outstanding
with JSON null. Keep independent proof at its source, using request as locator. Guide both SDD cleanup
paths to preserve conclusions then retire under live proof. Quarantine is manual and offline with authorization.

## 5. Error Handling & Edge Cases

Use ARGUMENT_INVALID for masked local writes, CONTEXT_STALE for changed versions and CONTEXT_UNVERIFIED
for an absent store at read entry. Check membership conflicts with keyed lookups. Never disclose malformed
content or arbitrary filenames.

## 6. Verification & Test Plan

- AC-01, AC-02. Reproduce stale replacement and Host checkpoint in unit tests before fixing.
  Check first action, late results and isolated B through CLI and E2E.
- AC-03. Interleave first access and bind, hold and correction in store tests. Check corruption errors.
- AC-04. Check omitted and mismatched input, independent evidence and stale writes in unit and CLI tests.
- AC-05. Compare default bytes with 114565 for 50 × 2 KiB rationales and 33281 for one 32 KiB progress.
  Check paging, clipping, detail and evidence through CLI.
- AC-06, AC-07. Check installed guidance, interruption, fresh clone and path reuse through bundle and E2E tests.
- Run wave checks on the combined tree. Recheck changed inputs before final report.
