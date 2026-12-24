---
id: PROP-shared-code-catalog
title: Find and reuse shared code through source markers and hybrid search
summary: Mark shared functions in source, publish them from registered paths through a scoped hybrid search command, and decide use, extend or separate in planning, so that later development reuses consolidated code.
status: draft                         # draft | reviewing | accepted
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

`code-sweep` finds duplicated code, and a later change consolidates it. No development stage then tells an agent that
the consolidated code exists. The guidance compares reuse only when it settles a product direction
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/direction-axes.md`).
The plan, task, implementer brief and review guidance ask nobody to look for existing code. An implementer may edit
only its assigned paths, so a local copy is easier than an extraction. An import needs no edit outside those paths.

`MAT-shared-code-catalog-evidence` records two verified cases:

- Commit `299d41f63` holds one feature that calls `atomic_write_text` and another that writes a temporary file and
  replaces the target itself. The plan said "atomically" and named no function.
- `SPEC-code-cleanup` created `devkit_docs.utils.paging.check_page`. The follow-up of a later sweep made a second
  public `check_page` in the same package with a different limit rule and no recorded reason.

The measured problem is small. Git execution, frontmatter parsing and file replacement already have widely used
owners. The solution stays proportionate: no check that blocks duplicated code and no maintained register.

**Hypothesis**: If planning searches a small catalog derived from source and writes the result into the implementer
brief, later development reuses consolidated code without an owner's reminder. The brief makes reuse happen. The catalog
makes the search cheap and shows which candidate is the official one.

## 2. Technical Spike Questions

- **Q1**: How does a search report that nothing fits? In the trial, the correct function scored as low as 0.197 while an
  unrelated query scored up to 0.496, so one similarity floor cannot separate them. Compare a floor on summaries
  with `USE_WHEN` text, a lexical and dense agreement condition, and showing candidates with their `NOT_WHEN` line and no verdict.
- **Q2**: Does indexing the `USE_WHEN` text raise the rank of the correct function, and does indexing the `NOT_WHEN` text raise it for
  the excluded situation, as the design assumes? Use queries written by someone who has not read the descriptions.
- **Q3**: Does a `use` entry in the brief change what an implementer writes? Replay the file replacement case of
  `299d41f63` from its parent commit with the original brief, with one search instruction and with the `use` entry.
- **Q4**: Which package owns the feature and its configuration? The starting point is a `devkit-agt` feature that reads
  `[tool.shared]` and calls `devkit_dist.features.search`. `devkit-dist` refuses unknown top-level keys, so a
  `[shared]` table needs a change of its schema.
- **Q5**: How does the rule compare the name in `SHARED` with the definition in languages other than Python? The search
  needs no parser, because the marker names the symbol. The starting point is a word match on the next nonblank line
  that is neither a comment nor a decorator.
- **Q6**: How can the self-contained `code-sweep` skill propose registrations? `CAP-DIST-essential-bundle#self-contained-skills`
  forbids naming a tool that the bundle or host does not provide.

## 3. Proposed Design & Impact

### Marker

The source comment is the only record of a catalog entry. It moves and disappears with the function.

```python
# [SHARED: check_page summary="Validate list paging arguments"]
# [USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
# [NOT_WHEN: "adding a listing command that must cap the page size"]
def check_page(limit: int, offset: int, *, item: str = "item") -> None:
```

The marker uses the one-line grammar of devkit's text output (`ARCH-08-1-agent-output`): `[KIND: value key="free text"]`
with free text as a JSON string.

| Line | Required | Content | Searched |
| --- | --- | --- | --- |
| `SHARED` | Yes | The symbol name and a `summary` of the behavior | Yes |
| `USE_WHEN` | Yes | When to use the function: the situation it serves | Yes |
| `NOT_WHEN` | Yes | When to write separate code: the situation it does not serve | No, shown with the result only |

- The three lines stand in this order, directly above the definition and its decorators, in the comment syntax of the
  language. Each statement ends on its own line.
- `NOT_WHEN` stays out of the index, because its words would raise the function for the situation it excludes.
- The text is English, because the embedding model reads only English (`CAP-SRCH-document-search`).
- `USE_WHEN` and `NOT_WHEN` name the work in progress and start with a verb in the `-ing` form: "saving a file that
  another process may read". A planner who has never seen the function must be able to answer "am I doing this?".
- Neither line describes the function. "Limit 0 means all items" is behavior and belongs in the docstring, with the
  parameters, the return value and the way to call it.
- The marker holds no caller count.
- Plain `WHEN` is unavailable, because devkit reserves it for advisories on stderr (`ARCH-08-1-agent-output`).

A project rule checks the marker through `devkit rules check`:

| Condition | Severity |
| --- | --- |
| A line is missing, repeated, out of order, unterminated or has an unknown key | error |
| The name differs from the definition below it, for example after a rename | error |
| Two visible entries carry the same symbol name | warning |
| The marker lies outside the registered paths | warning |

