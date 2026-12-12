---
id: PROP-essential-review-p3-target
title: Target Living Spec Structure for PROP-essential-review-p3
status: draft
proposal: PROP-essential-review-p3
created_at: 2026-12-12
targets:
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
---

# [Blueprint] PROP-essential-review-p3: Optional findings in essential review and triage

## 1. System Capabilities Plan

### `CAP-DIST-essential-bundle`

Keep the current names of replaced rules on delivery. Append new rules in the business rules section.
`CAP-DIST-essential-bundle#orchestrate-routing` still owns the roster and task routing.

1. **Three-grade reviewer**: Replaces **Code-reviewer role**. The `orchestrate` code reviewer MUST grade
   reachable defects, regressions and violations of stated intent P1, maintainability issues with a named clear
   payoff P2 and only qualifying optional improvements P3, dropping all other candidates.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
2. **Optional review evidence**: WHEN a candidate meets neither higher grade, the `orchestrate` reviewer and
   `review-triage` MUST admit P3 only for a reachable use with `file:line`, code evidence of a specific local
   ambiguity or unnecessary step and a low-risk, behavior-preserving local fix. Speculative guards, unreachable
   cases, style, taste, formatter or linter checks and padding never qualify.
   Tests: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py` and
   `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
3. **Reviewer return**: The `orchestrate` reviewer MUST report findings in P1, P2, P3 order with location,
   trigger or evidence, suggested fix and per-round totals `P1=<n> P2=<n> P3=<n>` including zeros.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
4. **Bounded review rework**: The `orchestrate` skill and its reviewer MUST limit automatic rework to P1,
   ending review at `P1=0` or after two rounds. Round two checks earlier P1 fixes and changes since round one
   without collecting new P3. Any P1 still open at the cap goes to the caller for decision.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
5. **Remaining suggestions**: WHEN review ends, `orchestrate` MUST surface each still-applicable P2 and
   optional P3 suggestion once for caller choice, independent of the last round's counts.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
6. **Explicit three-grade triage**: Replaces **Review triage**. Only on explicit user invocation,
   `review-triage` MUST report qualifying findings from supplied, directly reviewed or delegated candidates
   after deduplication and independent grading, even for claims supplied with a grade. Keep reachable defects and broken contracts P1, and correctness
   hazards or maintenance issues with a clear payoff and low-complexity fix P2. Show qualifying P3 as optional.
   Reporting authorizes no edits.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
7. **Triage follow-up**: WHEN re-reviewing fixes, `review-triage` MUST apply the follow-up filter only after
   independently grading candidates. Account for each prior finding with
   resolved or unresolved status and location evidence, retaining only unresolved prior findings and
   fix-introduced P1 regressions as open. Exclude new P2/P3 and unrelated findings on untouched code.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
8. **Triage summary**: The `review-triage` skill MUST start with
   `Summary: P1: <n>, P2: <m>, P3: <k> — <verdict>` counting only surviving findings, including zero counts.
   P1 alone determines whether further review is needed. Nonempty sections follow in severity order.
   Resolved findings stay separate from filtered counts.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.

## 2. Implementation and verification

In `review-triage/SKILL.md`, update Guardrails, delegated entry syntax, round rules, verification instructions,
final labels, completion checks and Output together. Strip all proposed grades before verification.
For local improvement claims, both direct and delegated verifiers check the cited use and its context.
Confirm the reachable ambiguity or unnecessary step with location evidence, or refute it if unsupported.
Correct behavior alone cannot refute an ambiguity. The verifier returns facts without grading.
Triage assigns severity before filtering new P2/P3 on re-review. Apply this order to supplied claims as well.
Preserve
the direct fallback, drop-versus-simplify filter, evidence checks, both existing verdicts and no-findings case.
Verify each source route against AC1–AC6 in the proposal. The reviewer's per-round count can differ from the
caller's retained list. Triage counts the open list.

## 3. Architecture and decision impact

`PADR-essential-review-p3` records why caller choice requires both skills. At handoff include the actual promoted
decision path in reconciliation and replace draft traces with delivered rule IDs. No earlier ADR changes.
The architecture search in `MAT-essential-review-p3` found no change to deployment, ownership, configuration
or review effort. No screen, use case, CLI, persistent record or project rule changes.

## 4. Formal responsibility impact

| Responsibility | Source and bounded reason | Verification |
| --- | --- | --- |
| Domain | The two skill rubrics assign an existing priority label to suggestions within a review. No new entity, identity or lifecycle. | Compare the grades against AC1 and the existing scope of `CAP-DLV-maintenance-sweep#priorities`. |
| Design | `roles/code-reviewer.md` and triage Output produce conversational reports. No shared mechanism or stored data format. `CAP-DIST-essential-bundle` owns observable counts and ordering. | Check the two output forms and skill self-containment. |
| Operations | Routing in `orchestrate/SKILL.md` retains the same implementer and caller, retry cap and missing-agent path. No operational symptom or recovery route changes. | Check the P1 exit and cap with AC2–AC3. |
