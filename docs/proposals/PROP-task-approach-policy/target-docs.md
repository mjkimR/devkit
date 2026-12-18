---
id: PROP-task-approach-policy-target
title: Target Living Spec Structure for PROP-task-approach-policy
status: draft
proposal: PROP-task-approach-policy
created_at: 2026-12-18
targets:
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/steering/glossary.md
  - file: docs/development/reference/distribution.md
  - file: docs/decisions/2026-11/20261102-adaptive-development-and-research.md
---

# [Blueprint] PROP-task-approach-policy: Resolve one development approach per task

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DIST-sync-and-transactions`

Keep § Shared development approach as project policy. Clarify in its prose and summary that the project
value is the intake default. Keep the shared parser, snapshot semantics, errors and sources. Add a task
resolution subsection, its interfaces and the implementing project use case and CLI adapter to entrypoints.

1. **New task default**: WHEN a new task has no explicit entry, the resolver MUST capture the validated project approach and its source at intake.
2. **Explicit task choice**: WHEN a new task names `/spec` or `/adaptive-dev`, the resolver MUST capture respectively `sdd` or `adaptive-dev` with that entry as origin.
3. **Task continuity**: WHEN a valid continuation carries no entry selector and live evidence agrees on task identity, approach and origin, the resolver MUST return that task unchanged across delegation, follow-ups, worktrees and valid default changes.
4. **Unresolved continuation**: IF a continuation lacks a unique live task, carries an entry selector or has missing, ambiguous or conflicting evidence, THEN the resolver MUST refuse with `TASK_APPROACH_UNRESOLVED` (exit 2) before any dependent action.
5. **Task inspection**: WHEN resolution succeeds, the resolver MUST report the task ID, approach and original source separately from the current project default and its source.
6. **Read only resolution**: The resolver MUST leave workspace files and configuration unchanged.
7. **Project validation first**: IF checkout policy is invalid, THEN task resolution MUST return the existing configuration error before interpreting task data.
8. **Legacy task evidence**: WHEN a valid continuation carries no entry selector and establishes the original approach of an active task that predates task selection, the resolver MUST preserve that approach with the supplied historical origin.
9. **Invalid task request**: IF input violates the request format, THEN the resolver MUST refuse with `ARGUMENT_INVALID` (exit 2).
10. **Independent project policy**: Task resolution MUST leave existing project inspection, committed policy and readiness inputs unchanged.

Exercise these drafts with `packages/devkit-dist/tests/integration/features/project/test_development.py`
and distribution CLI integration tests. Preserve `devkit config show`, `DevelopmentApproach`,
`read_development_approach(root)` and `development_approach(config)`.

### Interface for the distribution reference

Expose `ResolveTaskApproach().execute(root, request)` through `devkit_dist.features.project`.
Use a typed result with `project` and `task`. The CLI is
`devkit config task-approach [--workspace-root ROOT] [--format json]`. Read one UTF-8 JSON object on stdin.
The project use case validates effective checkout configuration before decoding the request. Support the same
request as a Python mapping for library callers. Render one JSON object on stdout using the existing JSON-only
boundary. Stable errors use the shared advisory object, with no raw input echoed.

| Request field | Contract |
| --- | --- |
| `mode` | Required `new` or `continue`. |
| `task_id` | Globally unique, nonsecret opaque ID supplied by the Host. Use 1–128 ASCII letters, digits, dots, underscores or hyphens. Required on intake. Missing identity on continuation is unresolved. |
| `entry` | Optional on intake, exactly `/spec` or `/adaptive-dev`. Any valid selector on continuation is unresolved, including the same choice. |
| `state` | Continuation only. Caller assessment `active`, `finished` or `unknown`. Missing or non-active state is unresolved. |
| `evidence` | Continuation only. Array of task objects representing all attributable references. Missing or empty is unresolved. Each must match the expected ID. Require identical objects, allowing repeated identical copies. |

A task object has exactly `task_id`, `approach` (`sdd` or `adaptive-dev`) and `origin`.
An inherited origin is `default` (SDD only) or `.devkit/config.toml` (either value). An explicit origin
is the exact matching entry. For a pre-selection task, the caller can supply `legacy-record` or
`legacy-confirmed` with either established value. Use record provenance when records suffice, confirmation
only when records are insufficient and consistent. Reuse that object thereafter. Neither origin overrides
conflicting evidence. Workflow callers verify attribution and active status before constructing the request.

Reject malformed JSON, duplicate keys, unknown fields or values, wrong types, invalid IDs, incomplete task
objects, impossible origin/value pairs and continuation fields on intake as invalid arguments. Apply format
checks before unresolved-state checks. On unresolved evidence the advisory directs callers to recover the
matching live task and original evidence or begin a separate request with a new ID. Never fall back to the
project value. Success exits 0 and returns `project: {approach, source}` and `task` under separate keys.
Follow `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`
for output options, notices, strict mode and errors.

## 2. Use Cases Plan (docs/usecases/)

No user workflow changes at this step. `PROP-sdd-task-entry` and `PROP-adaptive-task-entry` own
the entry scenarios, handoffs and prerequisite checks. Preserve the current lifecycle guards.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

`PADR-task-approach` partially supersedes `ADR-adaptive-development-and-research` §4. Retain the
earlier decision as accepted with only the matching supersession pointer. Check the promoted decision's rule
traces against delivered names. Preserve every other partial supersession.

Architecture search covered development approach, approach policy, project policy, task identity and context,
config show and adaptive-dev. `ARCH-05-2-components` lines 86, 106, 168 and 251 preserve bundle ownership,
guidance handling and the project feature's typed inspection role. `ARCH-05-1-containers` line 192 and
`ARCH-07-deployment` lines 233–240 preserve separate adaptive installation. Engineers still configure project
policy under `ARCH-03-context` line 39. Use the existing distribution → project edge and a `BaseUseCase`
through the configuration adapter under `ARCH-05-4-distribution-components` lines 80–104. No architecture
edit, additional package, new feature edge or storage component is needed.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Extend the Development approach glossary row with the project default and a task's effective choice.
In the distribution reference sections 2–3, add the interface above and its code table. Show a conflict by sending
the result below as evidence for a different active task, then retry with the matching identity.

## 5. System Before & After Comparison (Before & After)

With no project setting, `devkit config show` still reports `sdd` from `default`. The new command
takes `{"mode":"new","task_id":"a7","entry":"/adaptive-dev"}` and returns the following policy fields.

```json
{"project":{"approach":"sdd","source":"default"},"task":{"task_id":"a7","approach":"adaptive-dev","origin":"/adaptive-dev"}}
```

When work remains active, reuse the task object even after a valid project change.

```json
{"mode":"continue","task_id":"a7","state":"active","evidence":[{"task_id":"a7","approach":"adaptive-dev","origin":"/adaptive-dev"}]}
```

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Canonical owner and source identity | Action and verification |
| --- | --- | --- |
| Domain | Development approach glossary row, project and task values in `CAP-DIST-sync-and-transactions` | Distinguish one request from a batch, Unit and checkout. Check A1–A2 against the glossary. |
| Design | Project use case owns resolution. Distribution reference owns transient public request syntax. | Compare CLI and library in A1–A6. No stored format or new datasheet in dist. Lifecycle consumers own retention. |
| Operations | Existing configuration diagnostics and the distribution error table | Show identity recovery in A3–A4. There is no service, persisted store, repair command or operator routing change. |
