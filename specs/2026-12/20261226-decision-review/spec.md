---
id: SPEC-decision-review
title: Compare a change with the human decision behind it
summary: Reviews of a plan or a result compare its whole effect with the last human decision, so that agents repair gradual drift themselves and ask a person only when a decision cannot be kept or should change.
status: planned
created: 2026-12-26
depends_on:
  - SPEC-decision-context
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-decision-review] Compare a change with the human decision behind it

## 1. Problem Statement & Motivation

Handed off from proposal PROP-decision-review on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-decision-review`
- Target Docs Blueprint: `PROP-decision-review-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** People decide values, trade-offs and lasting commitments once, and agents apply them without asking again,
so that people have to decide as little as possible. Several reasonable-looking agent edits must not together take away
an outcome or a freedom that a person decided. Agents fix such drift themselves inside the agreed scope. A person hears
about it only when keeping the decision is impossible or the decision itself should change. Assumed: the result misses
the point if reviewers find drift but turn each finding into a question, or if every ordinary change has to prove that
it breaks no decision.

### 1. Background & Hypothesis

An agent recommends that the Adaptive Host delegates small fixes. Another adds a field for the delegate's name. A third
rejects records without it and adapts the rule text. Each edit is reasonable, and the last one agrees with the rule as
it now stands. Yet the Host can no longer make a fix itself, which a person had decided (`ADR-adaptive-host-discretion`).

#### What the siblings leave open

| Existing or accepted | What it covers | What it leaves open |
| --- | --- | --- |
| `CAP-DOCS-documentation-ownership#protected-changes` | Forbids such a change, also together with earlier ones | No review step looks for it |
| `CAP-DLV-delivery-roles#purpose-challenge`, `CAP-DLV-delivery-workflows#result-compared-with-the-purpose` | A result that misses the purpose of this change | A change that serves its own purpose and costs a freedom decided elsewhere |
| `challenger` item 4 | Conflicts with a MUST, an accepted ADR or a non-goal | A permission that disappears, and rule text that earlier edits already adapted |
| Reviewer briefs of `SPEC-decision-context` | The settled decisions that the caller found | The decision that the caller did not see at risk |
| Intent records of `SPEC-orchestration-intent` | Two decisions with their priority, cost and examples of crossing changes | A step that compares a change with them |

One gap remains: nobody starts from what a change does to people and agents and asks which human decision stood behind it.

#### A real miss

The first drafts of `SPEC-decision-context` made a lookup and a brief form duties of the Adaptive Host. The independent
`challenger` had the purpose check and read the Adaptive texts, and still did not report it. Its fourth finding even led
to one more duty. The Host found the conflict by comparing the drafts with `ADR-adaptive-host-discretion`.
`MAT-decision-review-missed-case` holds the analysis. Four things hid the conflict:

- The duties served the purpose, so the purpose check passed.
- The lost freedom stands in a MAY rule and in a clause about future limits. No MUST was broken in so many words.
- The drafts themselves quoted the decision as an example, in a narrower form: the Host may fix or delegate. The clause
  that restricts new limits was missing from the quotation.
- The fix for one finding added a duty, and nobody compared the fix with the decision.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Compare a change with the human decision behind it so that system capabilities are extended.

## 3. Non-Goals

**Scope Excluded**. No approval gate, register, dependency graph, edit history or new command. No mandatory review or
fixed limit in adaptive development. No change to the `/orchestrate` rules or to who owns behavior rules. No milestone
goal as a requirement: it stays a cross-check.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

None remain. The four pairs of the draft served as cases for the design in section 3.

### 3. Proposed Design & Impact

#### One added check

`context/settled-decisions.md`, the reference that `SPEC-decision-context` creates, gains one section, **Check a change**.
`target-docs.md` holds its text. The reviewer

