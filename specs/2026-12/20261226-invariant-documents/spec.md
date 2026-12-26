---
id: SPEC-invariant-documents
title: Collect behavior rules in invariant documents
summary: Add an INV document kind that owns every behavior rule of one subject, narrow capabilities to purpose, scope and interface commitments, and check subjects with states by a TLA+ model.
status: planned
created: 2026-12-26
namespace: global
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-invariant-documents] Collect behavior rules in invariant documents

**Purpose.** People decide once which behavior is a durable commitment, and agents find all rules of one subject in one
place, so that they need not ask again or work from a part of the rules. Assumed: maintainers of this repository benefit
first, projects that install the bundles later. Assumed: a result that adds documents but leaves the same rules in
several places, or that sends more questions to the user than before, misses the point.

## 1. Problem Statement & Motivation

Handed off from proposal PROP-invariant-documents on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-invariant-documents`
- Target Docs Blueprint: `PROP-invariant-documents-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A capability owns both the behavior rules of a feature and its interface (`CAP-DOCS-documentation-ownership#fact-type-routing`).
Features that share state therefore each state part of the same rules. Five capabilities, one agent instruction and one
design state who owns a backlog request and how it changes hands (`MAT-invariant-documents-evidence` section 1).
No document shows all of these rules together, so a missing or conflicting rule is hard to see.

Two trials wrote such rules down exactly and searched their states. Each found a gap in the rule text:

- If a second session of a task stays open after the first returns the request, two tasks can act as its owner.
- A wave run can count as complete while an earlier wave is held.

Much of that result came from collecting and restating the rules, and less from the search.

A later trial collected the request ownership rules and modelled them in TLA+. Collecting them exposed cases the sources
leave open and places where they disagree (`MAT-invariant-documents-trial`). The model reported every gap that a
hand-written table had shown, and further ones (`MAT-invariant-model-trial`).

**Hypothesis**: If one document owns every behavior rule of a subject and a model must give each combination of state and
event an outcome, missing and conflicting rules are found by a check and not by a reader's attention.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Collect behavior rules in invariant documents so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

All nine questions are answered. `MAT-invariant-documents-trial` holds the evidence for Q1 to Q3 and
`MAT-invariant-planning-options` the compared options for Q4 to Q9.

| Question | Answer |
| --- | --- |
| Q1: Does the sorting question place sentences reliably? | Yes for request ownership: two agents agreed on 91.5% of 352 statements |
| Q2: Do the sources get shorter? | They lose 813 words, but `docs/` grows by 1,541 with the new document |
| Q3: Do agents find the rules at least as well? | About equally well |
| Q4: What happens to citations of a moved rule? | Current citations change with the move. `ADR-capability-rule-ids` allows no rule alias |
| Q5: How does an agent load the followed rules? | `devkit docs show` names each followed document with path and rule count (user) |
| Q6: How does a stale model show? | `devkit rules check` fails and names the changed rules until the model has passed again (user) |
| Q7: Where is the line to `system/domain/`? | Domain documents own meanings, invariant documents own allowed changes (user) |
| Q8: How does a project run its models? | By a `devkit` command with a checker that the project supplies, v1.7.4 at first (user) |
| Q9: Where does a model live? | In `INV-<slug>/model/` beside the document (user) |

### 3. Proposed Design & Impact

#### Two kinds that cross

| | Capability (`CAP`) | Invariant document (`INV`) |
| --- | --- | --- |
| Question | What does this feature promise to its users? | What is allowed, and what must result? |
| Divided by | Feature | Subject: the rules that decide one shared state or result |
| Holds | Purpose, scope, followed `INV` IDs, commands, inputs, output formats, codes | States, allowed changes, conditions, precedence, defaults, limits, ordering |

The relation is many to many, as between capabilities and use cases. Invariant documents live in the direction group at
`docs/direction/invariants/<area>/INV-<slug>.md` and reuse the area names. A subject that only one capability uses today lives
there too, so a second user moves nothing.

References run one way. A capability lists the documents it follows in `invariants:`. An invariant document lists no
capabilities, and `devkit docs refs` answers the reverse question.

#### Sorting question

> Does changing this sentence change which states or results are allowed? If yes, it belongs to the invariant document.
> If it changes only how the result is presented, it belongs to the capability.

| Sentence | Owner |
| --- | --- |
| Another task cannot take an owned request | `INV` |
| The same task can resume its interrupted pickup | `INV` |
| A refusal exits `2` with `SPEC_PROPOSAL_INVALID` | `CAP` |
| The printed fix names the file to correct | `CAP` |

Capabilities keep rules with IDs and test links for their interface commitments. Agent instructions keep the working
procedure and cite rule IDs.

#### One subject moves at a time, completely

A subject moves with all of its rules, simple ones included. A document with only the difficult rules would make a check
of missing rules misleading. The change that adds the document also removes the previous statements.

A subject that has not moved stays in its capabilities under the current rules. No repository-wide migration follows
from this proposal. If a rule needs state that another document owns, it cites that document and copies nothing.

If a moved subject leaves a capability with only purpose and scope, merge it into the nearest capability.

#### Contents of an invariant document

1. The subject, its shared state and what it leaves out.
2. Numbered rules in the existing EARS form, each with the ID `<INV ID>#<slug>`.
3. If the subject has states, a TLA+ model in `INV-<slug>/model/`. No table of states and events is written by hand; the
   model prints one. The model's manifest names the rules that the model represents and those it does not.

#### Checks

| What is checked | How |
| --- | --- |
| States, order, concurrent sessions, interruption and missing decisions | TLA+ model |
| Format and required fields visible in the files | `devkit rules check` |
| Whether the commands follow the rules | pytest |
| Whether a person decided, and whether the model means what the rules say | Review |

