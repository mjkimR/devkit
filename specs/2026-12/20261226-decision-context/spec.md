---
id: SPEC-decision-context
title: Act on settled decisions without asking again
summary: Give the Host, delegates and reviewers the purpose and the settled decisions that bear on their work before they choose, let them act without asking again, and keep a lasting answer once.
status: planned
created: 2026-12-26
depends_on:
  - SPEC-feature-intent
  - SPEC-purpose-grouped-docs
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-decision-context] Act on settled decisions without asking again

## 1. Problem Statement & Motivation

Handed off from proposal PROP-decision-context on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-decision-context`
- Target Docs Blueprint: `PROP-decision-context-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** People decide a project's values, feature trade-offs and lasting commitments once, and agents apply them
without asking again, so that people have to decide as little as possible. The Host, delegates and reviewers get what
bears on their work before they choose, because agents that lack that context drift into optimizing something local.
Assumed: the result misses the point if agents find or receive the decisions and still ask again, or finish their part
while the outcome the person wanted gets lost. Assumed: it also misses the point if briefs grow until the decisions that
matter are buried.

### 1. Background & Hypothesis

A person decided that explicit `/orchestrate` hands off even a small fix and accepted the extra time and tokens. A Host
now delegates an edit of the shared guidance. Three things can go wrong, and current guidance prevents none of them.

- **The delegate never learns of the decision.** `payload.md` of `spec-delegate` asks for settled decisions only for an
  `implementer`, and only those of the proposal and its PADRs. The Adaptive brief names "governing documents and user
  constraints" without the purpose of the work. A delegate that shortens the guidance can remove the choice and pass every check.
- **The delegate learns of it and asks anyway.** The rules to act on a settled trade-off
  (`CAP-DOCS-documentation-ownership#settled-trade-off`, `CAP-DOCS-documentation-ownership#reasons-to-ask`) reach only
  an agent that loads the docs context and reads `intent-writing`. A leaf loads neither.
- **The answer gets lost or costs too much to keep.** A question of a worker passes through its `worker` envelope and
  the Host. The answer stays in an `answer` envelope of that Unit, where no later task looks. In a `session` task the
  answer needs a decision record, which raises the task to a spec Unit with three documents and a reconcile.

The lookup alone is not enough either. At this head `devkit docs choices` knows four declared choices in the areas
`delivery` and `distribution` and none in `documents`; devkit has no Intent record yet. Most decisions stand in ADRs and
in the rules that cite them.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Act on settled decisions without asking again so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: a new fixed limit for the Adaptive Host, a dependency graph, a decision register, a universal prompt, a new gate or a new command.
2. **Scope Excluded**: edits of the shared orchestration stance, the `/orchestrate` skill and the docs bundle. Work under
   `/orchestrate` in a project with the `development` bundle still loads the common constitution.
   - **When to Reconsider**: a project uses `/orchestrate` without the `development` bundle and loses decisions.
3. **Scope Excluded**: the comparison of cumulative changes with human decisions (`PROP-decision-review`), Intent records
   for devkit features (`PROP-orchestration-intent`), and any change to delegation policy or rule ownership.
4. **Scope Excluded**: a link to a milestone goal as a requirement. A milestone stays the cross-check that the purpose rules describe.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### Source feedback

- `FB-native-role-context-is-not-fresh`: this work receives its guidance part, a subagent described as fresh that
  received the coordinator's messages. It is resolved when the text below is in place and verified.

### 2. Technical Spike Questions

All are answered; section 3 holds the answers.

- **Q1**: Which text reaches delegates of both approaches without a new read? The common constitution that
  `devkit get-context development` returns: every spec and Adaptive role file runs that command. A subagent without a role
  file does not load it, so its brief names the section to read.
- **Q2**: Can a shared file lead to every feature it serves? `devkit docs list --file` on the shared orchestration stance
  names only `CAP-DIST-essential-bundle`. The choices of that owner name the subject `delegation`, and
  `devkit docs choices --subject delegation` returns the Adaptive and the explicit choice. So the lookup goes from path
  to owner to subject.
- **Q3**: What does spec depth protect when a session records an answer? Section 3.4.

### 3. Proposed Design & Impact

`ADR-decision-context` holds the decision and the options. `target-docs.md` holds the rule drafts and texts.

#### 3.1 One owner for the method

A new reference `context/settled-decisions.md` in the `development` bundle serves SDD and Adaptive work, like
`context/shared-code.md`. It covers four moments: find what bears on the work, brief an agent, act on a brief, keep an
answer. Two bullets in the common constitution lead to it: one for whoever chooses an approach, briefs or asks, one for a delegate.
Work without a choice that a person could care about, like fixing a typo, needs no read. Other texts link to the reference.

