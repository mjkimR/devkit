---
id: DESIGN-spec-wave-execution
title: "Verifying and recovering a task wave"
status: active
summary: "Connects task and path admission to combined checks and the first-parent commit that establishes a wave's verified inputs."
area: delivery
related_capabilities: [CAP-DLV-spec-bundles, CAP-DLV-delivery-roles, CAP-DLV-delivery-workflows]
related_domains: [DOMAIN-delivery-relationships]
related_operations: [OPS-spec-wave-recovery]
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/references/recovery.md
  - packages/devkit-development/src/devkit_spec/features/entrypoints/repositories/bundle.py
  - packages/devkit-development/src/devkit_spec/features/worker/usecases/check_wave.py
---

# [DESIGN-spec-wave-execution] Verifying and recovering a task wave

Two consumers can pass their own checks and still fail together. The orchestrator needs to identify the combined
tree they passed, then recover that evidence if another worker resumes the activity.

## From task declarations to assignments

`devkit spec wave check` reads the Unit's UTF-8 `tasks.md`. The [shared reader](../../../../../packages/devkit-development/src/devkit_spec/features/entrypoints/repositories/bundle.py)
uses the Markdown scanner to split the task prefix from the first active column-zero `## Wave handoffs`. Only the
prefix supplies task ordinals, boundaries and ACs. Without graph markers the checklist retains its sequential
interpretation. The reader checks the tail in either mode. Fenced checklist examples and attempt headings
inside comments contribute no tasks or attempts.

For an opted-in graph, the [wave check use case](../../../../../packages/devkit-development/src/devkit_spec/features/worker/usecases/check_wave.py)
validates the numbered waves, task fields, dependency order and journal heading syntax before admitting paths.
For a new destination, it follows the nearest existing ancestor through its actual filesystem binding and appends
the missing components. It first checks for paths that escape or cannot be resolved, then for intersections with
static reservations, then for intersections between tasks in one wave. Component comparisons distinguish `src/api`
from `src/api2`. A declaration covering the backing file of a symlinked task journal intersects a reservation.

The orchestrator extends that static comparison with the indirect outputs of the proposed tools. Two consumers
can have disjoint source files and still write one generator output. The orchestrator can take over that generator
and run it after both consumers stop. At quiescence it compares HEAD, index and actual changes against the admitted
union, including deletions, both rename endpoints and untracked files. Independent attribution can reveal a leaf
editing its sibling's assigned path. A diff of the union alone cannot identify that writer. The orchestrator
inspects shared-tool changes and runs the required exits in task order, deduplicating identical commands on the
final combined tree.

Those exits form the wave's check tier (`CAP-DLV-delivery-workflows#tiered-wave-release`). Between waves the tier
adds the fast checks and only the e2e tests the wave added, changed or renamed. In devkit the orchestrator selects
them as the e2e test paths among `git diff --name-only --no-renames --diff-filter=AMR <wave start>` and
`git ls-files --others --exclude-standard`. `just test-affected --tier e2e`, the dependency-graph superset, stays in
the final tier. A non-final tier that fails only on admitted tests can release as `red` with its expected-failure
list (`CAP-DLV-delivery-workflows#declared-red-handoff`).

## Handoff datasheet

The orchestrator appends attempts to the handoff section of the same UTF-8 `<unit>/tasks.md`. The identity within
the spec is the pair of positive decimal wave and attempt numbers. The wave must be declared. Attempts increase
within each wave and may interleave across waves. The heading ends with the status `green`, `red` or `held`, which
is not part of the identity. The reader retains each entry's heading and body, excluding
separating line endings. The worker procedure supplies and checks the metadata and five ordered items.

```markdown
### Wave 2 / attempt 1 — held
Starting HEAD: 1111111111111111111111111111111111111111
Observed base: 1111111111111111111111111111111111111111
Task IDs: T-02, T-03
1. T-02 edited src/import.py. T-03 edited src/export.py.
2. Both edits stayed within their assignments.
3. Both leaf checks passed. The combined round-trip check failed on an empty record.
4. The exporter drops the empty record.
5. Hold dependents. Repair T-03 in its admitted boundary and repeat the combined checks.
```

Item 1 identifies changed files by task, including orchestrator-owned tracked sync paths annotated `(sync output)` when
applicable. Items 2–5 record deviations and reasons (including any omitted, deferred or substituted `plan.md`
commitment or task deliverable), checks and results (including omissions and reasons), outstanding issues, and next
inputs, disposition and questions. Item 4 carries every deferred deliverable and every omission with an unmet purpose
until a task clears it or an `answer`, a `resolution` or a follow-up feedback or draft proposal disposes of it. In a
`red` entry, and in a `green` entry while earlier reds are uncleared, item 4 also carries every admitted expected
failure not yet cleared, by test ID with its case and clearing task. A `green` or `red` handoff travels with the verified source in its commit. The starting HEAD identifies the
input. First-parent history identifies the introducing commit containing the result.

## Two consumers, a retry and a restart

Wave 1 establishes an interface at commit G1. Its two consumers produce the held entry above at H2. A successful
retry of both consumers' required exits produces wave 2 attempt 2 at G2. A copy of its heading quoted inside a
fence in H2 has no effect on its identity. Suppose wave 3 subsequently holds and wave 1 receives a green repair
at G1b. On restart at G1b, wave 1 is green, wave 2 is stale and wave 3 is held. Had G2 recorded wave 2 as `red`
instead, it would have released wave 3 with its expected-failure list and gone stale at G1b the same way.

The [recovery procedure](../../../../../packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/references/recovery.md)
reads the committed task file at HEAD. It scans each changed snapshot and its first parent with the same reader. The
parent entries and their contents must remain an unchanged prefix. For every active `green` or `red` entry it identifies
the unique transition that introduced it, checks that the recorded start is ancestral to that commit and that the commit
is ancestral to HEAD. Rewritten, removed or ambiguous evidence holds dispatch. From each relied-on commit the
orchestrator inspects intervening commits and the net range as well as the index, working tree and untracked files. A
transient outside-scope rename can appear in the individual commits even when the net diff is empty.

Replaying entries in append order distinguishes the stale result from the held one. Fresh combined checks against
G1b and a committed wave 2 attempt 3, `green` or `red`, restore wave 2. Only a later `green` or `red` attempt for
wave 3 clears its own hold. A `red` entry releases dependents like a `green` one, carrying its expected-failure
list, but the final declared wave completes only on `green`: the reader refuses a `red` entry for it.

## Authority boundary

`CAP-DLV-spec-bundles` owns the task grammar and public validator results. `CAP-DLV-delivery-roles` owns assignment
authority. `CAP-DLV-delivery-workflows` owns release, recovery, sync-output inspection and review, including the check
tiers (`CAP-DLV-delivery-workflows#tiered-wave-release`) and the expected-failure list
(`CAP-DLV-delivery-workflows#declared-red-handoff`). `ADR-spec-worktree-orchestrator` records the shared-worktree
decision.

## Update triggers

Recheck this design when `devkit spec wave check`, the task reader, handoff layout, attempt statuses, check tiers,
combined exits or first-parent replay changes, including the `red` cases of `test_wave_reader.py`. Run `uv run pytest
packages/devkit-development/tests/unit/features/entrypoints/test_wave_reader.py
packages/devkit-development/tests/integration/features/worker/test_wave_check.py
packages/devkit-development/tests/integration/features/worker/test_wave_pilot.py
packages/devkit-development/tests/integration/features/worker/test_wave_recovery.py` to verify the attempt statuses with the
final-wave `red` refusal, admission, the consumers and the worked restart.