A subject with states gets a model by default. The model has two parts:

- **Decisions**: every combination of state and event has an outcome and names the rules that decide it. The check fails
  on a missing, undecided or conflicting combination.
- **Behavior**: sessions, interruptions and retries over time, for subjects where several sessions change the state or
  work resumes after an interruption.

An agent settles an undecided combination from the human decisions in force and names the source. It asks the user, in
one round, only about what these leave open and `CAP-DOCS-documentation-ownership#reasons-to-ask` names. It never fills
a gap with a merely plausible rule.

The rule text stays the owner, and the model is evidence about it. A passing model proves neither that it matches the
text nor that the code follows it. A separate reviewer therefore compares model and text, and tests derived from the
model's transitions run the real commands. Each result states its bounds.

Lean is no default. Consider it for a pure function whose failure is costly and for which property tests are too weak.

#### Moving a subject

1. Collect the rules and keep a list of every difference from the sources.
2. Judge each difference by its effect: it decides an open case, exposes a disagreement or is a mistake.
3. Correct the mistakes. Settle open cases and disagreements from the decisions in force; the user decides the rest.
4. A separate reviewer compares the corrected rules with the sources.

#### Changes

- The document kind, its template and a writing instruction in the `docs` bundle.
- Rule IDs, `contract` markers, `devkit docs evidence` and `devkit docs show` for `INV` rules.
- The ownership table in `CAP-DOCS-documentation-ownership` and its copy in the `living-spec-writing` instruction: the
  row for observable behavior splits between the two kinds.
- The capability template and the `capability-writing` instruction.
- A check that each ID in `invariants:` resolves. Whether a sentence is a behavior rule stays a review question.
- The command that runs a model, the record it writes and the check that compares the record with the rules.
- The first subject of this repository, request ownership, moved out of its current places.

Consuming projects get the kind with the `docs` bundle. Only a project that keeps a model needs Java and the TLA+ checker.
A project that writes no invariant document keeps its documents and
checks as they are. Its agents follow the settled rules too, because the `shared-backlog` instruction states them.

#### Planning decisions

- **Checker pin in the configuration** (user). One entry in `.devkit/config.toml` names version and SHA-256 for all models of
  a project, not one per model. It also holds the path of the file. A changed pin makes every record stale.
- **The record binds one run.** It covers the modelled rules, the subject section, the model files, the configuration list
  and the checker, and holds one digest over all of them. Two branches that each ran the model therefore need a new run after
  their merge.
- **Only modelled rules need a new run.** The manifest names them. A changed rule that no model covers cannot make a model
  stale, but a rule ID that the manifest does not list is an error.
- **References to other documents do not count as a change.** Otherwise a rename elsewhere would need Java.
- **An expected failure names its invariant.** Otherwise a configuration that fails for another reason counts as correct.
- **An `INV` ID needs a letter in the first word of its slug.** The ID grammar checks this, so an invoice number such as
  `INV-1001` stays plain text in projects that install the bundle.
- **No `entrypoints` on invariant documents.** Code belongs to the capabilities that follow them; a single rule may carry
  its own `Entrypoints:` line.
- **`RULE-capability-rule-ids` and `CAP_RULE` keep their names.** Projects and scripts use them.
- **The settled rules replace the live texts they contradict.** 44 of the 67 rules are current. The instruction lacks 23 or
  states them differently, and these land as active rules in the same change as the instruction. No rule needs a changed
  command (`MAT-request-ownership-current-state`), and this proposal fixes none.
- **The `shared-backlog` instruction gains the 23 rules** (user). Agents follow the instruction and not the document, so
  the rules have no effect without it.
- **A published change of a request carries a commit trailer** `Request-Change: <id>`, by which a retry finds it (user). The present
  match on proposal, revision, project and task cannot tell two pauses of one task apart.
- **The settled cases get their own decision record**, `ADR-request-ownership-cases`, so their reasons do not stay in trial
  materials.

#### Size

Three dependent waves: the kind with rule IDs and evidence, the writing guidance with the ownership split and the model
checks, and the request ownership subject with its model.

#### Non-goals

- **The checker inside a devkit package.** No wheel ships `tla2tools.jar` or requires Java.
- **Alloy, Z3 or Lean support.** Propose it when a subject needs what TLA+ and tests cannot check.
- **Moving every capability rule.** The repository has 1135 of them.
- **Invariant documents under a capability.** Shared rules would have no single place, and gaps between features would
  stay outside every document.
- **The name `docs/rules/`.** `devkit rules`, the `[rules]` configuration and the bundles' `rules/` directories already
  use the word for automated checks.
- **The pickup retry defect and the wave completion gap.** They are separate fixes and do not wait for this proposal.

### 4. Lifecycle & Retirement Criteria

Stop before adding the kind if one of these holds:

- The two agents keep disagreeing on the sorting question after its wording is revised.
- The statements that a collected document replaces cannot be removed.
- Agents answer less accurately with the draft than with the current documents.

In that case keep the model beside the capabilities, citing their rule IDs, and leave ownership unchanged.

The trial answers the three criteria for request ownership:

| Criterion | Result |
| --- | --- |
| Agents disagree on the sorting question | Not met: 91.5% agreement |
| Replaced statements cannot be removed | Not met for this repository's documents. Met for shipped bundle text: 79 of 210 rules stay there, as before this proposal. Shipped text does not count, because it may not cite a project's documents (user) |
| Agents answer less accurately | Not met: scores are about equal |

After delivery, review the first three subjects, or whatever exists six months after delivery if that comes first
(user). Count the gaps found while collecting them, the rules that later
appeared outside their document and the capabilities that had to merge. If collecting finds no gaps and rules keep
appearing in both kinds, return the rules to their capabilities and retire the kind.

