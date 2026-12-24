---
id: PROP-shared-code-catalog-target
title: Living Spec targets for shared-code-catalog
status: draft
proposal: PROP-shared-code-catalog
created_at: 2026-12-24
targets:
  - file: docs/capabilities/harness/CAP-HARN-shared-code.md
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/development/reference/shared.md
  - file: docs/development/reference/README.md
  - file: docs/steering/glossary.md
---

# [Blueprint] PROP-shared-code-catalog: Find and reuse shared code

## 1. System Capabilities Plan

### New document CAP-HARN-shared-code: Shared code markers and map

Area `harness`, `usecases: []`. Entrypoints: the `shared` feature of `devkit-agt` and the two rule packages of the `harness` bundle.

- **In-Scope**: the marker grammar, the `[tool.shared]` configuration, `devkit shared map`, the reuse decision table and the two rules.
- **Out-of-Scope**: when each workflow plans (`CAP-HARN-agent-guidance`, `CAP-DLV-adaptive-development`), the periodic sweep
  (`CAP-DLV-maintenance-sweep`), document search (`CAP-SRCH-document-search`) and the rules engine (`CAP-GOV-rules-engine`).

1. **Marker lines**: A shared symbol MUST carry the lines `SHARED`, `USE_WHEN` and `NOT_WHEN` in this order directly above its definition and decorators.
2. **Marker fields**: The `SHARED` line MUST name the symbol, one configured `topic` and a `summary`, and MAY name a `kind`.
3. **Svelte marker**: WHERE a marker stands in a `.svelte` file, it MUST carry the file name without extension and stand at the top of the script block.
4. **Visibility**: The map MUST show a marked symbol only if its file lies under a configured path without `for` or with a `for` directory that contains the
   `--for` directory.
5. **First screen**: WHEN `--topic` is absent, the map MUST print each topic that has visible symbols with its count and symbol names, then the
   unmarked top-level functions of the target package by file.
6. **Topic view**: WHERE `--topic` is given, the map MUST print the marker lines, path and line of each visible symbol of the named topics.
7. **Target package**: The map MUST take the nearest directory at or above `--for` that holds a `pyproject.toml` or `package.json` as the target
   package.
8. **Future directory**: IF the `--for` directory does not exist, THEN the map MUST use its nearest existing parent inside the workspace.
9. **Fresh scan**: The map MUST read the current source on every call and write no file.
10. **Malformed marker**: IF a marker is malformed, THEN the map MUST leave its symbol out, warn with the file and print the rest.
11. **No configuration**: IF `[tool.shared]` is absent, THEN the map MUST print the functions of the target package and state that no topic is configured.
12. **Unknown topic**: IF `--topic` names no configured topic, THEN the map MUST exit `2` with `SHARED_TOPIC_UNKNOWN` and list the configured topics.
13. **Reuse decision**: A plan or brief that names an existing or new symbol for a behavior at risk of a second version MUST record `use`, `extend` or
    `separate` by the table in section 4.
14. **Move before reuse**: WHEN the decision is `extend`, the change of the shared owner and its previous callers MUST finish before the feature work, which MUST
    hold no local copy.
15. **Move escalation**: IF a move changes a published interface, needs an undeclared dependency edge or a new package, THEN the planner MUST ask the
    user before the work starts.
16. **Marker check**: `RULE-shared-marker` MUST report a malformed marker, an unconfigured topic and a name that differs from an identified declaration as
    errors, and a repeated visible name and a marker outside the configured paths as warnings.
17. **Unidentified declaration**: IF the rule finds no declared name after a marker, THEN it MUST report no name mismatch.
18. **Copy check**: WHEN a checked Python file outside tests holds a top-level function equal to another one in the repository, `RULE-function-copy` MUST report a
    warning that names both.
19. **Equality**: The copy check MUST ignore the function name, local names, docstrings, annotations and decorators, and functions below `min_nodes`
    syntax nodes (default 30).
20. **Reasoned copy**: WHERE a `SEPARATE` comment above the function names the equal function and a reason, the copy check MUST NOT report the pair.
21. **Stale reason**: IF a `SEPARATE` comment names a missing or no longer equal function, THEN the copy check MUST report the comment.
22. **Opt-in preset**: Both rules MUST ship in the `shared-code` preset of the `harness` bundle and stay out of its default preset.

