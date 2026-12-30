---
name: kit-skillify
description: >-
  Create a repository skill from work you did, requirements for future work or both.
  Use only when the user explicitly invokes $kit-skillify or /kit-skillify.
---

# Create a repository skill

Run only when the user explicitly invokes this skill.
Keep the task's workflow and permissions, even when this skill is installed globally.
Creation authorizes a first local skill within scope.
It grants no setup, replacement, execution or publication rights.

## 1. Separate experience from requirements

1. Use the current task, the user's description or both.
   Narrow to any named focus.
   Design requested future work without performing it.
2. Look for a repository skill with the same purpose and trigger, including unselected bundle sources.
   Preserve its activation and instructions across upgrades.
   A match alone never starts it.
3. Before a context-dependent choice, follow [Lookup](references/reuse.md) including unlinked findings.
   Never route skill observations through ordinary curation, even with write access.
   Keep observations in conversation only until the main work and checks finish.
   Finish any authorized task and run its checks before asking about learning or writing.
4. Generalize only to supported repository cases.
   State when each heuristic applies.
   Omit one-off details, sensitive data, transcripts and raw logs.
   Keep mandatory checks in the procedure even when lookup fails.
5. Distinguish observations, requested steps and inferred assumptions in every draft or extension.
   Mark a step verified only with its conditions, passing check and observed result.
   For each step or assumption without passing evidence, including untried work and failed or missing checks,
   mark it unverified and give its prerequisites, verification method and observable pass condition.
   Keep the actual check outcome visible.
   Neither a finding nor successful distribution proves a step worked.

For example, keep the observed fixture comparison after regeneration.
For a requested performance comparison next time, require baseline and candidate timings on the same workload
under matching conditions. Mark it unverified until a report shows both. Claim no speedup in advance.

## 2. Reuse or ask once

1. If a skill already matches, reuse its source without a creation question or duplicate, even on refusal.
   Honor any review already due from actual use once.
   Combine requested extensions and learning changes with any such review in a single decision batch
   under [Changes](references/reuse.md).
   For a requested switch, inspect the owning source before proposing adding or removing Review and its call.
   If maintenance shares that section, include separating it into Changes and repairing all links in the same approval.
   Preserve lookup, requested maintenance, checks, step evidence and unrelated edits.
   Verify that OFF leaves no review references and that ON leads to one local review.
   On a distribution retry, recheck the saved source and permissions and resume incomplete checks without a new edit.
   Verify approved edits or retries by [repository setup](references/setup.md), then go to section 4.
2. If neither verified work nor stated requirements are available, go to section 4 with the missing input.
   Check the destination and permissions by [repository setup](references/setup.md).
   If blocked, go to section 4 without creating a skill.
3. For each new skill, honor an explicit ON or OFF without asking again.
   Otherwise ask once before writing, including setup.
   Give the user a chance to answer.

   > Enable learning for this skill? After work and checks it will review the result,
   > may save verified Knowledge within scope and may propose changes. Default is OFF.

   When heuristics, local judgment, trial and error, unverified steps or changing conditions make review useful,
   recommend ON with a short reason specific to this skill.
   For example, later runs can show when a cache reset helps.
   Only explicit ON enables learning. A recommendation, silence or an unclear reply leaves it OFF.
   Keep the choice on setup retries without asking again.

## 3. Write and verify

1. Complete only authorized missing setup.
   Write `skills/<name>/SKILL.md` at the repository bundle source.
   Include `name` and `description` in YAML frontmatter and require explicit user invocation in both description and body.
   State inputs, supported cases, ordered steps with evidence, branches, required checks and success criteria.
   For example, reset on a stale-cache diagnostic, regenerate and always compare the fixtures.
2. Copy [reuse](references/reuse.md) into the new skill's own `references/reuse.md`.
   With OFF, stop copying before `## Review` and omit every review call and link.
   Add the following instructions to the procedure.

   > Before a context-dependent choice, follow [Lookup](references/reuse.md) including unlinked findings.
   > Keep skill observations out of ordinary curation, even with write access.
   > Run only authorized steps. Report each check and result within the conditions tested.
   > Keep unverified steps visible. For requested maintenance, follow [Changes](references/reuse.md).

3. Only with ON, include the full reference and append this call.

   > After the task and checks, follow [Review](references/reuse.md) once in this session.

4. Check relative links and verify distribution by [repository setup](references/setup.md).
   Never ask about learning on ordinary use.
   With OFF, skip automatic review, its Knowledge writes and its proposals at creation and use.
   Preserve requested maintenance and unrelated workflow obligations.
5. Only with ON and actual work, apply [Review](references/reuse.md) once after checks in this session.
   Combine overlapping reviews. With requirements alone, defer review until actual use.

## 4. Report every outcome

For every input and learning choice, including blocked changes and retries,
report saved changes and distribution checks separately from step evidence.
Name unsaved items, unverified checks and what would close each gap.
