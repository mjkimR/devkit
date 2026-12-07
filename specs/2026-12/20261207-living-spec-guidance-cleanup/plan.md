---
id: PLAN-living-spec-guidance-cleanup
spec: SPEC-living-spec-guidance-cleanup
---

# Technical Plan: `SPEC-living-spec-guidance-cleanup` Reconcile Living Spec status guidance, seed files, and glossary

## 1. Constitution & Invariant Review

- The decision is the accepted `ADR-adaptive-doc-first-direction` (option C), which supersedes
  `ADR-planned-direction-placement` clause 9; the "Superseded in part by" pointer is already on the superseded ADR at
  the base. No further ADR is needed: rules 10-13 of `CAP-HARN-agent-guidance` restate that ADR's clause 5 and the
  anti-rot guidance adds no MUST to an architecture document.
- `ARCH-05-2-components`: `devkit_docs` MUST NOT import `devkit_spec`; this unit changes no code import and adds no
  feature edge (`.devkit/architecture.toml` unchanged). The layer split it writes restates current structure.
- Bundle self-containment (`agent-asset-writing`): bundle text cites no repository document ID; the adaptive
  constitution and the spec constitution each carry the planned reading for their own approach.
- `CAP-DLV-delivery-workflows` **Planned direction is implemented only when scoped** owns the never-implemented-unasked
  rule; rules 10-11 add only how planned direction is read and checked, so neither constitution restates the scope
  rule beyond the existing spec constitution line.

## 2. Architecture Overview & Impact

- Target Docs Blueprint: `PROP-living-spec-guidance-cleanup-target`.
- No production code changes. Changed assets:
  - `spec` bundle (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`): `AGENTS.md.jinja` §2 gains the
    planned reading (rule 10) and the runtime check (rule 11); `skills/spec-plan/SKILL.md`, `subagents/challenger.md`
    and `subagents/code-reviewer.md` each gain one pointer to that section; `skills/spec/references/milestone-completion.md`
    gains the anti-rot step (rules 12-13).
  - `adaptive-dev` bundle (`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`): `AGENTS.md`
    gains one planned-reading line; `skills/adaptive-dev/references/documents.md` items 6 and 10 plus one new upkeep
    item, and `roles/documenter.md` item 5, follow rules 44-46.
  - Living Spec: `CAP-HARN-agent-guidance` (rules 10-13 land; §4.2 item 2; §4.3 `living-spec-writing` row),
    `CAP-DLV-adaptive-development` (rule 16 **Interface identity** takes the replacement text in place, rules 45-46
    land as 44-45, the planned rule 44 is deleted; frontmatter `summary`, §1, §2 In-Scope and §4 product notes),
    `UC-advance-an-idea` (5b5, 6c, scenario 11), `UC-keep-the-living-spec-consistent` (goal, extension 1a, a
    scenario), `ARCH-05-2-components` (layer split paragraph, evidence row vocabulary), `docs/steering/glossary.md`
    (**Doc-first authoring**), `ADR-adaptive-doc-first-direction` (rule references by ID).
  - `devkit sync` outputs for the changed spec and adaptive assets (managed copies, projections, receipt).
- Choice: the interface rule replaces rule 16 in place so its ID and number stay; renumbering the two following rules
  is cheaper than leaving a gap, and the ADR's number citations become rule IDs.
- Choice: `drift-reconciliation` is located with `devkit playbook get maintenance/drift-reconciliation`, the command
  the `spec` playbook reference already uses, so absence of the `maintenance` bundle needs no other probe.

### Formal responsibility assessment

- Design: unaffected; no `DESIGN-` document covers bundle guidance text or adaptive document linkage (`devkit docs list
  design` at the base lists none for these sources).
- Domain: unaffected; the change introduces no domain concept beyond the glossary term, whose owner is
  `ADR-living-spec-lifecycle-status`.
- Operations: unaffected; no runtime symptom, evidence or action owner changes.

### Stale-wording rescan (AC-06)

Patterns of `MAT-stale-wording-baseline` over the owned surfaces at the base:

| Hit | Disposition |
| --- | --- |
| `[planned: PROP-living-spec-guidance-cleanup]` in the two capabilities | Removed by landing the rules (Task 2.1) |
| "marked agreed"/"marked as agreed" in adaptive `documents.md`, `UC-advance-an-idea` 5b5, `CAP-DLV-adaptive-development` | Rewritten (Tasks 1.2, 2.1) |
| "current contract" in `CAP-HARN-agent-guidance` §4.2 item 2 | Rewritten (Task 2.1) |
| "unbuilt behavior only as planned rules" in the §4.3 `living-spec-writing` row | Rewritten (Task 2.1) |
| `[planned: <ID>]`/`[planned: PROP-<slug>]` in `capability-writing`, `document_reference` guide, `planning.md`, `planning-worker`, `payload.md`, `depth-and-close.md` | Legitimate: malformed-marker and legacy-branch migration guidance owned by `SPEC-decouple-planned-rule-markers` |
| `[planned: PROP-gone]` and others in `document_reference/tests/test_rule.py` | Legitimate: malformed-marker test fixture |
| `settle-conflicts` in `post-handoff.md` and `recovery.md.jinja` | Legitimate: kept by `ADR-blueprint-held-direction` |
| "Read current contracts" in the spec constitution, "current contract" in `feedback-hygiene` | Legitimate: the current contract an observation is classified against |
| `implemented`/`unverified` in adaptive and spec bundles, `UC-advance-an-idea` 6c | Legitimate: verification-result and host-status wording |
| `[review]`, `RULE_REVIEW_TESTED`, mandatory coverage | None remain |
| Docs bundle seed `ARCH-*.md` statuses | All seven `status: planned`; seed README comment `planned \| active \| retired`: no-op |
| `docs/README.md`, `docs/proposals/README.md`, `docs/development/`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md` | No stale wording: no change |
| `packages/devkit/src/devkit_agt/` | No stale guidance fragment: no change |

## 6. Verification & Test Plan

- AC-01, AC-02, AC-03: new assertions in `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`
  (constitution, role pointers) and `test_milestone_completion_guidance.py` (anti-rot step); new assertion in
  `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py` (adaptive constitution line).
- AC-04: updated and added contract assertions in
  `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py`
  (`CAP-DLV-adaptive-development#interface-identity`, `#planned-direction-documents`, `#planned-direction-upkeep`);
  `rg -n "marked agreed" packages/devkit-adaptive/src`.
- AC-05, AC-06, AC-07: `uv run devkit rules check --ci` on the unit and touched documents, `uv run devkit rules check
  docs/decisions/`, `rg -n '\[planned: (PROP|SPEC)-living-spec-guidance-cleanup\]' docs/`.
- Repository checks: `just lint`, type checks, `just test-affected` (with its `mode=full` fallback), `uv run devkit
  sync --check`, `uv run devkit rules check --phase hygiene` on changed bundle assets.
- Outcome baseline: the base `9f4bce3ea` (`MAT-stale-wording-baseline` and the rescan above); after the change the
  counts of stale hits drop to the legitimate rows only.
