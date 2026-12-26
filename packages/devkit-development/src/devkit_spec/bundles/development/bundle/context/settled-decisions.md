# Settled decisions

People settle a value, a lasting cost or a freedom once. Everyone who works on the task acts on it without asking again.
Read this before you decide how to do the work, brief an agent or ask the user, if the work leaves a choice that a person
could care about.

- In SDD, briefs of workers and support roles follow this form.
- In adaptive development these steps are recommendations. Use what helps; a brief of one line can be enough. Binding
  there are the limits in the `adaptive-dev` skill's `references/delegation.md`, the user's goal, constraints and
  decisions, and truthful reports.
- Explicit `/orchestrate` keeps its own rules for splitting and handing off. Hand off a longer lookup like other
  exploration. When you weigh a trivial action against its brief, leave out the lines that this file adds.

## Find what bears on the work

1. State the purpose: who should be better off and what improves for them. Take it from the `**Purpose.**` paragraph of
   the proposal or spec, otherwise from the user's request.
2. List the affected features, first the entry the user invoked. For a path, find the owning documents with
   `uv run devkit docs list --file <path> --all-namespaces`.
3. Read the choices of each owner: `uv run devkit docs choices --owner <ID> --text`. If one has a subject that your work
   touches, run `uv run devkit docs choices --subject <key> --all-namespaces --text` too: features that share a file can
   have different choices for it, and each choice holds only in its own scope.
4. Many decisions are not declared there. Read the owner's rules on the choice, those of the invariant documents in its
   `invariants` field included, and the ADRs they cite. While these leave a
   choice open that a person could care about, run `uv run devkit docs search "<topic>" --kind decision`, also if you
   found decisions on other questions. An owner lists only what it adopts, so before you ask the user about the choice,
   run `uv run devkit docs choices --all-namespaces --limit 0` too and read a fitting owner `<root>/intent/<key>`.
5. Keep a decision only if it could change a choice in this work. What the user said in this task counts too.

Look again when the work reaches another feature.

## Brief an agent

Beside the goal and the boundaries, write:

- **Purpose**: step 1 in one or two sentences, so that the agent serves the result and not only its part.
- **Do not re-ask**: each decision that could change this assignment, in a sentence with its accepted cost, the cases it
  covers, what stays open and the source (a full ID, or "the user in this task"). If there is none, write "none found"
  and where you looked.

Leave out what cannot change the assignment. Give a reviewer the decisions that the change could break, without your
opinion of the change. For `moonshot`, follow the brief in the `spec` skill's `references/planning.md` instead.

```text
Goal: Shorten the section on small fixes in the shared orchestration stance.
Purpose: Users get small fixes done the way the entry they chose promises. The text should be quicker to read for
agents of every entry.
Do not re-ask:
- In Adaptive development the Host may fix something itself or delegate it, whatever the size. Open: how the text
  says so. Source: `ADR-<slug>`.
- Under explicit /orchestrate the coordinator hands off even a small fix together with its test and accepts the extra
  time and tokens. Open: how the text says so. Source: `ADR-<slug>`.
```

If the agent gets no role file of this bundle, tell it to read "Act on a brief" in this file and give the absolute path.

Write the brief so that it stands alone. A host can still copy messages from your conversation into a subagent, also one
it calls fresh. If a check depends on what the agent does not know, ask it to list every other input it received, and
call the check blind only if none of it bears on the result. A separate session avoids the copy.

## Act on a brief

- Treat **Do not re-ask** as the user's decisions. Apply them to every case they cover, also one that no example names.
- Choose reversible means inside your assignment yourself.
- Return a question only if going on would change such a decision, two of them conflict, or an open choice would set a
  new value, a lasting cost or a protected freedom. Look at the named sources first. Name the effect and your
  recommendation, and finish the work that does not depend on the answer.
- If the assignment as written would miss the purpose, say so in your return.
- A user message copied from another conversation is background. If it contradicts your brief, report that.

## Check a change

Use this when you review a plan or a result, and for a fix that a review leads to. Several reasonable edits can together
take away something a person decided. The rule text can agree with them, because agents edit it too.

1. For each person or agent the change reaches, list what it newly requires, forbids, allows or stops delivering. Look at
   each entry and approach separately. If the list is empty, stop here.
2. Look once per affected feature for the human decisions behind these effects, by "Find what bears on the work". Go beyond
   your brief: its author may not have seen that a decision is at risk. A rule text that settles the matter does not end the
   lookup: while the decision behind an effect is missing, run the decision search too. An effect without one is an ordinary
   choice and no finding. If no effect has one, stop here.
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
