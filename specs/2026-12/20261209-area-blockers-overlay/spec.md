---
id: SPEC-area-blockers-overlay
title: Area Blockers Overlay for devkit docs area
summary: Adds a typed devkit.docs.blockers entry-point group, called only by devkit docs area --blockers, and a devkit-spec provider that reports pending questions, unresolved problems, unfinished dependencies and blocking feedback on an area's documents.
status: planned
created: 2026-12-09
depends_on:
  - SPEC-area-status-rollup-and-adr-traces
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-area-blockers-overlay] Area Blockers Overlay for devkit docs area

## 1. Problem Statement & Motivation

Handed off from proposal PROP-area-blockers-overlay on 2026-12-09.
- **Preserved Materials**: `docs/materials/2026-12/20261209-area-blockers-overlay`
- Target Docs Blueprint: `PROP-area-blockers-overlay-target` (Living Spec targets for this plan and reconcile.md)

The user deferred the blockers layer of `SPEC-area-status-rollup-and-adr-traces` to this proposal during that SPEC's
Planning; the SPEC landed `devkit docs area` with `--with-evidence` and `--active-work` and no blockers. Planning turn
1 rechecked the evidence at HEAD `269ee7dae` (historical Git `dc394f293eff5181eee2dde8270cb7d6afe11837:docs/proposals/PROP-area-blockers-overlay/envelopes/scout-01.yaml` to `scout-03.yaml`,
`docs/materials/2026-12/20261209-area-blockers-overlay/20261209-area-blockers-overlay-evidence.md`) and settled the open source choice. The blueprint is
`target-docs.md`; the decision is `ADR-blockers-overlay`.

### 1. Background & Hypothesis

#### 1.1 Blockers are delivery state outside devkit-docs

An area rollup that shows what holds its documents up (a question waiting for the user, a recorded problem nobody
resolved, a prerequisite that has not landed, feedback filed as blocking) saves an agent from reading envelopes and
dependency lists unit by unit. That state belongs to devkit-spec and devkit-agt. devkit-docs must not import
devkit-spec (`ARCH-05-2-components`) and reads no work status or branch itself
(`CAP-DOCS-document-lookup#no-overlay-without-a-provider`); delivery state reaches `devkit docs` only through
entry-point groups (`ADR-active-work-overlay`, `ADR-area-rollup`). The user settled that both rules stay and that no
markdown output is offered.

#### 1.2 Evidence at the Planning head

- **Only the branch pass sees anything today.** At HEAD no feedback has ever used severity `critical` or `blocked` (0
  of 122), and every `depends_on` of the 35 units declaring one names a completed SPEC; an index-only source reports
  nothing for every area. The branch pass found two pending questions on `plan-host-only-delivery-model` at the scout
  snapshot (answered on that branch since), which map to the 28 documents that proposal's `target-docs.md` targets;
  the design does not depend on the count.
- **The pieces exist.** The active-work provider already discovers active units on the checkout and local `plan-*` and
  `dev-*` tips within 5 seconds and maps each to document paths (`CAP-DLV-proposal-planning#active-work-sources`,
  `CAP-DLV-proposal-planning#bounded-discovery`, `CAP-DLV-spec-bundles#active-spec-units`). Envelope hold state
  (unresolved problems, pending questions) is computed by `collect_envelopes` in the public module
  `devkit_agt.features.workflow.services.envelope`, which accepts lazy file loaders, so `git show` reads of a branch
  tip need no checkout. An unresolved `depends_on` is computed nowhere today; handoff checks only shape, existence
  and cycles.
- **Extending active work changes existing output.** A blocker kind on active-work items would change `devkit docs
  show` and `devkit docs list --active-work` (`CAP-DOCS-document-lookup#list-opt-in`); a text field through
  `devkit.docs.status_overlay` is untyped and paid on every `list` call, the option `ADR-active-work-overlay`
  rejected for work.
- **The architecture text names the groups.** `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components` and the
  `DOCS_OVERLAY_FAILED` fix text name the two existing `devkit.docs.*` groups; `ARCH-05-1-containers` names only
  `devkit.docs.status_overlay` and is already stale.

