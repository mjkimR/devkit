---
id: PROP-decision-context-target
title: Target Living Spec Structure for PROP-decision-context
status: draft
proposal: PROP-decision-context
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
  - file: docs/system/architecture/ARCH-04-delivery-strategy.md
  - file: docs/system/architecture/ARCH-04-2-delivery-policy.md
  - file: docs/reference/background/glossary.md
---

# [Blueprint] PROP-decision-context: Target Living Spec Structure

`PADR-decision-context` becomes the ADR.

## 1. Capability rule drafts

### `CAP-HARN-agent-guidance`

Append to its principles. Rules 1 to 6 bind SDD work, whose role contracts already require a brief. Rule 7 states their
force in adaptive development, and rule 8 their limit under explicit `/orchestrate`.

1. **Decisions before choices**: WHILE the task is SDD, WHEN the work leaves a choice that a person could care about, the
   Host MUST establish the purpose of the work and the settled decisions of the features it affects before it briefs a
   worker or support role, and SHOULD do so before it chooses an approach or asks the user about a trade-off.
2. **Purpose and decisions in a brief**: WHILE the task is SDD, WHEN briefing a worker or support role other than
   `moonshot`, the caller MUST give the purpose of the work and, under **Do not re-ask**, each settled decision that could
   change the assignment with the cases it covers, what stays open and its source, and MUST leave out decisions that
   cannot change it.
3. **Acting on a brief**: WHILE working on such a brief in SDD, a delegate MUST apply those decisions as the user's in
   every case they cover without asking again, choose reversible means itself and report when the assignment as written
   would miss the purpose.
4. **Questions from a delegate**: WHILE the task is SDD, a delegate MUST return a question about such a decision only if
   going on would change it, two decisions conflict, or an open choice would set a new value, a lasting cost or a
   protected freedom, and MUST finish the work that does not depend on the answer.
5. **Answers from settled decisions**: WHILE the task is SDD, WHEN a returned question falls within a settled decision, the
   Host MUST answer it from that decision instead of passing it to the user. A `Direction tradeoff:` question is closed as
   `CAP-DLV-proposal-planning` the **Direction tradeoff question and its closure** draft says.
6. **No assumed isolation**: WHILE the task is SDD, the caller MUST write a brief that stands without the caller's
   conversation, and WHERE a check depends on what a role does not know, MUST ask it for every other input it received.
   In either approach a report MUST NOT call a check blind if such an input bears on the result.
7. **Recommended in adaptive development**: WHILE the task is Adaptive, the Host and its delegates SHOULD work by rules 1
   to 6 where that helps, and MAY choose another way without giving a reason
   (`CAP-DLV-adaptive-development#host-discretion`). What binds there stays as it is: the user's goal, constraints and
   decisions, passed on when delegating (`CAP-DLV-adaptive-development#role-boundaries`), the authority to change a
   commitment (`CAP-DOCS-documentation-ownership#protected-changes`) and truthful reports
   (`CAP-DLV-adaptive-development#truthful-verification`). A lasting answer is kept as
   `CAP-DOCS-documentation-ownership#kept-answer` already requires.
8. **Explicit orchestration unchanged**: WHERE the user invoked `/orchestrate`, the guidance on settled decisions MUST leave
   its rules for splitting, early dispatch and handoff as they are. The lines this guidance adds to a brief do not count
   when the coordinator weighs a trivial action against its brief, and a longer lookup is exploration to hand off
   (`CAP-DIST-essential-bundle#active-delegation`, `CAP-DIST-essential-bundle#early-dispatch`).

### `CAP-DLV-delivery-workflows`

1. **What a session may write**: Replaces **A session has no unit and no artifacts**. The text of the current rule stays,
   with one permission after the Doc-first permission: "WHEN the user gives an answer for later cases during a session,
   the session MAY also add, in a commit of its own, an ADR that states it and an Intent record that cites the ADR, or
   widen one, beside production code or not." The last sentence becomes: "Removing a `[planned]` marker, an answer that
   supersedes an ADR or changes a current rule, any other lasting design record, a contract change and any other Living
   Spec change raise the depth to `spec`." The rule keeps its bold name, so that its ID survives.
