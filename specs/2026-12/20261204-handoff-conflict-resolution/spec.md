---
id: SPEC-handoff-conflict-resolution
title: Settle handoff reference-rewrite conflicts at integration without a manual base merge
summary: Handoff rewrites of sibling proposals' citations force a manual base merge at most integrations of a multi-proposal milestone; give the Host a mechanical resolution so these conflicts need no hand work.
status: planned
created: 2026-12-04
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-handoff-conflict-resolution] Settle handoff reference-rewrite conflicts at integration without a manual base merge

## 1. Problem Statement & Motivation

Handed off from proposal PROP-handoff-conflict-resolution on 2026-12-04.
- **Preserved Materials**: `docs/materials/2026-12/20261204-handoff-conflict-resolution`
- Target Docs Blueprint: `PROP-handoff-conflict-resolution-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

Source feedback: FB-handoff-rewrite-conflicts-recur-in-milestone.

Each handoff commit rewrites citations in sibling proposals on its own `dev-<slug>` branch. The base then deletes or
changes those siblings at their own handoff or acceptance, so integration stops with `WORKTREE_MERGE_CONFLICT` on
`docs/proposals/PROP-*/proposal.md` (modify/delete or one-line ID conflicts), and once on a promoted ADR's citation
line. In one milestone of nine sibling proposals this happened at least five times; none needed a design choice. The
manual procedure in `CAP-DLV-proposal-handoff` (take the base version, then `devkit rules fix`) settles each one. It does
not occur in ordinary single-proposal work.

Hypothesis: the smallest sufficient response is a Host procedure (a playbook or script) that applies the documented
resolution mechanically, with no change to integration or handoff.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Settle handoff reference-rewrite conflicts at integration without a manual base merge so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

<!-- Define key uncertainties and technical questions to answer -->
- **Q1** (answered in 3.2): Which response does Planning choose? The user prefers the smallest alternative first:
  - a Host playbook or script that merges the base, drops proposal files the base deleted, takes the base side of
    ID-only conflicts and runs `devkit rules fix` and `devkit sync`;
  - option A: integration settles these conflict classes itself, as it seeds registered generated artifacts;
  - option B: handoff leaves open sibling proposals untouched. This reverses the decision kept in
    FB-handoff-rewrite-edits-sibling-draft (a skipped `depends_on` dangles once the dev branch lands) and is not
    recommended.
- **Q2** (answered in 3.3): How does any mechanical resolution tell an ID-only conflict from a real content conflict, especially under
  `docs/decisions/`, so it never settles a conflict that needs a design choice?

### 3. Proposed Design & Impact

#### 3.1 Facts (head `121a501ea`, base `ffd2db51e`)

- **Frequency**: 15 `dev-*` integrations landed on 2026-12-03 and 2026-12-04; 4 needed a manual base merge with
  conflicts, 10 conflicted files in total (9 `docs/proposals/PROP-*/proposal.md`, 1 ADR under `docs/decisions/`). The
  feedback counts plan acceptances too ("at least five"). Replay and classification: `docs/materials/2026-12/20261204-handoff-conflict-resolution/conflict-replay.md`.
- **Exposure**: only while two or more proposals are open at once and hand off in turn (a milestone run). Every
  base-side change to a sibling traced to another proposal's handoff commit. Single-proposal work never conflicts this
  way.
- **Impact**: each occurrence stops one integration and costs a manual merge, `devkit rules fix`, `devkit sync`, the
  affected checks and a second integrate. No occurrence needed a design choice; the risk is a hand-settled conflict
  that silently drops a real edit, because the current recipe (`git checkout --theirs`, then `devkit rules fix`) never
  checks what the discarded side changed and fails on a path the base deleted (scout-01).
- **Code**: integration builds the merge with `git merge-tree` in the object store; its only settler
  (`GeneratedSeeding`) picks a stage side for registered generated artifacts and never writes content
  (`packages/devkit/src/devkit_agt/features/worktree/services/merging.py`,
  `packages/devkit/src/devkit_agt/features/integration/services/seeding.py`). The handoff's sibling rewrite list is
  printed but persisted nowhere. The PROP-to-SPEC map is derivable from the tree (`current_id` in
  `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, the same resolution as
  `RULE-document-reference`); a PADR-to-ADR map is not (scout-01).

#### 3.2 Options

| | Host command and playbook (recommended) | A: integration settles | B: no sibling rewrite |
| --- | --- | --- | --- |
| Change | A `devkit-spec` command run in the task worktree during the base merge; recovery guidance names it | A content-writing settler in `devkit-agt` integration, fed an ID map from `devkit-spec` through a new extension point | Handoff skips open sibling proposals |
| Integrations still stopped | Yes, the Host runs one command and continues | No | No, but later handoffs refuse on dangling `depends_on` |
| Safety check | Three-way per path against the merge base (3.3) | Same check, plus a `rules check` on the built tree | None needed |
| Contract cost | New command in `CAP-DLV-proposal-handoff`; integration unchanged | New ADR: integration authors content; settler model, extension point, disclosure notice | Reverses the decision kept in `FB-handoff-rewrite-edits-sibling-draft` |
| Size | M | L | S, plus the dangling-reference cost |

