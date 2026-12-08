---
id: PLAN-remove-overall-refactor
spec: SPEC-remove-overall-refactor
---

# Technical Plan: `SPEC-remove-overall-refactor` Remove the overall-refactor task kind and widen moonshot returns

## 1. Constitution & Invariant Review

- `ADR-delivery-classification` (alias of the former overall-refactor workflow decision) decided the task kind and
  workflow; `ADR-review-refactor-application` decided review-refactor's two-way route, direct mode and parallel
  application; `ADR-performance-pass` grants the overall-refactor route to review-refactor runs only. All three
  change in part: a new ADR, ADR-remove-overall-refactor (`docs/decisions/2026-12/20261208-remove-overall-refactor.md`),
  supersedes each in part. Their bodies gain only one "Superseded in part by" line each (decision-writing).
- `ADR-brief-only-moonshot-subagent` decided "returns one alternative design"; a second new ADR,
  ADR-moonshot-design-plus-ideas (`docs/decisions/2026-12/20261208-moonshot-design-plus-ideas.md`), supersedes that
  statement in part. Brief-only isolation, the host table and the fixed limit stay.
- No architecture `MUST` changes. `ARCH-04-delivery-strategy` restates the removed workflow in prose and is updated to
  match, citing the new ADR. No feature edge, package or test tier is added.

## 2. Architecture Overview & Impact

| Area | Change |
| --- | --- |
| `devkit-spec` `spec` bundle | Delete `workflows/sdd-overall-refactor.md` and its `bundle.toml` asset and preset entry; drop the task kind from `AGENTS.md.jinja` (constitution §3), `skills/spec/SKILL.md.jinja` (start table), `skills/spec/references/classification.md` (two lines replaced by one ordinary-criteria line) and `skills/spec-next/references/workflow-signals.md.jinja`; widen `skills/spec/references/planning.md` divergence routing to every design and idea. |
| `devkit-spec` tests | `test_workflows.py`: drop the workflow from `WORKFLOWS` and the session parametrization, add a scan asserting no `spec` bundle source names the removed kind (AC-02); `test_effort_procedure.py`: drop it from the cited-workflow list. |
| `devkit-docs` `docs` bundle | `subagents/moonshot.md`: description, procedure and return ask for at least one complete design plus any further alternatives, variants or loose ideas, no upper limit, each with assumptions; `test_moonshot_subagent.py` asserts it. |
| `devkit-catalog` `maintenance` bundle | `review-refactor/references/applying.md`: §1 routes each work item through the repository's workflow by its own criteria; §2–§5 compressed under their existing headings; §7 drops the task-kind sentence; `SKILL.md` only where it points into removed text. `performance-pass/references/changes.md`: override 3 reworded without the removed kind. A contract test for the new route and the safety points joins `test_bundles.py`. |
| Living Spec | `CAP-DLV-delivery-workflows` (rule `#one-definition-per-classification`, catalog table, stage list), `UC-route-development-intent` (3d, postcondition, Scenario 7), `CAP-HARN-agent-guidance` (workflow row), `CAP-DLV-review-refactor` (summary, scope, rules `#route`, `#direct-mode`, `#commits-and-verification`, `#review-report-and-integration`), `CAP-DLV-performance-pass` (out-of-scope bullet, `#application` branch sub-rule), `CAP-DLV-proposal-planning` (`#divergence-routing`; `#moonshot-brief` only if its text names a single design), `CAP-DIST-agent-projections#moonshot-subagent`, plus `ARCH-04-delivery-strategy`, `UC-review-and-refactor-accumulated-slop` and `CAP-DIST-content-packages` as scope extensions. |
| Sync outputs | `.devkit/installation.json` (receipt drops the workflow asset and records new digests); any other tracked file `devkit sync` writes. `.devkit/managed/` and agent projections are ignored. |

No code under `packages/*/src` outside bundle directories changes: `TASK_KINDS` already holds `feature` and `bugfix`
only (`devkit_spec.features.proposals.usecases.scaffold`).

## 3. Component & Interface Design

### 3.1 Classification text (AC-03)

`classification.md` replaces its two overall-refactor lines with one line: a behavior-preserving change across
several areas, including a work item agreed in a maintenance playbook's decision round, takes the ordinary task kind
(`feature`, or `bugfix` for a defect) and depth criteria; a multi-area refactor is normally `spec` depth with waves
(`spec-orchestrate`). The constitution's `task-kind` bullet lists `feature` and `bugfix` only. The `spec` skill start
table loses its `overall-refactor` row. `workflow-signals.md.jinja` names only the two session workflows as unit-less.

### 3.2 review-refactor `applying.md` (AC-04)

Headings stay, because `performance-pass` and `test_performance_pass_cites_existing_review_refactor_headings` cite
them (spec Assumption 1). Target shape:

- Lead paragraph: no longer says "with no planning or development worker and no work unit"; the repository's
  workflow decides that.
- §1 "Work items and route": steps 1 and 5 kept (one behavior-preserving work item plus one per contract change;
  the batch write scope); steps 2–4 replaced by "route each work item through the repository's development workflow,
  classified by that workflow's own criteria; state the route and the edited paths in the decision round". The "If
  the repository has no refactor workflow" bridge line goes.
- §2 "Branch and edit tasks": follow the repository's development workflow; without one, apply the work item on its
  own branch. Never discard changes the run did not write; stop for the user to commit, stash or exclude them.