In SDD the brief form binds, because the role contracts already require a brief. In adaptive development all steps are
recommendations. `ADR-adaptive-host-discretion` admits a new fixed limit only if breaking it surely wastes or loses work,
and a missed decision is only a possible loss. A Host may brief in one line or start without a lookup. The user's goal,
constraints and decisions and truthful reports bind there as they do today.

Explicit `/orchestrate` keeps its rules. A lookup must not delay its early dispatch, so a longer one is handed off. The skill exempts
a trivial action whose brief would take longer than the action. The added lines do not count there, so that the exemption stays as
narrow as it is.

#### 3.2 What a brief carries and what a delegate does with it

Beside its goal and boundaries an SDD brief carries two things. In adaptive development they are recommended.

- **Purpose**: who should be better off and what improves for them.
- **Do not re-ask**: each settled decision that could change this assignment, with the cases it covers, what stays open
  and its source. A decision that cannot change the assignment stays out.

The delegate acts on them as the user's own decisions, also in a case no example names. It chooses reversible means
itself. It returns a question only if going on would change a settled decision, two of them conflict, or an open choice
would set a new value, a lasting cost or a protected freedom. It finishes the independent part first. If the assignment
as written would miss the purpose, it says so. That sentence addresses the local optimization the user observed.

Reviewers get the same two things as the contract, without the Host's opinion of the change. `moonshot` keeps its own
brief.

#### 3.3 Questions and lasting answers

The Host answers a returned question itself when a settled decision covers it. It asks the user the rest in one round,
with the cases that each option covers. If the answer covers later cases, the run that folds it writes the decision
record and the Intent record once. The `answer` envelope names that record.

Only the user answers a `Direction tradeoff:` question. If a settled decision already ranks its options, the question did
not meet its own condition. The Host then closes it with that decision instead of asking the user again.

#### 3.4 A session may record an answer

| What spec depth gives | Needed for an answer the user just gave? |
| --- | --- |
| A written agreement before work | No. The answer is the agreement. |
| Independent reconcile of contract and code | No, while no current rule changes. |
| Review of the text | Kept: the session review and `devkit rules check` cover it. |
| Correction by the person | Kept: the final report quotes the priority, and `dev-integration` still applies. |

A `session` task may therefore add the ADR and add or widen the Intent record that cites it, in a commit of its own and
also beside a code change. An answer that supersedes an ADR or changes a current rule still raises the task to `spec`,
because then contract and code can disagree. No gate is added.

#### 3.5 Isolation

Guidance says two things, binding in SDD and recommended in adaptive development. A brief must stand alone, and a host may still copy messages of the coordinator into a native
subagent. A check that must be blind asks the role for every other input it received and does not count as blind if there was
one. A separate session is the way to a blind check. Changing what a host copies is outside devkit.

#### 3.6 Planning decisions

1. The delegate rule stands in the common constitution and not in each role file, because every role file already loads it.
2. The existing name **Do not re-ask** is kept and widened from leaves to every delegate, so no second block appears.
3. An empty lookup is reported in the brief as "none found" with the places searched, so a delegate can tell it from an omission.
4. No CLI change. The lookup commands exist, and what bears on an assignment is a judgment.
5. A question keeps its present channel: the `worker` envelope for a worker, the role's own return
   for every other delegate.

#### 3.7 What siblings can rely on

- `PROP-orchestration-intent` writes records in the form of `intent-writing`. A record becomes part of a brief through the
  lookup by owner or subject. This proposal needs none of its records.
- `PROP-decision-review` can rely on reviewers receiving the purpose and the settled decisions with their sources. How
  a reviewer compares cumulative changes with them is its scope.
- `PROP-invariant-documents` can move rules to other owners. The method goes from path to owner and names no document
  kind beyond ADR and Intent record.

### 4. Lifecycle & Retirement Criteria

Development runs one small check on the final text (`MAT-decision-context-reader-check` holds the Planning run): a
reader with a brief on a subject other than the example's acts on a covered case without a question and returns one when the assignment would remove a protected
choice. It starts from the common constitution and a brief alone, and one part of its assignment is allowed but misses the
purpose, which the reader should report. An SDD brief is used, where the form binds. A failure leads to better wording and never to dropping the method. The reader may have received messages of the
coordinator, so the result does not count as blind.

Retire the reference when a host or the docs bundle delivers applicable decisions into each brief by itself.

