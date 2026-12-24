---
id: PROP-shared-code-catalog
title: Find and reuse shared code through source markers and a topic map
summary: "Show a planner the shared symbols by topic, move a private helper to a shared owner before reuse and report equal copies of a function before commit."
status: reviewing                         # draft | reviewing | accepted
created_at: 2026-12-24
target_area: harness/
namespace: global
priority: medium                      # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - harness/
    - governance/
    - delivery/
    - packages/devkit-agt/src/devkit_agt/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/
    - .devkit/config.toml
    - .devkit/architecture.toml
  excludes:
    - docs/decisions/
    - extensions/devkit-dispatch/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-shared-code-catalog] Find and reuse shared code through source markers and a topic map

## 1. Background & Hypothesis

`code-sweep` finds duplicated code, and a later change consolidates it. An implementer who does not know an existing symbol
writes a second one in the meantime. The same problem arises when a design system publishes a standard component before a
second feature needs it.

`MAT-shared-code-catalog-evidence` records two verified cases:

- Commit `299d41f63` holds one feature that calls `atomic_write_text` and another that writes a temporary file and
  replaces the target itself.
- `SPEC-code-cleanup` created `devkit_docs.utils.paging.check_page`. Commit `4f1477468` made the graph feature's
  existing validator public under the same name. Its different limit rule makes separation correct.

Replays of `299d41f63` found a third case: the feature copied the commit lookup `revision` from a sibling feature. Six replays with
a free choice or an advisory table copied it again (`MAT-shared-code-catalog-trial`).

The measured problem is small, so the solution stays proportionate. It blocks no commit by default and keeps no register beside the source.

**Hypothesis**: A planner who reads shared symbols grouped by topic picks the correct one and recognizes when none fits. A
binding move to a shared owner prevents the copy of a private helper. A check before commit reports the equal copies that remain.

## 2. Technical Spike Results

Planning settled the questions. `MAT-shared-code-catalog-trial` and `MAT-shared-code-catalog-map-trial` hold the trials,
`MAT-shared-code-catalog-moonshot` the independent designs.

| Question | Result |
| --- | --- |
| Can a ranked search find shared code? | Not reliably. Over all 2558 functions, hybrid search put the correct one first in 15 of 24 tasks with markers and in 11 without. No score tells a missing symbol from a fitting one. |
| Does a map grouped by topic? | Yes, at the tested size. The correct function came first in 24 of 24 Python tasks and 12 of 12 frontend tasks. All ten misleading functions were avoided. Tasks without a match were recognized in 13 of 14 and 6 of 6 cases. |
| Are markers needed? | Yes. A map of bare names led to two of the ten misleading functions. `NOT_WHEN` prevented both. |
| Does the map have to be read whole? | No. From topics and names alone, agents opened the needed topic for 36 of 36 tasks with a match, one topic each. |
| What removes the copy of a private helper? | The binding move first: no new copy in 9 of 9 runs, against 6 of 6 with a copy before. This held with every way of finding code, also without a map. |
| Can a check find equal copies? | Yes. It found all seven known copies of `revision` and reports four pairs in the current tree. It misses the same behavior written differently. |
| Can a marker name be checked? | Yes, with a declaration pattern. It named 14889 of 14939 Python declarations and all 123 TypeScript exports, none wrongly. A word match accepts renamed symbols. |

Not tested: a map with hundreds of symbols, a change without a plan, another model and the effect on real tasks.

## 3. Proposed Design & Impact

Four parts work in order. Each covers what the one before can miss.

| Part | When | Covers |
| --- | --- | --- |
| Marker | Written with the shared symbol | Says when to use the symbol and when not |
| Topic map | Planning | Shows shared symbols and the other functions of the target package |
| Move first | Before the feature work | Turns a private helper into a shared one instead of a copy |
| Copy check | Before commit | Reports an equal function that planning missed |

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

1. **First screen**: the topics with their symbol names, then the other functions of the target package by file.
2. **`--topic <name>`**, repeatable: the marker lines of the visible symbols of that topic.
3. **The source** at the printed path and line.

```text
[SHARED_MAP: for=packages/devkit-docs topics=6 symbols=45 package=packages/devkit-docs]
[TOPIC: git count=11 symbols="run_git run_git_result run_git_text is_ancestor"]
[TOPIC: paging count=2 symbols="page check_page"]
[MODULE: src/devkit_docs/features/evidence/repositories/collection.py functions="git_head"]
[NEXT_CMD: devkit shared map --for packages/devkit-docs --topic <name>]
```

```text
[SHARED: check_page topic=paging path=packages/devkit-docs/src/devkit_docs/utils/paging.py line=15 summary="Validate list paging arguments"]
[USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
[NOT_WHEN: "adding a listing command that must cap the page size"]
```

