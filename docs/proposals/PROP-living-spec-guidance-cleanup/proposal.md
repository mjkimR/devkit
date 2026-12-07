---
id: PROP-living-spec-guidance-cleanup
title: Reconcile Living Spec status guidance, seed files, and glossary
summary: "Reconcile cross-cutting Living Spec Doc-first design and contract guidance across harness, adaptive-dev, docs READMEs, glossary, development docs, and seed files, and verify reciprocal ADR supersession links."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/harness/
priority: high                        # critical | high | medium | low
size: S                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: low                  # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
depends_on: [PROP-living-spec-status-unification, PROP-external-evidence-source-scoping, PROP-decouple-planned-rule-markers]
boundaries:
  owns:
    - docs/capabilities/harness/CAP-HARN-agent-guidance.md
    - docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    - docs/architecture/ARCH-05-2-components.md
    - docs/usecases/delivery/UC-advance-an-idea.md
    - docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    - docs/development/
    - docs/steering/glossary.md
    - docs/README.md
    - docs/proposals/README.md
    - docs/decisions/
    - packages/devkit-docs/README.md
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/
    - packages/devkit-spec/tests/
    - packages/devkit-adaptive/src/devkit_adaptive/
    - packages/devkit-adaptive/tests/
    - packages/devkit/src/devkit_agt/
    - packages/devkit/tests/
    - guides/INSTALL_GUIDE.md
  excludes:
    - docs/roadmap/_archive/MS-capability-contract-status.md
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-living-spec-guidance-cleanup] Reconcile Living Spec status guidance, seed files, and glossary

## 1. Background & Hypothesis

After the Living Spec status unification (`PROP-living-spec-status-unification`), opt-in contract evidence and external
source scoping (`PROP-opt-in-contract-evidence`, `PROP-external-evidence-source-scoping`), and active-work overlay plus
planned-marker decoupling (`PROP-active-work-cli-overlay`, `PROP-decouple-planned-rule-markers`) land, cross-cutting
reference docs, seed templates, harness/adaptive-dev guidance, glossary definitions, and ADR supersession metadata must
speak with one consistent **Doc-first design and contract** vocabulary (`docs/` allows `planned`/`partial` direction
without strict current-state-only lock-in, and agents verify runtime behavior alongside code, entrypoints, and
`devkit docs show`).

**Hypothesis**: A final bounded cleanup pass across cross-cutting guidance, bundle `seed/` files, reference READMEs,
glossary entries, and `docs/decisions/` supersession links aligns every surface with the Doc-first Living Spec
model and eliminates stale status/marker wording without mixing unrelated behavioral changes into earlier specs.

## 2. Technical Spike Questions

