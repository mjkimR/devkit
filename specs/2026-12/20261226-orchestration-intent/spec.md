---
id: SPEC-orchestration-intent
title: Settle the two delegation choices once for every agent
summary: Publish two Intent records, one for the Adaptive Host's free choice of method and one for active delegation under explicit /orchestrate, so that agents apply both decisions without asking again.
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

# [SPEC-orchestration-intent] Settle the two delegation choices once for every agent

## 1. Problem Statement & Motivation

Handed off from proposal PROP-orchestration-intent on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-orchestration-intent`
- Target Docs Blueprint: `PROP-orchestration-intent-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** People decide a project's values, feature trade-offs and lasting commitments once, and agents apply them
without asking again, so that people have to decide as little as possible. This proposal does that for two decisions
already made: in Adaptive development the Host may work directly or delegate, and an explicit `/orchestrate` delegates
even a small fix. Neither may turn into the other by a series of reasonable-looking edits. Assumed: a result that only
detects or demonstrates such a change would miss the point if an agent that meets either choice still has to
reconstruct the priority and its cost, or asks again.

### 1. Background

Both decisions stand in accepted ADRs, and the rules that follow from them ship. What an agent lacks at the point of
choice is the priority behind the rule and the cost that was accepted for it.

- `uv run devkit docs choices --subject delegation --text` returns three capability rules. They say what the Host may
  do and what the coordinator hands off. None states an accepted cost.
- The cost of explicit orchestration stands in section 5 of `ADR-active-orchestrate-delegation`: a very small task can
  take longer, more subagents use more tokens, and the owner accepts this. An earlier edit (`4e1aee5cb`) had already let
  the coordinator keep small work, without weighing it against the reason for delegating.
- The cost of the Adaptive choice, and the test for a new fixed limit, stand in `ADR-adaptive-host-discretion`. That ADR
  replaced clauses of 17 decisions and was meant to keep strict rules from returning one by one.

#### Which choices the rules leave open

| Choice that returns | Do the rules answer it with its cost? | Result |
| --- | --- | --- |
| Adaptive: may the Host make this fix itself? | Yes. `CAP-DLV-adaptive-development#host-discretion` permits any orchestration | An example in the record, no reason for one |
| Adaptive: may a new rule, skill step or template field require one way of working? | No. The rule grants the freedom, and only the ADR says what may limit it and which cost was accepted | Record |
| Explicit: who makes this small fix? | In part. `CAP-DIST-essential-bundle#active-delegation` says hand it off, but not that the extra time and tokens are accepted, so a general wish for speed reopens the choice | Record |
| Explicit: may the coordinator keep a little more? | No. The rule lists the present exceptions, not what a wider one would give up | Record |

Two records are therefore justified. They share the subject `delegation` and differ in priority and scope, which is the
case for which `intent-writing` asks for two. One record would have to state opposite priorities.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Settle the two delegation choices once for every agent so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### Scenario 1 [AC-01]: Carried from proposal
- Each record matches its text in `target-docs.md`, and each statement matches its source above.

### Scenario 2 [AC-02]: Carried from proposal
- `uv run devkit docs choices --owner <feature> --strict` exits 0 and lists the four sections of that feature's record
  and none of the other's, for both features.

### Scenario 3 [AC-03]: Carried from proposal
- The added assertion fails when the sentence is removed. The present wording tests pass unchanged.

### Scenario 4 [AC-04]: Carried from proposal
- No shipped skill, stance or capability rule changes.

A record changes with its decision, in the same change. It is retired when its trade-off no longer comes up or one rule
states both the answer and the accepted cost.

**Non-goals.** No change to delegation behavior or SDD precedence, no new gate or mandatory review, no fixed repair
count and no attempt to make the two entries uniform.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Spike questions

None remain. Planning settled the sources, the lookup and the test coverage (`docs/decisions/materials/2026-12/20261226-orchestration-intent/20261226-orchestration-intent-evidence.md`).

### 3. Proposed Design & Impact

#### Records

`target-docs.md` holds the exact files:

- `docs/direction/intents/delivery/adaptive-delegation.md`, adopted by `CAP-DLV-adaptive-development` in scope `adaptive`
- `docs/direction/intents/distribution/explicit-delegation.md`, adopted by `CAP-DIST-essential-bundle` in scope `explicit`

`delegation` keeps its one owning area, `delivery`, in `CAP-DLV-adaptive-development`, so neither record repeats it. A
query by owner returns only the record of that feature. A query by subject returns both, told apart by their scope.

