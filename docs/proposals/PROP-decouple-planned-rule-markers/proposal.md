---
id: PROP-decouple-planned-rule-markers
title: Decouple planned rule markers from work IDs and simplify proposal conflict handling
summary: "Make bare [planned] the only planned rule marker and drop work IDs from rule records, references, lookups and handoff, keep proposal rule drafts in target-docs.md until Development, allow Doc-first planned authoring at sdd-session depth, and add non-blocking planned-inventory and drift notices."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: L                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
depends_on: [PROP-active-work-cli-overlay, PROP-living-spec-status-unification]
boundaries:
  owns:
    - docs/capabilities/documents/CAP-DOCS-document-model.md
    - docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    - docs/capabilities/documents/CAP-DOCS-document-lookup.md
    - docs/capabilities/governance/CAP-GOV-spec-rules.md
    - docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    - docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    - docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    - docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md
    - docs/decisions/
    - docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    - docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    - docs/steering/glossary.md
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/src/devkit_docs/features/governance/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/src/devkit_spec/base/
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-spec/src/devkit_spec/features/governance/
    - packages/devkit-spec/src/devkit_spec/features/worker/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/
    - packages/devkit-spec/tests/
    - packages/devkit-catalog/src/devkit_catalog/maintenance/
    - packages/devkit-catalog/tests/
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-decouple-planned-rule-markers] Decouple planned rule markers from work IDs and simplify proposal conflict handling

## 1. Background & Hypothesis

Embedding `PROP`/`SPEC` work IDs into inline `[planned: <PROP|SPEC ID>]` markers inside shared `docs/capabilities/`
files couples the shared contract to work items (`ADR-rule-markers`, `ADR-planned-direction-placement`). Facts at the
Planning head (`envelopes/scout-01.yaml`, `envelopes/scout-02.yaml`):

- The work ID is a body reference with a `marker` flag, stored as `Rule.work` and in the parse memo (format 3),
  printed by `devkit docs evidence` and resolved to `work_status` by `devkit docs show`; `RULE-document-reference`
  exempts it; handoff rewrites it from `PROP-<slug>` to `SPEC-<slug>` through the generic ID rewrite. A bare
  `[planned]` is malformed today, so no planned rule can be written before a work item exists.
- The `spec-planned-rules` hygiene extension reports `SPEC_PLANNED_WITHOUT_WORK` and `SPEC_PLANNED_WORK_ENDED`
  (plus `SPEC_PARTIAL_MALFORMED` and `SPEC_REVIEW_MALFORMED`).
- Because Planning writes planned rules in owner capability files on `plan-<slug>`, a `planning-worker` derives a
  `planned-rules` write scope, Planning runs on one capability serialize and conflict, and a rejected Planning branch
  must never be merged.
