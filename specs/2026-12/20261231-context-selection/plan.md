---
id: PLAN-context-selection
spec: SPEC-context-selection
---
# Technical plan for `SPEC-context-selection`

## 1. Constitution & Invariant Review

- AC-01. The user in this task and `global/intent/orchestration-purpose` Priority require a useful
  first read before task reconstruction. Replace the independent proof rule of `CAP-DIST-working-context`
  within explicitly granted native bindings. Preserve its no-authority rule.
- AC-02. `global/intent/agent-runtime-ownership` Priority and Ask first, and
  `CAP-DIST-working-context#ambiguous-lookup` leave identity with the runtime. Refuse uncertain access.
- AC-03. `ADR-devkit-local-concurrency` §4 and `global/intent/local-concurrency` Priority favor
  local serialization with conditional changes. Update recovery preview for stopped Host assignments.
- AC-04. `ADR-task-approach` §4, `CAP-HARN-agent-guidance#interrupted-recovery`,
  `global/intent/adaptive-delegation` Priority and `CAP-DLV-adaptive-development#host-scratchpad`
  preserve original evidence, verified live authority and optional independent handoff.
- No architecture or decision conflict. `ARCH-05-1-containers` and `ARCH-05-2-components` already
  place assignment notes outside sync and workflow records in distribution. No new dependency.

## 2. Architecture Overview & Impact

US-1 and US-2 share the existing project feature. Use libs/devkit-core/src/devkit_core/core/git.py#run_git_text
for isolated Git, locks.py#flock_fd for a directory lock, locks.py#file_lock for each slot and
files.py#atomic_write_text for private writes. Use project/models/strict_json.py#strict_json_loads,
project/usecases/task_approach.py#ResolveTaskApproach and adapters/cli.py#sentinel.
Keep caller and name conflicts local to WorkingContext because these depend on assignment roles.
Use `PROP-context-selection-target` for all six reflection targets. `DESIGN-working-context` owns
key, format and lock order in ContextStore. `DOMAIN-delivery-relationships` illustrates name reuse.
`CAP-DIST-working-context` owns outcomes and codes and `UC-route-development-intent` the recovery route.
Update glossary, distribution reference examples and remedies, both READMEs and development guidance.
No upgrade action required. Prior bindings remain available through confirmation.

## 3. Component & Interface Design

```text
context refresh [NAME [--task-id ID] | --tag TAG | --confirm] [--evidence]
  -> WorkingContext.execute -> ContextStore -> private Git files
context bind [--replace [--preview]] | checkpoint | retire [--preview]
  -> verified continuation -> conditional change
```

Use existing input plus optional distinct nonblank tags on bind. Accept a separate shared=true
bind report with authorized Host, active continuation, location, request, assignment, caller and
current version. Verify ownership before holding that checkout and caller. Return only acknowledgement.
Return one detail or task-ordered rows with reminders. Keep links opt-in on detail.
Follow `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`.

## 4. Storage & State Management

Use version 2 for native eligibility. Validate every candidate and key before disclosure.
Scan current slots to avoid another index. Serialize changes in membership and holds across slots
before locking the target. Preserve atomic per-slot saves. Remove the hold on final withdrawal.
Host stop uses the stored role and owner at preview and apply. Verify transfer in handoff before retirement.

## 5. Error Handling & Edge Cases

Return exit 2 for invalid combinations (ARGUMENT_INVALID), missing or ambiguous identity
(CONTEXT_UNVERIFIED), corrupt notes (CONTEXT_UNAVAILABLE), unsafe paths (PATH_UNSAFE) and
stale mutations (CONTEXT_STALE). Never fall back from explicit confirmation.

## 6. Verification & Test Plan

- AC-01. Exercise bare CLI with closed and open stdin for each role. Compare zero recovery inputs,
  first useful checks and corrections with `MAT-context-selection-evidence`. Host measures live callers.
- AC-02. Check both streams, shared reports, malformed storage, prior notes, linked checkouts and clones.
- AC-03. Exercise conflicting binds and names, tag and detail filters, stale updates and interrupted close.
- AC-04. Run both approaches after default changes, also without notes. Check installed guidance and examples.
- Run targeted pytest including CLI E2E, just lint-check, just check, just test-affected with retained
  base, just test-dist, devkit sync --check and devkit rules check. Repeat affected checks after fixes.

### AC-01 live verification from the Host

The Host compared da18c9b64 with 9fd0fd16b on macOS, Codex CLI 0.180.0 app-server with a
scripted loopback model and hooks off. Bind the Host, a native writer in a linked checkout and a
native read-only reviewer. Save distinct checks, correcting the Host and writer actions. Withhold
task, assignment, receipt and stdin. For each actor run `devkit context refresh` first with no
compaction, then after manual, automatic pre-turn and automatic mid-turn compaction. Repeat with
stdin held open. Compare the private files, unbound refusal and confirmed controls.

The retained version recovered 0 of 12 checks by bare read. The new version recovered 12 of 12
including the applicable corrections and verification reminder, with no foreign or obsolete fields.
Nine real compactions ran. Open-stdin repeats matched, the unbound thread was refused and 42 files
stayed unchanged. Setup through correction took 1.396 s, grouped confirmed controls 210 ms and
first reads 97–111 ms. This measures the scripted command path, not spontaneous agent behavior
or other hosts. The separate Host shell check also passed.
