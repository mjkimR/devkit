---
id: PROP-essential-kit-skillify-target
title: Target Living Spec Structure for PROP-essential-kit-skillify
status: draft
proposal: PROP-essential-kit-skillify
created_at: 2026-12-30
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
  - file: docs/direction/intents/distribution/skill-learning.md
---

# [Blueprint] PROP-essential-kit-skillify: Target Living Spec Structure for Turn current work into a repository skill that improves with use

A developer can capture a verified procedure and use it again without the creator. Later runs can improve the
evidence behind the procedure. The developer decides which changes affect the next run.

---

## 1. System Capabilities Plan (docs/behavior/capabilities/ & docs/direction/invariants/)

Add `kit-skillify` to the summary, scope, skill entrypoints and opt-in selection table of
`CAP-DIST-essential-bundle` (lines 7–14, 24–27, 41–48 and 370–374). Its interface is
`/kit-skillify [focus]` or `$kit-skillify [focus]` on Codex. The optional focus narrows the current task.
Apply the Intent in §3 with `Scope: all` followed by `Applies: global/intent/skill-learning`.

### Rule drafts

1. **Skills including capture**: [planned] Replaces **Skills preset**. WHEN a project selects `essential:skills`,
   devkit MUST project `kit-orchestrate`, `kit-moonshot`, `kit-decision-brief`, `kit-code-sweep`, `kit-review-triage`,
   `kit-polish-skill`, `kit-retro`, `kit-product-review` and `kit-skillify` with `invocation = "user"` and
   `context_prerequisite = false`.
2. **Default exclusion**: [planned] The default `essential:subagents` selection MUST exclude every skill.
3. **Standalone skills**: [planned] Replaces **Self-contained skills**. Each `essential:skills` skill MUST run
   without `.devkit/` using references and roles relative to its own `SKILL.md`.
4. **Conditional setup**: [planned] Essential skills MUST name only tools, paths and skills provided by Essential
   or the host, except that `kit-skillify` MAY describe optional devkit setup and use conditionally.
5. **Capture timing**: [planned] WHEN explicitly invoked during a task, `kit-skillify` MUST keep observations
   in conversation until the main work and its checks finish.
6. **Repository procedure**: [planned] WHEN drafting a skill, `kit-skillify` MUST generalize verified steps
   only to supported repository cases, stating when heuristics apply and omitting one-off details and raw logs.
7. **Reuse**: [planned] WHEN a repository skill already covers the task, `kit-skillify` MUST reuse it or
   propose an extension at its source.
8. **Repository setup**: [planned] WHEN setup is incomplete, `kit-skillify` MUST guide the developer through
   only the missing devkit, docs and repository content bundle setup within existing permissions.
9. **Independent review**: [planned] Each generated skill MUST carry its own instructions to review the outcome
   once in the same session after the main work and verification, without calling the creator.
10. **Quiet completion**: [planned] WHEN review finds no improvement, the skill MUST finish without commentary,
   follow-up questions or edits about learning.
11. **Find the sense**: [planned] WHEN a generated skill needs evidence for a decision or a possible finding,
    it MUST first search across all permitted Knowledge topics on demand, including unlinked entries, with
    `docs search` and `docs terms`, then check matching passages and `docs refs` before deciding.
12. **Finding placement**: [planned] WHEN saving a finding, the skill MUST supplement a matching sense in place or, for a novel reusable
    experience, use the shared `skill-learning` topic with evidence, limits and links to related entries.
13. **Automatic additions**: [planned] WHEN a verified addition or simple supplement is nonconflicting and
    within write scope, the skill MUST save the supported finding automatically without raw logs.
14. **Review batch**: [planned] After the main work and checks, the skill MUST present evidence conflicts, changed
    judgments and proposed procedure changes together, showing each change before and after, the supporting
    evidence and the cases it covers, including simplifications.
15. **Approval**: [planned] The skill MUST leave each proposed change unapplied until the developer approves
    that item, without holding up the main result.
16. **Source edits**: [planned] WHEN approved, the skill MUST apply the authorized changes in the same session
    at the owning Knowledge or repository bundle source, never directly in managed files or projections.
17. **Verification**: [planned] After any edit, the skill MUST verify the changed result in that session through
    Knowledge retrieval or through source validation, sync and a fresh check of the projected skill, as applicable.
18. **Report**: [planned] WHEN a change is made or blocked, the skill MUST report saved changes and checks
    separately from unsaved or unverified results and identify what would unblock each gap.

