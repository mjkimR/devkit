---
id: SPEC-shared-code-catalog
title: Find and reuse shared code through source markers and a topic map
summary: Show a planner the shared symbols by topic, move a private helper to a shared owner before reuse and report equal copies of a function before commit.
status: in-progress
created: 2026-12-25
namespace: global
related_capabilities: [CAP-DIST-content-packages, CAP-HARN-agent-guidance, CAP-HARN-command-mount, CAP-DLV-delivery-roles, CAP-DLV-adaptive-development, CAP-DLV-maintenance-sweep, CAP-GOV-rule-authoring]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-shared-code-catalog] Find and reuse shared code through source markers and a topic map

## 1. Problem Statement & Motivation

`code-sweep` finds duplicated code, and a later change consolidates it. An implementer who does not know the existing symbol
writes a second one in the meantime. `MAT-shared-code-catalog-evidence` records two verified cases, and
`MAT-shared-code-catalog-trial` a third: a feature copied the commit lookup `revision` from a sibling feature, and six replays with a
free choice or an advisory table copied it again.

The goal is fewer duplicates, not none. The minimum is that a behavior which a sweep has consolidated is reused and not written again.

**Hypothesis**: A planner who reads shared symbols grouped by topic picks the correct one and recognizes when none fits. A
binding move to a shared owner prevents the copy of a private helper. A check before commit reports the equal copies that remain.

`ADR-shared-code-map` and `ADR-function-copy-check` hold the decisions, `MAT-shared-code-catalog-trial` and
`MAT-shared-code-catalog-map-trial` the measurements. `PROP-shared-code-catalog-target` drafts the capability rules.

## 2. User Stories

- **US-1**: As a planning agent, I want to see the shared symbols of a topic with their use and their limits, so that I reuse the correct one.
- **US-2**: As a planning agent, I want to see the private helpers of the package I work in, so that I move one instead of copying it.
- **US-3**: As an implementer, I want an equal copy reported before commit, so that it does not land unnoticed.
- **US-4**: As the person who applies a sweep finding, I want to decide whether the consolidated symbol needs a marker, so that the map stays useful.

## 3. Non-Goals

- **A ranked or semantic search for code.** Its result depends on the query.
- **A YAML or generated catalog file.** It goes stale, and parallel tasks collide on it.
- **Detection of the same behavior written differently.** It needs judgement and stays with the sweep.
- **A check that blocks a commit by default.**
- **A reuse check in code review.** It costs a repository search per new symbol. Reconsider if copies recur in changes without a plan.
- **A copy check for languages other than Python.** Reconsider if copies in frontend code recur.
- **Markers in `extensions/devkit-dispatch`.**

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The first screen shows topics and function counts
- **Given** a configured repository with valid markers
- **When** `devkit shared map --for <package directory>` runs
- **Then** it exits `0` and prints one `[SHARED_MAP: ...]` line, one `[TOPIC: <name> count= symbols=]` line per topic with a visible symbol, one
  `[FEATURE: <directory> count=]` line per feature or top-level directory with unmarked functions, and the `[NEXT_CMD: ...]` lines of the next steps
- **And** a symbol under a path with `for` is shown only when that directory contains the `--for` directory

### [AC-02] A topic shows its markers
- **Given** the same repository
- **When** `--topic paging` is added
- **Then** it prints for each visible symbol of that topic the `SHARED` line with path and line, the `USE_WHEN` line and the `NOT_WHEN` line, and no other topic
- **And** an unconfigured topic exits `2` with `SHARED_TOPIC_UNKNOWN` and lists the configured topics

### [AC-03] Function names are shown on request
- **Given** a target package with Python files
- **When** `--functions` or `--functions <directory>` is added
- **Then** it prints one `[MODULE: <file> functions=]` line per file with its unmarked top-level functions, private ones included and test files left out
- **And** more than 1000 matching functions print the `FEATURE` counts and ask for a directory
- **And** a package without a Python file gets an `[OK: ...]` line that says its language is not supported

### [AC-04] The map works on a target that does not exist yet and without configuration
- **Given** a `--for` directory that does not exist, or a repository without `[tool.shared]`
- **When** the map runs
- **Then** the nearest existing parent decides the target package, and the missing configuration is one `[OK: ...]` line, with exit `0` in both cases
- **And** a `--for` directory outside the workspace exits `2` with `ARGUMENT_INVALID`

