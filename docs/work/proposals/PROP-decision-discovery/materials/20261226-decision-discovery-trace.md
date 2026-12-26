---
id: MAT-decision-discovery-trace
title: How the same small fix reaches two delegation rules
created_at: 2026-12-26
summary: "A pathless Adaptive request and a shared guidance path require the same source checks even after a lexical miss."
---

# [MAT-decision-discovery-trace] How the same small fix reaches two delegation rules

At `f81e48692` in Planning, the questions from [AC-01] returned 177 English hits and zero Korean hits.
The narrower topic “adaptive orchestration” returned 55. Each used
`uv run devkit docs search "<query>" --mode lexical --kind decision --namespace global --limit 0`.
The CLI replay intercepted `devkit_dist.features.search.services.index.load_embedder` and saw zero calls in all three.
Automatic mode can try the loader before falling back
(`packages/devkit-dist/src/devkit_dist/features/search/services/index.py:60-75,93`).
At `14bc4dcbb` a second replay crossed both languages with path present or absent and two simulated loader
behaviors (return an object or raise an error). All eight cases looked up the Adaptive summary and both Intent
owners by subject, including the four zero-hit cases. The spy saw no calls. This tests the proposed retrieval
commands. Development still needs to test the shipped guidance in both model environments and review the
actual decisions and exceptions recovered.

## Two starting points

The scout at `f81e48692` found the Adaptive capability with “small fix myself adaptive development”.
Its source summary and the skill it names
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/SKILL.md:14`)
identify the Host's choice of method. The same summary is available without a word match via
`uv run devkit docs list capability --all-namespaces --limit 0 --format json`.

With the shared guidance path these commands returned one owner, no choices, three incoming references and
zero outgoing references from the rule. Use the current handle for detail.

```sh
uv run devkit docs list --file packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md --all-namespaces
uv run devkit docs choices --owner CAP-HARN-agent-guidance --text
uv run devkit docs graph paths CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief --direction in --depth 1
uv run devkit docs graph paths CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief --direction out --depth 1
uv run devkit docs graph detail h-82253ed2a31f09da
```

The detail located `ADR-decision-context` §4 at `docs/decisions/records/2026-12/20261226-decision-context.md:71`.
The other incoming references came from `CAP-DLV-delivery-roles#settled-decisions-in-leaf-briefs` and a draft
blueprint. The rule excludes `moonshot`. Its precise limits are in
`CAP-DLV-proposal-planning#moonshot-brief` (`docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md:314`).

## Compare the owners

`uv run devkit docs choices --subject delegation --all-namespaces --text` identified both consumers.

- `global/intent/adaptive-delegation` points to `SPEC-adaptive-shared-worktree` §1 for human direction.
  `ADR-adaptive-host-discretion` §4 and `CAP-DLV-adaptive-development#host-discretion` preserve direct work
  at the cost of less uniform runs. Required verification and truthful reporting remain.
- `global/intent/explicit-delegation` applies to explicit `/orchestrate` with subagents and no tighter constraint.
  `ADR-active-orchestrate-delegation` §4 keeps the fix and its check together, accepting more time and tokens.
  A single trivial action can stay local under `CAP-DIST-essential-bundle#active-delegation`.
  A fix and its test are multiple steps.

`uv run devkit docs refs ADR-adaptive-kernel-recast --supersedes --direction in` returned three partial replacements.
`ADR-paired-development-installation` changes installation. `ADR-leads-on-request` scopes a lead exception.
`ADR-adaptive-host-discretion` removes the ban on further delegation and the fixed reviewer check at
`docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md:80`.
`CAP-DLV-adaptive-development#governing-documents` still requires naming governing documents when delegating.

## Planner comparison

Adding only the lexical flag prevents model loading but leaves the path with zero choices and the Korean miss.
Repeating full traversal instructions at every entry duplicates the same procedure.
The shared SDD reference plus a short pointer in the plan skill preserves one owner. The independent docs
instruction keeps its local decision lookup. Compare both with the loader check and direct clause review.

## Check before briefing

The challenger identified a missing branch in the lookup. In
`packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py:17-72`,
the shop declares only the order-form choice. The cancellation record has its own subject.
A search miss plus no question skips the full listing retained by `SPEC-decision-review` [AC-09].
An area lookup can find the shop record. For an area-free record on an unknown subject, the Intent summaries
under the relevant roots identify candidates independently of adoption. Check the source before briefing.