- `devkit spec proposal settle-conflicts` (516 source and 427 test lines; the draft's 1,482 does not reproduce)
  settles conflicts that any handoff ID rewrite causes, sibling drafts' `depends_on` and citations included; it is
  not specific to planned markers and has no ADR (`SPEC-handoff-conflict-resolution`, `CAP-DLV-proposal-handoff`
  rules 3-5).
- The unmerged rejection procedure (`ADR-discard-rejected-planning`, `CAP-DLV-proposal-planning` rule 9) has six
  base-commit steps plus closing the pull request, the remote branch and the worktree; only its legacy clause and
  rule 17's "never merged" guarantee name capability files.
- No capability rule carries a `[planned` or `[partial` marker and no Living Spec document has `status: planned` at
  the Planning head.
- `CAP-DLV-delivery-workflows` rule 13 raises any Living Spec change to `spec` depth, so Doc-first design without
  code needs a Unit; `drift-reconciliation` reads `[planned: <ID>]` as accepted direction and has no signal for a
  stale marker or a `status: planned` document.

**Hypothesis**: Making bare `[planned]` the only planned form (work-ID-free `[partial]` and `Replaces **<old>**.`
unchanged), keeping a proposal's rule drafts in its `target-docs.md` until Development, allowing Doc-first planned
authoring at `sdd-session` depth and replacing the work-status hygiene with multi-signal non-blocking notices
preserves Doc-first authoring while restoring parallel Proposal Planning on shared capabilities and removing the
work-ID machinery (reference flag, `work`/`work_status`, handoff marker rewrite, `planned-rules` scope).

## 2. Technical Spike Questions

- **Q1 (Bare `[planned]`, `[partial]`, `Replaces`, interfaces & drift/hygiene)**: settled by `PADR-bare-planned-markers`:
  bare `[planned]` only, an argument (a legacy work ID included) is a malformed planned marker; no `work`, no marker
  reference, memo format 4; `devkit docs evidence`/`show` drop `work`/`work_status` and add the notice
  `RULE_PLANNED_LINKED`; `spec-planned-rules` reports `SPEC_PLANNED_MALFORMED`, `SPEC_PARTIAL_MALFORMED`,
  `SPEC_PLANNED_DOCUMENT_LIVE` and one `SPEC_PLANNED_INVENTORY`. Planned `## 4` interface entries and a
  `RULE-cli-contract` exemption are not added (q4 decided by the user, option a).
- **Q2 (`settle-conflicts` disposition)**: its cause, handoff ID rewrites of sibling drafts, survives this proposal;
  decided: keep it unchanged (q2, option a, by the user).
- **Q3 (Rejection workflow disposition)**: its steps preserve branch-only records and dispose of edges, independent of
  planned rules; decided: keep the unmerged discard and supersede only its planned-rule clause (q3, option a, by the
  user).
- **Q4 (Where Planning writes direction)**, added in Planning: settled by `PADR-blueprint-held-direction`: rule drafts
  in `target-docs.md`, capability files untouched until Development or session-depth Doc-first authoring (q1, option
  a, by the user).

## 3. Proposed Design & Impact

Exact Living Spec text: the planned rules listed in `target-docs.md` and its non-rule changes. Options compared:
`materials/options.md`.

- **Bare markers** (`PADR-bare-planned-markers`): `CAP-DOCS-document-model` grammar, lookalike and record rules and
  the memo; `devkit_docs.features.documents` (`models/rules.py`, `models/model.py`, `models/parse.py`,
  `repositories/memo.py`) and the `RULE-document-reference` exemption in `features/governance/`. Development
  rewrites to `[planned]` each `[planned: <ID>]` on its base that names no open proposal or spec (`target-docs.md`
  Migration).
- **Lookups without work** (`CAP-DOCS-contract-evidence`): `devkit docs evidence` and `devkit docs show` drop
  `work`/`work_status` in text and JSON and return `RULE_PLANNED_LINKED` for a planned rule with a counted test,
  never changing the exit (`features/evidence/`). devkit-docs reads no work document.
- **Planned inventory hygiene** (`CAP-GOV-spec-rules` 3.18): the `spec-planned-rules` extension keeps its name and
  returns `SPEC_PLANNED_MALFORMED`, `SPEC_PARTIAL_MALFORMED`, `SPEC_PLANNED_DOCUMENT_LIVE` (a `status: planned`
  document whose entrypoints all exist) and one `SPEC_PLANNED_INVENTORY` summary; the work-status codes retire
  (`devkit_spec.base.errors`, `features/governance/usecases/hygiene.py`).
- **Blueprint-held proposal direction** (`PADR-blueprint-held-direction`): Planning writes rule drafts in
  `target-docs.md` and changes no file outside its proposal directory except a new follow-up draft
  (`CAP-DLV-proposal-planning`); the `planned-rules` worker scope goes (`features/worker/`,
  `CAP-DLV-delivery-roles`, `ARCH-04-1-ecosystem-boundaries`); the scaffolded `target-docs.md` text changes
  (`features/proposals/usecases/scaffold.py`). Handoff then changes no capability file; its other ID rewrites stay.
- **Doc-first lane at `sdd-session`** (`CAP-DLV-delivery-workflows` rules 18-19): a session may add, edit or delete
  `[planned]` rules and create or edit `status: planned` documents when it changes no code and, in a document of
  another status, nothing but `[planned]` rules; removing a marker or any other Living Spec change still raises the
  depth. Planned direction is implemented only when a task scopes it in.
- **Development settles planned direction** (rule 20): `spec-sync` inspects every `[planned]` rule and
  `status: planned` frontmatter in its `reconcile.md` targets instead of `devkit docs refs <SPEC ID>`, and
  `reconcile-reviewer` reports a delivered but still marked one (P2); rule 15's evidence check also selects the rules
  written from blueprint drafts. `drift-reconciliation` reports a stale marker
  or planned document as a finding, using entrypoints and Git age only to select candidates.
- **Guidance**: docs bundle (`AGENTS.md`, `capability-writing`, `living-spec-writing`, capability template,
  `RULE-document-reference` guide), spec bundle (constitution §2 and §4, `planning`, `planning-worker`, `spec-sync`,
  `reconcile-reviewer`, `sdd-session-feature`, Backlog/close references), catalog `drift-reconciliation` playbook,
  `UC-plan-and-hand-off-a-proposal` and the glossary (inventory in `target-docs.md`).
- **Unchanged** (decisions q2 and q3): `devkit spec proposal settle-conflicts` and
  `CAP-DLV-proposal-handoff`; the unmerged rejection procedure except `ADR-discard-rejected-planning` clause 6.
  `RULE-cli-contract`, `devkit_agt` and feature edges are unchanged.

### Planning decisions

- Dependency assumptions: the document-level active-work overlay of `PROP-active-work-cli-overlay` (reviewing and
  accepted proposals and open specs shown on each document their `target-docs.md` `targets` name, across the base
  and local `plan-*`/`dev-*` branches) lands first and supplies the visibility removed here; the `linked`/`unlinked`
  tokens and the retirement of `[review]` and `SPEC_REVIEW_MALFORMED` of `PROP-opt-in-contract-evidence` land first
  too. Each planned rule names no token, so it holds either way; `target-docs.md` states the fallback.
- `PROP-living-spec-status-unification` is added to `depends_on`: it validates `status: planned` on every Living Spec
  kind, exempts planned documents from the entrypoint and format checks that refuse them today, gives unmarked rules
  of a planned capability the `planned` status and owns `ADR-planned-direction-placement` clause 7. The session
  lane, rule 20, `SPEC_PLANNED_DOCUMENT_LIVE` and the drift item rely on that (assumption: it lands as its draft
  states). It has no `depends_on`, so no cycle forms.
- Legacy markers: Development rewrites only `[planned: <ID>]` markers that name no open work; markers of accepted
  proposals and open specs stay until their own `spec-sync` or close, and open Planning branches move theirs into
  their blueprint on their next turn (`target-docs.md` Migration).
- `devkit docs refs` JSON loses `references[].marker` (`CAP-DOCS-document-lookup`, added to targets and
  boundaries).
- Adaptive development (`ADR-planned-direction-placement` clause 9, `CAP-DLV-adaptive-development`) is left to
  `PROP-living-spec-guidance-cleanup`, which depends on this proposal and relies on it for the `spec-planned-rules`
  hygiene code and the catalog `drift-reconciliation` playbook change (both in this proposal's boundaries).
- Boundaries narrowed to the documents and code the design changes: `features/entrypoints/`, `features/delivery/`,
  `packages/devkit-spec/pyproject.toml` and `README.md`, `devkit_agt` `cli_contract`, `packages/devkit/tests/`,
  `UC-keep-the-living-spec-consistent` and `docs/development/reference/rules.md` dropped;
  `ARCH-04-1-ecosystem-boundaries` added. The answers to q2-q4 kept `settle-conflicts`, the unmerged rejection and
  `RULE-cli-contract` unchanged, so none of those paths returns.
- Milestone exit: the user decided that the Host amends the `MS-living-spec-status-simplification` exit wording in a
  Backlog change on the base, so that keeping `devkit spec proposal settle-conflicts` and the unmerged rejection
  procedure (only its planned-rule clause changed) meets it. This proposal changes no roadmap document; the amendment
  lands outside this Planning branch.
- `dev_effort` raised to `high`: the change spans devkit-docs, devkit-spec and the catalog bundle, changes the
  published JSON of `refs`, `evidence` and `show`, and carries a legacy-marker migration and guidance in three
  bundles, so both Development reviewers in the bounded loop pay off.
- The draft's "drift-reconciliation skips planned rules" was inaccurate: it reads them as accepted direction; the
  change adds the stale-marker finding.

### Non-Goals

- **Scope Excluded**: Implementing the dynamic active-work CLI overlay (prerequisite `PROP-active-work-cli-overlay`) or
  changing Living Spec frontmatter status enums (`PROP-living-spec-status-unification`).
- **Scope Excluded**: Changing the handoff's other ID rewrites (sibling `depends_on` and citations).
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.
- **Scope Excluded**: Modifying `MS-capability-contract-status` (archived milestone).

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `PADR-bare-planned-markers` and `PADR-blueprint-held-direction` in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept decouple-planned-rule-markers --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged. Development starts with
  `devkit spec proposal handoff decouple-planned-rule-markers`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-decouple-planned-rule-markers --discard` deletes the Planning branch unmerged.