Recommended: the Host command. It removes the hand work and adds the safety check the manual recipe lacks, at a cost
proportionate to a friction that appears only in milestone runs. Option A removes the stop too but makes integration
author document content for the first time, across a package boundary (`devkit-agt` cannot import `devkit_spec`); its
classifier would be the command's, so A stays open as a later step if the stop itself still costs too much. A
playbook alone (no command) leaves the three-way normalized comparison to an agent reading conflict hunks, which is
the error-prone part. Option B is not taken.

#### 3.3 Classifier (Q2)

Per unmerged path, read the merge base (stage 1), the task side (stage 2) and the base side (stage 3). A side is
**ID-only** when it exists in stage 1, differs from it, and equals it once the same replacement is applied to both
texts: in the reference positions the handoff's ID rewrite reads (`CAP-DLV-proposal-handoff` 4.3), each
`PROP-<slug>` becomes `SPEC-<slug>` when the committed tree of either side (`HEAD` or `MERGE_HEAD`) declares
`SPEC-<slug>`, and `[ID]` is written `` `ID` ``. The map is read from the two committed trees, never the working
tree: in a modify/delete conflict Git leaves the handed-off `PROP-<slug>` file on disk, where it still declares its ID
(challenger-01 finding 1). Aliases and `PADR-` IDs take no part; no tree-derivable PADR-to-ADR map exists. A deleted
side and a stage that cannot be read as a document are never ID-only.

- If one side is ID-only, the other side wins unchanged: its deletion, or its stage as committed. If both are
  ID-only (crossing rewrites on one line), the base side wins. The ID repair of the result is the recovery's existing
  `devkit rules fix` step, which resolves on the settled working tree, where the handed-off proposal is gone
  (challenger-01 finding 5).
- Otherwise the conflict stays unmerged for the Host: any non-ID edit on both sides, a difference only in a `PADR-`
  reference, a relative-link rewrite, a path with no stage 1, an unreadable stage, a rename or other conflict type, a
  non-Markdown path and any path outside the rewrite scan set.

The comparison is with the merge base, never side against side: comparing the two sides would drop the base's real
edit in `ddd0dc4e6` and fail the crossing rewrite in `4beac93d7`. Under `docs/decisions/` the same rule applies: the
result is one side's committed text, and the following ID repair is a reference repair the constitution allows on an
existing ADR; any other ADR edit on both sides stays with the Host. Replayed with this map on the four merges, the
rule settles all 10 files (`docs/materials/2026-12/20261204-handoff-conflict-resolution/conflict-replay.md`, `docs/materials/2026-12/20261204-handoff-conflict-resolution/classify_replay.py`).

#### 3.4 Planning decisions

- The user chose a CLI command over a playbook for the deterministic resolution, and chose the whole rewrite scan set
  (Markdown under `docs/` and `specs/`, completed spec bundles excluded) as the paths the command classifies, not only
  `docs/proposals/` and `docs/decisions/` (answer-01, q1). Safety comes from the three-way check, not the path.
- The command is `devkit spec proposal settle-conflicts`, in the `proposals` feature of `devkit-spec` (its declared
  dependencies already cover `devkit_agt.features.worktree` and `devkit_docs.features.documents`; no new feature
  edge). Integration (`packages/devkit/`) does not change.
- It stages the winning stage or deletion unchanged and never commits, aborts the merge, writes merged content or
  touches a path Git did not leave unmerged; like `GeneratedSeeding`, it chooses a side.
- The `spec-integrate` recovery runs it right after `devkit generated resolve`; the `spec-next` post-handoff sibling
  recipe is replaced by a pointer to it. `devkit rules fix` and `devkit sync` stay in the recovery as today.
- `RULE-document-reference` and the handoff rewrite do not change; a PADR-to-ADR map is out of scope.

#### 3.5 Design, domain and operations impact

- Design: unaffected; `DESIGN-proposal-handoff` walks the handoff itself (its section on reference rewriting is
  unchanged), and no design document covers the base-merge recovery.
- Domain: unaffected; no new term beyond "ID-only conflict", defined in the capability rule.
- Operations: unaffected; the command runs in an agent's task worktree, no repository operation or CI changes.

#### 3.6 Verification baseline

Development reproduces each class in a temporary repository fixture (modify/delete each way, crossing rewrites,
ID rewrite against a real edit, a real conflict left, a `PADR-` difference left, an unreadable stage left, not
merging refused), and replays the four milestone merges of `docs/materials/2026-12/20261204-handoff-conflict-resolution/conflict-replay.md` with the real classifier
(all 10 files settled). No base measurement is needed.

### 4. Lifecycle & Retirement Criteria

<!--
- Preliminary decisions: devkit spec proposal padr handoff-conflict-resolution "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept handoff-conflict-resolution --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff handoff-conflict-resolution.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-handoff-conflict-resolution --discard deletes the Planning branch unmerged.
-->

