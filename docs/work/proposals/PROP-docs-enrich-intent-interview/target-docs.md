---
id: PROP-docs-enrich-intent-interview-target
title: Target Living Spec Structure for PROP-docs-enrich-intent-interview
status: draft
proposal: PROP-docs-enrich-intent-interview
created_at: 2027-01-01
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
---

# [Blueprint] PROP-docs-enrich-intent-interview

## 1. System Capabilities Plan

### CAP-DIST-essential-bundle

Append to the documentation review rules. Keep existing rules in force.

1. **Recurring choice discovery**: Within the selected focus, after checking applicable evidence and
   earlier decisions, `kit-docs-enrich` MUST proactively ask about unresolved human priorities that could
   materially change later work, even when behavior is clear. It MUST skip settled cases and minor details.
2. **Intent interview**: The skill MUST ask one question at a time within the ranked review, starting
   with the broadest consequential choice and using each reply to drop unnecessary follow-ups.
   It SHOULD ask about three questions or fewer in the first round, including follow-ups.
   It MUST briefly explain the situation, stakes and each distinct option's effect and who bears the cost.
   It MUST explain its recommendation when supported and identify missing grounds otherwise.
3. **Answer boundaries**: The skill MUST allow a free answer or skipping an item, topic or the whole
   interview, respecting that scope for the review. It MUST use only explicitly settled terms for future
   cases from any answer, including partial replies. Silence, skips and discretion settle no priority.
   An answer alone grants no edit permission.

## 2. Use Cases Plan

The existing conversation gains follow-ups. No screen changes or change to the maintenance sweep
in `UC-run-a-maintenance-sweep`.

## 3. Architecture & Decision Impact

`ARCH-05-1-containers` and `ARCH-05-2-components` retain the same opt-in skill and content-only wheel.
No dependency, distribution or cross-feature change. `ADR-essential-delegation-package` §4 stands.
The interview is local to one skill and needs no new technical decision record.

## 4. Development Conventions & Governance

Keep instructions self-contained in the essential skill. Preserve focus, evidence, challenge, edit
selection and verification. Describe the optional exchange in both user guides named by the proposal.

## 5. System Before & After Comparison

Today a maintainer can receive a correct description with no prompt about the trade-off behind it.
The reviewed version surfaces that trade-off before proposing a lasting answer and lets the person decline.

## 6. Formal Responsibility Impact and Maintenance

- Domain stays unchanged. `CAP-DIST-essential-bundle#human-choices` still distinguishes human decisions
  from observed behavior. No new concept or lifecycle.
- Design stays in the skill's conversation instructions. No stored result or shared mechanism.
  The capability owns observable behavior. Verify the additions against the skill and integration checks.
- Operations stays unchanged. The skill's read-only fallback still uses supplied evidence.
  There is no service, deployment step or incident routing change.
