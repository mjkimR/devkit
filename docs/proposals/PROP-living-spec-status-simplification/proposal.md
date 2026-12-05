---
id: PROP-living-spec-status-simplification
title: Simplify Living Spec status model and contract evidence
summary: "Simplify Living Spec status management by unifying document lifecycle statuses, retiring inline planned and review rule markers in favor of CLI overlays, and repositioning contract markers as opt-in evidence."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: XL                              # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
boundaries:
  owns:
    - docs/capabilities/
    - docs/usecases/
    - docs/architecture/
    - docs/ux/
    - docs/designs/
    - docs/domain/
    - docs/operations/
    - docs/development/
    - docs/roadmap/MS-capability-contract-status.md
    - docs/steering/glossary.md
    - docs/README.md
    - docs/proposals/README.md
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/src/devkit_spec/
    - packages/devkit-spec/tests/
    - packages/devkit-catalog/src/devkit_catalog/
    - packages/devkit-catalog/tests/
    - packages/devkit-adaptive/src/devkit_adaptive/
    - packages/devkit-adaptive/tests/
    - packages/devkit-viewer/
    - packages/devkit/src/devkit_agt/
    - pyproject.toml
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
needs_decompose: true                 # split in Backlog before Planning starts
workflow: sdd-proposal
---

# [PROP-living-spec-status-simplification] Simplify Living Spec status model and contract evidence

## 1. Background & Hypothesis

Two problems motivated `MS-capability-contract-status`:

1. Strict current-state-only synchronization of `docs/` imposed high maintenance cost with low return on investment.
2. Living Spec documents and work-progress statuses (`planned`, `in-progress`, and similar delivery states) conflicted
   because planned changes lacked a clean home relative to canonical contracts.

After `MS-capability-contract-status` landed across 16 completed specs, 14 ADRs under `docs/decisions/2026-12/`, and
366 commits, empirical inspection at `HEAD` (`767b38687`) shows that the resulting mechanism carries heavy ongoing
overhead while leaving core status gaps open:

- **Annotation and enforcement weight**: 62 active capabilities hold 730 rules (`implemented: 593` comprising 562 pytest
  rules and 31 viewer-only rules, `review: 137`, `unverified: 0`, `planned: 0`, `partial: 0`). Sustaining 0 unverified
  rules requires roughly 1,100+ annotations across the repository: 966 `@pytest.mark.contract` decorators (2,041 links),
  32 dual-maintained Vitest tags, and 137 `[review]` markers.
- **Process and tooling complexity**: Maintaining the model required an always-on `pytest11` plugin
  (`devkit-contract`), `spec-review` marker-assertion audits, `reconcile-reviewer` P2 checks, a 1,482-LOC merge
  conflict settler (`devkit spec proposal settle-conflicts`), and a 9-step unmerged rejection procedure
  (`ADR-discard-rejected-planning`) to prevent shared-capability edits on rejected Planning branches from polluting the
  base branch.
- **Unresolved semantic and lifecycle gaps**: Capability frontmatter `status` remained unvalidated (even `deprecated`
  is absent from `Kind.terminal_statuses`, so retired capabilities stay active in evidence, lint, and list views), while
  `--collect-only` reporting `implemented` overstates semantic verification because collection proves link existence,
  not test execution or behavioral proof.

**Hypothesis**: Keeping the high-ROI navigation primitives (`<CAP ID>#<slug>` rule addressing and on-demand CLI
inspection) while cutting 100% traceability enforcement, `[review]` markers, and in-body `[planned: ...]` edits—and
separating Living Spec lifecycle status from work progress status via a dynamic CLI overlay—will substantially reduce
maintenance friction and resolve the document-vs-progress status conflict cleanly.

## 2. Technical Spike Questions

