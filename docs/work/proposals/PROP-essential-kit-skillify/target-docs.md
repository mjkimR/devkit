---
id: PROP-essential-kit-skillify-target
title: Target Living Spec Structure for PROP-essential-kit-skillify
status: draft
proposal: PROP-essential-kit-skillify
created_at: 2026-12-30
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
  - file: docs/direction/intents/distribution/skill-learning.md
  - file: docs/system/architecture/ARCH-05-1-containers.md
  - file: docs/system/architecture/ARCH-05-2-components.md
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

### Rule drafts for `CAP-DIST-essential-bundle`

Here “both skills” means the creator and each generated repository skill. The drafts bind only these
consumers. Keep the Knowledge criteria separate from how these consumers invoke them.

#### Entry and use

1. **Skills including capture**: [planned] Replaces **Skills preset**. WHEN a project selects `essential:skills`,
   devkit MUST project `kit-orchestrate`, `kit-moonshot`, `kit-decision-brief`, `kit-code-sweep`, `kit-review-triage`,
   `kit-polish-skill`, `kit-retro`, `kit-product-review` and `kit-skillify` with `invocation = "user"` and
   `context_prerequisite = false`.
2. **Capture entry**: [planned] `kit-skillify` MUST start only on explicit user invocation.
3. **Standalone skills**: [planned] Replaces **Self-contained skills**. Each `essential:skills` skill MUST run
   without `.devkit/` using references and roles relative to its own `SKILL.md`.
4. **Conditional setup**: [planned] Essential skills MUST name only tools, paths and skills provided by Essential
   or the host, except for conditional guidance in `kit-skillify` on devkit setup, repository bundle
   distribution and Knowledge use.
5. **Capture timing**: [planned] WHEN explicitly invoked during a task, `kit-skillify` MUST keep observations
   in conversation until the main work and its checks finish.
6. **Repository procedure**: [planned] WHEN drafting a skill, `kit-skillify` MUST generalize verified steps
   only to supported repository cases, stating when heuristics apply and omitting one-off details, sensitive
   data and raw logs.
7. **Reuse**: [planned] WHEN a repository skill already covers the task, `kit-skillify` MUST reuse it or
   submit its extension for review in place.
8. **Repository setup**: [planned] WHEN setup is incomplete, `kit-skillify` MUST guide the developer through
   only the missing devkit, docs and repository content bundle setup within existing permissions.
9. **First capture**: [planned] WHEN no local skill matches and the destination is available within scope,
   `kit-skillify` MUST create the requested skill at its repository bundle source for explicit use.
10. **Required checks**: [planned] A generated skill MUST carry its mandatory verification steps in its own
    instructions independently of Knowledge retrieval.

#### Knowledge management criteria

11. **Finding eligibility**: [planned] Both skills MUST use `knowledge-usage` and `knowledge-writing`
    where available to distinguish a verified new sense from a matching sense across permitted topics.
12. **Automatic additions**: [planned] WHERE authorized to record additions, both skills MUST automatically
    save and report verified nonconflicting additions and simple supplements at the owning source.
13. **Review candidates**: [planned] Both skills MUST set aside conflicting evidence and changed judgments
    for review without automatically revising the affected claim.
14. **Evidence gap**: [planned] IF lookup or supporting evidence is insufficient, THEN both skills MUST
    leave the affected finding unsaved and report the gap.
15. **Finding verification**: [planned] WHEN a finding changes, both skills MUST verify retrieval of the
    supporting passage and resolution of the exact citation including affected references.

#### Skillify triggers, placement and procedure changes

16. **Active use**: [planned] WHERE Knowledge is available, both skills MUST consult applicable findings,
    including unlinked senses, before a context-dependent choice during capture or execution.
17. **Procedure authority**: [planned] Both skills MUST use findings only within choices left open by
    the current procedure and project commitments.
18. **Independent review**: [planned] Each generated skill MUST carry its own instructions to review the
    outcome once in the same session after the main work and checks without calling the creator.
19. **Quiet completion**: [planned] WHEN review finds no improvement or gap, both skills MUST finish
    without follow-up questions, commentary or edits about learning.
20. **Experience topic**: [planned] WHEN a reusable experience has no matching sense, both skills MUST
    place an authorized new finding in the shared `skill-learning` topic.
21. **Simplification**: [planned] WHEN considering a safeguard, both skills MUST first consider removing
    obsolete steps or combining redundant ones while retaining mandatory checks.
