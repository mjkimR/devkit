---
id: PLAN-task-approach-policy
spec: SPEC-task-approach-policy
---

# Technical Plan for `SPEC-task-approach-policy`

## 1. Constitution & Invariant Review

`ADR-task-approach` covers the limited change to `ADR-adaptive-development-and-research`.
No further conflict. The project feature owns typed inspection under `ARCH-05-2-components`.
Deployment of adaptive tooling remains separate under `ARCH-07-deployment`.

## 2. Architecture Overview & Impact

Use the existing distribution → project edge in `ARCH-05-4-distribution-components`.
For both stories, validate with read_effective_config to preserve local restrictions (AC-05).
Use its source map because merged values already contain defaults.
The glossary owns request meaning. Check concurrent identities against AC-01 and AC-02.
`CAP-DIST-sync-and-transactions` owns behavior. The distribution reference documents transient input,
output and recovery codes verified by AC-03 through AC-06. No service, stored format or operational
routing changes. Use the existing config adapter and JSON boundary under `ARCH-08-1-agent-output`.

## 3. Component & Interface Design

```text
config task-approach [--workspace-root ROOT] [--format json]
  → project.usecases.task_approach.ResolveTaskApproach().execute(root: Path, request: bytes | str | Mapping)
  → {project: DevelopmentApproach, task: TaskApproach}
```

Use frozen result types to preserve identity. Accept one UTF-8 JSON object without duplicate keys
or its mapping equivalent. Reject unknown fields, wrong types and values.
Require string mode new or continue. The string task_id matches [A-Za-z0-9._-]{1,128}.
New requires task_id and allows only optional entry (/spec or /adaptive-dev).
Continue admits task_id, entry, state (active, finished or unknown) and evidence (list).
Each list item has exactly task_id, approach (sdd or adaptive-dev) and origin.
Allow default for sdd, matching explicit entries, .devkit/config.toml and both legacy origins from AC-04.

## 4. Storage & State Management

Retain no state. Compare every validated reference to the expected active identity and the first reference.
An inherited origin describes intake even after policy changes. Callers recover lost contemporary evidence
with its original origin. Use legacy confirmation only when consistent records are insufficient for older work.

## 5. Error Handling & Edge Cases

Validate checkout, then format (`ARGUMENT_INVALID`), then continuity (`TASK_APPROACH_UNRESOLVED`).
Reject even a repeated selector on continuation. Use shared advisory errors without quoting input.

## 6. Verification & Test Plan

Run AC-01 through AC-06 through library and fresh-process distribution integration tests in
`just test-dist`. Verify the project reader and snapshot parser separately. Compare explicit adaptive
intake for a7 against the same command before implementation on d7bd22e90 (unknown command, exit 2).
Run `just lint-check`, `just check`, `just test-affected --base 64b8097ce` and scoped rules checks.
