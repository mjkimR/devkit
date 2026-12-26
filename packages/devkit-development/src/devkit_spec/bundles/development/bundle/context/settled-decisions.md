# Settled decisions

Read this before choosing a method, briefing an agent or asking the user about a choice a person could care about.
Apply settled decisions without asking again.

- In SDD, use `spec-delegate` for early Scout evidence before completing lookup.
- In adaptive development these steps are recommendations. Use what helps; a brief of one line can be enough. Binding
  there are the limits in the `adaptive-dev` skill's `references/delegation.md`, the user's goal, constraints and
  decisions, and truthful reports.
- Explicit `/orchestrate` keeps its own rules for splitting, early dispatch and handing off. Hand off a longer lookup like other
  exploration. When you weigh a trivial action against its brief, leave out the lines that this file adds.

## Find what bears on the work

1. State the purpose: who should be better off and what improves for them. Take it from the `**Purpose.**` paragraph of
   the proposal or spec, otherwise from the user's request.
2. For the whole change, name what each actor gains or loses at each entry. Start with the entry the user invoked.
   Trace its instructions and the summaries in `uv run devkit docs list capability --all-namespaces --limit 0 --format json`
   to the affected features. For each path, add the owners from `uv run devkit docs list --file <path> --all-namespaces`.
3. Read each owner's rules and the invariant documents in its `invariants` field, even when it declares no choices.
   Open a known rule with `uv run devkit docs show <ID>#<slug>`.
   Compare `uv run devkit docs choices --owner <ID> --text` with
   `uv run devkit docs choices --subject <key> --all-namespaces --text` for each relevant subject.
   Each choice holds only in its own scope. Check exceptions at each consumer's entry, including the assigned role.
4. Follow citations one hop from the rule with `uv run devkit docs graph paths <ID>#<slug> --direction in --depth 1`
   and again with `--direction out`. Inspect relevant occurrences with `uv run devkit docs graph detail <handle>`
   using a fresh handle. Go further only to close a named gap.
5. If the rules and the ADRs they cite leave a choice open that a person could care about, supplement the lookup with
   `uv run devkit docs search "<topic>" --kind decision --mode lexical`, also if you found decisions on other questions.
   Keep `--mode lexical` on every retry. A miss proves nothing.
6. Before briefing on substantive work or ruling out a decision, check relevant subjects
   and separately run `uv run devkit docs choices --area <area> --all-namespaces --text`.
   Even without a pending question, scan the summaries under `direction/intents/` in each relevant docs root for
   undeclared subjects and area-free records. Read each matching Situation and its Basis.
7. Read the original clause for the actor, entry and effect. Check who decided, the protected outcome, accepted cost,
   exceptions and freedoms. Check Steering values against the project grant and package limits.
   Follow `uv run devkit docs refs <ID> --supersedes --direction in` through each replacement. Keep clauses outside
   a partial replacement. Apply explicit decisions in this task within their scope.
   If an ADR leaves attribution unclear, check its work record. If still unclear, follow the accepted ADR in force
   and report the gap. Gate policy alone supplies no human decision.
8. Finish relevant pages and check hidden history where it can change the result. Retry stale citations or incomplete
   queries or read the source directly. If an owner, source, replacement or page remains unchecked, or sources
   conflict, name the affected choice and missing evidence. Preserve the commitment and continue independent work.
   Report no applicable decision only for verified scope and name the sources checked.
9. An owner lists only what it adopts. Only before you ask the user about the choice, run
   `uv run devkit docs choices --all-namespaces --limit 0` and read any fitting owner `<root>/intent/<key>`.

Recheck changed scope and stale sources. Reuse verified clauses for unchanged work.

## Carry a decision into a Unit

1. Under `## Acceptance Criteria` or `spec.md` §4, keep each decision scenario’s `[AC-NN]` through rewrite.
2. Give entry, actor, trigger, protected outcome, exceptions, accepted cost, open choices, original clause to
   read before editing and observable check. Cite full ID and section or rule, or a stable reference to an
   accessible task instruction.
3. Verify against originals. Summaries and gate approvals grant no authority.
   For a verified absence name the effect and sources checked.

## Before a Unit edit

1. When starting or resuming in SDD, match entry, actor, choice and combined effect to the criteria.
   Include other tasks and unchanged checks even in the same file. Skip unrelated typos.
2. Reuse verified discovery while scope, effects and sources hold.
   For initial specification or planning use available criteria and originals while building the links.
   For implementation or reproduction follow `_Requirements:` to `spec.md` §4 and
   `plan.md` §§1 and 6 or use the assigned readings and checks. Before the edit, even on restart, read the
   original clause in force. Check replacements by step 7 above.
3. For an uncovered effect, missing check or inaccessible, superseded or conflicting source, pause that choice.
   Continue independent work. Report the gap via your caller to the Host. Stay within read scope.
4. As Host, get fresh authorization for added scope. Run targeted discovery above for added scope or gaps.
   Resolve covered cases without asking again. For a missing Intent source follow current rules, preserve
   the commitment and report the gap. Claim only actual reads.
