---
id: SPEC-decision-context
title: Act on settled decisions without asking again
summary: Give the Host, delegates and reviewers the purpose and the settled decisions that bear on their work before they choose, let them act without asking again, and keep a lasting answer once.
status: completed
created: 2026-12-26
depends_on:
  - SPEC-feature-intent
  - SPEC-purpose-grouped-docs
related_capabilities:
  - CAP-HARN-agent-guidance
  - CAP-DLV-delivery-workflows
  - CAP-DLV-delivery-roles
  - CAP-DLV-proposal-planning
related_usecases:
  - UC-route-development-intent
  - UC-handle-delivery-problems-and-exceptions
  - UC-plan-and-hand-off-a-proposal
  - UC-resolve-stale-activity-branches
workflow: sdd-spec-feature
---
# [SPEC-decision-context] Act on settled decisions without asking again

## 1. Problem Statement & Motivation

**Purpose.** People decide a project's values, feature trade-offs and lasting commitments once, and agents apply them
without asking again, so that people have to decide as little as possible. The Host, delegates and reviewers get what
bears on their work before they choose, because agents that lack that context drift into optimizing something local.
Assumed: the result misses the point if agents find or receive the decisions and still ask again, or finish their part
while the outcome the person wanted gets lost. Assumed: it also misses the point if briefs grow until the decisions that
matter are buried.

Handed off from proposal PROP-decision-context on 2026-12-26. `ADR-decision-context` holds the decision,
`MAT-decision-context-reader-check` the Planning run of the reader check, and `target-docs.md` the rule drafts and texts.

### Background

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

- **US-1**: As the user, I settle a value, an accepted cost or a freedom once, so that no agent of a later task asks me again.
- **US-2**: As a delegate or reviewer, I get the purpose and the decisions that bear on my assignment, so that I serve the
  result and not only my part (`UC-route-development-intent`).
- **US-3**: As the Host of a `session` task, I record a lasting answer without opening a spec Unit, so that it is not lost.

## 3. Non-Goals

1. **Scope Excluded**: a new fixed limit for the Adaptive Host, a dependency graph, a decision register, a universal prompt, a new gate or a new command.
2. **Scope Excluded**: edits of the shared orchestration stance, the `/orchestrate` skill and the docs bundle. Work under
   `/orchestrate` in a project with the `development` bundle still loads the common constitution.
   - **When to Reconsider**: a project uses `/orchestrate` without the `development` bundle and loses decisions.
3. **Scope Excluded**: the comparison of cumulative changes with human decisions (`PROP-decision-review`), Intent records
   for devkit features (`PROP-orchestration-intent`), and any change to delegation policy or rule ownership.
4. **Scope Excluded**: a link to a milestone goal as a requirement. A milestone stays the cross-check that the purpose rules describe.

## 4. Acceptance Criteria & Behavioral Contracts

"The reference" is `.devkit/managed/development/context/settled-decisions.md`.

### [AC-01] Every agent is led to the method
- **Given** a project with the `development` bundle
- **When** an agent of either approach runs `devkit get-context development`
- **Then** the constitution tells whoever chooses an approach, briefs or asks to read the reference if the work leaves a
  choice a person could care about, exempts work without one, and tells a delegate to take **Do not re-ask** as the user's
  decisions, to serve the **Purpose** and to report an assignment that would miss it
- **And** the reference is deployed with the bundle

### [AC-02] The reference holds the whole method
- **Given** the deployed reference
- **When** an agent reads it
- **Then** it covers finding decisions from path to owner to subject, briefing, acting on a brief and keeping an answer
- **And** each `devkit docs` command in it runs with exit code `0` in this repository
- **And** it tells the caller to leave out a decision that cannot change the assignment and to write "none found" with the
  places searched after an empty lookup

### [AC-03] SDD briefs carry purpose and settled decisions
- **Given** an SDD task
- **When** a caller builds a payload from `spec-delegate`
- **Then** the common fields require **Purpose** and **Do not re-ask** for every role that takes this payload, proposal and
  PADR decisions included; `moonshot` keeps its own brief

### [AC-04] Adaptive development keeps its freedom
- **Given** an Adaptive task
- **When** its Host reads the constitution, the reference or `references/delegation.md`
- **Then** each states the steps as recommendations
- **And** the section Limits of `delegation.md` still has exactly four items with unchanged text

### [AC-05] Explicit orchestration is unchanged
- **Given** an explicit `/orchestrate`
- **When** the change is compared with its base
- **Then** the `/orchestrate` skill and the shared orchestration stance have no difference
- **And** the reference says that its lines do not count when a trivial action is weighed against its brief and that a
  longer lookup is handed off

### [AC-06] A session records a lasting answer
- **Given** a `session` task in which the user settles something for later cases, with or without a code change
- **When** the Host adds the ADR and adds or widens the Intent record that cites it, in a commit of its own
- **Then** the task keeps `session` depth, and `devkit rules check --staged` and `--ci` report no violation on the two files
- **And** an answer that supersedes an ADR or changes a current rule still raises the task to `spec`
- **And** `context/sdd.md` and the session workflow state the same exception

### [AC-07] Questions end at the settled decision and answers are kept once
- **Given** a question a run returned
- **When** a settled decision covers it
- **Then** the Host answers it from that decision, and closes a `Direction tradeoff:` question that the decision ranks with
  `choice: null` and `by: host`, naming the decision
- **And** an answer of the user for later cases is recorded once by the run that folds it, and the `answer` envelope names
  the decision record
- **And** rejecting a proposal or closing a Unit keeps the record of such an answer

### [AC-08] No assumed isolation
- **Given** a check that depends on what a role does not know
- **When** a caller follows `spec-delegate` or the reference
- **Then** it asks the role for every other input it received, calls the check blind only if none bears on the result, and
  finds a separate session named as the way to a blind check

### [AC-09] A delegate acts on the final text
- **Given** a reader with the constitution's delegate bullet, the reference and an SDD brief on a subject other than the
  example's
- **When** it works on an assignment with one covered but unnamed case, one part that would remove a protected choice and
  one part that is allowed but misses the purpose
- **Then** it acts on the first without a question, returns the second as a question and reports the third
- **And** the record of the check lists its other inputs and does not call it blind if one bears on the result

### [AC-10] The Living Spec states the contract
- **Given** the delivered texts
- **When** the Living Spec is read
- **Then** the rule drafts of `target-docs.md` stand in their capabilities, `ADR-decision-context` cites them by rule ID and
  each of its clauses is readable on its own, and the use cases, two architecture documents and the glossary agree

## 5. Assumptions

- The two `Assumed:` marks of the purpose stay unconfirmed: the user was told of them and has not answered.
- `UC-handle-delivery-problems-and-exceptions` extension 1c restates the rule on lasting records in a session, so it is
  repaired too although the blueprint does not list it. The same holds for the kept
  record of an answer in `UC-plan-and-hand-off-a-proposal` extension 5a and `UC-resolve-stale-activity-branches` extension 5c.

## 6. Source feedback

- `FB-native-role-context-is-not-fresh`: this work receives its guidance part, a subagent described as fresh that
  received the coordinator's messages. It is resolved when the text below is in place and verified.

## 7. Retirement

Retire the reference when a host or the docs bundle delivers applicable decisions into each brief by itself.
