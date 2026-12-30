---
name: kit-docs-enrich
description: >-
  Find missing decisions, reusable findings and practical guidance in an existing project.
  Use only when the user explicitly invokes $kit-docs-enrich or /kit-docs-enrich.
---

# Find the smallest useful documentation change

Run only when the user explicitly invokes this skill.
Use any supplied area, path, reader question or focus to limit the review.
Start read-only. Invocation alone authorizes no edits.

Keep the project's instructions, permissions, document owners and approval process.
Use only permitted sources. Keep private transcripts, secrets and personal data out of the review.
Work from available files or supplied evidence even without tools, project docs or other agents.
Keep findings in the conversation. Skip installation, scaffolding, generated inventories and unsolicited backlog items.

## 1. Follow a reader

1. Start with a real entry such as an import command, a failing check or a maintenance task.
   Without a scope, choose one consequential path from the current work or a public entry.
   State what you picked and what you left out. Avoid a repository-wide scan.
2. Name the reader, the question that can recur and what a wrong answer would change.
   Look for warnings, recurring support requests, boundary tests or non-obvious choices.
   Identify a concrete cost, such as repeating an investigation or choosing the wrong recovery.
   Drop gaps based only on an absent file, heading, link count or document type.
3. Try the lookup the reader would use, before jumping to a known answer.
   Follow entry instructions, indexes, links and current owners across relevant package boundaries.
   Check relevant decision records, runbooks, issue resolutions, research notes and measurements where available.
   If the project uses devkit docs, read [structured lookup](references/devkit.md) before document discovery.
4. Compare the actual passages with their sources at the applicable revision.
   Check examples against behavior, tests or other direct evidence.
   Check the reader's exact mode, version and filters. A complete view can hide a broken filtered view.
   Treat a failed lookup, a clipped list or an inaccessible source as an unchecked lead.
   Retry from the source and bound any absence claim to what you verified.

## 2. Decide what belongs

1. For a human trade-off (Intent), follow the relevant owner, area and subject to the original decision.
   Follow the project's structured lookup and direct citations. For decisions, skip keyword and embedding search.
   Without a registry, read relevant decision summaries and cited records or use the supplied human instruction.
   For other questions, try the reader's words and alternatives such as an error message and a symptom.
   Check the deciding authority, actor, scope, exceptions and later replacements, retaining unaffected clauses.
   Require an explicit human choice for future cases.
   Code, habit, policy approval, accepted status alone and a one-time exception cannot establish one.
   Preserve the stated reason, accepted cost, who bears it, bounds and freedoms. Mark unstated details.
   If an existing rule already answers the choice and cost everywhere it applies, use that rule.
2. For a reusable finding (Knowledge), verify the claim against the exact passage or reproducible result.
   Check its meaning, version, date, workload and limits where relevant.
   Merge into the existing explanation of that sense. Keep distinct senses and versions clear.
   Leave raw runs and one-off observations in their original materials.
   One faster run on a sample cannot justify a general speed claim or adoption by the project.
3. For other questions, choose the owner by what the reader must do.
   Put observable guarantees with behavior, confusing identities with domain and necessary mechanisms with design.
   Leave routine implementation detail in code.
   For recovery, connect the symptom and distinguishing evidence to the existing action owner and normal result.
   Keep recovery permissions and instructions with that owner.
4. For disagreement, check the decision in force before suggesting a correction.
   Correct stale guidance within authority. Report a code defect separately and preserve the contract.
   If intent conflicts or remains unclear, hold that change and name the missing evidence.

## 3. Challenge each proposal

1. Distinguish a confirmed gap from a discovery problem.
   If the answer exists, try a link, better summary or existing term before adding text.
   If it is missing, try one sentence, example or table row at the nearest maintained owner.
   Reserve a separate page for a recurring question that needs independent maintenance.
   With no docs, start at an existing reader entry if one fits. Never require a document system.
2. For concrete candidates, if permitted and available, use a read-only `reviewer` subagent in a fresh context.
   Give it the questions, proposed edits, allowed sources and revisions, and the read boundary.
   Ask it to find an existing answer, unsupported inference, cheaper fix or reason to do nothing.
   Require evidence for each objection and stop after one pass with no edits or further delegation.
   If unavailable or restricted, state the limitation and run that challenge yourself without claiming independence.
3. Verify objections against the sources. Drop changes whose benefit fails to justify upkeep.
   For example, if a guide already explains why a trace can be empty, skip a new design page.
   If a summary hides when a warning becomes an error, fix only the summary and point to the rule.

## 4. Offer the result and apply only authorized edits

1. Group by reader problem and rank by evidence of recurrence, cost of error and evidence strength.
   By default show at most five actionable groups. Use no quota or coverage score.
   Give each a selectable number, gap type, reader question, consequence, exact evidence and location,
   smallest destination and proposed wording. Explain why the current route falls short.
   Keep significant unchecked leads and conflicts separate, with the missing check and its impact.
2. If nothing merits a change, report that within the checked scope and stop.
   If no changes are authorized, stop after the proposals. Invite selection by number.
3. Apply only explicitly selected or already authorized documentation changes through the project's workflow.
   Before each edit, reopen the evidence and target, check for concurrent changes and confirm scope.
   If the basis changed, reassess it and hold any change beyond the grant.
   Keep one source per fact. Preserve unrelated edits and history.
4. Run applicable checks and inspect the diff and affected links.
   Repeat the lookup from the reader's entry with different wording and the original mode and filters.
   Follow the result back to the exact passage and verify the answer and limits.
   Fix misses within scope and retry. Stop if blocked or no further improvement is justified.
5. Report what changed, what stayed on hold, the lookup result and any unverified checks.
   Claim success only for answers the reader can now reach and use.