### [AC-05] A malformed marker does not hide the others
- **Given** a file with a malformed marker and a file with a valid one
- **When** the map runs
- **Then** it prints the valid symbol, leaves the malformed one out and warns with `SHARED_MARKER_INVALID`, the file and the line
- **And** an invalid `[tool.shared]` table exits `2` with `SHARED_CONFIG_INVALID`

### [AC-06] The marker rule reports defects
- **Given** a project that selects `harness:shared-code`
- **When** a targeted file holds a marker with a missing, repeated, misordered or unterminated line, an unknown key, an unconfigured topic or a name that
  differs from the identified declaration
- **Then** `RULE-shared-marker` reports an error at that line
- **And** `RULE-shared-marker-placement` reports a marker outside the configured paths, or a name marked twice in one visibility scope, as a warning
- **And** a marker above a declaration that the pattern does not identify reports no name mismatch

### [AC-07] The copy check reports equal functions
- **Given** two Python top-level functions outside tests that are equal except for name, docstring, decorators, annotations and local names
- **When** the rules run and one of the files is targeted
- **Then** `RULE-function-copy` reports one warning at that function and names every equal function
- **And** a function below `min_nodes`, a different literal, a different outside name or a different f-string text is not reported

### [AC-08] A deliberate copy keeps its reason
- **Given** a comment `# [SEPARATE: <path>#<symbol> reason="..."]` above one of two equal functions
- **When** the rules run
- **Then** the pair is not reported
- **And** a comment whose target is missing or no longer equal is reported at its line

### [AC-09] The rules are opt-in
- **Given** a project that selects no preset of the `harness` bundle
- **When** it synchronizes
- **Then** none of the three rules is installed, and `harness:shared-code` installs them

### [AC-10] The command belongs to the harness
- **Given** an environment without `devkit-agt`
- **When** `devkit shared` runs
- **Then** it exits with `HARNESS_COMMAND_UNAVAILABLE`

### [AC-11] Planning and implementing guidance use the map
- **Given** the synchronized `development` bundle
- **When** an agent plans, partitions or implements code, also in a session task without a plan
- **Then** the text it loads names `context/shared-code.md`, which holds the decision table, the move steps and the marker decision

### [AC-12] The sweep names owner, callers and order
- **Given** the synchronized `code-sweep` skill
- **When** its cleanup area proposes a consolidation
- **Then** its checklist asks for an existing owner outside the selected roots, for every caller with a reason for each that stays, and whether the duplicate was written after its owner

### [AC-13] This repository uses the parts
- **Given** the finished change
- **When** `devkit rules check` and `devkit shared map --for packages/devkit-docs` run here
- **Then** none of the rules reports a finding, the five known groups are merged or carry a reason, and the first screen takes at most 2000 tokens
- **And** every reviewed owner of an earlier consolidation is marked or listed with the reason why it is not

## 5. Behavior in Detail

### Marker

The source comment is the only record of a shared symbol. It moves and disappears with the named declaration.

```python
# [SHARED: check_page topic=paging summary="Validate list paging arguments"]
# [USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
# [NOT_WHEN: "adding a listing command that must cap the page size"]
def check_page(limit: int, offset: int, *, item: str = "item") -> None:
```

```tsx
// [SHARED: UserSelector topic=people-search kind=component summary="Search for and select one user"]
// [USE_WHEN: "adding a single-user picker with the standard layout"]
// [NOT_WHEN: "building a custom layout that needs only the search state"]
export function UserSelector(props: UserSelectorProps) {
```

The marker follows the one-line grammar of `ARCH-08-1-agent-output`. Free text is a JSON string.

| Line | Content |
| --- | --- |
| `SHARED` | Symbol name, `topic`, optional `kind` and `summary` |
| `USE_WHEN` | The task the symbol serves |
| `NOT_WHEN` | The nearby situation the symbol excludes |

- All three lines are required, in this order, directly above the definition and its decorators, in the comment syntax of the language.
- `USE_WHEN` and `NOT_WHEN` name the work in progress and start with a verb in the `-ing` form. A planner who has never seen
  the symbol must be able to answer "am I doing this?".
- `topic` is one of the topics that the configuration lists. A closed list keeps one subject from splitting into `git` and `Git`.
- A topic names what the caller works on and not a technical layer. A picker, its search hook and its request function share one topic,
  so a custom layout finds the hook beside the picker.
- `kind` is a free label for the reader, such as `component` or `hook`. Nothing filters by it.
- A `.svelte` file declares no symbol. Its marker stands at the top of the script block and carries the file name without extension.
- Contract details such as "Limit 0 means all items" stay in the symbol's documentation. The marker holds no caller count.

