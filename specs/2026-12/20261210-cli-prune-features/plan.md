---
id: PLAN-cli-prune-features
spec: SPEC-cli-prune-features
---

# Technical Plan: `SPEC-cli-prune-features` Prune feature CLI leaves: rules context, workflow checks, exec logs, docs area, docs supersession, adaptive show/return

## 1. Constitution & Invariant Review

- Three accepted decisions name a removed command as decided: `ADR-change-scoped-rule-notices` (the explicit read
  companion), `ADR-isolated-test-runs` (the `exec` group owns `logs`) and `ADR-adaptive-assignment-commands` (the
  verbs `return` and `show`). A changed decision is a new ADR with `supersedes`: ADR-cli-leaf-pruning (planned) supersedes
  each in part, and each earlier ADR gains the matching "Superseded in part by" pointer (`decision-writing`).
- The `docs area` removal (AC-04) also replaces clauses of `ADR-area-rollup`, `ADR-blockers-overlay`,
  `ADR-volatile-remark-store` and `ADR-viewer-area-status-data-path`; T-07 adds those statements to the same ADR.
- `workflow checks` and `docs supersession` carry no decision clause: `ADR-partial-supersession-statements` names
  the supersession command only in its consequences, which stay as history.
- `ARCH-05-2-components` lists `exec logs` and `docs supersession` (and `docs area` through its options) in its
  feature table; it is owned by a sibling unit and is reported, not edited. No architecture invariant changes: no
  feature edge, layer or package moves (`ARCH-05-2-components` feature rules, `AGENTS.md` architecture section).

## 2. Architecture Overview & Impact

| Area | Change | Package / feature |
| --- | --- | --- |
| Rules | Delete the `rules context` Click command, `ReadRuleContextUseCase` (`usecases/context.py`), and the session memo (`repositories/read_sessions.py`), excerpt helpers and `RULE_READ_SESSION_*` errors where nothing else imports them | devkit-agt `features/rules` |
| Workflow | Delete the hidden `workflow checks` command and `ListChecksUseCase` | devkit-agt `features/workflow` |
| Isolated execution | Delete `exec logs` and the use case/service code used only by it; `status`/`wait` keep their log paths | devkit-agt `features/isolated_execution` |
| Documents | Add `--supersedes` to `docs refs`; remove the `supersession` command; `SupersessionDocumentsUseCase` remains the computation `refs --supersedes` calls | devkit-docs `features/documents` |
| Evidence (T-07) | Remove the `docs area` Click command (`evidence/cli/area.py`); keep `AreaListUseCase`, `AreaRollupUseCase`, the blockers loader and the devkit-spec provider | devkit-docs `features/evidence`, devkit-spec `features/scope` |
| Adaptive | Remove `assignment show` and `ShowAssignmentUseCase`; fold `return` options into `verify`; remove `ReturnAssignmentUseCase` | devkit-adaptive `features/assignment`, `adaptive_dev` bundle |
| Playbook | `adr-consolidation` step 1 uses `devkit docs refs <ID> --supersedes` | devkit-spec `spec` bundle |

No new dependency, feature edge or entry point. Bundle sources change in `adaptive_dev` and `spec`, so the
orchestrator runs `devkit sync` and commits its tracked outputs.

### Choice for decision 5: a `--supersedes` filter on `refs`

`refs` cannot filter by reference type today: an ADR's frontmatter `supersedes` is decision metadata, not a reference
edge, so `refs ADR-viewer-reduction --direction out` reports its superseded ADRs with `fields=body` only, mixed with
every other body citation, and carries neither the replaced scope nor the statement line. A playbook filter on
`fields=` therefore cannot find the pairs. A `--supersedes` flag that routes to the existing supersession
computation is the smaller change that keeps the playbook's answer (pair, scope, statement) in one command.

### Choice for decision 6: remove `show`, fold `return` into `verify`