Section 4 holds the marker grammar, the decision table of the proposal, the configuration table (`topics`, `paths.path`, `paths.for`), the output lines
`SHARED_MAP`, `TOPIC`, `MODULE`, `SHARED`, `USE_WHEN` and `NOT_WHEN`, the JSON object and the codes `SHARED_CONFIG_INVALID`,
`SHARED_TOPIC_UNKNOWN` and `SHARED_MARKER_INVALID`.

### `CAP-HARN-command-mount` section 4.2

Add `devkit shared map` to the command catalog.

### `CAP-HARN-agent-guidance`: addition

1. **Reuse before planning**: WHEN planning code in an SDD task, the planner MUST read the shared code map for the target directory or, without it, search the
   repository, and MUST record the reuse decisions of CAP-HARN-shared-code in `plan.md` or, for a session, in its stated approach.

### `CAP-DLV-delivery-roles`: addition

1. **Reuse decisions in leaf briefs**: WHEN a leaf's behavior has a reuse decision, the orchestrator MUST name it with `path#symbol` in the leaf's brief, and the leaf MUST
   return a symbol that does not fit instead of changing it.

### `CAP-DLV-adaptive-development`: addition

1. **Reuse decisions in assignments**: WHEN partitioning code work, the coordinator MUST read the shared code map or search the repository, record the reuse
   decisions of CAP-HARN-shared-code in the assignment brief and assign an `extend` move before the work that uses it.

### `CAP-DLV-maintenance-sweep`: addition

1. **Existing owner**: WHEN the cleanup area proposes a consolidation, the finding MUST name an existing owner also outside the selected roots or state that none was
   found, list every caller with a reason for each that stays, and say whether the duplicate was written after its owner.

## 2. Use Cases Plan

`UC-run-a-maintenance-sweep` keeps its steps and guarantees. The other parts change how an agent plans and add no user goal. No use case document changes.

## 3. Architecture & Decision Impact

- Promote `PADR-shared-code-map` and `PADR-function-copy-check` at handoff.
- `ARCH-05-1-containers`: add `devkit shared` and the shared code feature to the `devkit-agt` entry.
- `ARCH-05-2-components`: add `devkit_agt.features.shared` to the component table.
- `.devkit/architecture.toml`: declare the feature `shared` with the edge to `devkit_dist.features.project`, and its parser as a public module for the two
  rule packages.
- `ARCH-08-1-agent-output` governs the output lines. `WHEN` is reserved for stderr, and `USE_WHEN` and `NOT_WHEN` are other kinds.
- `ADR-cli-leaf-pruning` asks for one command per question. `map` is the only new leaf.

## 4. Development Conventions & Governance

- The `harness` bundle gains the rules `shared-marker` and `function-copy` with guides and tests, and the preset `shared-code`.
- The `development` bundle changes `spec-plan`, the overlap section of `direction-axes`, the overlap section of the Adaptive `discovery` reference, both `implementer`
  roles and the Adaptive `planner` role. The table has one source, and the other files point to it.
- The `code-sweep` cleanup checklist gains the four questions of the proposal.
- New reference page `docs/development/reference/shared.md`, listed in its README. The `devkit-agt` README names the command and the preset.
- This repository selects `harness:shared-code` and configures `[tool.shared]`. The four pairs that the copy check reports are merged or get a `SEPARATE`
  reason.

## 5. System Before & After Comparison

| Step | Before | After |
| --- | --- | --- |
| Planning | The agent may search the repository | The agent reads topics and records a decision per behavior |
| Private helper of a sibling feature | Copied | Moved to a shared owner first |
| Commit | No check | An equal function is reported |
| Sweep | Finds equal and different duplicates | Finds mostly duplicates written differently |

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Unaffected: the glossary holds the two terms, and no lifecycle or relationship between concepts arises | `docs/steering/glossary.md` | Add "Shared symbol" and "Shared code map" with the owner CAP-HARN-shared-code |
| Design | Unaffected: the marker grammar is an interface of the capability, and the scan stores nothing | CAP-HARN-shared-code | Review of section 4 against the reference page |
| Operations | Unaffected: a read-only command and two warnings need no routing by symptom | `docs/operations/` holds no document on rules findings | Rule guides give the remedy |