A symbol qualifies through either route. In doubt, leave it unmarked.

1. **Observed reuse.** At least two features or packages import it outside tests. An agent unaware of it would
   plausibly write it again, and a different version would cause a named problem.
2. **Project standard.** An existing decision or published interface designates it for a specific use, such as a design system's
   picker. Cite the basis in the change that adds the marker. Anticipated reuse alone is insufficient.

**Consolidated duplicates need a decision, not a marker.** A change that merges copies of a behavior into one symbol, new or existing,
for example to apply a sweep finding, decides whether to mark that symbol. It records the decision with a one-line reason in the commit message,
and in the plan if there is one. For such a symbol this table replaces the two routes:

| Decision | When |
| --- | --- |
| Mark | Code outside the current callers could need the behavior, and its author would not come across the symbol. The merged copies count as evidence that a second version is plausible, so two importing features are not required. |
| Leave unmarked | Only the current callers can need it, the next author would edit the file that already holds it, or a second version would do no harm |

In doubt, mark it if the merged copies came from different features or packages, and otherwise leave it unmarked. An obvious name is no reason
to leave it unmarked: `atomic_write_text` has one and was written again.

If a marked symbol lies outside the configured paths, the change adds its path, with `for` when only that directory may import it.

### Configuration

```toml
[tool.shared]
topics = ["files", "git", "paging", "people-search"]

[[tool.shared.paths]]
path = "libs/devkit-core/src"

[[tool.shared.paths]]
path = "frontend/src/ui"
for = "frontend"
```

- A path without `for` is visible to every task. A path with `for` is visible to tasks that work below that directory.
- Visibility grants no permission to import across a dependency boundary.
- `devkit-dist` passes `[tool.*]` tables through unread, so its schema does not change.

### Topic map

`devkit shared map --for <path>` reads the source on every call and takes no query. `--for` names the directory the task works in.
A directory that the task will create counts as its nearest existing parent.

The map opens in steps:

1. **First screen**: the topics with their symbol names, then the features of the target package with their number of unmarked functions.
2. **`--topic <name>`**, repeatable: the marker lines of the visible symbols of that topic.
3. **`--functions`**: the names of the unmarked functions of the target package by file.
4. **The source** at the printed path and line.

```text
[SHARED_MAP: for=packages/devkit-docs package=packages/devkit-docs topics=6 symbols=45 functions=539]
[TOPIC: git count=11 symbols="run_git run_git_result run_git_text is_ancestor"]
[TOPIC: paging count=2 symbols="page check_page"]
[FEATURE: features/evidence count=59]
[NEXT_CMD: uv run devkit shared map --for packages/devkit-docs --topic <name>]
[NEXT_CMD: uv run devkit shared map --for packages/devkit-docs --functions]
```

```text
[SHARED: check_page topic=paging path=packages/devkit-docs/src/devkit_docs/utils/paging.py line=15 summary="Validate list paging arguments"]
[USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
[NOT_WHEN: "adding a listing command that must cap the page size"]
```

```text
[MODULE: features/evidence/repositories/collection.py functions="run_collection write_index git_head"]
```

| Step | Size in tokens, measured on this repository |
| --- | --- |
| First screen | About 270 for 45 symbols and at most 100 for the features |
| One topic | 290 to 800 |
| Function names | 540 for a package of 80 functions, 3000 to 4400 for the four main packages |

- The target package is the nearest directory at or above `--for` with a `pyproject.toml` or `package.json`.
- `--functions` lists private functions too, so that a sibling feature's helper is visible. It covers Python only. For another language it says so,
  and the planner searches that package as before.
- If the package has more than 1000 functions, `--functions` prints the features with their counts and asks for `--functions <directory>`.
- Classes are not listed. The trials covered functions only.
- A malformed marker leaves its symbol out and prints a warning that names the file. The rest of the map is printed.
- A repository without `[tool.shared]` gets the features and functions and an `[OK]` line that says no topic is configured.

### Decision in planning

The planner reads the first screen once per plan and opens the topics the plan touches. If the plan adds a helper that no topic covers, the
planner reads the function names of the package once. The plan or brief records one decision for each
behavior whose second version would risk an inconsistent contract, such as file replacement, locking, parsing, process
execution, validation or a design system's picker.

| Order | Situation | Decision |
| --- | --- | --- |
| 1 | The symbol fits as it is and the new code may import it | `use` |
| 2 | The behavior fits and only the input or output form differs | `use`, with the conversion at the call site |
| 3 | The behavior exists where the new code may not import it, or a compatible addition serves both | `extend` |
| 4 | Anything else, or doubt about the contract | `separate`, with the contract difference |

