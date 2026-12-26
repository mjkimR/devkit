# Settled decisions

Apply settled decisions without asking again.

- In SDD the Host or current activity worker may ask Scouts directly with an open question.
  Use no intermediary for lookup. Reconcile evidence before decisions and substantive briefs.
- In adaptive development these steps are recommendations except for “Read project Steering” in `.devkit/managed/development/context/project-steering.md`. One line can be enough.
  Keep the `adaptive-dev` limits in `references/delegation.md`, the user's goal, constraints and decisions, and truthful reports.
- Explicit `/orchestrate` keeps its own rules. Hand off a longer lookup.
  When weighing a trivial action against its brief, leave out the lines that this file adds.

## Find what bears on the work

1. State the purpose and beneficiary from the `**Purpose.**` paragraph or the user's request.
2. At the entry the user invoked, name what each actor gains or loses.
   Use `uv run devkit docs list --file <path>` or `uv run devkit docs list capability --area <area> --format json`.
   Follow shared consumers. For another package add `--namespace <name>` to list and choice queries.
   Use no keyword or embedding search, even on retry.
3. Compare `uv run devkit docs choices --owner <ID>` with `uv run devkit docs choices --subject <key>`.
   For files you can use `uv run devkit docs choices --owner <ID> --mode adaptive --path src/cart.py --path tests/test_cart.py`.
   Repeat per relevant mode. Paths aid discovery. Purposes explain goals. Neither grants authority or adoption.
   Treat results without a mode as leads. Before applying a package refinement, run
   `uv run devkit docs choices --owner <ID> --mode <mode>` for the consuming feature and concrete mode.
   Check the originals. Verify that this feature currently adopts the exact project passage through
   current links in that mode and that the project grants the stated discretion. A planned link cannot
   support a current restriction. Keep the project choice if the refinement fails.
   Each choice holds only in its own scope. Check exceptions at each consumer, including the assigned role.
   Even without choices, check rules and invariants with `uv run devkit docs show <ID>#<slug>`.
4. Trace citations with `uv run devkit docs graph paths <ID>#<slug> --direction in --depth 1`
   and `--direction out`. Repeat as needed. Use `uv run devkit docs graph detail <handle>` with a fresh handle.
5. Before briefing on substantive work check `uv run devkit docs choices --area <area>` and relevant
   `direction/intents/` summaries for undeclared subjects and area-free records even without a pending question.
   Verify Situation and Basis. Explain exclusions. If all effects are covered, skip only step 6. Always check originals and exceptions.
   An owner alone adds only what it adopts. Check each effect before you ask the user.
6. If rules and the ADRs they cite leave a choice open or links are missing, page through
   `uv run devkit docs list decision --format json` in the affected namespace. Check fitting owners `<root>/intent/<key>`.
   As a last resort for gaps or verifying absence, finish the metadata listing across allowed namespaces
   (decision and capability summaries, `uv run devkit docs choices --all-namespaces`).
   Follow `--offset`. Open only relevant sources. Use `--history` as needed.
7. Read the original clause for the actor, entry and effect. Check who decided, protected outcomes, accepted cost,
   exceptions and freedoms. Check Steering against the project grant and package limits.
   Follow `uv run devkit docs refs <ID> --supersedes --direction in` through each replacement. Keep clauses outside
   a partial replacement. Apply explicit decisions in this task within their scope.
   If attribution is unclear, check the work record. If unresolved, follow the accepted ADR in force
   and report the gap. Gate policy alone proves no human decision.
8. Finish relevant pages and check hidden history as needed. Retry stale citations or incomplete
   queries or read the source directly. For an unchecked owner, source, replacement or page or a conflict,
   name the choice and evidence gap or both sources. Preserve the commitment and continue independent work.
   Limit negative findings to verified scope and name the sources checked.

Reuse verified clauses unless scope or sources change.

## Assess an alternative

Before excluding a plausible option by rule in SDD:

1. Use “Find what bears on the work” for this actor and entry, including earlier edits.
   Check project and package Steering, Intent, Invariants and explicit instructions wherever recorded.
   Packages may narrow only what the project delegates.
2. Even a repeated MUST needs an original human decision to establish a human veto.
   Show why actual premises imply a restriction and retest changed premises.
   Apply a person's exclusion only within its scope without asking again.
3. For missing, conflicting or still unattributed evidence, keep current rules and commitments.
   Report through the caller to the Host for verification. Hold only that change.
   Continue independent work and conditional comparison. Apply “Before a Unit edit” steps 4–5.
4. Compare open options with keeping the design on purpose, risk, compatibility and cost of revision
   or exception. Explain the recommendation and required transition. Keep divergence and tradeoff routing.