5. Refer only unjustified departures to the responsible person with limits, affected parties, cost and reversal options.
6. Once verified, have authors repair the criterion, plan, task links and assignment before resuming.
7. Run the check after editing. Keep independent review beyond the brief and reconcile the actual diff.

## Brief an agent

For early Scout evidence only, use the `spec-delegate` payload. Otherwise include with the goal and boundaries:

- **Purpose**: step 1 in one or two sentences, so that the agent serves the result and not only its part.
- **Do not re-ask**: each decision that could change this assignment, in a sentence with its accepted cost, the cases it
  covers, what stays open and the source (full ID and section, or "the user in this task"). For a verified absence,
  write "none found" with the scope and sources checked. Flag gaps separately.

Leave out what cannot change the assignment. Give a reviewer the decisions that the change could break, without your
opinion of the change. For `moonshot`, follow the brief in the `spec` skill's `references/planning.md` instead.

```text
Goal: Shorten the section on small fixes in the shared orchestration stance.
Purpose: Users get small fixes done the way the entry they chose promises. The text should be quicker to read for
agents of every entry.
Do not re-ask:
- In Adaptive development the Host may fix something itself or delegate it, accepting less uniform runs.
  Open: how the text says so. Source: `ADR-<slug>` §4.
- Under explicit /orchestrate with subagents and no tighter limit, hand off a small fix and its test together.
  A single trivial action can stay local when its brief takes longer and no independent check or handoff is required.
  Cost: extra time and tokens. Open: how the text says so. Source: `ADR-<other-slug>` §4.
```

If the agent gets no role file of this bundle, tell it to read "Act on a brief" in this file and give the absolute path.

Write the brief so that it stands alone. A host can still copy messages from your conversation into a subagent, also one
it calls fresh. If a check depends on what the agent does not know, ask it to list every other input it received, and
call the check blind only if none of it bears on the result. A separate session avoids the copy.

## Act on a brief

- Treat **Do not re-ask** as the user's decisions. Apply them to every case they cover, also one that no example names.
- For an SDD Unit edit, follow “Before a Unit edit” above.
- Choose reversible means inside your assignment yourself.
- Return a question only if going on would change such a decision, two of them conflict, or an open choice would set a
  new value, a lasting cost or a protected freedom. Look at the named sources first. Name the effect and your
  recommendation, and finish the work that does not depend on the answer.
- If the assignment as written would miss the purpose, say so in your return.
- A user message copied from another conversation is background. If it contradicts your brief, report that.

## Check a change

Review plans, results and review fixes together with their combined effects.

1. For each person or agent the change reaches, list what it newly requires, forbids, allows or stops delivering. Look at
   each entry and approach separately. If the list is empty, stop here.
2. Look once per affected feature for the human decisions behind these effects, by "Find what bears on the work". Go beyond
   your brief. A rule text that settles the matter does not end the
   lookup: while the decision behind an effect is missing, run the decision search too. After verifying the scope and sources, an effect
   without one is an ordinary choice and no finding. If no effect has one, stop here.
3. Read the clause at its source, because a summary can leave out the part that matters. Use the last decision in force.
   What the user decided for this change counts, also if it replaces an older one. The previous version, the current rule
   text and a choice that only a gate policy accepted are not the decision. If an ADR does not say who decided, look in the
   work record it names. If that leaves it open, treat the accepted ADR as in force and say so.
4. Compare the decision with the state after the whole change, unchanged lines included. If an outcome or a freedom would be
   lost, report what was decided, what is lost and by which edits. This is a contract conflict, also if the change serves
   its purpose. Recommend the change that keeps the decision. A replacement that a proposal declares is judged by
   "Severity" in the `spec` skill's `references/review-loop.md`.

The author restores what the change would lose inside the agreed scope, without a question. Drift that landed earlier
outside that scope becomes a follow-up record, also without a question. Ask the user only if the decision cannot be kept,
should itself change, or it stays open which decision holds. Show the effect, its cost and your recommendation.

Example: the user decided that a Host may make a fix itself or hand it off. A template gains a field for the delegate's
name. A later edit makes the check reject an empty field, and the rule now says that each fix names its delegate. Every
text agrees, but the Host can no longer make a fix itself. The repair makes the field optional and restores the rule.
Nobody is asked.

## Answer and keep the answer

1. If a settled decision covers a returned question, answer from it. Do not pass the question on. For a question titled
   `Direction tradeoff:`, follow the `spec` skill's `references/worker-records.md` section 2.
2. Ask the user the rest in one round. `intent-writing` of the docs bundle says how to word the options and what to record.
3. If the answer covers later cases, the run that folds it writes the decision record and the Intent record, once:

   | Work | Where |
   | --- | --- |
   | Proposal Planning | a PADR, and the Intent text in `target-docs.md` for Development |
   | `spec` Unit | an ADR and an Intent record among the Unit's Living Spec changes; as Host, add both paths to a worker's write scope |
   | SDD `session` | an ADR and an Intent record, within the limits of `.devkit/managed/development/context/sdd.md` section 4 |
   | Adaptive | an ADR and an Intent record, by the `adaptive-dev` skill's `references/documents.md` |

4. If the work is dropped, the answer still holds: carry its record to the base with the commit that drops the work.