#### 1.3 Hypothesis

A typed `devkit.docs.blockers` entry-point group, called only by `devkit docs area --blockers`, with a devkit-spec
provider that reuses the active-work unit discovery, surfaces an area's blockers without devkit-docs importing
devkit-spec or reading branches, and without changing `show`, `list` or the default `area` lines other than one
`blockers=-` summary field.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Area Blockers Overlay for devkit docs area so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### Scenario 1 [AC-01]: Carried from proposal
- With one fake provider registered, `devkit docs area AREA --blockers` prints one `AREA_BLOCKER` line per (blocker,
  area document) pair, ordered by document then blocker ID, a matching `blockers=<n>` and a JSON `blockers` list;
  without the flag the fake provider is never called and the summary shows `blockers=-`.

### Scenario 2 [AC-02]: Carried from proposal
- A raising provider and a malformed result produce `DOCS_OVERLAY_FAILED`, exiting `1` under `--strict` like any
  other warning; a provider with skipped sources produces `DOCS_BLOCKERS_PARTIAL` with the exit code unchanged under
  `--strict`; with no provider the layer is empty with no notice.

### Scenario 3 [AC-03]: Carried from proposal
- `devkit docs show` and `devkit docs list` output is byte-identical with and without the group registered (existing
  tests stay green).

### Scenario 4 [AC-04]: Carried from proposal
- The devkit-spec provider, on a fixture repository with a `plan-*` branch whose unit holds a pending question, an
  unresolved problem and a `depends_on` on a non-completed SPEC, and a checkout holding open `blocked` feedback
  targeting a capability ID, reports exactly those four items on the expected paths, writes no file and moves no ref.

### Scenario 5 [AC-05]: Carried from proposal
- `devkit rules check` passes on the changed documents, and the architecture checks pass with the new feature edge.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions (settled in Planning turn 1)

- **Q1 (sources)**: the branch pass (option b). It alone meets the goal's "units holding a problem or pending
  question"; option c reports nothing at HEAD and cannot see either. Feedback is read from the checkout's document
  index only (Planning decision 3).
- **Q2 (targets)**: unit blockers take the unit's active-work paths; feedback attaches through its `target` naming an
  indexed document; a dependency is unresolved unless its target is a completed SPEC in the current checkout
  (Planning decisions 2 to 4).
- **Q3 (consumers)**: `devkit docs area --blockers` only. `show` and `list` stay unchanged, and
  `PROP-viewer-area-status-view` excludes Git-reading layers under `CAP-VIEW-repository-viewer`.

### 3. Proposed Design & Impact

#### 3.1 devkit-docs: the group and the area layer

- devkit-docs defines `devkit.docs.blockers`. Each provider is called as `provider(root, documents)` in entry-point
  name order (then value) and returns `{"items": [...], "skipped": [{"source", "reason"}]}`; an item has `id`,
  `kind` (`problem`, `question`, `dependency` or `feedback`), a one-line `summary`, a `source` reference and the
  workspace-relative document `paths` it targets.
- `devkit docs area AREA --blockers` alone calls the group: one `AREA_BLOCKER` line per blocker and area document it
  targets, a `blockers=<n>` field appended last to `AREA_SUMMARY` (the count of distinct blockers attached to at least
  one area document) and a top-level `blockers` JSON list. Without the flag no provider runs, the summary shows
  `blockers=-` and the JSON `blockers` key and summary `blockers` value are `null`.
- A blocker attaches to a document only on an exact indexed path; a blocker ID several providers report is kept once,
  from the provider loaded first. With no provider registered the layer is empty and adds no notice.
- A failing provider is left out with a `DOCS_OVERLAY_FAILED` warning naming it, whose fix text becomes
  group-neutral, and keeps the exit code of any other warning (1 under `--strict`); skipped sources add one
  `DOCS_BLOCKERS_PARTIAL` notice, which leaves the exit code unchanged also under `--strict`
  (`CAP-DOCS-document-lookup#area-notices-never-fail`). Computing blockers writes nothing, fetches nothing and moves
  no Git ref.
