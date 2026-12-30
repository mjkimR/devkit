---
id: PROP-skillify-creation-and-learning-target
title: Target Living Spec Structure for PROP-skillify-creation-and-learning
status: draft
proposal: PROP-skillify-creation-and-learning
created_at: 2026-12-30
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
  - file: docs/direction/intents/distribution/skill-learning.md
---

# [Blueprint] PROP-skillify-creation-and-learning: Target Living Spec Structure for Create skills from experience or requirements and choose whether they learn

A skill can be ready to invoke while some steps still need evidence. The developer decides separately
whether to include a review after use.

---

## 1. System Capabilities Plan (docs/behavior/capabilities/ & docs/direction/invariants/)

Revise the summary and interface of `CAP-DIST-essential-bundle` (lines 28–29 and 447–454).
Keep one explicit entry, `/kit-skillify` or `$kit-skillify` on Codex. Use the current task, an optional
focus, supplied requirements or a combination. Learning means reviewing the outcome for improvements.

### Creation and evidence

1. **Supported procedures**: [planned] Replaces **Repository procedure**. WHEN drafting from experience,
   requirements or both, `kit-skillify` MUST generalize only to supported repository cases, stating when
   heuristics apply and omitting one-off details, sensitive data and raw logs.
2. **Step evidence**: [planned] `kit-skillify` MUST distinguish requested steps from assumptions and label each step
   and assumption verified or unverified with its check and observed or required evidence of success.
3. **Creation from requirements or experience**: [planned] Replaces **First capture**. WHEN no local skill
   matches and the destination is available within scope, `kit-skillify` MUST create the requested skill for
   explicit use at the repository bundle source even without a prior run.
4. **Learning choice**: [planned] WHEN creating each new skill without an explicit choice, `kit-skillify`
   MUST ask once whether to include post-work review, possible Knowledge additions and proposals, stating
   that learning stays off without explicit opt-in.
5. **Explicit choice**: [planned] WHEN the developer explicitly chooses ON or OFF, `kit-skillify` MUST honor
   the choice without asking the creation question.
6. **Recommendation**: [planned] WHEN asking about a skill with heuristics, local decisions, trial and error,
   unverified steps or changing environments, `kit-skillify` MUST briefly recommend learning with a reason.
7. **Existing skills**: [planned] Upgrading the creator MUST leave existing repository skills unchanged.
8. **Later choice**: [planned] Both skills MUST honor the saved choice without prompting at execution,
   changing it only through a deliberate, authorized source edit.

### Learning and verification

9. **Learning off**: [planned] WHILE learning is off, both skills MUST skip post-work review, its Knowledge
   writes and its proposals for this skill, including at creation, without blocking explicitly requested maintenance.
10. **Learning on**: [planned] Replaces **Independent review**. WHERE learning is enabled, the creator during
    capture and the self-contained generated skill on later runs MUST review actual work once in the same
    session after its checks, combining any overlapping review.
11. **Skillify permissions**: [planned] Both skills MUST pass read-only access for ordinary Knowledge lookup
    in either mode and pass only existing, scoped curation authority to an enabled review after work and checks.
12. **Unverified proposals**: [planned] Both skills MUST keep proposed steps and assumptions out of Knowledge
    until verified with supporting evidence.
13. **New experiences**: [planned] Replaces **Experience topic**. WHEN learning is on and review runs, both skills MUST
    place an authorized reusable experience in `skill-learning` only when no matching sense exists.
14. **Decisions after work**: [planned] Replaces **Review batch**. WHEN enabled review or requested maintenance
    leaves proposals after the work and checks, both skills MUST group conflicts, changed judgments and procedure
    changes, including simplifications, in one approval request showing evidence, affected cases and before and after.
15. **Distribution checks**: [planned] Replaces **Skill verification**. WHEN a skill changes, both skills MUST
    verify distribution in that session through source validation, preset selection, sync, sync check, receipt
    inspection and a safe fixture confirming a fresh session can find and load the projection without the creator.
16. **Separate results**: [planned] Replaces **Report**. WHEN a change is made or blocked, both skills MUST
    distinguish saved changes and distribution readiness from evidence for each procedure step, naming unsaved
    items, unverified results and what would close each gap.

