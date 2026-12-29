---
id: CAP-HARN-shared-code
title: "Shared Code Markers and Map"
summary: "Source markers, a topic map and opt-in rules that lead a planner to existing code instead of a second version."
area: harness
status: active
entrypoints:
  - packages/devkit-agt/src/devkit_agt/features/shared/
  - packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/rules/
created_at: 2026-12-25
---

# [CAP-HARN-shared-code] Shared Code Markers and Map

## 1. Overview

A marker above a definition names the topic of a shared symbol, the situation it serves and the one it excludes. `devkit shared map` shows the
marked symbols by topic and the unmarked functions of one package, in steps and without a query. A plan records whether it uses, extends or
separates from an existing symbol. Opt-in rules check the markers and report equal copies of a function.
`ADR-shared-code-discovery` explains both decisions.

## 2. Scope

- **In-Scope**: the marker grammar, the `[tool.shared]` configuration, `devkit shared map`, the reuse decision and the rules.
- **Out-of-Scope**: when each workflow plans (`CAP-HARN-agent-guidance`, `CAP-DLV-adaptive-development`), the periodic sweep
  (`CAP-DLV-maintenance-sweep`), document search (`CAP-SRCH-document-search`) and the rules engine (`CAP-GOV-rules-engine`).

## 3. Rules

1. **Marker lines**: A shared symbol MUST carry the lines `SHARED`, `USE_WHEN` and `NOT_WHEN` in this order directly above its definition and decorators.
2. **Marker fields**: The `SHARED` line MUST name the symbol, one configured `topic` and a `summary`, and MAY name a `kind`.
3. **Svelte marker**: WHERE a marker stands in a `.svelte` file, it MUST carry the file name without extension and stand at the top of the script block.
4. **Visibility**: The map MUST show a marked symbol only when a configured path names the file or a containing directory
   and either omits `for` or sets it to a directory containing the `--for` directory. A name that the file system
   accepts under a different case or Unicode normalization MUST match the file as listed. Both forms MUST exclude
   Git-ignored files, pinned copies, links that resolve outside the workspace and files in dependency and cache
   directories excluded from workspace discovery.
   When both a file and its symlink qualify, the map MUST show the symbol once under the file's own name.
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
13. **Function names**: WHERE `--functions` is given, the map MUST print the names of the Python top-level functions without a visible marker of the target package or of the
    named directory by file, private ones included and test files left out.
14. **Function limit**: IF more than 1000 functions match `--functions`, THEN the map MUST print the counts by directory and ask for a directory.
15. **Unsupported language**: IF the target package holds no Python file, THEN `--functions` MUST state that the package's language is not supported.
16. **Reuse decision**: In SDD work, a plan or brief that adds a behavior at risk of a second version MUST record `use`, `extend` or `separate` by the decision
    table for that behavior.
17. **Move before reuse**: WHEN the decision is `extend` in SDD work, the change of the shared owner and its previous callers MUST finish before the feature work, which MUST
    hold no local copy.
18. **Leftover check**: WHEN a move finishes in SDD work, the implementer MUST confirm by the copy check or a search that the old definition is gone.
19. **Move escalation**: IF a move changes a published interface, needs an undeclared dependency edge or a new package, THEN the planner MUST ask the
    user before the work starts, unless a decision of the user in force covers that change (`CAP-DOCS-documentation-ownership#protected-changes`).
20. **Marker check**: `RULE-shared-marker` MUST report in targeted files a malformed marker, an unconfigured topic and a name that differs from an identified
    declaration as errors, and an invalid `[tool.shared]` table or a configured path that does not exist in every run.
21. **Marker placement**: `RULE-shared-marker-placement` MUST report in targeted files as a warning a marker outside the configured paths and a name that is marked
    twice where one task sees both markers.
22. **Unidentified declaration**: IF the rule finds no declared name after a marker, THEN it MUST report no name mismatch.
23. **Copy check**: WHEN a targeted Python file outside tests holds a top-level function equal to others in the repository, `RULE-function-copy` MUST report
    one warning that names each of them.
24. **Equality**: The copy check MUST compare syntax trees without the function name, decorators, docstring and annotations, with parameters and local variables
    numbered in their scope in order of appearance, and with every other name, literal, f-string text and annotation of a nested class unchanged.
25. **Size limit**: The copy check MUST ignore a function whose compared tree has fewer than `min_nodes` nodes (default 30).
26. **Reasoned copy**: WHERE a `SEPARATE` comment above either function names the other one and a reason, the copy check MUST NOT report that pair.
27. **Stale reason**: IF a `SEPARATE` comment in a targeted file cannot be read, stands above no top-level function or names a function that is missing, not compared or no longer equal, THEN the copy check MUST report the comment.
28. **Opt-in preset**: The rules MUST ship in the `shared-code` preset of the `harness` bundle and stay out of its default preset.
29. **Marker decision**: WHERE `[tool.shared]` is configured, WHEN a change merges copies of a behavior into one new or existing symbol, its commit message, and
    its plan if there is one, MUST record whether it marks that symbol, with a reason.

## 4. Interface

### 4.1 Marker

```python
# [SHARED: check_page topic=paging summary="Validate list paging arguments"]
# [USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
# [NOT_WHEN: "adding a listing command that must cap the page size"]
def check_page(limit: int, offset: int, *, item: str = "item") -> None:
```

- The comment prefix is `#` in Python, Ruby and shell files and `//` in JavaScript, TypeScript, Svelte, Vue, C#, Go, Java, Kotlin, Rust and Swift files.
  Other files are not scanned. In a Python file only real comments count.
- `summary` and the two conditions are JSON strings. `kind` is a free label that nothing filters by.
- The declared name is identified in Python, JavaScript, TypeScript and Vue files.
- A deliberate copy carries `# [SEPARATE: <path>#<symbol> reason="..."]` in the comment lines directly above its definition.

### 4.2 Configuration

| Key of `[tool.shared]` | Meaning |
| --- | --- |
| `topics` | The topics a marker may name: lowercase letters, digits and hyphens |
| `paths.path` | A directory or file that holds shared symbols |
| `paths.for` | Optional: only a task at or below this directory sees the symbols of the path |

### 4.3 Output of `devkit shared map`

| Line | Content |
| --- | --- |
| `SHARED_MAP` | `for`, `package`, `source` (the directory that function files are relative to: `src/<name>` if every Python file lies in it) and the numbers of topics, symbols and functions |
| `TOPIC`, `FEATURE` | First screen: the symbols of a topic, and the number of unmarked functions of a feature or directory |
| `SHARED`, `USE_WHEN`, `NOT_WHEN` | `--topic`: the marker with path and line |
| `MODULE` | `--functions`: the unmarked functions of a file |

`--format json` prints one object with `for`, `configured`, `package`, `source`, `topics`, `features` and `notices`, plus `symbols` with `--topic` and
`modules`, `python` and `too_many` with `--functions`.

| Code | Exit | Condition |
| --- | --- | --- |
| `SHARED_CONFIG_INVALID` | `2` | `[tool.shared]` is malformed or names a path that does not exist |
| `SHARED_TOPIC_UNKNOWN` | `2` | `--topic` names no configured topic |
| `SHARED_MARKER_INVALID` | `0` | Warning: a marker is malformed or names an unconfigured topic |

### 4.4 Reuse decision

`context/shared-code.md` of the `development` bundle holds the decision table, the move steps and the criteria of a marker. In Adaptive work
rules 16 to 18 are recommendations (`CAP-DLV-adaptive-development#reuse-decisions`).