- The layer lives in `devkit_docs.features.evidence` beside `--active-work`; the group contract (models, loader,
  error codes) sits in `devkit_docs.features.documents` beside the active-work contract, so no new feature edge is
  needed.

#### 3.2 devkit-spec: the provider

- Registered as `spec = devkit_spec.features.scope.services.blockers:blockers` in `devkit.docs.blockers`, sharing the
  active-work provider's unit discovery, source selection (`CAP-DLV-proposal-planning#one-item-per-work`), path
  mapping and 5-second bound; it reports the same skipped sources.
- For each active unit at its selected source it reports what holds the unit by `CAP-DLV-workflow-envelopes` section
  4, computed by `collect_envelopes(...).hold()`: a `question` per pending question, a `problem` per unresolved
  problem and per malformed `worker` envelope; a unit whose envelopes cannot be read is a skipped source. It also
  reports a `dependency` per `depends_on` target that is not a completed SPEC in the current checkout, each on the unit's
  paths. From the checkout's document index it reports a `feedback` item per open feedback with severity `critical`
  or `blocked` whose `target` is an indexed document ID (a `#` fragment dropped) or an indexed document's
  workspace-relative path.
- `devkit_spec.features.scope` gains the feature edge `devkit_agt.features.workflow` in `.devkit/architecture.toml`.

#### 3.3 Documents

`CAP-DOCS-document-lookup` (a new section 3.9, the area flag, interfaces and codes), `CAP-DLV-proposal-planning`
(provider source rules after `#bounded-discovery` and the registration paragraph), `ARCH-04-1-ecosystem-boundaries`,
`ARCH-05-1-containers`, `ARCH-05-2-components` and the devkit-docs README, as `target-docs.md` lists.

#### 3.4 Planning decisions

1. **Branch-pass sources** (Q1): option b, by the goal's named units with problems or questions; option c is rejected
   on the HEAD counts.
2. **Unit blockers take active-work paths**: one mapping, owned by `CAP-DLV-proposal-planning#active-proposals` and
   `CAP-DLV-spec-bundles#active-spec-units`, so a blocker and the work it holds up land on the same documents.
3. **Feedback from the checkout index only**: no feedback has ever used `critical` or `blocked`; reading unit
   feedback directories on branch tips adds tree reads for an empty source. A blocking item filed on an unlanded
   branch appears once that branch lands.
4. **Dependency resolution against the checkout**: a target resolves only as a completed SPEC indexed in the current
   checkout; a PROP target, a SPEC not completed and an ID that resolves to nothing are unresolved. Drafts are not
   active units and report no dependency.
5. **No `severity` field and no per-row blocker counts**: only feedback carries a severity, which its `kind` and
   summary already imply; `AREA_CAP` and `AREA_DOC` stay unchanged and `AREA_BLOCKER` lines carry the document ID.
6. **Area-only consumer** (Q3): a separate subcommand, a generic facet group, a docs-side deadline and an
   out-of-process provider were weighed (`docs/materials/2026-12/20261209-area-blockers-overlay/20261209-area-blockers-overlay-moonshot.md`) and none adopted.
7. **Concurrent area layers**: `PROP-volatile-remarks-store` also appends `AREA_SUMMARY` fields and owns the same
   sources; each layer appends its fields after those already landed and keeps its JSON key `null` without its flag,
   and the one landing second rebases its field order. New line kinds (`AREA_BLOCKER`, `AREA_REMARK`) follow the
   lines already landed, in landing order, and the `blockers` JSON value is built wherever the area JSON is assembled
   at landing time (`AreaRollup.to_dict` once `PROP-viewer-area-status-view` lands it). No sequencing is required.

### 5. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept area-blockers-overlay --by user`;
  Development starts with `devkit spec proposal handoff area-blockers-overlay`.
- **On Rejection**: one base commit deletes this proposal, recording the user's decision and reason as a decision
  sentence; `devkit worktree finish plan-area-blockers-overlay --discard` deletes any Planning branch unmerged.

