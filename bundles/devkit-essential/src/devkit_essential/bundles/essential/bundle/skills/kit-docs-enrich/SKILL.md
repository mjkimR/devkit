---
name: kit-docs-enrich
description: >-
  Finds missing decisions, reusable findings and practical guidance in existing projects.
  Use only when the user explicitly invokes $kit-docs-enrich or /kit-docs-enrich.
---

# Find the smallest useful documentation change

Run only when the user explicitly invokes this skill.
Start read-only. Invocation alone authorizes no edits.
Follow project instructions, permissions, document ownership and approvals.
Use only permitted sources.
Without tools, docs or other agents, work from available files or supplied evidence.
Exclude private transcripts, secrets and personal data.
Keep findings in the conversation. Skip installation, scaffolding, generated inventories and unsolicited backlog items.

## 1. Trace the reader's question

1. Limit the review to the supplied area, path, question or focus.
   Without one, choose one consequential path from current work or a public entry.
   State what you cover and omit. Avoid a repository-wide scan.
2. Start at a real entry such as an import command, failing check or maintenance task.
   Look for warnings, recurring support requests, boundary tests or non-obvious choices.
   Name the reader, recurring question and cost of a wrong answer, such as repeating research or choosing the wrong recovery.
   Dismiss gaps based solely on missing files, headings, link counts or document types.
3. If the project uses devkit docs, read [structured lookup](references/devkit.md) before document discovery.
   For decisions, use structured lookup and direct citations. Skip keyword and embedding search even on retry.
   For decisions without a registry, use decision summaries and cited records or the supplied human instruction.
   For other questions, try the reader's words and alternatives such as an error message and a symptom.
4. Try the reader's lookup before going to a known answer.
   Follow entry instructions, indexes, links and current owners across relevant packages.
   Check relevant decisions, runbooks, issue resolutions, research notes and measurements.
   Match the reader's mode, version and filters. A full view can hide a broken filtered view.
5. Verify passages against their sources at the applicable revision and examples against behavior, tests or direct evidence.
   Treat failed lookups, clipped lists and inaccessible sources as unchecked leads.
   Retry from the source and limit absence claims to verified scope.

## 2. Choose what to propose

1. For Intent, trace the owner, area and subject to an explicit human choice for future cases.
   Check who decided, whom it affects, scope, exceptions and replacements. Retain unaffected clauses.
   Reject code, habit, policy approval, accepted status alone and one-time exceptions as proof.
   Preserve the reason, accepted cost, who bears it, bounds and freedoms. Mark unstated details.
   If one rule answers the choice and cost everywhere it applies, use that rule.
2. For Knowledge, verify each reusable claim against an exact passage or reproducible result.
   Check applicable meaning, version, date, workload and limits.
   Propose updating the matching sense in place. Keep distinct senses and versions clear.
   Leave raw runs and one-off observations in their original materials.
   One faster sample run justifies neither a general speed claim nor project adoption.
3. Match other gaps to the reader's task.
   Route observable guarantees to behavior, confusing concepts to domain and necessary mechanisms to design.
   Leave routine implementation detail in code.
   For recovery, connect the symptom and distinguishing evidence to the normal result and existing action owner.
   Leave instructions and permissions with that owner.
4. If sources disagree, check the decision in force before proposing a correction to stale guidance.
   Report code defects separately and preserve the contract.
   If intent conflicts or remains unclear, hold that change and name the missing evidence.

## 3. Challenge each proposal

1. Distinguish missing answers from hard-to-find ones.
   If the answer exists, try a link, clearer summary or existing term before adding text.
   If missing, propose one sentence, example or table row at the nearest maintained source.
   Reserve separate pages for recurring questions needing independent maintenance.
   Without docs, use an existing reader entry if one fits. Never require a document system.
2. For concrete candidates, use a fresh read-only `reviewer` subagent when permitted and available.
   Pass each question with its entry, mode, filters, proposed edit, read boundary and allowed sources and revisions.
   Give absolute paths for local sources.
   Request one pass without edits or delegation, with evidence for each objection.
   Ask for an existing answer, unsupported inference, cheaper fix or reason to do nothing.
   If unavailable or restricted, disclose the limit and challenge the proposals yourself without claiming independence.
3. Verify objections against sources and drop changes that do not justify their upkeep.
   If a guide explains why a trace can be empty, skip a new design page.
   If a summary hides when a warning becomes an error, propose only a summary correction pointing to the rule.

## 4. Present the options

1. Group by reader problem. Rank by evidence of recurrence, cost of error and strength of evidence.
   Show at most five actionable groups by default, with no quota or coverage score.
   Number each option and give the gap type, reader question, why the lookup falls short, consequence,
   exact evidence and location, smallest edit location and proposed wording.
   List significant unchecked leads and conflicts separately with the missing check and its impact.
2. If nothing merits a change, report that within the checked scope and stop.
   Without edit authority, invite selection by number and stop.

## 5. Apply only explicitly selected or previously authorized documentation changes

1. Follow the project's workflow. Before each edit, reopen the evidence and target.
   Check for concurrent changes and confirm scope.
   If the basis changed, reassess and hold anything beyond the grant.
   Maintain one source per fact and preserve unrelated edits and history.
2. Run applicable checks and inspect the diff and affected links.
   Repeat the lookup from the reader's entry with different wording and the original mode and filters.
   Follow the result to the exact passage and verify the answer and limits.
   Fix misses within scope and retry. Stop if blocked or no further improvement is justified.
3. Report changes, holds, lookup results and unverified checks.
   Claim success only for answers the reader can now reach and use.