- §3 "Subagent edits": an editing subagent gets the agreed edits and a write scope inside the batch's; neither it nor
  you adds an exception, ignore entry, rule setting or check bypass to make a change pass (resolve the placement or
  return the change to the decision round).
- §4 "Commits and verification": verify and commit each change separately with its preservation evidence
  (`criteria.md` §4); after an agreed removal, recheck what only the removed path reached and remove what became
  unreachable within the agreed change, recording what you keep or defer.
- §5 "Review": have the final diff reviewed before integration with each change's preservation claim; fix each
  confirmed difference or return it to the decision round.
- §7 "Integration": the repository's integration path and its own approval; the task-kind sentence goes.
- §6, §8 and `criteria.md`: unchanged in substance.

### 3.3 performance-pass override 3 (AC-05)

"The work item's branch and integration path are those of the workflow the decision round routed it to, whatever
the number of modules it edits." The sentence naming the overall-refactor branch policy goes. `CAP-DLV-performance-pass`
drops its out-of-scope bullet on the direct-mode overall-refactor route and rewords the `#application` branch
sub-rule the same way.

### 3.4 moonshot contract (AC-08, AC-09)

- `subagents/moonshot.md`: description "Designs at least one ambitious alternative, plus any further alternatives,
  variants or ideas, from the brief in its prompt alone ..."; procedure step 2 designs at least one complete
  alternative and adds any further alternatives, variants or loose ideas worth raising, with no upper limit; step 3
  lists each one's assumptions; step 4 checks each against the invariants; Return lists the designs, ideas, each
  one's assumptions and the invariants checked. Isolation, web-use and fixed-limit text unchanged. The body still
  cites no document ID and no role file (`test_the_body_is_its_whole_contract`).
- `planning.md`: "classify each divergence between each returned design or idea and the Planning design"; the
  material's `divergences <n>, raised <m>, adopted <k>` line counts across all of them. Brief unchanged.

### 3.5 Decision records (AC-07)

- ADR-remove-overall-refactor: context (waves inside one Unit carry multi-area refactors; two routes for one kind of
  work), decision (remove the task kind and workflow, no shim; ordinary classification; review-refactor routes via the
  repository workflow and compresses §2–§5; performance-pass follows its routed workflow), options (keep; keep as a
  spec-depth variant; remove), consequences. `supersedes: [ADR-delivery-classification, ADR-review-refactor-application, ADR-performance-pass]`
  with one "Supersedes in part" bullet per ADR naming the replaced clauses.
- ADR-moonshot-design-plus-ideas: decision (at least one complete design plus unlimited further alternatives,
  variants or ideas, each with assumptions; per-design and per-idea divergence routing), `supersedes:
  [ADR-brief-only-moonshot-subagent]`.
- Each superseded ADR gains exactly one line "Superseded in part by `ADR-<new>`: <the replaced clauses>." below its
  heading or at the affected statement.

### 3.6 Rule IDs

Retiring or renaming rules follows capability-writing: column-zero rules only. `devkit docs refs` shows no inbound
citation for `CAP-DLV-review-refactor#route`, `#direct-mode`, `#commits-and-verification`,
`#review-report-and-integration` or `CAP-DLV-delivery-workflows#one-definition-per-classification` (checked at
`8fd0c0155`). Keep a rule's bold name when its subject stays (route, commits and verification, review); retire
`#direct-mode` by deletion, folding its kept safety sub-points (no governance relaxation, unrelated changes) into the
remaining rules. `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts` keeps its ID; only the test's
parametrization drops the removed workflow.

## 5. Error Handling & Edge Cases

- A user or external runner naming `sdd-overall-refactor` now gets `WORKFLOW_NOT_FOUND` (exit 2) with the five
  remaining ids in its fix line; no alias is added (Decision 1).
- Completed specs, materials, envelopes, feedback and ADR bodies keep their text (Non-Goal 3); `devkit rules check`
  resolves their citations to existing IDs because no ID is renamed away from them.

## 6. Verification & Test Plan

Execution: one wave of eight disjoint leaves (`tasks.md`), then orchestrator sync, combined checks and review.

| AC | Proof |
| --- | --- |
| AC-01 | `test_workflows.py` (five workflows); `uv run devkit workflow show sdd-overall-refactor` exits 2 `WORKFLOW_NOT_FOUND`; `uv run devkit sync --check` |
| AC-02 | new bundle-scan test in `test_workflows.py`; `rg -n -i "overall.refactor" packages/*/src` returns no match |
| AC-03 | `test_workflows.py` scan plus existing spec bundle guidance tests |
| AC-04 | new contract test in `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`; existing heading-citation tests |
| AC-05 | `rg` on `changes.md`; existing performance-pass tests |
| AC-06 | `uv run devkit rules check --ci --base 7336943f8`; `uv run devkit docs refs <retired ID> --direction in` |
| AC-07 | `git diff 7336943f8 -- docs/decisions/2026-11 docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md` shows only added "Superseded in part" lines; rules check |
| AC-08 | `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py` |
| AC-09 | reading `planning.md` and the rules; reconcile check |
| AC-10 | `just lint-check`, `just check`, `uv run devkit generated check`, `uv run devkit sync --check`, `uv run devkit rules check --ci --base 7336943f8`, `just test-affected --base 7336943f8` (mode=full fallback kept) |

Between waves: lint, type checks and the affected integration tests of `devkit-spec`, `devkit-docs` and
`devkit-catalog`. No e2e test is added or changed, so none runs before the final `just test-affected`.