2. **One recorder for a lasting answer**: WHEN the user answers a question that a run of a proposal or spec Unit
   recorded, and answers it for later cases, the run that folds the answer MUST write its decision record and Intent
   record, and the `answer` envelope MUST name the decision record. No other actor records it again. In Planning the records are a PADR and a draft in `target-docs.md`.

### `CAP-DLV-delivery-roles`

1. **Settled decisions in every leaf brief**: Replaces **Settled decisions in leaf briefs**. The list of the leaf's own
   fields stays. "settled proposal or PADR decisions in a **Do not re-ask** block" becomes "the purpose and the settled
   decisions, those of the proposal and its PADRs included, by `CAP-HARN-agent-guidance` the **Purpose and decisions in a
   brief** draft". The rule keeps its bold name.

### `CAP-DLV-proposal-planning`

1. **Direction tradeoff question and its closure**: Replaces **Direction tradeoff question**. The text stays, with a second
   exception to `by: user`: IF a settled decision that the runner missed ranks the options, THEN the Host MUST close the
   question with `choice: null` and `by: host`, naming that decision, and the runner records the choice under
   `CAP-DLV-proposal-planning#ranked-tradeoff-decision`. The rule keeps its bold name.

## 2. Texts of the `development` bundle

### `context/settled-decisions.md` (new)

````markdown
# Settled decisions

People settle a value, a lasting cost or a freedom once. Everyone who works on the task acts on it without asking again.
Read this before you choose an approach, brief an agent or ask the user, if the work leaves a choice that a person could
care about.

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
   touches, run `uv run devkit docs choices --subject <key> --all-namespaces --text` too: features that share a file can have different
   choices for it, and each choice holds only in its own scope.
4. Many decisions are not declared there. Read the owner's rules on the choice and the ADRs they cite. If you find none,
   run `uv run devkit docs search "<topic>" --kind decision`.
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
  says so. Source: ADR-adaptive-host-discretion.
- Under explicit /orchestrate the coordinator hands off even a small fix together with its test and accepts the extra
  time and tokens. Open: how the text says so. Source: ADR-active-orchestrate-delegation.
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

## Answer and keep the answer

1. If a settled decision covers a returned question, answer from it. Do not pass the question on. For a question titled
   `Direction tradeoff:`, follow the `spec` skill's `references/worker-records.md` section 2.
2. Ask the user the rest in one round. `intent-writing` of the docs bundle says how to word the options and what to record.
3. If the answer covers later cases, the run that folds it writes the decision record and the Intent record, once:

   | Work | Where |
   | --- | --- |
   | Proposal Planning | a PADR, and the Intent text in `target-docs.md` for Development |
   | `spec` Unit | an ADR and an Intent record among the Unit's Living Spec changes; as Host, add both paths to a worker's write scope |
   | SDD `session` | an ADR and an Intent record, within the limits of `sdd.md` section 4 |
   | Adaptive | an ADR and an Intent record, by the `adaptive-dev` skill's `references/documents.md` |

4. If the work is dropped, the answer still holds: carry its record to the base with the commit that drops the work.
````

### Edits

| File | Change |
| --- | --- |
| `AGENTS.md` | Add the two bullets below |
| `context/sdd.md` section 4 | Replace the sentence on a needed Living Spec change by the text below |
| `workflows/sdd-session-feature.md` | The same exception in its completion conditions |
| `skills/spec-delegate/references/payload.md` | Add the common field `settled_decisions`: "**Purpose** and **Do not re-ask** by `.devkit/managed/development/context/settled-decisions.md`, for every role". Add "settled proposal and PADR decisions included" to the field, and shorten the sentence in the `implementer` row to a mention of the **Do not re-ask** block, which `test_wave_dispatch_guidance.py` expects there |
| `skills/spec-delegate/SKILL.md` step 1 | Add: "A fresh context can still hold copied messages; follow \"Brief an agent\" in `.devkit/managed/development/context/settled-decisions.md` when the check must be blind" |
| `skills/spec/references/worker-records.md` section 2 | Extend the first Host bullet with "or a settled decision covers the question", and add one bullet that a lasting answer is recorded by the folding run and named in the `answer` envelope, with a link to the reference. Add the closure of a `Direction tradeoff:` question that a settled decision ranks to its bullet |
| `skills/spec/references/proposal-rejection.md` step 1.2 | Also keep a PADR whose decision the user gave for later cases, as an ADR |
| `skills/spec/references/depth-and-close.md` Close | The same, in one clause |
| `skills/adaptive-dev/references/delegation.md` Brief | Add after the list, which stays as it is: "Recommended when a decision could change the assignment: give the purpose and the settled decisions as `.devkit/managed/development/context/settled-decisions.md` shows. This is no further limit." The section Limits stays unchanged |

