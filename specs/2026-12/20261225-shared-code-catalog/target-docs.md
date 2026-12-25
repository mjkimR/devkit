---
id: PROP-shared-code-catalog-target
title: Living Spec targets for shared-code-catalog
status: draft
proposal: SPEC-shared-code-catalog
created_at: 2026-12-24
targets:
  - file: docs/capabilities/harness/CAP-HARN-shared-code.md
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/architecture/ARCH-05-3-command-plugins.md
  - file: docs/development/reference/shared.md
  - file: docs/development/reference/README.md
  - file: docs/development/reference/distribution.md
  - file: guides/install/bundle-recommendations.md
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
5. **First screen**: WHEN neither `--topic` nor `--functions` is given, the map MUST print each topic that has visible symbols with its count and symbol
   names, then each feature or top-level directory of the target package with its count of unmarked functions.
6. **Topic view**: WHERE `--topic` is given, the map MUST print the marker lines, path and line of each visible symbol of the named topics.
7. **Target package**: The map MUST take the nearest directory at or above `--for` that holds a `pyproject.toml` or `package.json` as the target
   package.
8. **Future directory**: IF the `--for` directory does not exist, THEN the map MUST use its nearest existing parent inside the workspace.
9. **Fresh scan**: The map MUST read the current source on every call and write no file.
10. **Malformed marker**: IF a marker is malformed, THEN the map MUST leave its symbol out, warn with the file and print the rest.
11. **No configuration**: IF `[tool.shared]` is absent, THEN the map MUST print the target package without topics and state that no topic is configured.
12. **Unknown topic**: IF `--topic` names no configured topic, THEN the map MUST exit `2` with `SHARED_TOPIC_UNKNOWN` and list the configured topics.
13. **Function names**: WHERE `--functions` is given, the map MUST print the names of the unmarked Python top-level functions of the target package or of the
    named directory by file, private ones included and test files left out.
14. **Function limit**: IF more than 1000 functions match `--functions`, THEN the map MUST print the counts by directory and ask for a directory.
15. **Unsupported language**: IF the target package holds no Python file, THEN `--functions` MUST state that the package's language is not supported.
16. **Reuse decision**: A plan or brief that adds a behavior at risk of a second version MUST record `use`, `extend` or `separate` by the decision
    table for that behavior.
17. **Move before reuse**: WHEN the decision is `extend`, the change of the shared owner and its previous callers MUST finish before the feature work, which MUST
    hold no local copy.
18. **Leftover check**: WHEN a move finishes, the implementer MUST confirm by the copy check or a search that the old definition is gone.
19. **Move escalation**: IF a move changes a published interface, needs an undeclared dependency edge or a new package, THEN the planner MUST ask the
    user before the work starts.
20. **Marker check**: `RULE-shared-marker` MUST report in targeted files a malformed marker, an unconfigured topic and a name that differs from an identified
    declaration as errors.
21. **Marker placement**: `RULE-shared-marker-placement` MUST report in targeted files as a warning a marker outside the configured paths and a name marked twice under paths with
    the same `for` or once under a path without `for`.
22. **Unidentified declaration**: IF the rule finds no declared name after a marker, THEN it MUST report no name mismatch.
23. **Copy check**: WHEN a targeted Python file outside tests holds a top-level function equal to others in the repository, `RULE-function-copy` MUST report
    one warning that names each of them.
24. **Equality**: The copy check MUST compare syntax trees without the function name, decorators, docstring and annotations, with parameters and local variables
    numbered in order of appearance, and with every other name, literal and f-string text unchanged.
25. **Size limit**: The copy check MUST ignore a function whose compared tree has fewer than `min_nodes` nodes (default 30).
26. **Reasoned copy**: WHERE a `SEPARATE` comment above either function names the other one and a reason, the copy check MUST NOT report that pair.
27. **Stale reason**: IF a `SEPARATE` comment in a targeted file names a missing or no longer equal function, THEN the copy check MUST report the comment.
28. **Opt-in preset**: The rules MUST ship in the `shared-code` preset of the `harness` bundle and stay out of its default preset.
29. **Marker decision**: WHERE `[tool.shared]` is configured, WHEN a change merges copies of a behavior into one new or existing symbol, its commit message, and
    its plan if there is one, MUST record whether it marks that symbol, with a reason.

