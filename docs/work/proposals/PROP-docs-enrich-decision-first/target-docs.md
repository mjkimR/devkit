---
id: PROP-docs-enrich-decision-first-target
title: Target Living Spec Structure for PROP-docs-enrich-decision-first
status: draft
proposal: PROP-docs-enrich-decision-first
created_at: 2026-12-30
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
---

# [Blueprint] PROP-docs-enrich-decision-first: Target Living Spec Structure for Make kit-docs-enrich present decision-first triage

This document defines the target blueprint of the Living Spec changes proposal `PROP-docs-enrich-decision-first` makes if accepted. It represents a hypothesis plan subject to adjustment during Planning and implementation.

---

## 1. System Capabilities Plan

### Rule change drafts for `CAP-DIST-essential-bundle`

1. **Scoped documentation review entry**: Replaces **Documentation review entry**.
   Only on explicit invocation, `kit-docs-enrich` MUST review the selected focus immediately, limiting discovery to necessary sources and disclosing unchecked scope.
2. **Unclear review focus**: WHEN explicitly invoked without a clear focus, `kit-docs-enrich` MUST wait for a scope choice after asking once in one line with a grounded recommendation before deep discovery.
3. **Decision-first triage**: Replaces **Useful changes**.
   By default, `kit-docs-enrich` MUST present up to five ranked groups of minimal actions in total, separating a concise batch of individually selectable verified fixes with destinations from questions requiring human judgment that show what each distinct option changes and recommend one where warranted.
4. **Review detail**: WHEN asked about an item, `kit-docs-enrich` MUST provide its reader question, lookup trace, risk, exact source locations and proposed wording within disclosure limits.
5. **Empty documentation review**: WHEN no change merits maintenance, `kit-docs-enrich` MUST stop after a brief scoped result including any material limitations.

Restore the two replaced names on delivery to preserve their rule IDs.
For the five drafts, use the entry point
`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md`
and the text checks in `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
Retain the explicit invocation requirement, reader evidence, human attribution, verified reusable findings,
independent challenge and fallback, edit authority, refresh and repeat lookup rules in the same section.

### Interfaces and Data Contracts

Revise the existing `kit-docs-enrich` paragraph. Keep both invocation forms and standalone operation.
A kind, area, path, question or deliberate combination supplies a focus. A deliberately selected broad pass also counts.
Describe the single question when scope is unclear.
Give the checked scope and counts, short numbered fixes, questions and material limitations including the impact of missing evidence.
Keep pending decisions visible and note any groups omitted by the limit. Keep details on demand. Show how selection, exclusions and a prior grant relate to the displayed batch.
Distinguish a decision response from permission for unrelated edits.

## 2. Use Cases Plan

`UC-run-a-maintenance-sweep` covers a different skill. This conversational review adds no screen or new use case.

## 3. Architecture & Decision Impact

The opt-in skills remain in the content-only wheel described by `ARCH-05-1-containers` and `ARCH-05-2-components`.
Selection in `ARCH-07-deployment` is unchanged. See the architecture check in the proposal materials.
`CAP-DIST-essential-bundle#edit-authority` already permits a prior grant covering an edit.
No authorization change, new recurring human decision or technical rationale needs a PADR or Intent draft.

## 4. Development Conventions & Governance

- Change the skill's initial scope choice and presentation. Apply the scope limit to subsequent discovery.
  Keep the existing conditional `references/devkit.md`, source checks, challenge and post-edit procedure.
  Preserve standalone operation without naming or depending on another skill.
- Update “Find missing guidance” in `bundles/devkit-essential/README.md` with focused and bare examples,
  selection and exclusion, and access to details.
- Extend `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
  Check the shipped guidance for both scope branches, classification, combined limit, detail retrieval, selection and quiet exit.
  Preserve checks for explicit invocation, conditional tooling, permitted dependencies and standalone size.
  Review the six scenarios in the acceptance criteria against the actual text.
  Record static checks separately from any observed invocation.
- Run the bundle tests, `uv run devkit sync` and `uv run devkit sync --check` during Development.
  Check selected outputs for agreement with source. Leave selection unchanged.

## 5. System Before & After Comparison

| Entry | Current | Proposed |
| --- | --- | --- |
| Unclear focus | Agent chooses one consequential path | Maintainer picks once with a recommendation |
| Named kind or target | Generic focus, area, path or question | Start immediately and follow only necessary evidence |
| Mixed results | Every group carries the full audit inline | Batch with individual overrides, separate questions and details on request |
| Authorized edits | Selection or a covering grant | Same boundary with explicit examples and unchanged checks |

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Owner and evidence | Impact and verification |
| --- | --- | --- |
| Domain | `CAP-DOCS-documentation-ownership` and the skill's candidate checks | No change to what constitutes Intent or Knowledge. Verify attribution and the read-only Knowledge case. |
| Design | `CAP-DIST-essential-bundle` and the skill's presentation step | Conversational grouping changes. No new persistent format or implementation mechanism. Verify the worked reply and detail request. |
| Operations | `ARCH-07-deployment` and the essential bundle README | Invocation examples change in the README. No installation, recovery or incident routing change. Check the examples against the skill and confirm sync. |
