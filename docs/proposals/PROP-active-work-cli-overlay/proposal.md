---
id: PROP-active-work-cli-overlay
title: Compute active proposal and spec overlays in devkit docs lookup
summary: "Compute and display a 1:N overlay of active proposal and spec work targeting capability and Living Spec document IDs on demand in devkit docs show and browse commands without editing shared capability files."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
depends_on: [PROP-opt-in-contract-evidence]
boundaries:
  owns:
    - docs/capabilities/documents/CAP-DOCS-document-lookup.md
    - docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    - docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    - docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    - docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    - docs/architecture/ARCH-05-2-components.md
    - docs/decisions/
    - .devkit/architecture.toml
    - packages/devkit-docs/README.md
    - packages/devkit-docs/src/devkit_docs/base/errors.py
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-spec/src/devkit_spec/features/policy/
    - packages/devkit-spec/src/devkit_spec/features/scope/
    - packages/devkit-spec/src/devkit_spec/features/entrypoints/
    - packages/devkit-spec/tests/
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-active-work-cli-overlay] Compute active proposal and spec overlays in devkit docs lookup

## 1. Background & Hypothesis

Today, visibility into which proposal or spec is changing a capability rule relies on embedding `PROP`/`SPEC` work IDs
in shared `docs/capabilities/` files via `[planned: PROP-...]` / `[planned: SPEC-...]` markers and rewriting those IDs
at handoff. That work-ID coupling serializes Proposal Planning on shared areas, creates merge conflicts across
concurrent work, and introduces `spec-review`↔`spec-sync` ordering traps.

**Hypothesis**: Computing a document-level (`CAP` and Living Spec document IDs) 1:N overlay of active `PROP` and `SPEC`
items on demand—surfacing it on `devkit docs show <CAP ID>[#<slug>]` and relevant browse commands—gives agents accurate
active-work visibility in both text and JSON output without mutating shared capability files, avoiding pre-creation
`<CAP ID>#<slug>` rule citations disallowed by `RULE-document-reference` and ignoring broad `boundaries.owns` directory
prefixes (such as `docs/capabilities/`). Because on `main` active `SPEC` units (`planned`/`in-progress`) live
exclusively on `dev-<slug>` branches and `reviewing` proposals (`target-docs.md`) live on `plan-<slug>` branches, a
workflow-neutral overlay contract in `devkit_docs.features.documents` backed by a `devkit-spec` entry-point provider
(Planning dropped the draft's fallback from base `DocumentIndex` incoming references: see Planning decisions) delivers cross-branch visibility with zero reverse
dependency from `devkit-docs` on `devkit-spec`—enabling `PROP-decouple-planned-rule-markers` to remove embedded
`PROP`/`SPEC` work IDs and handoff rewrites.

## 2. Technical Spike Questions

- **Q1 (Active-work discovery & document-level matching)**: How should active-work matching resolve a 1:N list of active
  `PROP` and `SPEC` items at the document level (`CAP` and Living Spec document IDs)—without relying on pre-creation
  `<CAP ID>#<slug>` rule citations (prohibited under `RULE-document-reference`) or falsely matching broad directory
  prefixes in `boundaries.owns` (such as `docs/capabilities/`)—and discover work across `main` and local branches given
  that on `main` active `SPEC` units (`planned`/`in-progress`) live exclusively on `dev-<slug>` branches and `reviewing`
  proposals (`target-docs.md`) live on `plan-<slug>` branches?
- **Q2 (Output contract & JSON schema)**: What exact text and `--format json` output structure should carry the 1:N
  document-level active `PROP`/`SPEC` overlay in `devkit docs show <CAP ID>[#<slug>]` and browse commands
  (`CAP-DOCS-document-lookup`, `CAP-DOCS-contract-evidence`, revising `ADR-rule-show`) while keeping default agent
  output bounded?
- **Q3 (Coexistence with inline markers)**: How should the computed active-work overlay coexist cleanly with remaining
  `[planned: <ID>]` work-ID markers until `PROP-decouple-planned-rule-markers` lands, and alongside bare `[planned]` /
  `[partial]` progress markers afterward?
- **Q4 (Cross-branch discovery & extension boundary)**: Given that `devkit-docs` must not depend on or reverse-import
  `devkit-spec`, how should `devkit_docs.features.documents` define a workflow-neutral overlay contract (consumable by
  both `documents` browse and `evidence` `show` without a feature cycle; the draft's fallback from base `DocumentIndex`
  incoming references and its matching on document references were dropped in Planning) following the `devkit.docs.status_overlay` entry-point pattern, and how should `devkit-spec`
  register the provider reading base proposals plus local `plan-*`/`dev-*` branches/worktrees (`target-docs.md`
  `targets`, `reconcile.md` targets, explicit document paths in `boundaries.owns`, and document references)?

## 3. Proposed Design & Impact

The planned rules hold the contract (`target-docs.md` lists them); `PADR-active-work-overlay` records the decision.

- **Workflow-neutral extension point** (`CAP-DOCS-document-lookup` section 3.7): a new entry-point group
  `devkit.docs.active_work`, separate from `devkit.docs.status_overlay`, whose contract lives in
  `devkit_docs.features.documents` so `list` (documents) and `show` (evidence, which already depends on documents)
  both consume it without a feature cycle. A provider returns work items (`id`, `kind`, `status`, `ref`, `via`,
  `paths`) and skipped sources; devkit-docs attaches items to documents by exact indexed path (1:N), isolates a
  failing provider as `DOCS_OVERLAY_FAILED`, reports skipped sources as `DOCS_ACTIVE_WORK_PARTIAL`, and computes
  nothing itself without a provider. No devkit-docs module imports devkit-spec.
- **devkit-spec provider** (`CAP-DLV-proposal-planning` rules 18-21, `CAP-DLV-spec-bundles` rule 10): registered in
  `packages/devkit-spec/pyproject.toml` and placed in `devkit_spec.features.scope`, reusing its ref inventory, unit
  identification, pinned-tree reader and declaration parsing (`materials/discovery-evidence.md`); `scope` already
  depends on `proposals`, `policy` and `devkit_docs.features.documents`, so no feature edge changes. It reads the
  current checkout and the committed tips of local `plan-*`/`dev-*` branches under a 5-second budget: a
  `reviewing` or `accepted` proposal contributes its `target-docs.md` targets and the exact `docs/` files of its
  `boundaries.owns`; an open spec unit its `reconcile.md` targets, else its `target-docs.md` targets, each path with
  its `via`. One item per work ID, read from the slug's activity branch before the base copy (which keeps a proposal
  under Planning as `draft`); a proposal gives way to any spec of its slug.
