---
reconcile_id: REC-living-spec-status-unification
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-release-handbook.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/ux/viewer/UX-browse-formal-documents.md
    resolution: modified
  - file: docs/development/reference/rules.md
    resolution: modified
formal_docs:
  design: "none: the repository's three DESIGN documents describe viewer, distribution and evidence mechanisms that state no Living Spec status vocabulary or liveness exemption; their own status stays active and valid"
  domain: "none: no DOMAIN document defines document statuses; the status vocabulary is owned by CAP-DOCS-document-model section 3.1 rule 10"
  operations: "none: no operations document routes document status handling; the change persists nothing and adds no operational route"
---

# Reconciliation: `SPEC-living-spec-status-unification`

## Contract comparison

The targets follow the diff `730bf867d..HEAD` and land the planned rules of `PROP-living-spec-status-unification-target`
(`ADR-living-spec-lifecycle-status`).

- `CAP-DOCS-document-model` section 3.1: rule 10 **Living Spec status** delivered (`kinds.py` `LIVING_SPEC_STATUSES`,
  `living_status`; every status-aware consumer compares through it). Rule 8 **Terminal statuses** replaced by the
  former rule 11 under its name (slug `terminal-statuses` kept): CAP, UC, UX and ARCH rows hold
  `terminal_statuses={"retired"}` and `DocumentIndex.is_terminal` trims. The `ux` row paragraph, the formal role
  schema status sentence, the interface `status` row and the summary follow the blueprint.
- `CAP-DOCS-contract-evidence` section 3.4 rule 10 **Planned capability** delivered (`services/status.py`
  `planned_document`, the `planned` flag of `rule_status` and `review_tested`, `RuleEvidence.planned`,
  `RuleLookup.status`); section 2 names the three lifecycle values. Token names stay `implemented`/`unverified`
  (spec non-goal 1; the parallel evidence-token change reconciles rule 10 by reference to rule 1).
- `CAP-GOV-spec-rules`: section 3.5 rules 1-4 delivered (`spec_format.py` `_living_status`, `_status_target`,
  `_rewrite_status`; ARCH `format_scope=EVERY_ROOT`; Living Spec `default_status="planned"`); the 3.5 lead, Scope
  and **Fix** bullet, catalog rows of `RULE-spec-format`, `RULE-traceability-link`, `RULE-code-entrypoints`,
  `RULE-ux-links` and `RULE-ux-coverage`, the 3.11 pointer and the formal role validation sentence follow. Rule 2
  states that a block-scalar value is reported as not fixable, matching `_living_status`. Section 3.6 rule 1 (`traceability_link.py` `_retired` in `_gaps`, so check and fix agree), 3.15 rule 1 and 3.16 rule 1
  (`services/ux.py` `agrees`, gating the step-citation, terminal and reachability reports and the step coverage)
  delivered.
- `CAP-TRACE-code-entrypoints` section 3.2 rule 5 delivered (`code_entrypoints.py` `_planned`); the retired DESIGN
  paragraph covers every retired entrypoint-bearing document.
- `CAP-DLV-release-handbook` section 3.2: rule 5 **Coverage** replaced by the former rule 6 under its name
  (`scripts/handbook.py` `UNCOVERED_STATUSES`, trimmed and lower-cased).
- `CAP-VIEW-repository-viewer` section 4.5: rule 4 **Retirement** replaced by the former rule 19 under its name
  (`identity.ts` `isRetiredLivingSpec`, `KnowledgeViews.svelte`); former rule 20 is rule 19 **Living Spec status
  labels** (`ChapterSection.svelte` with one label class per status, `KnowledgeSidebar.svelte`, `FrontmatterHeader.svelte`), rebuilt
  static assets.
- `CAP-DOCS-document-lookup`: the `--history` bullet and the formal-role retirement paragraph cover retired Living
  Spec documents, matching the `--history` help text in `documents/cli/commands.py`.
- `UC-find-the-right-documents` extension 1f and `UX-browse-formal-documents` Content cover every Living Spec kind.
- `docs/development/reference/rules.md`: the `RULE-cli-contract` row states the planned/retired skip and the
  malformed-frontmatter fallback (`cli_contract/rule.py` `_skipped`, no `devkit_docs` import). The blueprint also
  named rows of the five `docs` bundle rules there; the reference lists only builtin harness rules, so those rules'
  status behavior is stated in their bundle `guide.md` files and `CAP-GOV-spec-rules` instead, and no row was added.
- Decisions: the five partial-supersession pointer lines to `ADR-living-spec-lifecycle-status` were already present
  at the handoff head (`ADR-formal-role-document-identities`, `ADR-ux-screens`, `ADR-planned-direction-placement`,
  `ADR-review-rule-status`, `ADR-terminal-statuses-are-historical`); `uv run devkit rules check docs/` reports no
  `RULE-decision-supersession` violation, so no decision file changes.

## Evidence

`uv run devkit docs evidence` over the 14 delivered rule IDs reports `covered=14 uncovered=0` (pytest contract
markers in the rule-local tests, `test_kinds.py`, `test_terminal_history.py`, `test_planned_capability.py`; viewer
tags in `FormalReading.test.ts` and `FrontmatterHeader.test.ts`).

## Consistency with other consumers

- `resolve`, `refs`, `show` and explicit-ID evidence never filter terminal documents, so retired documents stay
  resolvable (AC-05 test).
- The bundle templates, architecture seed, constitution, `living-spec-writing` and `capability-writing` name the
  three statuses (`packages/devkit-docs/src/devkit_docs/bundles/docs/`); `.devkit/installation.json` is the tracked
  `devkit sync` output. The seeded architecture documents moved from `status: draft` to `planned` (the seed README's schema example too), because
  `RULE-spec-format` now checks architecture documents and `draft` would be reported in every newly seeded project.
- Cross-cutting guidance outside the `docs` bundle is out of scope (spec non-goal 4).

## Entrypoints

`devkit spec entrypoints derive` proposes the cross product of the tasks' broad boundaries (package directories,
tests, README) for every target; all candidates are rejected as broad shared directories, tests or hubs. The changed
doorways are already declared: `features/documents/`, `features/evidence/`, `features/governance/`
(`CAP-GOV-spec-rules`), `code_entrypoints.py`, `scripts/handbook.py` and `packages/devkit-viewer/frontend/src/`; no
entrypoint changes. `RULE-cli-contract` has no owning capability
(`FB-cli-contract-has-no-owning-capability`).

## Source feedback

- `FB-cli-contract-has-no-owning-capability`: not addressed (spec non-goal 5); stays open in this bundle for a
  later owner decision.
