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

Revise the summary and Skillify interface in `CAP-DIST-essential-bundle` §§1 and 4.
Keep one explicit entry, `/kit-skillify` or `$kit-skillify` on Codex. Accept the current task, an optional
focus, supplied requirements or a combination. Keep trigger, inputs, supported cases, branches, required
checks and success criteria in the generated procedure. Learning means reviewing actual work for improvements.

### Creation and evidence

1. **Supported procedures**: [planned] Replaces **Repository procedure**. WHEN drafting from experience,
   requirements or both, `kit-skillify` MUST generalize only to supported repository cases, stating when
   heuristics apply and omitting one-off details, sensitive data and raw logs.
2. **Step evidence**: [planned] `kit-skillify` MUST distinguish observed work, requested steps and inferred
   assumptions, marking each verified only with a passing check and its observed result, otherwise unverified
   with a verification method and observable pass condition.
3. **Creation from requirements or experience**: [planned] Replaces **First capture**. WHEN no local skill
   matches and its destination is available within scope, `kit-skillify` MUST create the requested skill for
   explicit use at the repository bundle source from verified work, stated requirements or both.
4. **Execution authority**: [planned] Both skills MUST keep untried steps unexecuted without separate
   authority to perform the work.
5. **Learning choice**: [planned] WHEN creating a new skill without a prior explicit choice, after any
   main work and checks and before writing, `kit-skillify` MUST ask once whether to enable post-work
   review, possible Knowledge additions and proposals, stating the OFF default.
6. **Recommendation**: [planned] WHEN asking about a skill that would benefit from review because of
   heuristics, local judgments, trial and error, unverified steps or changing environments, `kit-skillify`
   MUST briefly recommend ON with a reason specific to that skill.
7. **Saved choice**: [planned] `kit-skillify` MUST include review instructions in a new skill's own
   source only for explicit ON and omit them otherwise.
8. **Existing skills**: [planned] Upgrading the creator MUST leave existing repository skills unchanged.
9. **Later choice**: [planned] Both skills MUST follow the existing skill's review instructions without
   prompting for a learning choice on reuse or execution, changing them only by an approved source edit.

### Learning and verification

10. **Learning off**: [planned] WHILE learning is off, both skills MUST skip automatic review, its Knowledge
    writes and its proposals for this skill at creation and use, preserving requested maintenance.
11. **Learning on**: [planned] Replaces **Independent review**. WHERE learning is on, the creator at
    capture and the self-contained generated skill on use MUST review actual work once in the same session
    after its checks, combining any overlapping review and skipping review when no work ran.
12. **Skillify permissions**: [planned] Both skills MUST supply only read permissions to Knowledge lookup
    and only existing, scoped curation authority to an enabled review after work and checks.
13. **Unverified proposals**: [planned] Both skills MUST keep proposed steps and assumptions out of Knowledge
    until verified with supporting evidence.
14. **New experiences**: [planned] Replaces **Experience topic**. WHEN an enabled review finds a reusable
    experience with no matching sense, both skills MUST place an authorized new finding in `skill-learning`.
15. **Decisions after work**: [planned] Replaces **Review batch**. WHEN enabled review or requested maintenance
    leaves proposals after any work and checks, both skills MUST group conflicts, changed judgments and procedure
    changes, including simplifications, in one approval request showing evidence, affected cases, dependencies
    and before and after.
16. **Distribution checks**: [planned] Replaces **Skill verification**. WHEN a skill changes, both skills MUST
    verify distribution in that session through source validation, preset selection, sync, sync check, receipt
    and projection inspection and fresh invocation without the creator using a safe fixture.
17. **Separate results**: [planned] Replaces **Report**. WHEN a change is made or blocked, both skills MUST
    distinguish saved changes and distribution checks from evidence for each procedure step, naming unsaved
    items, unverified results and what would close each gap.

Inspect a fresh reader's use of local references, required checks and an unaffected case.
Loading alone establishes only discovery and access. Report blocked checks independently.
Keep `CAP-DIST-essential-bundle#automatic-additions` and `CAP-DIST-essential-bundle#review-candidates`
unchanged. The calling skill supplies permission and destination. Knowledge criteria grant neither.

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