- **CLI** (`CAP-DOCS-contract-evidence` section 3.5 rules 9-13, `CAP-DOCS-document-lookup` section 3.7 rule 7):
  `devkit docs show` accepts Living Spec document IDs beside rule IDs, runs no evidence collection for a
  document-only call, and prints `[ACTIVE_WORK: ...]` lines per named document and per rule's capability;
  `devkit docs list --active-work` keeps the documents under change and adds their work IDs. Default `list`,
  `resolve`, `refs` and `search` output and cost are unchanged.
- **Decision and architecture text**: `PADR-active-work-overlay` supersedes in part `ADR-rule-show` (clause 1 and
  the one-collection sentence of clause 2); `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components` and the
  devkit-docs README name the new group.

### Planning decisions

- **Spike answers**: Q1 and Q4: declared targets plus exact owned document files, read from the current checkout and
  activity refs by a devkit-spec provider behind `devkit.docs.active_work`. Q2: `[ACTIVE_WORK: ...]` lines and an
  `active_work` JSON object on `show`, opt-in `list --active-work` (`target-docs.md`). Q3: the overlay is computed
  independently of the in-text marker (`CAP-DOCS-contract-evidence` section 3.5 rule 13): while `[planned: <ID>]`
  markers remain, `show` reports both the marker's `work` and the active-work items, and a bare `[planned]` or
  `[partial]` after `PROP-decouple-planned-rule-markers` changes nothing here.
- **Dropped from the draft**: body references of work documents as a matching input, and the devkit-docs fallback
  from base incoming references of non-terminal proposals and specs: proposals reference 6 to 19 Living Spec
  documents each, mostly context (ADRs, architecture), against 1 to 8 explicit document files, and every one of
  them lies under a broad `boundaries.owns` prefix; the fallback would also see no activity branch and make
  devkit-docs read work statuses (`PADR-active-work-overlay` option C). The user confirmed no fallback (q1):
  without a provider the overlay is empty and silent (`CAP-DOCS-document-lookup` section 3.7 rule 3).
- **Committed state only**: another worktree's uncommitted edits are not read; workers commit at the end of each
  turn, and reading worktree files would make the result depend on which checkouts exist.
- **Local branches only**: remote-tracking `plan-*`/`dev-*` refs are not read, matching the milestone's "base and
  local" scope; a stale fetched ref would otherwise report rejected or finished work until pruned. The existing
  status overlay (`CAP-DLV-proposal-planning` rule 10) keeps reading fetched `plan-*` refs; the two differ on purpose.
  The user confirmed local branches only (q2; `CAP-DLV-proposal-planning` rule 18).
- **Challenger round 1 folded**: source order per slug (activity branch before the base copy), `via` per path, no
  skipped notice for branches without a unit or outside Git, a proposal suppressed by any spec of its slug, and a
  fixed 5-second budget (`envelopes/challenger-01.yaml`).
- **Dependency on `PROP-opt-in-contract-evidence`**: assumed that its link-presence token decision (renaming the
  computed rule statuses and the evidence summary) leaves `show`'s argument and collection rules (section 3.5
  rules 1 and 2) and the `[RULE_SHOW: ...]` summary in place. This proposal adds rules beside them and replaces
  only those two; if that proposal rewrites them first, Development rebases rules 9 and 10 onto its wording without
  changing their substance.
- **Followed by `PROP-decouple-planned-rule-markers`**: that proposal can drop the marker's work ID because rule 13
  keeps the overlay independent of it; no `dev-decouple-planned-rule-markers` branch exists at this head. Its
  Planning keeps a proposal's rule drafts in `target-docs.md` and leaves capability files untouched until
  Development; the overlay matches the files `target-docs.md` `targets` lists, not markers in those files, so it
  shows such a proposal on its target documents unchanged.

### Non-Goals

- **Scope Excluded**: Adding a package dependency or reverse import from `devkit-docs` to `devkit-spec`.
- **Scope Excluded**: Removing embedded `PROP`/`SPEC` work-ID syntax from `[planned]` markers, `Replaces **<old>**.`
  rewrites, `spec-planned-rules`, handoff rewrites, or `settle-conflicts` (handled in
  `PROP-decouple-planned-rule-markers`).
- **Scope Excluded**: Storing generated overlay state in `docs/` or mutating capability files during lookup.
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr active-work-cli-overlay "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept active-work-cli-overlay --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with `devkit spec proposal handoff active-work-cli-overlay`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-active-work-cli-overlay --discard` deletes the Planning branch unmerged.
