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
Keep findings in the conversation. Skip installing tools, creating scaffolds, generated inventories and unsolicited backlog items.

## 1. Trace the reader's question

1. Start immediately for a kind (Intent or Knowledge), drift, an area, a path, a question or a deliberate broad pass.
   Combine supplied constraints, such as Intent for failed imports.
   For a broad pass, sample one consequential reader path across relevant kinds.
   Only if focus is unclear, ask once in one line with a reasoned recommendation and wait for the choice before deeper discovery.
   Before asking, use at most a quick permitted status check.
   For example, “The import command changed, so I suggest drift. Check that, Intent, Knowledge or a broad pass?”
   Without a signal, recommend one public reader path and say why.
   Start the chosen review without asking again.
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
   Across kinds, follow only evidence needed for the chosen focus within the permitted read scope.
   On that path, flag an untouched starter only when a placeholder leaves the reader's question unanswered.
   For example, check whether “describe dependencies here” hides which service must start first.
   Skip intentional empty examples, optional sections and prompts that already serve their purpose.
   Fill a gap only with verified project evidence and authorization for that edit under section 5.
   For Intent, trace the decision in force to its original basis.
   For Knowledge, compare matching senses and supporting material.
   For drift, compare the affected contract, behavior and tests.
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
   If a decision source remains unchecked, say where to get the missing passage and hold dependent conclusions.
   Within the selected focus, after checking applicable evidence and prior decisions, flag unresolved priorities
   that could materially change future work even when behavior is clear.
   Skip settled cases, minor details and Knowledge-only reviews.
   Bring each remaining choice to section 4 even if there is no fix.
2. For Knowledge, verify each reusable claim against an exact passage or reproducible result.
   Check applicable meaning, version, date, workload and limits.
   Treat a Knowledge focus as lookup only, even with general edit permission.
   Without a curation request or an explicitly enabled workflow step, offer no curation candidates and make no Knowledge edits.
   This skill enables no automatic curation.
   For authorized curation, follow project rules and prefer updating the matching sense in place.
   Keep distinct senses and versions clear.
   Leave raw runs and one-off observations in their original materials.
   One faster sample run justifies neither a general speed claim nor project adoption.
3. Match other gaps to the reader's task.
   Route observable guarantees to behavior, confusing concepts to domain and necessary mechanisms to design.
   Leave routine implementation detail in code.
   For recovery, connect the symptom and distinguishing evidence to the normal result and existing action owner.
   Leave instructions and permissions with that owner.
4. If sources disagree, check the decision in force before proposing a correction to stale guidance.
   Report code defects separately and preserve the contract.
   Hold unsupported changes and name the missing check and its impact.
   Ask only if a person must settle intent, resolve a conflict or choose an exception beyond your discretion.
   Choose reversible wording yourself.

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

## 4. Separate verified fixes from decisions

1. If nothing merits upkeep, give a brief result with checked scope and material limitations, then stop.
   Keep significant conflicts, unchecked leads and code defects visible even in this case.
2. Group by reader problem and rank by recurrence, cost of error and strength of evidence.
   By default show at most five groups in total across fixes and decisions.
   Count a reader problem once even when it has both a fix and an interview question.
   Use no quota or coverage score.
   Reserve room for a pending decision even when fixes outrank it.
   Lead with checked scope, omissions and counts of offered fixes and decisions.
   If groups are omitted, give their count and offer to show them.
   Omit empty sections.
3. Batch verified fixes with a clear owner and a supported correction, including stale guidance and fully sourced recurring choices.
   Give each fix one short change and destination.
   Keep a stable number for each fix even within a cluster.
   Offer details by number instead of showing the full audit by default.
4. Ask each open question separately.
   Show only materially different options with the cases each covers and its important consequence.
   For Intent, ask proactively, one question at a time, starting with the broadest priority that can rule out later questions.
   Briefly explain the situation, stakes and who bears each option's cost.
   Recommend one option and explain why when evidence supports it.
   Otherwise name the missing grounds for a recommendation.
   For example, “Rows are independent and retries frequent. Should future imports save valid rows or reject the whole file?
   I suggest saving valid rows to spare uploaders repeat work, though operators must track failures.
   Rejecting the file gives operators one outcome but makes uploaders retry everything.”
   Invite a free answer or a skip for this item, the topic or the whole interview.
   Honor that scope for the rest of the review and continue independent work.
   After each reply, drop questions it resolves or makes irrelevant.
   Aim for at most three questions in the first round, including follow-ups.
   Offer another round only for worthwhile gaps and wait for interest before continuing.
   Even for a partial reply, propose only explicit terms for future cases and leave unstated costs unknown.
   Keep skipped and unanswered choices open.
   Treat silence, one-off exceptions and delegated discretion as settling no priority.
   Run new proposals through section 3 before offering them as fixes.
   Keep code defects, conflicts and missing checks separate from the batch and explain their impact briefly.
5. Keep details available by item in the conversation within disclosure limits.
   On “details for 2”, give only that item's reader question, lookup trace, gap, risk, exact source lines and proposed wording.
   Distinguish verified drafts from alternatives awaiting a decision.
   Honor requests for more detail without treating them as approval.
6. For fixes without prior authorization, offer selection by number and wait before applying them.
   “Apply all” selects only the displayed batch, leaving hidden fixes and decisions untouched.
   Accept exclusions (“apply except 2”) and subsets (“only 2”).
   A decision answer selects no batch fixes.
   Follow any separate project duty to record a lasting answer.

## 5. Apply only explicitly selected or previously authorized documentation changes

1. Treat invocation, focus selection and detail requests alone as read-only.
   Honor an explicit prior grant only for matching changes after verification and challenge.
   For example, “fix broken links in the import guide” covers only those link repairs.
   Follow the project's workflow. Before each edit, reopen the evidence and target.
   Check for concurrent changes and confirm scope.
   If the basis changed, reassess and hold anything beyond the grant or no longer supported.
   Maintain one source per fact and preserve unrelated edits and history.
2. Run applicable checks and inspect the diff and affected links.
   Repeat the lookup from the reader's entry with different wording and the original mode and filters.
   Follow the result to the exact passage and verify the answer and limits.
   Fix misses within scope and retry. Stop if blocked or no further improvement is justified.
3. Report changes, holds, checks run, lookup results and unverified checks.
   Claim success only for answers the reader can now reach and use.