---

## 2. Use Cases Plan (docs/behavior/usecases/)

Keep the existing maintenance sweep use case unchanged (`CAP-DIST-essential-bundle`, lines 16–17).
The proposal's [AC-01] through [AC-07] exercise the skill in conversation. No screen or separate use case changes.

---

## 3. Architecture & Decision Impact (docs/system/architecture/ & docs/direction/decisions/)

The opt-in asset preserves the content-only package boundary (`ADR-essential-delegation-package`, lines 43–52).
`ADR-knowledge-evidence-scope` (lines 23–38) already covers internal findings.
`CAP-DOCS-documentation-ownership#knowledge-senses` and `CAP-DOCS-documentation-ownership#adoption-boundary`
(lines 158–164) retain ownership of sense identity and adoption. No architecture change, PADR or general Knowledge
rule is proposed.

### Draft Intent for `global/intent/skill-learning`

```markdown
---
title: "Keep developers in control of skill changes"
summary: "Read before deciding what a repository skill can learn automatically after use."
---

# Keep developers in control of skill changes

Subject: skill-learning
Owning area: distribution
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The user authorized automatic, reported additions to Knowledge within scope and reserved changes of judgment or procedure for approval.

## Situation

A developer captures a task with kit-skillify or runs a repository skill created with it.

## Priority

Finish the work and checks first. Keep verified, nonconflicting additions and simple supplements without interrupting the developer.
To retain control of future runs, the developer reviews proposed changes to judgments and procedures in one batch.
No cost bound stated.

## Left open

None stated.

## Ask first

Ask the developer before a change that reverses the priority, passes the accepted cost or removes a choice left
open. This includes dropping a step that appears redundant.

## Examples

- Add and report a verified generator version to an existing finding within write scope.
- If that version clears its own cache, show the evidence and ask before removing the reset step.
```

---

## 4. Development Conventions & Governance (docs/reference/development/ & .devkit/)

Under `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/` add `skills/kit-skillify/SKILL.md`,
local references and the manifest entry (`bundle.toml:57–65,123–132`). Update `bundles/devkit-essential/README.md:16`.
Keep setup guidance conditional. For a new repository, explain the minimal approved installation and content
package. For partial setup, preserve changes and distinguish interrupted sync from restoration. For an existing
installation, inspect the selection and reuse its local provider. For devkit self-use, check `devkit-dev`
(`tools/devkit-dev/pyproject.toml:9–10`, `pyproject.toml:64,81`) before proposing another package.
Follow `CAP-DIST-in-repo-bundles` (lines 38–75 and 107–149) and `guides/install/existing-repository.md:208–235`.

In `bundles/devkit-essential/tests/integration/bundles/essential/` extend `test_skills_preset.py:23–31,94–110`,
`test_global_eligibility.py:23–32,44–68` and `test_explicit_skills.py:28–44,97–162`. Check local and global
projection, default exclusion, explicit invocation, conditional setup and relative links. Exercise [AC-02] through
[AC-07] in a fresh session without the creator. Compare the source and projection after approval and after refusal.
Run `uv run devkit sync`, `uv run devkit sync --check` and `uv run devkit rules check` where installed.
Repeat the Knowledge search with different wording and follow the result back to the supporting passage.

---

## 5. System Before & After Comparison (Before & After)

| Existing contract | Proposed effect |
| --- | --- |
| `CAP-DIST-essential-bundle#skills-preset` (lines 61–64) | Add explicit capture to the opt-in preset. |
| `CAP-DIST-essential-bundle#self-contained-skills` (lines 111–114) and `CAP-DIST-essential-bundle#global-eligibility-of-the-essential-assets` (lines 138–142) | Keep `global_eligible = true` and allow conditional setup guidance while capture works without a project installation. |
| `CAP-DIST-essential-bundle#task-retrospective` (lines 193–198) and `CAP-DIST-essential-bundle#polish-skill` (lines 123–127) | Keep both skills unchanged. Generated skills review their own results. |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | No new identity for a finding | `CAP-DOCS-documentation-ownership` (lines 158–164) | Check reuse of a matching sense outside `skill-learning`. |
| Design | No new store or runtime | `CAP-DIST-in-repo-bundles` (lines 107–149) | Verify reuse from a synced bundle without the creator. |
| Operations | No new recovery mechanism | `guides/install/existing-repository.md:208–235` | Check that a partial installation preserves edits and reports the missing step. |
