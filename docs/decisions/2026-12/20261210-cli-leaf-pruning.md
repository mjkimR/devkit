---
id: ADR-cli-leaf-pruning
title: Prune unused and duplicated CLI leaf commands
summary: "For a command surface agents read in help and docs, we remove leaf commands with no caller and merge duplicates into refs and verify, to keep one command per question without losing information, accepting the loss of hunk reads, log tails, the assignment event view and the area command."
proposal: SPEC-cli-prune-features
supersedes: [ADR-change-scoped-rule-notices, ADR-isolated-test-runs, ADR-adaptive-assignment-commands, ADR-area-rollup, ADR-blockers-overlay, ADR-volatile-remark-store, ADR-viewer-area-status-data-path]
status: accepted
created_at: 2026-12-10
---

# [ADR-cli-leaf-pruning] Prune unused and duplicated CLI leaf commands

Superseded in part by `ADR-adaptive-kernel-recast`: the `devkit adaptive assignment show` removal and the `assignment return` fold into `assignment verify --status` clauses only.

## 1. Context & Problem Statement

Each leaf command is a surface an agent reads in help output, reference docs and capability text. The project
maintains each one with tests and contract rules. Several leaves have no caller of their own or duplicate another
command (`SPEC-cli-prune-features` section 1):

- `devkit rules context` is cited only by its own rule in `CAP-GOV-rules-engine` and by the reference docs.
- The hidden `devkit workflow checks` and its `ListChecksUseCase` serve no workflow, skill or test outside
  themselves.
- `devkit exec logs` repeats evidence that `exec status` and `exec wait` already return as log paths.
- `devkit docs supersession` has one caller, the `adr-consolidation` playbook. It answers a reference question,
  which `devkit docs refs` owns.
- `devkit adaptive assignment show` repeats the matching `list --format json` item, and `return` is always followed
  by `verify`.
- `devkit docs area` has one consumer, the repository viewer, which calls `AreaRollupUseCase` and `AreaListUseCase` in
  process and only matched the command's printed object in a parity test.

Each kept leaf costs context in every help read and adds upkeep to every contract change.

## 2. Decision Drivers

- A smaller agent-facing command surface.
- One command per question.
- No loss of information an agent uses.

## 3. Considered Options

- **Keep the leaves**: nothing to migrate, but agents keep reading the unused and duplicated surface, and the project
  keeps maintaining it.
- **Deprecate with aliases**: callers keep working for a period, but the surface stays as large and an alias
  layer is added to maintain and later remove.
- **Remove or merge the leaves** (selected): the smallest surface; the few callers move to the surviving commands,
  and the information that only a removed leaf showed is lost.

## 4. Decision Outcome

We decided to remove the unused leaves and merge the duplicated ones into the commands that answer the same question.

- `devkit rules context` is removed, together with its bounded hunk excerpts and its session-scoped suppression of
  delivered notices; `devkit rules check` still reports NOTICE findings.
- The hidden `devkit workflow checks` command and `ListChecksUseCase` are removed.
- `devkit exec logs` is removed; `exec status` and `exec wait` keep returning the log evidence paths.
  → `CAP-HARN-isolated-execution` §4 (MUST)
- `devkit docs supersession` merges into `devkit docs refs ID --supersedes`, which lists an ADR's or PADR's
  supersession pairs with scope and statement line and refuses any other subject.
  → `CAP-DOCS-document-lookup` §3.3a (MUST)
- `devkit adaptive assignment show` is removed; the `list --format json` item carries the same recorded fields.
  The assignment group itself was later removed (`ADR-adaptive-kernel-recast`).
- `devkit adaptive assignment return` folds into `assignment verify --status ...`, which records the return and its
  verification in one ledger transaction; `verify` without `--status` re-verifies the current return.
  The assignment group itself was later removed (`ADR-adaptive-kernel-recast`).
- `devkit docs area` is removed; `AreaRollupUseCase` and `AreaListUseCase` stay as library use cases with the same
  opt-in layers as options, and the `devkit.docs.blockers` providers stay, called only by the `blockers` option.
  → `CAP-DOCS-document-lookup#area-rollup` and `CAP-DOCS-document-lookup#blocker-providers` (MUST)
- The repository viewer's area endpoints define their object by the use cases: the rollup's `to_dict()` over every
  namespace, read-only, and the list `AreaListUseCase` returns. → `CAP-VIEW-repository-viewer#area-rollup-endpoint`
  and `CAP-VIEW-repository-viewer#area-list` (MUST)
- A removed command fails as an unknown command; no alias or deprecation shim is kept.
- Removal and merging serve the smaller surface and one-command-per-question drivers; each merge keeps the fields
  agents read, which serves the no-information-loss driver.

Supersedes in part `ADR-change-scoped-rule-notices`: clause 4, the explicit read companion `devkit rules context` with its changed-file status, bounded hunk context and caller-selected transient session suppression of delivered notice fingerprints.

Supersedes in part `ADR-isolated-test-runs`: `logs` among the operations the separate `exec` group owns.

Supersedes in part `ADR-adaptive-assignment-commands`: the verbs `return` and `show` in the `devkit adaptive assignment` command group clause.

Supersedes in part `ADR-area-rollup`: the clause that `devkit docs area AREA` computes the rollup; `AreaRollupUseCase` computes it as a library use case with no command.

Supersedes in part `ADR-blockers-overlay`: the clauses that only `devkit docs area` given `--blockers` calls the blocker providers and computes blockers; only the `blockers` option of `AreaRollupUseCase` does.

Supersedes in part `ADR-volatile-remark-store`: the clause that the area rollup reads remarks only under `--with-remarks`; it reads them only under the `with_remarks` option of `AreaRollupUseCase`.

Supersedes in part `ADR-viewer-area-status-data-path`: the clauses that the viewer answers the exact object `devkit docs area <AREA> --all-namespaces --format json` prints and that one serializer serves the CLI and the endpoint; the viewer answers the object `AreaRollupUseCase` returns with `all_namespaces` and `read_only`.

## 5. Consequences

- **Positive**: help output, reference docs and capability text shrink; the `adr-consolidation` playbook and every
  other reference question use `devkit docs refs`; the adaptive assignment loop takes one command fewer per return.
- **Negative / Risks**: an agent can no longer read changed-file hunks through `rules context`; it reads the diff
  with Git instead. `exec logs --tail` is gone; an agent reads the log files at the paths `exec status` and
  `exec wait` return. The assignment event history that `show` printed has no command view; the ledger still records
  every event, and no guidance reads the history. A return can no longer be recorded for an assignment whose worktree is missing, since `verify --status` verifies at once and needs the worktree; such an assignment is dispatched again or closed. An agent can no longer print an area's rollup on the command line;
  it reads the area in the repository viewer or joins `list --area` and `refs` itself. Callers outside this repository that invoke a removed command fail
  with Click's usage error.
- **Follow-ups**: when a caller needs one of the lost views (hunk context, a log tail, the event history or the area
  rollup), propose
  it as an option of a surviving command rather than restoring the leaf.

## 6. Confirmation

CLI tests in the touched test directories assert that each removed command exits `2` as an unknown command; the
area rollup tests call `AreaRollupUseCase` directly, and the viewer's area tests compare the endpoint with the use case
output;
`RULE-decision-supersession` checks the partial-supersession statements and pointers; `devkit rules check` checks
the restating documents of Decision Outcome.
