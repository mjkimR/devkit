---
id: PROP-shared-code-catalog
title: Find and reuse shared code through source markers and hybrid search
summary: Find shared symbols by task and consumer path, optionally filter by kind and tell the implementer which symbols to use or extend and when to write separate code.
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
    - delivery/
    - packages/devkit-agt/src/devkit_agt/features/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/
    - .devkit/config.toml
  excludes:
    - docs/decisions/
    - extensions/devkit-dispatch/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-shared-code-catalog] Find and reuse shared code through source markers and hybrid search

## 1. Background & Hypothesis

`code-sweep` finds duplicated code, and a later change consolidates it. Adaptive discovery already compares paths to the
same outcome (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/discovery.md:21-25`).
The missing step is to find a concrete symbol and pass it to the implementer before editing. The same problem arises
when a design system publishes a standard component before a second feature needs it.

`MAT-shared-code-catalog-evidence` records two verified cases:

- Commit `299d41f63` holds one feature that calls `atomic_write_text` and another that writes a temporary file and
  replaces the target itself. The plan said "atomically" and named no function.
- `SPEC-code-cleanup` created `devkit_docs.utils.paging.check_page`. Commit `4f1477468` made the graph feature's
  existing validator public under the same name. Its different limit rule gives the trial a case where separation is correct.

The measured problem is small. Git execution, frontmatter parsing and file replacement already have widely used
owners. The solution stays proportionate: no check that blocks duplicated code and no maintained register.

**Hypothesis**: Given the same task, a planner with a scoped catalog finds more suitable shared symbols than a planner
with a general instruction to search the repository. Passing the choice in the brief increases correct reuse while
preserving separate implementations where the contracts differ.

## 2. Technical Spike Questions

- **Q1**: How does a search report that nothing fits? In the trial, the correct function scored as low as 0.197 while an
  unrelated query scored up to 0.496, so one similarity floor cannot separate them. Compare a floor on summaries
  with `USE_WHEN` text, a lexical and dense agreement condition, and showing candidates with their `NOT_WHEN` line and no verdict.
- **Q2**: Does indexing the `USE_WHEN` text raise the rank of the correct function, and does indexing the `NOT_WHEN` text raise it for
  the excluded situation, as the design assumes? Use queries written by someone who has not read the descriptions.
- **Q3**: Does the catalog improve reuse beyond a search instruction? Replay file replacement from the parent of
  `299d41f63`, capped graph paging and the frontend cases in Q7. Compare independent runs with the original process,
  a repository search instruction, catalog search and a supplied correct decision. Only the last run gets the answer.
  Record discovery before editing, the brief decision, the implementation and the time spent searching. Check byte
  encoding and file permissions for replacement. Reject the unrestricted paging helper for capped queries.
- **Q4**: Which package owns the feature and its configuration? The starting point is a `devkit-agt` feature that reads
  `[tool.shared]` and calls `devkit_dist.features.search`. `devkit-dist` refuses unknown top-level keys, so a
  `[shared]` table needs a change of its schema.
- **Q5**: Which declaration forms allow reliable name checks? Test Python definitions and decorators, TypeScript
  exports, arrow functions and multiline declarations. Try a word match on the first declaration line. Check for
  false matches on references to a renamed symbol. Report a mismatch only when the declared name can be identified.
- **Q6**: How can the self-contained `code-sweep` skill propose registrations? `CAP-DIST-essential-bundle#self-contained-skills`
  forbids naming a tool that the bundle or host does not provide.
- **Q7**: Does filtering help when several kinds serve the same task? Build a small frontend fixture with a standard
  `UserSelector`, a `useUserSearch` hook and a `fetchUsers` function. Include similar candidates for team search,
  multi-user selection and profile lookup so the visible set exceeds five. Test a standard picker and a custom layout
  that needs only the hook. Compare top-three results and final choices with and without a kind filter in both ranking
  modes. Omit symbol names from the tasks. Verify that a backend consumer cannot see frontend-only entries.

### Planning results

`MAT-shared-code-catalog-trial` records the trials.

| Question | Result |
| --- | --- |
| Q1 | No similarity floor or agreement condition tells a missing symbol from a fitting one. Show candidates with `NOT_WHEN` and no verdict, and keep `list`. |
| Q2 | `USE_WHEN` raises the correct Python function into the first three for 23 of 24 tasks instead of 21. Indexing `NOT_WHEN` raises an excluded symbol in one of ten tasks more. |
| Q3 | The catalog improved nothing: every process found the correct symbol, so no improvement was measurable. In the full-size task the original process copied a private helper of a sibling feature in 3 of 3 runs without noting it. With a search instruction and the decision table, 3 of 3 briefs named the copy and proposed a shared owner first. |
| Q4 | A `shared` feature in `devkit-agt` with `[tool.shared]`. `devkit-agt` already depends on `devkit-dist` and runs the rules, and `devkit-dist` passes `[tool.*]` through unread. |
| Q5 | Compare the name with a declaration pattern, not with a word match. Report nothing if the pattern finds no name. A `.svelte` component has no declaration, so its file name must stand in for one. |
| Q6 | `code-sweep` names no command. If the repository's agent guide documents a way to publish shared code, it proposes an entry in that form. Otherwise it proposes only the consolidation. |
| Q7 | The correct kind puts all 12 frontend symbols into the first three. Final choices were already correct without it. |

The user then rejected search as the way to find shared code, because its result depends on the query.
`MAT-shared-code-catalog-map-trial` tests a grouped map instead, and `MAT-shared-code-catalog-moonshot` holds independent designs.

- An agent that read the marked functions grouped by topic chose the correct one first in 24 of 24 tasks. It avoided all ten
  misleading functions and recognized 13 of 14 tasks without a match.
- With all functions in the index, search placed the correct one first in 15 of 24 tasks with markers and 11 without. The markers
  therefore stay, and Q3 does not justify removing them.
- A binding rule to move a private helper to a shared owner first removed the new copy in 9 of 9 runs. It did so with every way
  of finding code, so that task shows no advantage of the map.
- A check for equal functions found all seven known copies of `revision`.

The proposed direction replaces the search command:

| Part | Function |
| --- | --- |
| Marker | As in section 3, with a topic and no `kind` filter |
| Map | `devkit shared map --for <path>` first prints the topics with the names of their marked symbols, and the names of the other functions of the target package by file. `--topic <name>` prints the summary, `USE_WHEN` and `NOT_WHEN` of one topic. It takes no query. |
| Planning | Read the first screen once per plan, open the topics the plan touches and record `use`, `extend` or `separate` per behavior |
| Move first | `extend` of a private helper moves it to a shared owner before the feature work, without a local copy |
| Copy check | A rule reports a function equal to an existing one before commit, with a reasoned exception |

The copy check changes a non-goal of section 3. A map beyond one readable page, a frontend map and a helper that the plan never
lists are untested. Section 3 describes the earlier search design until the direction is accepted.

## 3. Proposed Design & Impact

### Marker

The source comment is the only record of a catalog entry. It moves and disappears with the named declaration.

```python
# [SHARED: check_page kind=function summary="Validate list paging arguments"]
# [USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
# [NOT_WHEN: "adding a listing command that must cap the page size"]
def check_page(limit: int, offset: int, *, item: str = "item") -> None:
```

The same marker can describe a component in a registered frontend directory.

```tsx
// [SHARED: UserSelector kind=component summary="Search for and select one user"]
// [USE_WHEN: "adding a single-user picker with the standard layout"]
// [NOT_WHEN: "building a custom layout that needs only the search state"]
export function UserSelector(props: UserSelectorProps) {
```

The marker follows the one-line grammar of `ARCH-08-1-agent-output`. Free text is a JSON string.

| Line | Required | Content | Searched |
| --- | --- | --- | --- |
| `SHARED` | Yes | Symbol name, optional `kind` and required `summary` | Name and summary |
| `USE_WHEN` | Yes | The task the symbol serves | Yes |
| `NOT_WHEN` | Yes | The situation the symbol excludes | No, shown with the result only |

Use `kind` for the role a consumer needs. A React function that renders a picker can carry `kind=component`.
Suggested values are `function`, `class`, `component`, `hook`, `type` and `constant`. Projects can use their own
labels such as `composable` without registering them. An omitted kind stays unspecified.

- The three lines stand in this order, directly above the definition and its decorators, in the comment syntax of the
  language. Each statement ends on its own line.
- `NOT_WHEN` stays out of the index to avoid promoting a symbol for the situation it excludes.
- The text is English, because the embedding model reads only English (`CAP-SRCH-document-search`).
- `USE_WHEN` and `NOT_WHEN` name the work in progress and start with a verb in the `-ing` form: "saving a file that
  another process may read". A planner who has never seen the symbol must be able to answer "am I doing this?".
- Keep contract details such as "Limit 0 means all items" in the symbol's documentation.
- The marker holds no caller count.
- Plain `WHEN` is unavailable, because devkit reserves it for advisories on stderr (`ARCH-08-1-agent-output`).

A project rule checks the marker through `devkit rules check`:

| Condition | Severity |
| --- | --- |
| A line is missing, repeated, out of order, unterminated or has an unknown key | error |
| The marker name differs from a declaration name the rule can identify | error |
| Two visible entries carry the same symbol name | warning |
| The marker lies outside the registered paths | warning |

The rule catches malformed markers and stale names. The author decides whether a symbol deserves a marker.

A symbol qualifies through either route.

1. **Observed reuse.** At least two distinct features or packages import it outside tests. An agent unaware of it
   would plausibly write it again, and a different version would cause a named problem.
2. **Project standard.** An existing project decision or published interface designates it for a specific use.
   A design system's standard picker qualifies before a second consumer exists. Cite the basis in the change that
   adds the marker. Anticipated reuse alone is insufficient.

In doubt, leave the symbol unmarked. The import count alone kept 45 of 71 public functions in the Python sample
(`MAT-shared-code-catalog-evidence`, section 2), including internal plumbing.

### Registered paths and scope

`.devkit/config.toml` lists the paths that may publish entries. The key names depend on Q4.

```toml
[[tool.shared.paths]]
path = "libs/devkit-core/src"

[[tool.shared.paths]]
path = "packages/devkit-docs/src/devkit_docs/utils"
for = "packages/devkit-docs"
```

| Location | Published | Visible to |
| --- | --- | --- |
| Repository-wide module | Yes, without `for` | Every task |
| Shared code of one package | Yes, with `for` | Tasks that work below the `for` path |
| Explicitly shared symbols owned by a feature | Yes, with `for` | Tasks under the declared consumer path |

- Register the existing owner. For example, a project can publish `frontend/src/ui` with `for = "frontend"`.
  Visibility grants no permission to import across a dependency boundary.
- A marker outside the registered paths is left out of the results. Its warning refuses no commit.
- An unmarked symbol inside a registered path stays unpublished.

### Command

`devkit shared search "<English query>" --for <path> [--kind <label>]` scans the registered paths on every call.

`--for` identifies the consumer path. By default all visible symbols compete together, including those without a kind.
If supplied, `--kind` selects exact matches within that scope before ranking or limiting results. It never widens the
scope. The label has no ranking weight.

```sh
devkit shared search "select a user from a searchable list" --for frontend/
devkit shared search "manage user search state" --for frontend/ --kind hook
devkit shared list --for frontend/ --kind component
```

- It ranks with the existing `devkit_dist.features.search`. `auto` uses hybrid ranking when the `search` extra is
  installed and lexical ranking otherwise.
- Each result carries the symbol, `kind` when declared, `path`, `line`, `summary`, `USE_WHEN` and `NOT_WHEN`.
  Show up to five candidates. In the Python trial, hybrid ranking placed the expected function first for 4 of 10
  queries and in the first three for 9. Q7 tests whether this carries over to frontend symbols.
- Without the extra it says that the ranking is lexical. The lexical ranking placed 5 of 10 in the first three.
- `devkit shared list --for <path> [--kind <label>]` applies the same filters. It groups entries by source file and
  prints one line per symbol with its declared kind if present, `line` and `summary`.

```text
[SHARED: check_page kind=function path=packages/devkit-docs/src/devkit_docs/utils/paging.py line=15 summary="Validate list paging arguments"]
[USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
[NOT_WHEN: "adding a listing command that must cap the page size"]
```

`line` is the line of the `SHARED` comment, so reading from there shows the marker and the declaration. The
scan computes it on every call. A brief names `path#symbol` instead, because an edit above the function moves the line.

The planner checks the candidate's contract and the allowed dependency direction before choosing it. If no candidate
fits, inspect the visible list without a kind filter. A custom layout can still reuse a search hook even when no
component fits. Planning drops `list` if Q1 gives the search a reliable "nothing fits" answer (`ADR-cli-leaf-pruning`).

### Decision in planning

Search once per behavior when variation risks an inconsistent contract or the project provides a standard for the
task. Examples include file replacement, locking, parsing, process execution, validation, paging and a design system's
picker. Start across kinds unless the task requires a specific role. Record one decision per behavior in the brief.

| Order | Situation | Decision |
| --- | --- | --- |
| 1 | The symbol fits as it is | `use` |
| 2 | The behavior fits and only the input or output form differs | `use`, with the conversion at the call site |
| 3 | The purpose is the same and no existing caller changes behavior | `extend`, as a separate earlier task |
| 4 | Anything else, or doubt | `separate`, with the reason |

A new option that switches between two behaviors indicates a different purpose and leads to `separate`.

The implementer follows the brief and runs no search. If the symbol does not fit, the implementer changes the decision
to `separate` and reports the reason. It never extends a shared symbol on its own.

> Search results are candidates. Writing separate code is a normal result. Do not change a requirement, pass a
> meaningless value or hide an error to fit a shared symbol. Give separate code a different name and record why.

The SDD and Adaptive planning and implementer guidance carry the same decisions.

### Code sweep

- Before proposing a consolidation, look for an existing owner outside the sweep scope too.
- Propose adding a marker to a qualifying symbol. Before proposing removal, check both qualification routes.
- Count a consolidation as finished only when every caller has moved or the report names the reason for each that stays.
- Separate duplicates written after their owner existed from first occurrences. The first count shows whether this works.

The sweep still writes only its report (`ADR-code-sweep-coverage`). The change that applies a finding edits the marker.

### Size

Three dependent waves: the scanner, marker rule, configuration and command; the guidance that calls it; the first markers and
registered paths of this repository. They ship together, because a catalog without a planning step has no reader and
a planning step without entries finds nothing.

### Non-goals

- **A YAML or generated catalog file.** It goes stale between sweeps, and parallel tasks collide on it.
- **A kind registry, hierarchy or per-kind index.** The first version filters a single catalog of named declarations.
  Standalone assets and patterns spanning multiple files remain outside it.
- **A clone detector, a rule that blocks duplicated code or a Git hook.** Reconsider if later sweeps keep finding duplicates of marked symbols.
- **A reuse check in code review.** It costs a repository search per new symbol. A small change without a plan can
  therefore still add a duplicate that waits for the next sweep. Reconsider if such duplicates recur.
- **Korean queries.** They need another embedding model. The trial found neither of two.
- **Markers in `extensions/devkit-dispatch`.**

## 4. Lifecycle & Retirement Criteria

Record results for Q1 to Q3 and Q7 and settle Q4 to Q6 before acceptance. If the supplied decision fails to improve
correct reuse over the original process, keep only the sweep changes. If a general search instruction works as well
as the catalog at comparable cost, keep the guidance and omit the command and markers.

After delivery, sample available plans and briefs at the next sweep. Count confirmed reuse opportunities, uses and
duplicates introduced after publication. Distinguish missed searches, unsuccessful searches and justified separation.
Treat missing records as unknown. If no opportunity arose, defer judgment. If repeated confirmed opportunities yield
no reuse, retire the command and markers and keep the planning decision table.