- **Q1 (Cross-cutting wording, adaptive-dev & reading guidance alignment)**: Which cross-cutting files across
  `CAP-HARN-agent-guidance`, `CAP-DLV-adaptive-development` (`adaptive-dev` bundle `references/documents.md`),
  `ARCH-05-2-components`, `UC-keep-the-living-spec-consistent`, `docs/README.md`, `docs/proposals/README.md`,
  `docs/steering/glossary.md`, `docs/development/`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`, and
  `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/` still carry strict current-state-only lock-in
  wording or stale `[review]`, `[planned: <ID>]`, or mandatory-coverage references? How should agent reading guidance
  across `spec-plan`, `challenger`, `code-reviewer`, and `adaptive-dev` distinguish `status: planned` documents and
  `[planned]` capability rules (intended future direction—compatible where practical, never assumed to be live runtime
  behavior, never implemented unasked) from `active` non-`CAP` document bodies (which remain current-state-only)?
- **Q2 (ADR supersession metadata audit)**: Do all touched and superseded ADRs across `docs/decisions/`—including
  `ADR-collected-rule-evidence`, `ADR-contract-marker-plugin`, `ADR-computed-rule-status`, `ADR-review-rule-status`,
  `ADR-rule-markers`, `ADR-planned-direction-placement`, `ADR-rule-show`, `ADR-evidence-source-failure`,
  `ADR-external-evidence-sources`, `ADR-vitest-rule-tags`, `ADR-discard-rejected-planning`,
  `ADR-terminal-statuses-are-historical`, `ADR-formal-role-document-identities`, and `ADR-ux-screens`—have complete,
  reciprocal `superseded_by` / `supersedes` metadata without deleting any historical ADR?
- **Q3 (Layer separation & lightweight anti-rot routine)**: How should `CAP-HARN-agent-guidance`,
  `CAP-DLV-adaptive-development`, `devkit-spec` (`spec-sync` and `references/milestone-completion.md`), `hygiene`
  (`devkit rules check -p hygiene`), and `drift-reconciliation` (`CAP-DLV-drift-reconciliation`) articulate the boundary
  that `devkit-docs` stays minimal and workflow-neutral while consumer guidance and periodic anti-rot checks offset doc
  drift without re-introducing blocking coverage gates—including wiring the lightweight planned-inventory / anti-rot
  check into `spec` bundle's `references/milestone-completion.md` and `devkit rules check -p hygiene` so repositories
  without the opt-in `maintenance` catalog bundle still run periodic anti-rot review at milestone boundaries?

## 3. Proposed Design & Impact

- **Guidance, adaptive-dev & reading alignment**: Reconcile `CAP-HARN-agent-guidance`, `CAP-DLV-adaptive-development`
  (`adaptive-dev` bundle `references/documents.md`), `packages/devkit-adaptive/src/devkit_adaptive/`,
  `packages/devkit/src/devkit_agt/`, and `docs` / `spec` bundle guidance to the Doc-first design and contract
  framing—allowing `status: planned` documents and `[planned]` capability rules to be written before code integration
  (superseding `ADR-planned-direction-placement` clause 9 via a superseding ADR under `docs/decisions/`). Ensure agent
  reading guidance across `spec-plan`, `challenger`, `code-reviewer`, and `adaptive-dev` treats `status: planned`
  documents and `[planned]` rules returned by `devkit docs list`/`search` as intended future direction (compatible where
  practical, never assumed to be live runtime behavior, and never implemented unasked), while keeping `active` non-`CAP`
  document bodies current-state-only and instructing agents to verify runtime behavior alongside code, entrypoints,
  and `devkit docs show`.
- **Layer-separation & anti-rot wiring**: State clearly across `CAP-HARN-agent-guidance`, `CAP-DLV-adaptive-development`,
  `devkit-spec` (`spec-sync` and `references/milestone-completion.md`), `hygiene`, and `drift-reconciliation` guidance
  that `devkit-docs` stays minimal and workflow-neutral (structural framing and factual lookup only) while consumer
  guidance and periodic `hygiene`/`drift-reconciliation` playbooks offset doc drift without re-introducing blocking
  coverage gates. Wire the lightweight planned-inventory / anti-rot check into `spec` bundle's
  `references/milestone-completion.md` and `devkit rules check -p hygiene` so repositories without the opt-in
  `maintenance` catalog bundle still run periodic anti-rot review at milestone boundaries, alongside non-blocking CLI
  signals (`[planned]` + `linked` notice) and `drift-reconciliation` when installed.
- **Reference docs, architecture, usecase, glossary, and seed files**: Update `ARCH-05-2-components`,
  `UC-keep-the-living-spec-consistent`, `docs/README.md`, `docs/proposals/README.md`, `docs/steering/glossary.md`,
  `docs/development/`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`, and
  `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/` to reflect the Doc-first framing and remove stale
  `[review]` / `[planned: <ID>]` / mandatory-coverage references.
- **Reciprocal ADR supersession verification**: Widen the audit from `docs/decisions/2026-12/` to all touched ADRs
  under `docs/decisions/` (including `ADR-terminal-statuses-are-historical`, `ADR-formal-role-document-identities`, and
  `ADR-ux-screens`) and repair any missing reciprocal supersession metadata links without changing decisions or deleting
  ADRs.

### Non-Goals

- **Scope Excluded**: Re-introducing blocking coverage or drift gates into `devkit-spec`, `devkit-adaptive`, `hygiene`,
  or `drift-reconciliation`.
- **Scope Excluded**: Fixing the `--scope` flag bug in `spec-delegate` `references/worker.md` (obsoleted by
  `PROP-decouple-planned-rule-markers`, which removes the `planned-rules` derived worker scope).
- **Scope Excluded**: Closing, editing, or changing the status of `MS-capability-contract-status` (milestone status
  changes remain a Backlog-only user decision).
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.
- **Scope Excluded**: Changing `hygiene` code or the `drift-reconciliation` playbook; the planned inventory and the
  playbook's planned-direction check belong to `PROP-decouple-planned-rule-markers`, and this proposal only calls them
  from milestone completion guidance.

### Planning decisions