`show <id>` returns the folded assignment plus its event history; the `list --format json` item for the same ID is
the same folded assignment plus `observed` (`services/operations.py` `show_assignment`/`list_assignments`). Every
field the bundle guidance reads on resume (goal, stop, grant, governing documents, checks) is in the list item; no
guidance reads the event history. So `show` is removed, not aliased. `verify` takes `return`'s options; with
`--status` it appends the `returned` and the `verified` events inside one ledger transaction.

### Design, domain and operations assessment

- Design: affected IDs are the capability documents in §3 and `UC-find-the-right-documents`; no `DESIGN-*` document
  describes these commands (`devkit docs search` for each command name returns none). Unaffected.
- Domain: no `DOMAIN-*` document names assignment events, supersession pairs or read context. Unaffected.
- Operations: `docs/development/reference/{rules,workflow,exec,adaptive}.md` restate the commands and are updated by
  the owning task; no `OPS-*` document names a removed command.

## 3. Component & Interface Design

### `devkit docs refs ID --supersedes`

```text
devkit docs refs ID [--direction out|in] [--supersedes] [--limit N] [--offset N] [-w DIR] [--format text|json]
```

- With `--supersedes`, `out` lists the decisions `ID` supersedes and `in` the ADRs whose `supersedes` names `ID`,
  in canonical ID order, paged like `refs`. Text: `[REF: <id> path= status= scope=whole|partial line= text=]` per
  pair, then `[PAGE: ...]` and `[NEXT_CMD: ...]` carrying `--supersedes`. JSON: the `refs` page object plus
  `"supersedes": true`, items `{id, path, status, scope, line, text}`.
- `ID` must be an ADR or PADR ID or alias; a rule ID or another kind is `ARGUMENT_INVALID` (exit `2`).
- Without `--supersedes`, output is unchanged.

### `devkit adaptive assignment verify`

```text
devkit adaptive assignment verify <id> [--status completed|needs_input|failed [--final <rev>]
    [--check <name>=<outcome>]... [--unverified <text>]... [--summary <text>]]
```

- `--final`, `--check`, `--unverified` and `--summary` require `--status` (`ARGUMENT_INVALID`, exit `2`).
- With `--status`, the return is recorded exactly as `return` recorded it, then verified; both events are appended
  in one transaction. A refusal before the verification result (invalid status, unresolved `--final`, unavailable
  worktree, closed assignment) appends nothing.
- Without `--status`, behavior is unchanged (`ADAPTIVE_ASSIGNMENT_NOT_RETURNED` when there is no return).
- Output, exit codes and the JSON payload stay those of `verify`.

### Removed commands

`rules context`, `workflow checks`, `exec logs`, `docs supersession`, `docs area` (T-07), `adaptive assignment
show` and `adaptive assignment return` leave the Click groups; Click reports them as unknown (exit `2`). No alias.

## 4. Storage & State Management

The adaptive ledger schema is unchanged: `verify --status` appends the same `returned` then `verified` records the
two commands appended. The rules session memo directory `.devkit/transient/rules/read-notices/` is no longer
written; existing transient files are left as they are.

## 5. Error Handling & Edge Cases

- `RULE_READ_SESSION_EXPIRED` and `RULE_READ_SESSION_UNAVAILABLE` retire with the read companion when nothing else
  raises them; `RULES_TARGET_INVALID` stays where other commands use it.
- `refs --supersedes` on a rule ID or non-decision: `ARGUMENT_INVALID`, fix "Pass an ADR or PADR ID or alias".
- `verify` return-only options without `--status`: `ARGUMENT_INVALID`.

## 6. Verification & Test Plan

- Per task: the task's `_Exit-Check:` commands (focused pytest on the touched test directories).
- Between waves and final: `just lint-check`, `just check`, `just test-affected --base 9dbccdb756566d000508749df6564962b830d893`
  (its automatic `mode=full` fallback not suppressed), `uv run --frozen devkit sync --check`,
  `uv run --frozen devkit rules check` and the docs link checks.
- AC-01..03, 06-08 unknown-command exits: CLI tests in the touched test directories assert exit `2` for each
  removed command.
