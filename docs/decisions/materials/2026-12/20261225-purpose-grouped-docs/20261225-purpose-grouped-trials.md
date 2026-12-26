---
id: MAT-purpose-grouped-trials
title: Filing, passage selection and move inventory for the grouped tree
summary: "Two independent filing predictions each missed two destinations. A fixture replay preserves passage budgets across three ownership states. The move inventory covers the pinned tree, with upgrade tests still required."
created_at: 2026-12-25
---

# [MAT-purpose-grouped-trials] Filing, passage selection and move inventory for the grouped tree

## Filing from labels

Two fresh agent readers each saw one directory tree and the same six tasks, with no answer key.
The trees included all eligible kinds, optional direction, packages and archive. Count each
directory below `docs/` down to kind or area, starting again at the root for each task.
The reader predicted its first destination and any backtracking. The final column is the owner's
key under the selected variant. For B, remove the purpose prefix except for Steering.

| Task | B first choice | D first choice | Correct D destination |
| --- | --- | --- | --- |
| Project value | direction/steering | direction/steering | direction/steering |
| Glossary term | domain/&lt;area&gt; | reference/background | reference/background |
| Transferred delivery rule | capabilities/delivery | behavior/capabilities/delivery | direction/invariants/delivery |
| Delivery interface promise | capabilities/delivery | system/designs/delivery | behavior/capabilities/delivery |
| Adopted rationale | decisions | decisions/records | decisions/records |
| Open proposal | proposals | work/proposals | work/proposals |

Both predicted zero backtracks. B had two misses in ten directory descents. D had two in
fourteen. Correct routes take nine and fourteen respectively. The comparison measures predictions
from a visible tree. It observes neither human navigation nor time spent recovering. One reader
per tree cannot establish that grouping improves accuracy. Put the last two delivery examples
side by side at the docs entry point. Test again with the entry guide available.

## Scope before filing

At `3fa0d6f74d7208cb5931b0dcb58acd1038a1b445` I replayed `MAT-decision-layout-trials` in memory.
I read the live A, W, O and U ranges in that material and counted 47, 35, 95 and 52 words.
The same illustrative S, I and P supply 7, 9 and 9. I built the mode sets independently of the
expected table, then parsed its twelve rows as the comparison key.

- Adaptive has S, A and W. Explicit orchestration has S, I, O and U. Only mobile adds P.
  Delivery takes the union. Delegation excludes writing. Moving the explicit feature changes
  its area's route from distribution to collaboration. A third Adaptive consumer adds no clause.
- Keep A and W together and O and U together under `behavior/capabilities/`. Then give W
  its own owner under `direction/invariants/`. Finally collect A, O and U at one other invariant.
  S and P use the same Steering key in separate roots. I stays in Intent.
- For each state I compared key sets, distinct source files and whitespace counts to the table.
  All 36 matched. The Adaptive budget is 89 words, explicit 163, mobile 172, web 163.
  The historical comparison covered other layouts. This replay checks expected sets and
  costs given declarations. It does not test an implemented query or automatic inference.

A small bug fix with dependent diagnosis, edit and test steps is a useful discriminator.
`CAP-DLV-adaptive-development#host-discretion` leaves the decision to the Host.
On a host with subagents, `CAP-DIST-essential-bundle#active-delegation` and
`CAP-DIST-essential-bundle#unit-size` send that explicit orchestration unit to one delegate.
Keep the narrow single trivial action exception and host limits. A small unit alone is no exception.

## Inventory at the same commit

Group `git ls-tree -r --name-only 3fa0d6f74:docs` by first component. Substitute the blueprint
prefixes, applying the same substitution inside `_archive/`. Compare destination strings and
case-folded strings. Check for pre-existing destinations in the checkout.

| Project sources | Files | Destination |
| --- | ---: | --- |
| capabilities 65, usecases 24, ux 5 | 94 | behavior |
| architecture 17, designs 8, domain 4 | 29 | system |
| steering 3, development 24, operations 4 | 31 | reference |
| decisions 191, materials 363 | 554 | decisions |
| roadmap 3, proposals 108 | 111 | work |
| retired and terminal files | 38 | _archive with group |
| README | 1 | unchanged path |

All 858 paths were distinct under both comparisons. Only the unchanged README already existed
at its destination. No package tree or direction files were present. There were six proposal
bundles, no active specs from `uv run devkit docs list spec` and no matching Development branch
for `PROP-invariant-documents`, `SPEC-feature-intent`, `PROP-decision-context` or
`PROP-orchestration-intent` in the local and fetched branch listing. The accepted invariant
proposal still uses the direct path. The other three were drafts. Recompute on the delivery base.
Handoff alone changes which bundles, materials and decisions exist.

A tracked-file search for `docs/` followed by one of these old first directory names
outside docs, specs and handbook matched 339 files, including tests, generated assets and
examples. Of these 132 were in devkit-development, 119 in devkit-docs and 26 in devkit-viewer.
This is a candidate list. It misses composed paths and includes historical literals.
Follow the readers named in the blueprint. Never edit all matches mechanically.
A separate relative-link search for `\](\.\./.*docs/` reached 27 files under specs.
Distinguish historical evidence from live links before repair.

The earlier evidence remains pinned at its own revisions. `MAT-purpose-layout-predecessor`
points to the verified predecessor tree. Its answer and approval do not decide this proposal.