- **Q1 (Living Spec status enum & terminal migration)**: Should all Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`,
  `DESIGN`, `DOMAIN`, `OPS`) standardize on `active | retired` or retain `draft | active | retired`? How should
  existing `deprecated` documents migrate to `retired`, and which `Kind.terminal_statuses` values exclude a document
  from active evidence, lint, and default `devkit docs list` output?
- **Q2 (Computed evidence tokens & pytest plugin default)**: Which honest link-presence tokens should replace
  `implemented` and `unverified` (`linked` / `unlinked` vs `covered` / `uncovered`), and should the `devkit-contract`
  pytest plugin become opt-in (`-p devkit-contract` / CLI-only) or warning-only by default so external consumers and
  `build-verify` are not blocked at test collection?
- **Q3 (CLI overlay mechanics & `[partial]` marker)**: How should `devkit docs show` and `devkit docs list` resolve
  active `PROP` and `SPEC` work targeting a capability or rule (via `target-docs.md`, `targets`, or `spec.md`
  references) without touching shared `docs/capabilities/` files? Should the `[partial]` rule marker stay or retire to
  ordinary prose?
- **Q4 (Rejection workflow & `settle-conflicts`)**: Once Proposal Planning stops editing shared capability documents,
  should `ADR-discard-rejected-planning` remain as a simpler unmerged discard or return to ordinary rejection cleanup,
  and should `devkit spec proposal settle-conflicts` retire completely or narrow to sibling-proposal ID rewrites only?
- **Q5 (Scope-aware external evidence sources & degradation)**: How should `devkit docs evidence` map `--area` or
  document/rule ID filters to external `[[tool.docs.evidence.sources]]` entries, and what exact exit code and advisory
  notice contract applies when an external source is unavailable?
- **Q6 (Milestone & ADR disposition)**: How should `MS-capability-contract-status` (still `status: planned` despite 9
  delivered children) be closed or superseded, and which ADRs in `docs/decisions/2026-12/` (`ADR-collected-rule-evidence`,
  `ADR-contract-marker-plugin`, `ADR-computed-rule-status`, `ADR-review-rule-status`, `ADR-rule-markers`,
  `ADR-planned-direction-placement`, `ADR-rule-show`, `ADR-evidence-source-failure`, `ADR-external-evidence-sources`,
  `ADR-vitest-rule-tags`, `ADR-discard-rejected-planning`) are superseded versus amended?

## 3. Proposed Design & Impact

### Pillar 1 — Opt-in contract evidence and retiring `[review]` markers

- **Honest link-presence status**: Replace `implemented` and `unverified` in `CAP-DOCS-contract-evidence` with
  link-presence tokens (settled in Q2) so computed output states what collection actually proves.
- **Retire `[review]` markers**: Remove the `[review]` inline rule marker, strip the 137 `[review]` annotations from
  `docs/capabilities/`, remove `RULE_REVIEW_TESTED`, and drop mandatory rule-coverage audits from `spec-review` and
  `reconcile-reviewer` (retiring the `ADR-review-rule-status` requirement).
- **Opt-in invariant links**: Reposition `@pytest.mark.contract` and Vitest contract tags as opt-in links for high-value
  invariants rather than a 100% traceability mandate.
- **Non-blocking test collection**: Stop the `devkit-contract` pytest plugin from failing collection by default for
  external consumers and during `build-verify` (Q2), keeping marker validation available through explicit CLI or opt-in
  invocation.
- **Scope-aware, gracefully degrading evidence**: Route `devkit docs evidence` filters (`--area`, document/rule IDs) so
  irrelevant `[[tool.docs.evidence.sources]]` commands are skipped, and degrade gracefully with a structured advisory
  notice when an external source cannot run (revising `ADR-evidence-source-failure` and `ADR-external-evidence-sources`).
- **Consistency and CI checks**: Fix the coverage-gap contradiction in
  `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`
  (`CAP-DLV-drift-reconciliation`), and add CI verification for frontend Vitest contract tags when present.

### Pillar 2 — Retiring inline `[planned: <ID>]` in shared capabilities and switching to CLI overlay

- **Isolate planned changes in work bundles**: Retire `[planned: PROP-...]` / `[planned: SPEC-...]` rule markers and
  `Replaces **<old>**.` temporary-name rewrites inside shared `docs/capabilities/` files (superseding
  `ADR-planned-direction-placement` and the planned-marker portion of `ADR-rule-markers`). Planned changes stay in
  `docs/proposals/PROP-<slug>/` and `specs/.../`, restoring parallel Proposal Planning on shared areas and eliminating
  `spec-review`↔`spec-sync` ordering traps.
- **Dynamic CLI overlay**: Extend `devkit docs show` (and relevant browse commands under `CAP-DOCS-document-lookup`) to
  compute and display active `PROP` and `SPEC` work referencing a capability or `<CAP ID>#<slug>` rule on demand.
- **Retire or shrink planned-marker machinery**: Remove or narrow `devkit spec proposal settle-conflicts`
  (`CAP-DLV-proposal-handoff`), the `spec-planned-rules` hygiene extension (`SPEC_PLANNED_WITHOUT_WORK` in
  `CAP-GOV-spec-rules`), and planned-rule handoff rewrites (`CAP-DLV-proposal-planning`), and revisit
  `ADR-discard-rejected-planning` (Q4).

### Pillar 3 — Unifying Living Spec frontmatter `status` and cleaning up contradictions