`worker-records.md` has 552 bytes left below its limit of 12288; shorten in place if the edit needs more. `planning.md`
has 51 and stays unchanged.

Bullets in `AGENTS.md`:

> - If the work leaves a choice that a person could care about, read
>   `.devkit/managed/development/context/settled-decisions.md` before you choose an approach, brief an agent or ask the
>   user. Work without such a choice, like fixing a typo, needs no read. In adaptive development its steps are
>   recommendations.
> - As a delegate, take the decisions under **Do not re-ask** in your brief as the user's and serve its **Purpose**. Say
>   in your return if the assignment as written would miss it. Before you return a question, read "Act on a brief" there.

Sentence in `sdd.md` and, with the same content, in the session workflow (the Doc-first text between the marks stays):

> A needed Living Spec change raises it to `spec`, except two cases. Doc-first lane: [current text]. Lasting answer: when
> the user settles something for later cases, a `session` task MAY, in a commit of its own, add the ADR and add or widen
> the Intent record that cites it; one that supersedes an ADR or changes a current rule raises it. Removing a `[planned]`
> marker or any other Living Spec change raises it.

## 3. Other documents

- `UC-route-development-intent`: extension `*a` and Scenario 14 name the exception of a recorded answer.
- `ARCH-04-delivery-strategy` section 2.2: `session` needs no contract change and no Living Spec change beyond the
  exceptions of `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts`.
- `ARCH-04-2-delivery-policy` principle 4: its heading becomes "`session` depth creates no Unit records". The rule on
  envelopes and reconcile files stays.
- `glossary`: add **Settled decision**: a value, accepted cost, freedom or commitment that the responsible person decided
  and that still holds, wherever it is recorded. Excludes an agent's inference and a choice that only a gate policy accepted.
- `FB-native-role-context-is-not-fresh`: `status: resolved` with a Disposition at reconcile.
- `CAP-HARN-agent-guidance` section 4.1 names the new reference beside both approach documents.

## 4. Verification

- A bundle test in `packages/devkit-development/tests/integration/bundles/` checks that the reference ships, that the
  texts of the table name it and that `sdd.md` and the session workflow state the same exception.
- The same test checks that the common constitution, the reference and the Adaptive `delegation.md` state the steps as
  recommendations for adaptive development, that the bullet holds the exemption for work without such a choice and that
  the section Limits of `delegation.md` still has four items. The existing tests of the Adaptive kernel and
  `test_orchestrate_skill.py` pass unchanged.
- One reader check on the final text, as section 4 of the proposal describes.

## 5. Formal Responsibility Impact

| Responsibility | Result | Evidence |
| --- | --- | --- |
| Domain | Unaffected: no entity or lifecycle changes. `DOMAIN-feedback-lifecycle` covers the resolution of the feedback as it stands. | Search for "session" and "brief" in `docs/system/domain/` |
| Design | Unaffected: no command, format or component changes. | The bundle deploys the directory `context` as one asset |
| Operations | Unaffected: no running service or recovery step changes. | The change is guidance text |
| Architecture | Two lines on `session` depth, listed in section 3. The delegation chain and the actor tables stay. | Search for "session", "delegat", "brief" and "fresh context" in `docs/system/architecture/` |
