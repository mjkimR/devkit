---
id: PROP-living-spec-guidance-cleanup
title: Reconcile Living Spec status guidance, seed files, and glossary
summary: "Reconcile cross-cutting Living Spec Doc-first design and contract guidance across harness, adaptive-dev, docs READMEs, glossary, development docs, and seed files, and verify reciprocal ADR supersession links."
status: draft                         # draft | reviewing | accepted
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
    - docs/development/
    - docs/steering/glossary.md
    - docs/README.md
    - docs/proposals/README.md
    - docs/decisions/2026-12/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/
    - packages/devkit-spec/tests/
    - packages/devkit-adaptive/src/devkit_adaptive/
    - packages/devkit-adaptive/tests/
    - packages/devkit/src/devkit_agt/
    - packages/devkit/tests/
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
glossary entries, and `docs/decisions/2026-12/` supersession links aligns every surface with the Doc-first Living Spec
model and eliminates stale status/marker wording without mixing unrelated behavioral changes into earlier specs.

## 2. Technical Spike Questions

- **Q1 (Cross-cutting wording & seed alignment)**: Which cross-cutting files across `CAP-HARN-agent-guidance`,
  `CAP-DLV-adaptive-development` (`adaptive-dev` bundle), `docs/README.md`, `docs/proposals/README.md`,
  `docs/steering/glossary.md`, `docs/development/`, and `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/`
  still carry strict current-state-only lock-in wording or stale `[review]`, `[planned: <ID>]`, or mandatory-coverage
  references?
- **Q2 (ADR supersession metadata audit)**: Do all superseded ADRs under `docs/decisions/2026-12/` (`ADR-collected-rule-evidence`,
  `ADR-contract-marker-plugin`, `ADR-computed-rule-status`, `ADR-review-rule-status`, `ADR-rule-markers`,
  `ADR-planned-direction-placement`, `ADR-rule-show`, `ADR-evidence-source-failure`, `ADR-external-evidence-sources`,
  `ADR-vitest-rule-tags`, `ADR-discard-rejected-planning`) have complete, reciprocal `superseded_by` / `supersedes`
  metadata without deleting any historical ADR?
- **Q3 (Layer separation & lightweight anti-rot routine)**: How should `CAP-HARN-agent-guidance`,
  `CAP-DLV-adaptive-development`, `devkit-spec` (`spec-sync`), `hygiene`, and `drift-reconciliation`
  (`CAP-DLV-drift-reconciliation`) articulate the boundary that `devkit-docs` stays minimal and workflow-neutral while
  consumer guidance and periodic `hygiene`/`drift-reconciliation` playbooks offset doc drift without re-introducing
  blocking coverage gates—including the lightweight anti-rot routine (non-blocking `[planned]` + `linked` CLI signals
  plus an optional `drift-reconciliation` check at milestone close or major feature boundaries)?

## 3. Proposed Design & Impact

- **Guidance & capability alignment**: Reconcile `CAP-HARN-agent-guidance`, `CAP-DLV-adaptive-development`
  (`adaptive-dev` bundle), `packages/devkit-adaptive/src/devkit_adaptive/`, `packages/devkit/src/devkit_agt/`, and
  `docs` / `spec` bundle guidance to the Doc-first design and contract framing—allowing `planned` / `partial` direction
  in `docs/` without current-state-only lock-in while instructing agents to verify runtime behavior alongside code,
  entrypoints, and `devkit docs show`.
- **Layer-separation & anti-rot guidance**: State clearly across `CAP-HARN-agent-guidance`,
  `CAP-DLV-adaptive-development`, `devkit-spec` (`spec-sync`), `hygiene`, and `drift-reconciliation` guidance that
  `devkit-docs` stays minimal and workflow-neutral (structural framing and factual lookup only) while consumer guidance
  and periodic `hygiene`/`drift-reconciliation` playbooks offset doc drift without re-introducing blocking coverage
  gates. Document the lightweight anti-rot routine: rely on non-blocking CLI signals (`[planned]` + `linked` notice)
  plus an optional `drift-reconciliation` check at milestone close or major feature boundaries.
- **Reference docs, glossary, and seed files**: Update `docs/README.md`, `docs/proposals/README.md`,
  `docs/steering/glossary.md`, `docs/development/`, and `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/`
  to reflect the Doc-first framing and remove stale `[review]` / `[planned: <ID>]` / mandatory-coverage references.
- **Reciprocal ADR supersession verification**: Audit `docs/decisions/2026-12/` and repair any missing reciprocal
  supersession metadata links without changing decisions or deleting ADRs.

### Non-Goals

- **Scope Excluded**: Re-introducing blocking coverage or drift gates into `devkit-spec`, `devkit-adaptive`, `hygiene`,
  or `drift-reconciliation`.
- **Scope Excluded**: Fixing the `--scope` flag bug in `spec-delegate` `references/worker.md` (obsoleted by
  `PROP-decouple-planned-rule-markers`, which removes the `planned-rules` derived worker scope).
- **Scope Excluded**: Closing, editing, or changing the status of `MS-capability-contract-status` (milestone status
  changes remain a Backlog-only user decision).
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.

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