5. Follow current limits until the authorized change takes effect. A one-off exception covers only
   its task, effect and duration. Keep any required ADR.

## Carry a decision into a Unit

1. Under `## Acceptance Criteria` or `spec.md` §4, keep each decision scenario’s `[AC-NN]` through rewrite.
2. Give entry, actor, trigger, protected outcome, exceptions, accepted cost, open choices, original clause to
   read before editing and observable check. Cite full ID and section or rule, or a stable reference to an
   accessible task instruction.
3. Keep the assessed commitment or evidence gap, current execution limit
   and open means distinct in the scenario and assignment. State any condition for adoption.
4. Verify against originals. Summaries and gate approvals grant no authority.
   For a verified absence name the effect and sources checked.

## Before a Unit edit

1. On SDD start or resume, match entry, actor, choice and combined effect to criteria.
   Include other tasks and unchanged checks in the same file. Skip unrelated typos.
2. Reuse verified discovery while scope, effects and sources hold. For specs or plans use
   available criteria and originals. Otherwise follow `_Requirements:` to
   `spec.md` §4 and `plan.md` §§1 and 6 or assigned readings and checks.
   Before the edit, even on restart, read the original clause. Check replacements by step 7.
3. For uncovered effects, missing checks or inaccessible, superseded or conflicting sources,
   pause that choice. Continue independent work. Report via caller to Host within read scope.
4. Host: get fresh authorization for added scope. Verify gaps and added effects.
   Resolve covered cases without asking again. For missing Intent sources follow current rules,
   preserve commitments and report the gap. Claim only actual reads.
5. Refer only unjustified departures to the responsible person with limits, affected parties, cost and reversal options.
6. After verification repair criterion, plan, task links and assignment before resuming.
7. Run checks after editing. Keep independent review beyond the brief and reconcile the actual diff.

## Brief an agent

For early Scout evidence only, use `spec-delegate`. Otherwise add to goal and boundaries:

- **Purpose**: step 1 in one or two sentences.
- **Do not re-ask**: each relevant decision, accepted cost, the cases it covers, what stays open and
  the source (full ID and section or "the user in this task"). For verified absence say "none found"
  with scope and sources checked. Flag gaps.

Give execution limits and evidence gaps outside **Do not re-ask**.
Leave out what cannot change the assignment. Brief reviewers on decisions at risk without your opinion.
For `moonshot` use the `spec` skill's `references/planning.md` instead.

```text
Goal: Shorten small-fix guidance.
Purpose: Help agents find their options.
Do not re-ask: Adaptive allows direct fixes despite less uniform runs (ADR-<slug> §4).
Explicit /orchestrate with agents and no tighter limit delegates fixes despite extra time and tokens
unless a single trivial action costs less than briefing and needs no handoff or independent check
(ADR-<other-slug> §4). Wording stays open.
```

Without a bundle role file give this file's absolute path and require “Act on a brief”.

Write the brief so it stands alone. Even fresh agents can get copied messages.
For blind checks ask for every other input it received. Call a check blind only if none of it
bears on the result. A separate session avoids copying.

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

Review plans, results and review fixes together. In SDD before either early exit, check rule-based
exclusions even without behavior changes. Repeat “Assess an alternative” against originals independently.
Flag a bare veto, lost protection, missing execution limit or premature adoption. Accept a reasoned
choice to retain the design, reversible change within limits or supported conditional revision.
Judge a declared transition by “Severity” in the `spec` skill's `references/review-loop.md`.

1. For each person or agent by entry and approach, list what it newly requires, forbids,
   allows or stops delivering. If the list is empty, stop here.
2. Find the human decisions behind these effects once per feature beyond your brief by "Find what bears on the work".
   A rule text that settles the matter does not end the lookup. If the decision is missing, check paged decision metadata.
   Verified absence leaves an ordinary choice and no finding. If no effect has one, stop here.
3. Read the last decision in force at its source, including explicit changes in this task.
   The previous version, current rule text and what only a gate policy accepted are not the decision.
   Check unclear attribution by step 7 above.
4. Compare the state after the whole change, unchanged lines included. Report lost outcomes or freedoms
   as contract conflicts, also if the change serves its purpose. Name the decision, loss, edits and remedy.

The author restores what the change would lose inside the agreed scope, without a question.
Drift that landed earlier outside that scope becomes a follow-up record, also without a question.
Ask the user only if the decision cannot be kept, should itself change, or it stays open which decision holds.
Give effect, cost and recommendation.

Example: requiring a delegate name after adding a field takes away protected direct work.
Make the field optional and correct the rule.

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