Amend `global/intent/skill-learning` in place. Keep its subject, scope, adoption and independent Knowledge
decision. Retain `## Left open` unchanged. The user's combined request revises the previous unconditional
review for new skills. No change to an accepted technical decision.

```markdown
Basis: The user chose independent Knowledge management and automatic, reported additions within scope. The user extended creation to requirements and mixed inputs and made learning opt-in for each new skill, retaining developer approval of conflicts, changed judgments and procedure changes.

## Situation

A developer creates a repository skill from experience, requirements or both, or uses it later.

## Priority

Keep Knowledge management independent of the workflow that calls it. Automatically save and report verified,
nonconflicting additions and simple supplements within scope. Verify retrieval and citation.

For Skillify, distinguish tested work from unverified steps and assumptions with their verification criteria.
Ask once per new skill unless the developer already chose. Default to OFF. Recommend ON with a reason when
continued improvement would help. Keep repository distribution, generalization, lookup and checks either way.

Only with learning ON, review actual work after checks and apply the Knowledge criteria to observations.
To keep control of future runs, the developer decides on conflicts, changed judgments and procedure changes
in one batch in that session. Apply only approved items. Follow the choice on later runs until the developer
changes it. No cost bound stated.

## Left open

None stated.

## Ask first

Ask the developer before a change that reverses the priority, passes the accepted cost or removes a choice left
open. This includes dropping a step that appears redundant. A recommendation to enable learning grants no consent.

## Examples

- With learning off, consult a finding and run the required comparison without proposing improvements.
- With learning on, report a verified supplement and ask before removing a redundant step.
```

---

## 4. Development Conventions & Governance (docs/reference/development/ & .devkit/)

Revise “Capture a working procedure” in `bundles/devkit-essential/README.md` and the creator under
`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-skillify/`.
Expand the entry and adjust the verified-only guard in `SKILL.md`. Keep lookup and its Knowledge criteria
usable without the Review section of `references/reuse.md`. Remove any dangling references to Review for OFF.
For ON, include the review section and its invocation. Retain local links, repository setup and safe
verification in `references/setup.md`. Add no setting, migration or command.

Extend `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
Its lookup test currently expects unconditional Review. Its setup example checks bundle selection and
activation only. Check the revised instructions and local links, then exercise all six combinations with
fresh readers. Use the same safe fixture with a context-dependent reset, mandatory comparison and a verified
supplement. Record prompts, observed checks, review count, file changes and proposals separately at creation
and on use. Test explicit answers, silence, an unclear reply, recommendation without consent and an unavailable
lookup. Cover a matching unselected source, a blocked sync and retry, overlapping review, stale or declined
edits, repeated evidence and missing write authority. Compare sources and fresh behavior across an upgrade
and both approved reversals.

---

## 5. System Before & After Comparison (Before & After)

| Existing behavior | Proposed behavior |
| --- | --- |
| `CAP-DIST-essential-bundle#first-capture` requires a verified procedure. | Requirements suffice. Unverified steps stay visible after successful distribution. |
| `CAP-DIST-essential-bundle#independent-review` requires every generated skill to review. | New skills review only with explicit ON. Existing skills keep their behavior. |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | No change to finding identity or adoption | `CAP-DOCS-documentation-ownership#knowledge-senses`, `ADR-knowledge-evidence-scope` §4 | Reuse matching senses across topics. Check an untested step creates no finding. |
| Design | No separate state store, new format or component | `CAP-DIST-essential-bundle` the **Saved choice** draft and the generated source | Compare local references and projected instructions after each reversal. |
| Operations | Existing setup recovery still applies | `CAP-DIST-essential-bundle#repository-setup` and the creator's `references/setup.md` §§1 and 4 | Report incomplete sync independently of step evidence. Recheck the source on retry. |
| Architecture | Same content-only skill, opt-in preset and dependencies | `ARCH-05-1-containers` under `devkit-essential` and `ARCH-05-2-components` on `devkit_essential` | Check that the existing asset still works without a new runtime or required docs installation. |
