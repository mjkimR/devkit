# Code sweep run protocol

Use this procedure with the router's Constraints, area order and finding format.

## 1. Record intake and protect the plan

1. After scope is known, record the run ID, repository identity, HEAD, `git status --short`, selected areas and
   scope, prior reports and report destination. Include untracked files individually. Where safe, record local
   content fingerprints of dirty files, including staged and working versions. Keep intake for the exit check.
2. Resolve the temporary parent to an absolute physical path. Check that it is trusted and outside the repository,
   its Git directory and common Git directory, including through symlinks. If any check fails, use the fallback
   below before creating anything.
3. Under that verified parent, run `mktemp -d "$parent/code-sweep.XXXXXXXX"` once. Before use, verify that the
   result is an absolute, private directory owned by you directly under that physical parent with no link
   substitution. Retain its identity as `<scratch>` for cleanup. Never reuse another run's directory.
4. Write only `<scratch>/plan.md` and short batch notes there. Generate local filename keys such as `b01.md`
   yourself and record each file's identity. Store sanitized evidence and probe summaries without source copies. Only the main agent accesses
   scratch. Send finders relevant summaries inline on every host.
5. If creation, access or verification is unsafe, unavailable or denied, disclose the fallback and keep the same
   plan inline. Reconstruct what you can and mark any lost evidence as a gap. Never fall back to repository files.

## 2. Plan each area before dispatch

1. Inventory the files implied by the selected roots, operations, contracts or revision range, including relevant
   dirty and untracked paths. Record exclusions and why they fall outside scope.
2. Assign each path once per area. Put shared configuration, CI, fixtures and root documents in a shared batch
   or an explicit main-agent slice. Reads may overlap. Choose batches by ownership and available capacity
   without a file-count threshold. Count a separate main-agent slice as a batch for comparison.
3. From the selected checklist derive one group per `##` heading. Where it has `###` children, use those children
   instead and include the parent's checks with them. Keep the heading path as the group key.
4. Save the inventory, assignments, expected groups per batch, shared checks and required comparisons before
   dispatch. Mark work `pending`, then `done` or `gap` as results arrive. Reference shared evidence such as a
   baseline once across applicable batches. Keep one compact row per group, without a form per bullet.

## 3. Collect leads and batch returns

1. Before its first consumer, run each applicable safe discovery probe once per distinct scope and revision.
   Examples include co-change history, configured import and dead-code checks, environment key names against
   configuration and docs, and installed link or CLI rules. Use a checklist's manual alternative when available.
   Record a blocked required check without equivalent evidence as a gap. Reuse discovery across areas only for
   identical inputs, including dirty content. Never substitute discovery for the router's verification reruns.
2. Where supported, dispatch one read-only `scout` subagent per delegated batch. Keep the plan, verification,
   classification and decisions yourself. If `scout` or `reviewer` is unavailable, report the missing role and why,
   do its work locally or record a gap. Never substitute another subagent type.
3. Give each finder, including the reviewer, the following brief.
   - Supply the absolute repository and selected checklist paths, assigned read scope, intake answers and record,
     relevant baseline and probe summaries, expected groups and earlier leads. Require reading the checklist first.
   - Copy the router's Constraints except its install clause and section 3's finding format.
   - Require read-only work. Edit, stage, commit, stash or switch nothing. Install nothing. Report missing tools.
     Run no tests or timed measurements. Ask the user nothing. Return after the assigned review.
   - Request provisional group rows with candidate keys and evidence, findings in the router's format,
     dropped candidates with reasons, every path read and any unfinished scope.
4. For multiple batches, request a digest even from a batch with no local findings in the areas below.
   Group repeated signals. Use up to eight short lines per batch with qualified identity, behavior and
   `file:line`, or explain why there is no signal. Name any omitted scope. The cap applies only to the digest.

| Area | Signal |
| --- | --- |
| Cleanup | Helper behavior, shared constants or environment keys. For decision paths, include the operation, outcome and source of the decision. |
| Docs drift | Documented defaults and command or configuration claims |
| Docs compress | Repeated prescriptions and their owners |
| CLI and MCP surfaces | Qualified names, inputs, defaults and shared backend |
| Tests | Fixture scope, setup cost and assertions serving the same behavior |