22. **Review batch**: [planned] WHEN the main work and checks finish and proposals remain, both skills
    MUST group evidence conflicts, changed judgments and proposed procedure changes in one request
    showing the before and after, supporting evidence and cases covered, including simplifications.
23. **Approval**: [planned] Both skills MUST leave a proposed change unapplied without specific approval
    covering the current source and its required edits within scope.
24. **Source edits**: [planned] WHEN approved and still applicable, both skills MUST apply the authorized
    changes in that session at the owning source, never directly in managed files or projections.
25. **Skill verification**: [planned] WHEN a skill changes, both skills MUST verify it in that session
    through source validation, sync, sync check and fresh use of the projection.
26. **Report**: [planned] WHEN a change is made or blocked, both skills MUST report saved changes and checks
    separately from unsaved or unverified results and identify what would unblock each gap.

Retain `CAP-DIST-essential-bundle#subagents-preset` for default exclusion and
`CAP-DIST-essential-bundle#global-eligibility-of-the-essential-assets` for global availability.
Keep the replaced rule IDs and test links on delivery. The conditional exception concerns only the creator.
A generated skill belongs to its own provider.

---

## 2. Use Cases Plan (docs/behavior/usecases/)

Keep the existing maintenance sweep use case unchanged (`CAP-DIST-essential-bundle`, lines 16–17).
The proposal's [AC-01] through [AC-08] exercise the skill in conversation. No screen or separate use case changes.

---

## 3. Architecture & Decision Impact (docs/system/architecture/ & docs/direction/decisions/)

The opt-in asset preserves the content-only package boundary (`ADR-essential-delegation-package`, lines 43–52).
`ADR-knowledge-evidence-scope` (lines 23–38) already covers internal findings.
`CAP-DOCS-documentation-ownership#knowledge-senses` and `CAP-DOCS-documentation-ownership#adoption-boundary`
(lines 158–164) retain ownership of sense identity and adoption. Update the explicit lists of opt-in skills in `ARCH-05-1-containers`
(lines 195–201) and `ARCH-05-2-components` (lines 78–84) against the manifest. Keep package boundaries,
the default preset and deployment unchanged. `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-4-distribution-components`
and `ARCH-07-deployment` already describe the general role or give examples.
The user settled the recurring choice below. It needs no new technical rationale or PADR.
Each run reviews its own result and carries no pending workflow state into a later session.
Existing Knowledge and distribution owners retain their rules.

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
Basis: The user chose separate Knowledge management and Skillify responsibilities. The user authorized automatic, reported additions within scope and reserved conflicts, changed judgments and procedure changes for review.

## Situation

A developer captures a task with `kit-skillify` or runs a repository skill created with it.

## Priority

Keep Knowledge management independent of the workflow that calls it. Automatically save and report verified,
nonconflicting additions and simple supplements within scope. Verify retrieval and citation.

For Skillify, finish the work and checks first. To keep control of future runs, the developer decides on
conflicts, changed judgments and procedure changes in one batch in the same session. Apply only approved items.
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
local references and the manifest entry (`bundle.toml:57–65,123–132`). Update `bundles/devkit-essential/README.md:16`
and the Essential row of `guides/install/bundle-recommendations.md:46`. Keep the creator self-contained
with relative links and conditional instructions that work without this repository's guides or document IDs.
Use the local bundle manifest for the generated skill's invocation (`CAP-DIST-manifest-spec`).
Check the explicit trigger in the body as well as native settings because Antigravity relies on the body
(`CAP-DIST-agent-projections`).
Keep setup guidance conditional. For a new repository, explain the minimal approved installation and content
package. For partial setup, preserve changes and distinguish interrupted sync from restoration. For an existing
installation, inspect the selection and reuse its local provider. For devkit self-use, check `devkit-dev`
(`tools/devkit-dev/pyproject.toml:9–10`, `pyproject.toml:64,81`) before proposing another package.
Follow `CAP-DIST-in-repo-bundles` (lines 38–75 and 107–149) and `guides/install/existing-repository.md:208–235`.

For the local provider, check `uv run devkit bundle validate <source>` and
`uv run devkit bundle plan <source> --preset <preset>`. Select only the needed assets in the repository.
Check the actual receipt and host copy after sync. Preserve existing selections. A collision, edited projection
or stale receipt calls for diagnosis before repair. Do not replace it to force a passing check.

### Existing Knowledge instructions and proposed use

Load `uv run devkit get-context docs` where installed. Refer to the existing instructions on demand.
Keep formats, evidence rows, correction and promotion rules with their current owners.