1. lists what the change newly requires, forbids, allows or stops delivering, for each person or agent it reaches,
2. looks once per affected feature for the human decisions behind these effects, also those the brief does not name,
3. reads the last decision in force at its source,
4. compares it with the state after the whole change, and not with the previous version or the current rule,
5. recommends the change that keeps the decision.

If the change has no such effect or no decision stands behind it, the check ends without a finding. No edit history is needed: the state after the change
already contains every earlier edit. That is what makes the comparison cumulative.

#### Where it runs

- **Plan**: `challenger` item 4, contract conflicts, gains the comparison. The numbering and the lens split stay.
- **Result**: `spec-review` Step 2 gains an item. It applies to every review, a `session` and a self-review included,
  because a series of small edits is where drift starts.
- **Fixes**: the author compares the finished proposal in step 5 of `planning.md`, and a fix before closing a result
  review. At `medium` no second reviewer reads a fix, and in the real miss a fix added to the loss.
- **Adaptive development**: a good default in `references/tiers.md` recommends it. The Host decides whether to use it.
  The section Limits stays as it is.

Explicit `/orchestrate` needs no rule of its own. Its text is reviewed like any other.

#### What happens with a finding

The author restores the decision inside the agreed scope and asks nobody. Drift that landed earlier outside the scope
becomes a follow-up record, also without a question. A person gets a question only if the decision cannot be kept, should
itself change, or the evidence leaves open which decision holds. It then shows the effect, its cost and a recommendation,
as `CAP-DOCS-documentation-ownership#unresolved-authority` requires. In Planning it is a `Decision needed:` finding, in
Development a problem for the Host. A changed decision is recorded once by `CAP-DOCS-documentation-ownership#kept-answer`
and the recording rules of `SPEC-decision-context`, and later reviews compare with it.

#### The draft's cases

| Case | Answer of the design |
| --- | --- |
| A suggested handoff becomes mandatory in Adaptive development | The new duty is an effect. The finding asks to make it a suggestion again. |
| The trivial-action exemption of `/orchestrate` grows to a whole small fix | The new permission is an effect. A rule text adapted to it does not count as the decision. |
| An export omits its last partial page | The lost rows are an effect. The author fixes them without a question. Another page size has no such effect. |
| A cleanup would delete the only source copy | If the source can stay, the author keeps it. Otherwise the user decides first, as `CAP-DOCS-documentation-ownership#unresolved-authority` already says. A past exception does not carry over (`CAP-DOCS-documentation-ownership#temporary-exceptions`). |

#### Dropped from the draft

- Counting missed violations and rejecting the method by trial results. The purpose is a kept decision, not a score. A
  weak run leads to better wording.
- Rules for exceptions, authority, approval at `plan-accept` and evidence conflicts. Current rules already cover them.
- A duty for the Adaptive Host. `ADR-adaptive-host-discretion` admits a new limit only against a nearly certain loss.

#### Planning decisions

1. The method has one owner, the new section. The role and the skill name when to use it and link to it, because the
   lookup it needs stands in the same file.
2. Item 4 is extended instead of adding an item 8. A lost decision is a contract conflict, and a second item would
   overlap with it.
3. `reconcile-reviewer` gets no step. It compares the documents with a result that has passed the comparison, and
   it already reports a text that goes further than the result.
4. No PADR. The proposal carries out `ADR-human-decision-authority`, which already covers the cumulative effect.
5. `moonshot` did not run, because the direction was given.

### 4. Lifecycle & Retirement Criteria

A bundle test holds the wording and the links. Two runs check that the text can be followed, one on the missed drafts and
one on a small result with one crossing and one ordinary edit (`MAT-decision-review-missed-case`, "Check in
Development"). The Host runs both in a separate process, because a native subagent can receive the coordinator's
messages. A miss or a needless question leads to better wording and one new run, never to dropping the check by a count.

Development starts after `SPEC-decision-context` is integrated, because the section extends its new file.

Retire the section when the reviews find the decision behind an effect without it.