- **Unified Living Spec lifecycle enum**: Standardize frontmatter `status` across all Living Spec kinds (`CAP`, `UC`,
  `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) on one validated lifecycle vocabulary (Q1) in `CAP-DOCS-document-model`, and
  enforce it in `RULE-spec-format`.
- **Consistent terminal handling**: Populate `Kind.terminal_statuses` consistently so retired capabilities (and other
  retired Living Spec documents) become historical and leave active evidence reports, active lint checks, and default
  `devkit docs list` views.
- **Strict separation of work progress statuses**: Restrict progress statuses (`planned`, `reviewing`, `accepted`,
  `in-progress`, `completed`, `done`, `dropped`) to work documents (`MS`, `PROP`, `SPEC`) and keep them out of Living
  Spec frontmatter.
- **Documentation and guidance cleanup**: Reconcile stale or conflicting status and workflow guidance across
  `CAP-HARN-agent-guidance`, `CAP-DLV-adaptive-development` (`adaptive-dev`), `docs/README.md`,
  `docs/proposals/README.md`, `docs/steering/glossary.md`,
  `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/`, and the `--scope` flag bug in
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/worker.md`.

### Impact Summary

- `devkit-docs`: document model (`Kind.terminal_statuses`), `RULE-spec-format`, evidence collection/status/source
  routing, `devkit-contract` pytest plugin activation, CLI overlay in `devkit docs show`/`list`, docs bundle
  instructions (`capability-writing`, `living-spec-writing`) and `seed/`.
- `devkit-spec`: proposal/spec workflows (`CAP-DLV-proposal-planning`, `CAP-DLV-proposal-handoff`,
  `CAP-DLV-delivery-workflows`), `spec-planned-rules` hygiene check, `settle-conflicts`, `spec-review`,
  `reconcile-reviewer`, and `spec-delegate` `references/worker.md`.
- `devkit-catalog`, `devkit-adaptive`, `devkit-viewer`, `devkit`: `drift-reconciliation` playbook, `adaptive-dev`
  guidance alignment, viewer status rendering consistency (`CAP-VIEW-repository-viewer`) and frontend Vitest tag CI
  check, harness guidance (`CAP-HARN-agent-guidance`).
- Living Spec documents and reference docs: remove 137 `[review]` markers, align frontmatter `status` values, update
  `docs/steering/glossary.md`, `docs/README.md`, `docs/proposals/README.md`, `docs/development/`, and close/update
  `MS-capability-contract-status`.

### Candidate Decomposition (Non-Binding)

1. **Living Spec status unification**: Unify frontmatter `status` enum and `Kind.terminal_statuses` across Living Spec
   kinds, enforce in `RULE-spec-format`, migrate existing documents, and align `devkit-viewer` status display.
2. **Opt-in contract evidence & `[review]` retirement**: Rename computed status tokens, remove `[review]` markers and
   `RULE_REVIEW_TESTED`, make `devkit-contract` non-blocking/opt-in, add scope-aware graceful degradation for external
   sources, add frontend Vitest tag CI check, and remove mandatory coverage audits from review roles.
3. **`[planned: <ID>]` retirement & CLI overlay**: Remove inline planned-rule editing and `spec-planned-rules` /
   handoff rewrites, implement dynamic active-work CLI overlay in `devkit docs show` / browse commands, and settle the
   fate of `settle-conflicts` and `ADR-discard-rejected-planning`.
4. **Guidance, seed, glossary & milestone cleanup**: Reconcile `drift-reconciliation`, `CAP-HARN-agent-guidance`,
   `adaptive-dev`, `docs/README.md`, `docs/proposals/README.md`, `seed/`, `spec-delegate` `references/worker.md`,
   `docs/steering/glossary.md`, and `MS-capability-contract-status`.

### Preserved Assets & Non-Goals

Preserved assets:

- `<CAP ID>#<slug>` rule IDs and `RULE-capability-rule-ids`.
- Document and rule reference checking via `RULE-document-reference`.
- On-demand navigation commands (`devkit docs resolve`, `devkit docs refs`, `devkit docs show`).

Non-Goals:

- **Scope Excluded**: Executing test suites during `devkit docs evidence` collection or storing test-run results or
  last-verified SHAs in the repository.
- **Scope Excluded**: Redesigning the `devkit-viewer` UI beyond keeping its status labels and filters consistent with
  the simplified Living Spec status model.
- **Scope Excluded**: Retroactively rewriting historical `specs/` records or deleting existing ADRs in
  `docs/decisions/` (superseded decisions keep their historical record with supersession links).

## 4. Lifecycle & Retirement Criteria

- `size: XL` with `needs_decompose: true`: Backlog decomposes this draft through the `decomposer` before any child
  starts Proposal Planning.
- On decomposition, each child proposal is created with `--decomposed-from PROP-living-spec-status-simplification`, and
  this draft is deleted in the same commit.
- On rejection before decomposition, one base commit deletes this proposal and keeps any lasting rejection ADR or
  research, with the user's decision and reason recorded in the commit message.
- Retire the resulting milestone or child work once all decomposed children are completed or explicitly dropped by the
  user.