| Current owner | What to reuse |
| --- | --- |
| `knowledge-usage`, `CAP-DOCS-docs-bundle#source-applicability` and `CAP-DOCS-docs-bundle#evidence-gaps` | Compare senses and verify versions, conditions and supporting passages. |
| `knowledge-writing`, `CAP-DOCS-docs-bundle#knowledge-placement` and `CAP-DOCS-docs-bundle#claim-refresh` | Update the matching sense once, preserve keys and other claims, separate version limits, and use the existing templates for a distinct sense. |
| `CAP-DOCS-docs-bundle#reuse-check` and `CAP-DOCS-document-lookup` §3.12 | Check the revised evidence through a different query and use canonical page and entry addresses. |

Use `uv run devkit docs search`
with `--kind knowledge` and `uv run devkit docs terms` across permitted namespaces.
Open the matching senses and passages, and inspect `docs refs` for affected references.
Distinguish a failed search from no match. Check the topic inventory before declaring novelty.
A matching sense outside write scope remains there. Report a proposed supplement without duplicating it.
Apply `CAP-DOCS-document-model#evidence-coverage` to internal trials and external sources alike.

The proposed criteria add automatic reporting and persistence of eligible additions within the caller's
authority. Skip duplicate evidence. Keep contradictory observations and revised judgments for review.
After writing, run the applicable rules and check retrieval. Use `uv run devkit docs resolve` and
`uv run devkit docs show` on the exact address. Compare `uv run devkit docs refs` with `--direction in`
before and after the edit through the last page. A broken entry key or stale citation fails verification even if the search succeeds.

### Skillify verification

Apply the criteria at the capture, execution and reflection points above. Keep the trigger, default topic
for novel experience and procedure approval in the skill instructions. Add no shared component or global rule.

In `bundles/devkit-essential/tests/integration/bundles/essential/` extend `test_skills_preset.py:23–31,94–110`,
`test_global_eligibility.py:23–32,44–68` and `test_explicit_skills.py:28–44,97–162`. Check local and global
projection, default exclusion, explicit invocation, conditional setup and relative links. Exercise [AC-02] and [AC-03]
with the creator. Exercise [AC-04] through [AC-07] in fresh sessions without the creator.
Compare the source and projection after approval and after refusal.
Run `uv run devkit sync`, `uv run devkit sync --check` and `uv run devkit rules check` where installed.
Repeat the Knowledge search with different wording and follow the result back to the supporting passage.

| Development scenario | Observable result |
| --- | --- |
| Invoke during the fixture repair on an unconfigured repository, then on an existing provider | No early persistence. Only missing setup is proposed. A fresh agent sees one selected local skill and can run its checks. |
| Invoke again with a matching skill and a changed step | One extension proposal. No duplicate asset or change before approval. |
| Run without the creator, with an unlinked applicable finding and an incompatible namesake | The applicable case informs the action. The unrelated case does not. Required checks still run on a lookup miss. |
| Supply a verified supplement in another topic and a novel local trial | The first updates one existing sense. The second is retrievable and citable in `skill-learning`. Repeating yields no change or question. |
| Combine a safe addition, a contradiction and a simplification | Save and report only the safe addition automatically. After checks, observe exactly one batch. Approve one independent item and compare source, projection and main result. |
| Decline removing the reset, then replay the same symptom with the finding available | The fresh agent still resets and compares fixtures. The declined change has no effect on execution. |
| Break a glossary key while keeping its parent searchable | A search hit alone fails the citation check. A valid new page without any incoming references can pass. |
| Apply [AC-08] to a different caller | The same eligibility and verification decisions hold without carrying any Skillify trigger, destination or procedure authority. |
| Deny write access, alter a source before approval or interrupt sync | The unavailable item stays pending in the report. Existing edits survive. Report any saved source and failed check separately. |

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
| Domain | `DOMAIN-bundle-selection-and-installation` retains selection and receipt identity. No new identity for a finding. | `CAP-DOCS-documentation-ownership` (lines 158–164) | Check reuse of a matching sense outside `skill-learning`. |
| Design | No new store or runtime. `DESIGN-distribution-file-directory-replacement` retains transaction ordering and journal fields. | `CAP-DIST-in-repo-bundles` (lines 107–149) | Verify reuse from a synced bundle without the creator. |
| Operations | `OPS-distribution-sync` and `OPS-search-mode-and-model-routing` retain their symptoms and recovery owners. | `guides/install/existing-repository.md:208–235` | Check that a partial installation preserves edits and reports the missing step. |