Section 4 holds the marker grammar, the configuration table (`topics`, `paths.path`, `paths.for`), the output lines `SHARED_MAP`, `TOPIC`, `FEATURE`, `MODULE`,
`SHARED`, `USE_WHEN` and `NOT_WHEN`, the JSON object, and the codes `SHARED_CONFIG_INVALID`, `SHARED_TOPIC_UNKNOWN` and
`SHARED_MARKER_INVALID`. It names `context/shared-code.md` of the `development` bundle as the owner of the decision table.

Rule inputs: `RULE-function-copy` declares every Python file, because an untargeted file can hold the equal function. `RULE-shared-marker` declares
`.devkit/config.toml` and the files under the configured paths. Both find files through the rules cache, which skips ignored files and `.devkit/managed/`.

### `CAP-DIST-content-packages`

Add `devkit shared` to the harness engines of `devkit-agt` and the opt-in preset `shared-code` to the row of the `harness` bundle.

### `CAP-HARN-agent-guidance`: addition

1. **Reuse before planning**: WHEN planning code in an SDD task, the planner MUST read the shared code map for the target directory or, without it, search the
   repository, and MUST record the reuse decisions of CAP-HARN-shared-code in `plan.md` or, for a session, in its stated approach.

### `CAP-DLV-delivery-roles`: addition

1. **Reuse decisions in leaf briefs**: WHEN a leaf's behavior has a reuse decision, the orchestrator MUST name it with `path#symbol` in the leaf's brief, and the leaf MUST
   return a symbol that does not fit instead of changing it.

### `CAP-DLV-adaptive-development`: addition

1. **Reuse decisions**: WHEN work adds a function, class or component or merges copies, the Host SHOULD read the shared code map or search the repository, name
   the reuse decisions of CAP-HARN-shared-code to the task they concern and finish an `extend` move before the work that uses it.

### `CAP-DLV-maintenance-sweep`: addition

1. **Existing owner**: WHEN the cleanup area proposes a consolidation, the finding MUST name an existing owner also outside the selected roots or state that none was
   found, list every caller with a reason for each that stays, and say whether the duplicate was written after its owner.

## 2. Use Cases Plan

`UC-run-a-maintenance-sweep` keeps its steps and guarantees. The other parts change how an agent plans and add no user goal. No use case document changes.

## 3. Architecture & Decision Impact

- Promote `ADR-shared-code-map` and `ADR-function-copy-check` at handoff.
- `ARCH-05-1-containers`: add `devkit shared` and the shared code feature to the `devkit-agt` entry.
- `ARCH-05-2-components`: add `devkit_agt.features.shared` to the component table.
- `.devkit/architecture.toml`: declare the feature `shared` with the edge to `devkit_dist.features.project`, and its parser as a public module for the two
  rule packages.
- `ARCH-05-3-command-plugins`: add `shared` to the name-only harness list. `HARNESS_COMMANDS` in `devkit_dist/cli.py` changes with it.
- `ARCH-08-1-agent-output` governs the output lines. `WHEN` is reserved for stderr, and `USE_WHEN` and `NOT_WHEN` are other kinds.
- `ADR-cli-leaf-pruning` asks for one command per question. `map` is the only new leaf.

## 4. Development Conventions & Governance

- The `harness` bundle gains the rules `shared-marker` and `function-copy` with guides and tests, and the preset `shared-code`.
- The `development` bundle gains `context/shared-code.md` with the decision table and the move steps. `spec-plan`, the overlap section of `direction-axes`, the overlap
  section of the Adaptive `discovery` reference, both `implementer` roles and the Adaptive `planner` role link to it. `context/sdd.md` and
  `context/adaptive-dev.md` link to it too, because a small task without a plan loads none of the others.
- The `code-sweep` cleanup checklist gains the three questions of the proposal. `context/shared-code.md` holds the marker decision of the change that applies a
  consolidation, because the sweep skill may name no tool outside its bundle.
- New reference page `docs/development/reference/shared.md`, listed in its README. `reference/distribution.md`, `guides/install/bundle-recommendations.md` and the `devkit-agt`
  README name the preset, and the README names the command.
- This repository selects `harness:shared-code` and configures `[tool.shared]`. The five groups that the copy check reports are merged or get a `SEPARATE`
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