- The planner checks the contract in the source before choosing. A brief names `path#symbol` and no line.
- The table covers code symbols. Who owns a decision or an outcome stays with the overlap guidance of each workflow, which the table joins.
- Writing separate code is a normal result. No requirement changes to fit a shared symbol.
- The implementer follows the brief. If the symbol does not fit, the implementer stops at that behavior and reports the difference.
- Without `[tool.shared]` or the command, the planner searches the repository and uses the same table.

### Move first

`extend` is a task of its own that finishes before the feature work:

1. Move the helper to a module that both callers may import under the declared dependencies, or make the compatible addition there.
2. Keep the behavior and update every caller in the same change.
3. Run the tests of the previous callers.
4. Run the copy check or search for the old definition, because a move can leave one behind.
5. Use the shared owner in the new code. Leave no local copy as a stand-in.

- Move only the helpers that the task needs. Some trial runs moved more.
- If the move changes a published interface, crosses a package boundary without a declared edge or needs a new package, the planner
  asks the user before the work starts.
- A move does not require a marker. A move that merges copies records the marker decision.
- A task that applies a sweep consolidation follows the same steps and records the same decision.

### Copy check

`RULE-function-copy` compares the Python top-level functions that the rules engine discovers, without test files. Two functions are equal if their
syntax trees are equal after these changes:

- The function name, decorators, docstring and annotations are left out.
- Parameters and local variables are numbered in order of appearance.
- Everything else counts, including names from outside the function, literals and the text of f-strings.

The rule behaves as follows:

- It reports a function in a targeted file and names every equal function in the repository, also in a group of three.
- A function whose compared tree has fewer than 30 nodes is ignored. The limit is a setting.
- It is a warning. A project can raise it to an error.
- A deliberate copy carries a comment above the definition. The reason moves with the code:

  ```python
  # [SEPARATE: packages/devkit-dist/src/devkit_dist/x.py#_fsync_directory reason="bundled rule runs without devkit-core"]
  ```

- One comment on either side covers the pair. In a larger group every function without a comment is still reported.
- A `SEPARATE` comment whose target is missing or no longer equal is reported. If the comment stands in a file that a staged run does not
  target, the next full run reports it.

`RULE-shared-marker` reports the errors and `RULE-shared-marker-placement` the warnings, because the engine gives a rule one severity:

| Condition | Severity |
| --- | --- |
| A line is missing, repeated, out of order, unterminated or has an unknown key | error |
| The topic is not configured | error |
| The marker name differs from a declaration name that the pattern identifies | error |
| The same name is marked twice under paths with the same `for`, or once under a path without `for` | warning |
| The marker lies outside the configured paths | warning |

The rules ship in a `shared-code` preset of the `harness` bundle. A project selects it, so no consumer gets new findings from an upgrade.

### Code sweep

The cleanup checklist gains three questions. The sweep still writes only its report.

- Look for an existing owner outside the selected roots before proposing a consolidation.
- List every caller of the consolidated behavior, with a reason for each that stays.
- Say whether a duplicate was written after its owner, from the Git history of the run.

The sweep proposes no marker, because its checklist adds no comments (`cleanup.md` section 2) and may name no tool outside its bundle
(`CAP-DIST-essential-bundle#self-contained-skills`). The change that applies the finding makes the marker decision.

Duplicates written differently stay with the sweep, because no other part finds them.

## 6. Retirement Criteria

At the next two sweeps, compare duplicates among symbols created after delivery with those before it. Count for each:

- duplicates of a behavior that an earlier change had consolidated, the main measure, and the marker decision recorded for its owner;
- equal copies that the check reported and planning missed;
- duplicates written differently, and whether the map listed the owner;
- `use` decisions that were later undone.

| Observation | Action |
| --- | --- |
| Duplicates of marked symbols recur although plans read the map | Review the marker text and topics. If they recur after that, retire the markers and the map and keep move first and the copy check. |
| A consolidated behavior is duplicated again and its owner has no marker | Mark it. If the decision was missing, correct the guidance; if it was wrong, correct the criteria. |
| Private helpers of other packages are the main miss | Reconsider cards for unmarked functions |
| The first screen exceeds about 2000 tokens | Test counts without names on the first screen before adding symbols |
| `SEPARATE` comments outnumber the merged pairs | Raise the size limit or retire the check |

If no opportunity for reuse arose, defer the judgement.