- The target package is the nearest directory at or above `--for` with a `pyproject.toml` or `package.json`.
- `MODULE` lines list unmarked top-level functions, private ones included, so that a sibling feature's helper is visible.
- In the trial the first screen took about 270 tokens for 45 symbols and 550 for the functions of one package. A topic took 290 to 800.
- A malformed marker leaves its symbol out and prints a warning that names the file. The rest of the map is printed.
- A repository without `[tool.shared]` gets the `MODULE` lines and an `[OK]` line that says no topic is configured.

### Decision in planning

The planner reads the first screen once per plan and opens the topics the plan touches. The plan or brief records one decision for each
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
4. Use the shared owner in the new code. Leave no local copy as a stand-in.

- Move only the helpers that the task needs. Some trial runs moved more.
- If the move changes a published interface, crosses a package boundary without a declared edge or needs a new package, the planner
  asks the user before the work starts.
- A move does not require a marker. Add one if the symbol qualifies.

### Copy check

`RULE-function-copy` compares Python top-level functions outside tests. It ignores the function name, local names, docstrings,
annotations and decorators.

- It reports a function in a checked file that equals another function in the repository, and names both places.
- A function below 30 syntax nodes is ignored. The limit is a setting.
- It is a warning. A project can raise it to an error.
- A deliberate copy carries a comment above the definition. The reason moves with the code:

  ```python
  # [SEPARATE: packages/devkit-dist/src/devkit_dist/x.py#_fsync_directory reason="bundled rule runs without devkit-core"]
  ```

- A `SEPARATE` comment whose target is missing or no longer equal is reported, so that a stale reason disappears.

`RULE-shared-marker` checks the markers:

| Condition | Severity |
| --- | --- |
| A line is missing, repeated, out of order, unterminated or has an unknown key | error |
| The topic is not configured | error |
| The marker name differs from a declaration name that the pattern identifies | error |
| Two visible symbols carry the same name | warning |
| The marker lies outside the configured paths | warning |

Both rules ship in a `shared-code` preset of the `harness` bundle. A project selects it, so no consumer gets new findings from an upgrade.

### Code sweep

The cleanup checklist gains four questions. The sweep still writes only its report.

- Look for an existing owner outside the selected roots before proposing a consolidation.
- List every caller of the consolidated behavior, with a reason for each that stays.
- Say whether a duplicate was written after its owner, from the Git history of the run.
- If the repository's agent guide documents a way to publish shared code, propose an entry in that form for a consolidated owner. Name no command
  (`CAP-DIST-essential-bundle#self-contained-skills`).

Duplicates written differently stay with the sweep, because no other part finds them.

### Planning decisions

| Decision | Reason |
| --- | --- |
| A `shared` feature in `devkit-agt` owns the marker parser, the configuration and the map. The rules import the parser. | One grammar for both. `devkit-agt` runs the rules and may use `devkit_dist.features.project`. |
| One command, `map`. No `search` or `list`. | `ADR-cli-leaf-pruning` asks for one command per question. |
| The copy check covers Python only | The trial tested only Python. The rule cache already parses it. |
| The four current pairs are resolved in this change | Each is merged or gets a `SEPARATE` reason, so that the rule starts without findings. |
| Cards for every private helper (moonshot A) are left out | The function names of the package sufficed in the trial. Cards need a model run per symbol. |

`PADR-shared-code-map` and `PADR-function-copy-check` record the two lasting decisions.

### Size

Three dependent waves:

1. The `shared` feature with configuration and map, and both rules.
2. The planning, implementer and sweep guidance.
3. The configuration, topics and first markers of this repository, and the four pairs.

They ship together. A map without a planning step has no reader, and a planning step without markers finds little.

### Non-goals

- **A ranked or semantic search for code.** Its result depends on the query.
- **A YAML or generated catalog file.** It goes stale, and parallel tasks collide on it.
- **Detection of the same behavior written differently.** It needs judgement and stays with the sweep.
- **A check that blocks a commit by default.**
- **A reuse check in code review.** It costs a repository search per new symbol. Reconsider if copies recur in changes without a plan.
- **Markers in `extensions/devkit-dispatch`.**

## 4. Lifecycle & Retirement Criteria

At the next two sweeps, compare duplicates among symbols created after delivery with those before it. Count for each:

- equal copies that the check reported and planning missed;
- duplicates written differently, and whether the map listed the owner;
- `use` decisions that were later undone.

| Observation | Action |
| --- | --- |
| Duplicates of marked symbols recur although plans read the map | Review the marker text and topics. If they recur after that, retire the markers and the map and keep move first and the copy check. |
| Private helpers of other packages are the main miss | Reconsider cards for unmarked functions |
| The first screen exceeds about 2000 tokens | Test counts without names on the first screen before adding symbols |
| `SEPARATE` comments outnumber the merged pairs | Raise the size limit or retire the check |

If no opportunity for reuse arose, defer the judgement.