#### Sources

Every statement of a record traces to a human decision:

| Record | Statement | Source |
| --- | --- | --- |
| Adaptive | The Host reaches the goal freely; a fixed limit only where breaking it surely wastes work | The user's request in `SPEC-adaptive-shared-worktree` section 1; `ADR-adaptive-host-discretion` section 4 |
| Adaptive | A possible risk or a tidier process is not enough; the decision names the loss | `ADR-adaptive-host-discretion` section 4 |
| Adaptive | Accepted cost: less uniform runs | `ADR-adaptive-host-discretion` summary ("accepting less uniform runs") and section 3 |
| Adaptive | Freedoms, and what stays binding | `ADR-adaptive-host-discretion` section 4, first, fifth and sixth clause |
| Adaptive | An explicit `/orchestrate` follows the other record | The user's constraints bind (same section, fifth clause); a pattern the user names is used (`SPEC-adaptive-shared-worktree` AC-01) |
| Explicit | Hands-on work is handed off whatever its size; no mode | `ADR-active-orchestrate-delegation` section 4; `ADR-orchestrate-fewer-limits` section 4 lists it under "What the user chose stays" |
| Explicit | Accepted cost: time on very small tasks, and tokens | `ADR-active-orchestrate-delegation` section 5 ("The owner accepts this") |
| Explicit | Freedoms | `ADR-orchestrate-fewer-limits` section 4; the user's request in `SPEC-orchestrate-fewer-limits` section 1 |

`ADR-adaptive-host-discretion` names no person. Its work record does: the user wants the Host to reach the goal freely,
wants a fixed limit only where breaking it surely wastes work, and wants the direction recorded and conflicting
decisions retired. That covers the priority, the test for limits and the recording. It does not itself mention the cost,
which the ADR written on that request states. `intent-writing` takes the accepted downside from such an ADR.

#### Left out of the records

These have no human source, so no record, rule or test may treat them as settled:

- a bound for either cost
- acceptance of a defect that lands because the Host skipped a review; the ADR lists it as a risk, not as an accepted cost
- a preference between elapsed time and tokens under `/orchestrate`; it is only a driver of the ADR
- a default between direct work and delegation in Adaptive development

Reviews and leads only on request are settled for `/orchestrate`, but they are another trade-off. No record covers them
until the choice comes back.

#### Checks

A test can hold the shipped wording. It cannot show what an agent does or find a contradiction in new prose. Planning
applied eight single edits to copies of the skill texts and ran the present tests:

- Five fail already: a fifth Adaptive limit, the lost precedence of the Adaptive text over the shared stance, a wider
  trivial action, a fourth action kept by the coordinator and the lost "whatever its size".
- One gap is cheap to close: the sentence that offers direct work can disappear unnoticed. One assertion for "Work
  directly when a separate context adds nothing" in `test_the_host_chooses_any_orchestration` closes it.
- Two new sentences pass: one that mandates delegation in Adaptive development, and one that lets the coordinator keep a
  fix under five minutes. Only a review against the record finds them. A list of forbidden phrases would not,
  because the next edit words it differently.

Development runs the lookup once with `--strict` on the final files. No permanent test covers it: the lookup itself
reports a broken declaration, and `FB-direction-records-references-unchecked` tracks the general gap.

#### Planning decisions

- Two records, not one, for the reason in section 1.
- No new ADR: both decisions exist and stay as they are.
- No live agent run, neither as a test nor for acceptance. A run would show one agent's behavior, not
  protect the decision. The evidence from readers is thin: `SPEC-feature-intent` (`plan.md` section 7) had one reader act on an
  `/orchestrate` record and rates that as weak evidence, and no reader has acted on an Adaptive record.
- No change to shipped text. In another project an agent sees only the skills, which already carry both behaviors; the
  records serve agents that work in or on this repository.
- `docs/README.md` gains the missing directory row, because these are the first files under `direction/`.

#### Siblings

- `PROP-decision-context` can rely on the keys `global/intent/adaptive-delegation` and `global/intent/explicit-delegation`
  and on the owner query. Bringing them to the Host and its delegates is its work.
- `PROP-decision-review` can use the `Ask first` examples as cases, above all the two edits that no wording test finds.
  Comparing cumulative changes with a decision is its work.
- `PROP-invariant-documents` may move the cited rules. It then updates the rule IDs in the examples and moves the
  adoption lines with the feature. The records own no rule, so nothing else changes.