Neither creation nor learning grants permission to execute the requested task. The fixture gives no evidence
that untested steps work. Keep `CAP-DIST-essential-bundle#automatic-additions` and
`CAP-DIST-essential-bundle#review-candidates` unchanged.
Retain read-only lookup across permitted topics, including unlinked findings, before context-dependent choices
in both modes (`CAP-DIST-essential-bundle#active-use` and `CAP-DIST-essential-bundle#procedure-authority`).
Keep mandatory checks local even if lookup fails (`CAP-DIST-essential-bundle#required-checks`).
Reuse matching skills and submit extensions for review in place without changing activation
(`CAP-DIST-essential-bundle#reuse`). Preserve specific approval and same-session source edits
(`CAP-DIST-essential-bundle#approval` and `CAP-DIST-essential-bundle#source-edits`).
Keep retrieval and citation checks for saved findings and silence when review has nothing to report
(`CAP-DIST-essential-bundle#finding-verification` and `CAP-DIST-essential-bundle#quiet-completion`).

---

## 2. Use Cases Plan (docs/behavior/usecases/)

Exercise each row with learning off and on. The entry remains conversational with no separate screen or use case.

| Input | Evidence expected in both modes |
| --- | --- |
| Experience | A successful fixture comparison supports the tested case only. |
| Requirements alone | A requested comparison lists the method and expected result without claiming a run. |
| Both | Keep verified regeneration. For the requested performance comparison on the next run, mark the step unverified until a report shows baseline and candidate timings for the same workload under matching conditions. Claim no speedup in advance. |

---

## 3. Architecture & Decision Impact (docs/system/architecture/ & docs/direction/decisions/)

Amend `global/intent/skill-learning` in place (lines 15–42). Keep the independent Knowledge decision,
`Scope: all` and `Left open` unchanged. No architecture, ADR or general Knowledge policy change.

```markdown
Basis: The user retained independent Knowledge management and approval for conflicts, changed judgments and procedure changes. The user made learning opt-in for each new skill.

## Situation

A developer creates a repository skill from experience, requirements or both, or uses it later.

## Priority

Keep Knowledge management independent of the calling workflow. Automatically save and report verified,
nonconflicting additions and simple supplements within scope. Verify retrieval and citation.

For Skillify, ask once at creation unless the developer already chose. Default to off to avoid unwanted learning.
Keep lookup and required checks either way. Only with learning on, review after work and checks and apply the
Knowledge criteria to observations. The developer decides on conflicts, changed judgments and procedure changes
in one batch in that session. Apply only approved items. No cost bound stated.

## Ask first

Ask the developer before a change that reverses the priority, passes the accepted cost or removes a choice left
open. A recommendation to enable learning grants no consent.

## Examples

- With learning off, consult a finding and run the required comparison without proposing improvements.
- With learning on, report a verified supplement and ask before removing a redundant step.
```

---

## 4. Development Conventions & Governance (docs/reference/development/ & .devkit/)

Revise `bundles/devkit-essential/README.md:201–209` and the creator under
`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-skillify/`.
Expand the input description in `SKILL.md:3–13`. Separate read-only lookup from optional review in
`SKILL.md:25–52` and `references/reuse.md:3–75`.
Include or omit review instructions at the repository source. Keep references local and preserve repository setup (`references/setup.md:5–41,77–107`).
Add no setting, shared component, migration or creation command.

Extend `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py:408–450`.
Run all six cases from fresh projections without the creator. Check explicit answers, an unanswered prompt,
a recommendation without consent and no execution prompt. Compare writes and proposals at creation and reuse.
Check one combined review, automatic supplements, declined edits and repeated evidence.
Reverse the choice in both directions through approved source edits and repeat distribution checks.
Verify an upgrade leaves existing skills intact and a refused extension leaves the original source unchanged.

---

## 5. System Before & After Comparison (Before & After)

| Existing behavior | Proposed behavior |
| --- | --- |
| `CAP-DIST-essential-bundle#first-capture` requires a verified procedure. | Unverified requirements remain visible even after successful distribution. |
| `CAP-DIST-essential-bundle#independent-review` requires every generated skill to review. | Only skills with learning enabled review after work. Existing skills keep their behavior. |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | No change to finding identity | `CAP-DOCS-documentation-ownership#knowledge-senses` | Reuse a matching sense across topics. |
| Design | No separate state store | `CAP-DIST-essential-bundle#repository-setup` | Check the source and projected instructions after reversal. |
| Operations | No change to setup recovery | `references/setup.md:5–41,94–107` under the creator | Report incomplete sync independently of step evidence. |