## 4. Compare batches before Verify

1. For a single batch skip the digest and comparison. Otherwise, after all returns or declared gaps, run one
   read-only `reviewer` subagent for this area under step 3's brief and fallback. Supply all batches' findings,
   coverage, available digests and shared probe summaries inline. Include performance and docs split even
   without digests.
2. Ask the reviewer to check duplicates, overlaps and contradictions across batches. Treat digests only as leads.
   For cleanup, ask the reviewer to group paths that decide the same question for an operation, even when names differ.
   Have the reviewer compare outcomes and the inputs, defaults or policies that determine them.
   Require the reviewer to read both locations before raising a candidate. Inspect omitted paths directly or
   record the remaining comparison gap. Record the comparison result and evidence.
3. Return to the router's Verify and Classify. Independently verify both locations and reject deliberate
   parallel structure without demonstrated cost. Handle a cross-area lead during the later selected area's
   verification. Do not add a final general review.

After classification finalize each group with read paths or a probe reference and one result. Identify missing
evidence by expected path or check. Merge identical rows only if the batch mapping stays recoverable.

| Result | Use when |
| --- | --- |
| `checked N` + verified keys | All applicable checks ran and yielded N distinct findings. |
| `clean` | All applicable checks ran and yielded none. |
| `N/A (reason)` | No check in the group applies. |
| `gap (reason)` + any confirmed keys | Even one applicable check is incomplete. Name the affected scope. |

For post-change proof, check that each applicable finding carries the required evidence instructions.
Mark execution outside the sweep because no change was applied. Use `N/A` if no such change is proposed.
For example, a CLI removal needs a future usage error and a working named replacement.
Keep `P3` findings out of the decision round. Count distinct keys once across groups and count dropped candidates
and `P3` separately.

## 5. Reconcile once immediately before decisions

1. Even with zero findings or no user present, compare intake inventory with assignments and actual reads.
   Resolve duplicates and outstanding batches. Require a supported row for every expected group, shared check
   and required comparison. Complete missing work where possible. Otherwise record the scope and reason as a
   gap, including unfinished batches and unsampled paths unless the agreed scope was the sample.
2. Compare HEAD, dirty paths and already dirty content against intake. Check for newly in-scope paths.
   Recheck changed evidence and refresh affected rows, or withhold affected candidates and mark gaps.
   If changes cannot be localized or compared safely, invalidate the affected scope conservatively.
3. Record the presentation version supporting each finding and covered scope, including revised locations and
   local content fingerprints for rechecked evidence. Keep these separate from intake.
4. Show remaining gaps before asking for decisions. With nothing to present, put them directly in the report.

## 6. Close the run

1. Compare evidence with its presentation versions, including already dirty content. Mark newly stale findings
   for revalidation and affected coverage as a gap. Preserve decisions. A return to intake content can still
   invalidate the evidence presented.
2. On exit or a handled stop, if permitted, recheck directory and file identities and remove only this run's
   verified notes and empty directory. Leave unknown contents untouched. Disclose any cleanup residue without
   its path.
3. Write the local Markdown report at the intake destination. Omit scratch paths. Include the following.
   - Open with verified counts by priority. Infer no coverage from a zero count.
   - Give the intake, baseline, fallbacks, cleanup issues and checkout check.
   - For each area list assigned and read paths by batch, exclusions with reasons, group rows with evidence,
     shared checks, comparison status, gaps, stale evidence, dropped and `P3` counts.
   - Give findings with priority, evidence versions, decisions, provenance and required proof, follow-ups,
     totals per disposition and pending count.
   - List each distinct `P3` once in one line with area, `file:line`, observation and smallest fix. State that
     these lines carry no decision and may be stale once the code changes.
   - Derive outcome from decisions alone. Use `stopped at decision round` for no answer to presented findings,
     `partially decided` for some answers and `decided` for all answered or none needed (zero pending).
4. Compare HEAD, `git status --short` and dirty content with intake separately. Report unexpected changes as
   an unmet completion check, even if rechecked evidence remains current. Never restore concurrent edits.
   A partial run can close with gaps. Limit every coverage claim to the reviewed scope.
