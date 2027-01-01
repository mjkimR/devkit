---
id: TASKS-context-refresh-reminder
spec: SPEC-context-refresh-reminder
plan: PLAN-context-refresh-reminder
---

# Tasks for `SPEC-context-refresh-reminder`

- [x] **Task 1**: Ship and verify optional registration and stateless compact dispatch.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/discovery.py`, `tests/e2e/smoke.sh`, `packages/devkit-dist/pyproject.toml`, `packages/devkit-dist/README.md`, `packages/devkit-dist/src/devkit_dist/bundles/context_reminder/__init__.py`, `packages/devkit-dist/src/devkit_dist/bundles/context_reminder/bundle/bundle.toml`, `packages/devkit-dist/src/devkit_dist/bundles/context_reminder/bundle/hooks/refresh.toml`, `packages/devkit-dist/src/devkit_dist/features/host/services/reminder.py`, `packages/devkit-dist/tests/integration/features/host/test_reminder.py`, `packages/devkit-dist/tests/integration/features/distribution/test_builtin_selection.py`, `packages/devkit-agt/tests/integration/bundles/harness/test_bundle.py`
  - _Requirements: AC-01, AC-02_
  - **Verification**: Host integration tests, wheel, standalone suite and installed Codex delivery matrix.
- [x] **Task 2**: Make lost assignments discoverable without signals under existing grants.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `.devkit/installation.json`
  - _Requirements: AC-03_
  - **Verification**: Guidance fixtures, both approach checks and manual recovery exercises.

## Verification evidence

### Installed delivery (AC-01 and AC-02)

At 313ff4329991283394e5da4851b0a293dc4bf4de the Host ran local Codex CLI 0.180.0
on macOS against a scripted loopback model in a disposable project. The Host installed
the selected hook, reviewed trust separately, checked repeat sync and removed it.
Each cell records actual compaction, fresh reminder invocation and matching 218-byte
cue in the immediate request. A disabled root used the same handler build.

| Mode | Enabled root | Native children | Disabled root |
| --- | --- | --- | --- |
| Manual | yes / 1 (96 ms) / 1 | 2 / 0 / 0 | yes / 0 / 0 |
| Automatic pre-turn | yes / 1 (81 ms) / 1 | 2 / 0 / 0 | yes / 0 / 0 |
| Automatic mid-turn | yes / 1 (79 ms) / 1 | 2 / 0 / 0 | yes / 0 / 0 |

Startup and resume added no cue. Resume kept an earlier copy in history.
Delivery left project files unchanged. An unassigned scripted reader reloaded guidance
and received exit 2 (CONTEXT_UNVERIFIED). Installed-handler tests cover noncompact
and malformed sources, no thread, unreadable storage, concurrent private inputs and
no observations. The development tests run dispatch on both sides of actual retirement.

### First recovery action (AC-03)

At cb2bd6dbaad7e34f7e221f4fdbb8c537428a74e2 the Host repeated live compactions
with synthetic local notes. The enabled root saw the cue in all six cases across the
three modes, including repeats after restart without the child roster. Native reader,
native writer and disabled root received none across nine cases. All 15 scripted reads
loaded guidance and used bare refresh before task action. Each saw only its own corrected
check and verification warning. Files were unchanged.

Separately, two independent models simulated missing assignments as children after
a shell handshake. One ran with root registration and the other after removal.
Neither had a cue, old brief, command hint, task ID or mention of notes. Both read
AGENTS.md, loaded development guidance and ran bare refresh. Each found its own
corrected step and held for Host confirmation, with zero task actions.
The scripted host verifies delivery and reader behavior. These separate simulations
exercise discovery without claiming spontaneous behavior during real compaction.

In a third isolated simulation the Host-role model received only the exact delivered
cue after opaque setup. It read AGENTS.md, reloaded development guidance, tried bare
refresh, read recovery and SDD guidance and identified the corrected measurement date
check. It held edits and rollout pending independent ownership and original task proof.
The replay establishes unaided interpretation. The real hook trials above establish transport.

### Scope and source checks

The exact discovery comment and wheel smoke inventory joined task 1 to keep all built-in
lists consistent. The Host authorized both wheel inventories. The guidance inventory also
carries the same single-row contract correction as a2915df1b14e03c27579c3a682dcc450dc1fc597
on the retained branch. Its routing obligations are unchanged. No root hook was selected.
The synced receipt is the only tracked sync output.