Dependency assumptions (each cited by proposal ID until it hands off; the Host sequences acceptance in `depends_on`
order):

- **A1**: The status decision of `PROP-living-spec-status-unification` gives Living Spec kinds
  `planned | active | retired` with `draft` folded into `planned`, keeps `active` non-`CAP` bodies current-state-only,
  lets `devkit rules fix` rewrite only `deprecated` to `retired`, and keeps drafts of new non-capability documents of a
  proposal or spec in its own records, so `status: planned` documents come only from Doc-first authoring outside
  proposals and specs. The adaptive lane (rule 45) is such authoring. That proposal changes the docs bundle seed
  `architecture/README.md` status comment but names none of the seven `ARCH-*.md` seeds (`status: draft`); this unit
  sets any seed still outside the landed vocabulary to `planned`.
- **A2**: The planned-marker decision of `PROP-decouple-planned-rule-markers` makes markers bare `[planned]`, owns the
  `hygiene` planned inventory and the `drift-reconciliation` changes, and states the never-implemented-unasked rule
  (its planned rule **Planned direction is implemented only when scoped** in `CAP-DLV-delivery-workflows`); rule 10
  here only adds how planned direction is read. It leaves `ADR-planned-direction-placement` clause 9 to this proposal
  (it supersedes clauses 1-6 only) and keeps `settle-conflicts` and the unmerged rejection procedure. After it lands,
  Planning writes rule changes as drafts in `target-docs.md`: when a refresh brings it to this branch, the next turn
  moves rules 10-13 and 44-46 into `target-docs.md` drafts and restores both capability files to the merge base, as
  its legacy-branch clause requires. Planned commands stay in prose.
- **A3**: The source-scoping decision of `PROP-external-evidence-source-scoping` is described in the `devkit-docs`
  README and glossary by that proposal; this one only removes wording it left stale. Its worktree setup change to
  `just init` is fully covered there (`.devkit/config.toml`, `docs/development/reference/viewer.md`,
  `docs/development/ci-cd.md`); `guides/INSTALL_GUIDE.md` names no worktree setup, and the `just viewer install` in
  `docs/development/setup.md` is the frontend-change routine, which stays.
- **A4**: The evidence decision of `PROP-opt-in-contract-evidence` uses `linked`/`unlinked`, retires `[review]` and
  warns on invalid markers; the glossary item uses that vocabulary.
- **User decision q1** (`envelopes/answer-01.yaml`): adaptive development folds the agreed shared-interface note into
  planned markers (`PADR-adaptive-doc-first-direction` option C, rule 44, `UC-advance-an-idea` step 5b5).

Spike answers:

- **Q1**: The baseline scan (`MAT-stale-wording-baseline`) finds the stale rule-status, `[review]` and work-ID marker
  wording almost entirely on surfaces the dependencies and siblings already rewrite; this proposal owns the residue
  after they land, plus the guidance no sibling owns: planned-direction reading for all roles and both approaches
  (`CAP-HARN-agent-guidance` rules 10-11, written once in the harness and pointed to from `spec-plan`, `challenger`,
  `code-reviewer` and the adaptive bundle) and the adaptive Doc-first lane (`CAP-DLV-adaptive-development` rules
  44-46, `PADR-adaptive-doc-first-direction`). Folding the adaptive "marked agreed" interface note into planned
  direction touches `UC-advance-an-idea` step 5b5, so that file joins `boundaries.owns`.
- **Q2**: `RULE-decision-supersession` already enforces reciprocal `supersedes`, `superseded_by` and partial pointer
  text, and passes at this head. The audit is one `devkit rules check docs/decisions/` run after the dependencies'
  ADRs land, with repairs limited to metadata and pointer text, plus this proposal's own pointer in
  `ADR-planned-direction-placement`.
- **Q3**: The anti-rot routine is guidance, not a gate: milestone completion runs `devkit rules check -p hygiene` and
  reviews its planned inventory, and runs `drift-reconciliation` when the `maintenance` bundle is installed; findings
  become feedback or follow-up work and never hold the milestone open (`CAP-HARN-agent-guidance` rules 12-13). The
  layer split is stated once in `ARCH-05-2-components`; `devkit-docs` gains no check.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr living-spec-guidance-cleanup "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept living-spec-guidance-cleanup --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with
  `devkit spec proposal handoff living-spec-guidance-cleanup`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-living-spec-guidance-cleanup --discard` deletes the Planning branch unmerged.