The two errors are decidable without judgment. Without them a typing mistake or a rename would silently drop the function
from the search. No check decides whether a function deserves a marker.

A function qualifies only if both conditions hold:

1. At least two areas import it. An area is a feature or a package. Tests and files of the same feature do not count.
2. An agent unaware of it would plausibly write it again, and a different version would cause a named problem.

In doubt, leave the function unmarked. The first condition alone keeps 45 of 71 public functions in this repository,
including internal plumbing. A one-line body does not disqualify a function: `atomic_write_text` has one.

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
| Code inside one feature | No | Nobody through the catalog |

- When a second feature needs feature code, move it to the package's shared location and register it there.
- A marker outside the registered paths is left out of the results. Its warning refuses no commit.
- An unmarked function inside a registered path stays unpublished.

### Command

`devkit shared search "<English query>" --for <path>` scans the registered paths on every call and keeps no register.

- It ranks with the existing `devkit_dist.features.search`. `auto` uses hybrid ranking when the `search` extra is
  installed and lexical ranking otherwise.
- It returns three to five candidates with `path`, `line`, `summary`, `USE_WHEN` and `NOT_WHEN`. The trial placed the correct
  function first for 4 of 10 queries and in the first three for 9, so one result is not enough.
- Without the extra it says that the ranking is lexical. The lexical ranking placed 5 of 10 in the first three.
- `devkit shared list --for <path>` prints one line per visible entry with symbol, `line` and `summary`, grouped by source file.
  The file path is the group, so the marker carries no category.

```text
[SHARED: check_page path=packages/devkit-docs/src/devkit_docs/utils/paging.py line=15 summary="Validate list paging arguments"]
[USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
[NOT_WHEN: "adding a listing command that must cap the page size"]
```

`line` is the line of the `SHARED` comment, so reading from there shows the marker, the signature and the docstring. The
scan computes it on every call. A brief names `path#symbol` instead, because an edit above the function moves the line.

The planner searches first and stops when a candidate fits. It reads the list only when no candidate clearly fits, to
confirm that nothing does. Browsing groups before every search is no required step. Planning drops `list` if Q1 gives
the search a reliable "nothing fits" answer (`ADR-cli-leaf-pruning`).

### Decision in planning

The planner searches once, only when the change introduces behavior that is dangerous to vary: file replacement,
locking, parsing, process execution, input validation or paging. It writes one decision per behavior into the brief.

| Order | Situation | Decision |
| --- | --- | --- |
| 1 | The function fits as it is | `use` |
| 2 | The behavior fits and only the input or output form differs | `use`, with the conversion at the call site |
| 3 | The purpose is the same and no existing caller changes behavior | `extend`, as a separate earlier task |
| 4 | Anything else, or doubt | `separate`, with the reason |

A new option that switches between two behaviors indicates a different purpose and leads to `separate`.

The implementer follows the brief and runs no search. If the function does not fit, the implementer changes the decision
to `separate` and reports the reason. It never extends a shared function on its own. The guidance states:

> Search results are candidates. Writing separate code is a normal result. Do not change a requirement, pass a
> meaningless value or hide an error to fit a shared function. Give separate code a different name and record why.

The SDD and Adaptive planning and implementer guidance carry the same decisions.

### Code sweep

- Before proposing a consolidation, look for an existing owner outside the sweep scope too.
- Propose adding a marker to a qualifying function and removing one that no longer qualifies.
- Count a consolidation as finished only when every caller has moved or the report names the reason for each that stays.
- Separate duplicates written after their owner existed from first occurrences. The first count shows whether this works.

The sweep still writes only its report (`ADR-code-sweep-coverage`). The change that applies a finding edits the marker.

### Size

Three dependent waves: the scanner, marker rule, configuration and command; the guidance that calls it; the first markers and
registered paths of this repository. They ship together, because a catalog without a planning step has no reader and
a planning step without entries finds nothing.

### Non-goals

- **A YAML or generated catalog file.** It goes stale between sweeps, and parallel tasks collide on it.
- **A clone detector, a rule that blocks duplicated code or a hook.** Reconsider if later sweeps keep finding duplicates of marked functions.
- **A reuse check in code review.** It costs a repository search per new function. A small change without a plan can
  therefore still add a duplicate that waits for the next sweep. Reconsider if such duplicates recur.
- **Korean queries.** They need another embedding model. The trial found neither of two.
- **Markers in `extensions/devkit-dispatch`.**

## 4. Lifecycle & Retirement Criteria

Accept when Q1 to Q3 have recorded results and Q4 to Q6 have a settled answer. If Q3 shows no difference between the
original brief and the `use` entry, drop the hypothesis and keep only the code sweep changes.

After delivery, the next code sweep reports two numbers: duplicates written after their marked owner existed, and planning
runs whose search returned no usable entry. If no planning run used a catalog entry by then, remove the command and the
markers and keep the planning decision table.
