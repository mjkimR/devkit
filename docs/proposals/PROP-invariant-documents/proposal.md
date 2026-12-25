---
id: PROP-invariant-documents
title: Collect behavior rules in invariant documents
summary: "Add an INV document kind that owns every behavior rule of one subject, narrow capabilities to purpose, scope and interface commitments, and check subjects with states by a TLA+ model."
status: reviewing                         # draft | reviewing | accepted
created_at: 2026-12-24
target_area: capabilities/documents/
namespace: global
priority: medium                      # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/documents/
    - capabilities/delivery/
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
  excludes:
    - docs/decisions/
    - extensions/devkit-dispatch/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-invariant-documents] Collect behavior rules in invariant documents

## 1. Background & Hypothesis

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

## 2. Technical Spike Questions

`MAT-invariant-documents-trial` answers Q1 to Q3 for request ownership: sorting is reliable, `docs/` grows, and agents
answer about equally well. `MAT-invariant-planning-options` compares the options for Q4 to Q9. Q4 follows from
`ADR-capability-rule-ids`: citations are rewritten and no rule alias is added. Q5 to Q9 wait for the user's decision.

- **Q1**: Does the sorting question in section 3 place sentences reliably? Let two agents sort the same sentences
  independently and compare. Record every disagreement and the wording that settles it.
- **Q2**: Do the sources get shorter? List each normative sentence that the draft replaces in the capabilities, the
  `shared-backlog` instruction and `DESIGN-proposal-handoff`, and what remains there.
- **Q3**: Do agents find the applicable rules at least as well? Ask the same questions with the current documents and with
  the draft, and compare correct answers and documents read.
- **Q4**: What happens to citations of a moved rule? A rule ID changes with its document and keeps no alias. Accepted
  ADRs and completed specs cite old IDs. Compare a rule-level alias with rewriting current citations only.
- **Q5**: How does an agent working on one capability load the rules it follows? Compare listing the IDs with having
  `devkit docs show` print the followed rules.
- **Q6**: How does a document show that a model ran on an older rule text? Compare a recorded digest of the rules with a
  review instruction.
- **Q7**: Where is the line to `domain/`, which also describes lifecycles? The starting point is that a domain document
  says what a state means and an invariant document says which changes are allowed.
- **Q8**: How does a project run its models? Compare a `devkit` command, a pytest helper and a CI step. Settle where the
  checker comes from, how its version is pinned and what happens where Java is missing.
- **Q9**: Where does a model live? The starting point is beside its invariant document.

## 3. Proposed Design & Impact

### Two kinds that cross

| | Capability (`CAP`) | Invariant document (`INV`) |
| --- | --- | --- |
| Question | What does this feature promise to its users? | What is allowed, and what must result? |
| Divided by | Feature | Subject: the rules that decide one shared state or result |
| Holds | Purpose, scope, followed `INV` IDs, commands, inputs, output formats, codes | States, allowed changes, conditions, precedence, defaults, limits, ordering |

The relation is many to many, as between capabilities and use cases. Invariant documents live beside capabilities at
`docs/invariants/<area>/INV-<slug>.md` and reuse the area names. A subject that only one capability uses today lives
there too, so a second user moves nothing.

References run one way. A capability lists the documents it follows in `invariants:`. An invariant document lists no
capabilities, and `devkit docs refs` answers the reverse question.

### Sorting question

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

### One subject moves at a time, completely

A subject moves with all of its rules, simple ones included. A document with only the difficult rules would make a check
of missing rules misleading. The change that adds the document also removes the previous statements.

A subject that has not moved stays in its capabilities under the current rules. No repository-wide migration follows
from this proposal. If a rule needs state that another document owns, it cites that document and copies nothing.

If a moved subject leaves a capability with only purpose and scope, merge it into the nearest capability.

### Contents of an invariant document

1. The subject, its shared state and what it leaves out.
2. Numbered rules in the existing EARS form, each with the ID `<INV ID>#<slug>`.
3. For each rule, how it is checked: model, `devkit rules check`, test or review.
4. If the subject has states, the path of its TLA+ model. A table of states and events is generated from the model on
   demand and never written by hand.

### Checks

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

The user settles each undecided combination. An agent does not fill it with a plausible rule.

The rule text stays the owner, and the model is evidence about it. A passing model proves neither that it matches the
text nor that the code follows it. A separate reviewer therefore compares model and text, and tests derived from the
model's transitions run the real commands. Each result states its bounds.

Lean is no default. Consider it for a pure function whose failure is costly and for which property tests are too weak.

### Moving a subject

1. Collect the rules and keep a list of every difference from the sources.
2. Judge each difference by its effect: it decides an open case, exposes a disagreement or is a mistake.
3. Correct the mistakes. The user decides the open cases and disagreements.
4. A separate reviewer compares the corrected rules with the sources.

### Changes

- The document kind, its template and a writing instruction in the `docs` bundle.
- Rule IDs, `contract` markers, `devkit docs evidence` and `devkit docs show` for `INV` rules.
- The ownership table in `CAP-DOCS-documentation-ownership` and its copy in the `living-spec-writing` instruction: the
  row for observable behavior splits between the two kinds.
- The capability template and the `capability-writing` instruction.
- A check that each ID in `invariants:` resolves. Whether a sentence is a behavior rule stays a review question.
- The first subject of this repository, request ownership, moved out of its current places.

Consuming projects get the kind with the `docs` bundle. Only a project that keeps a model needs Java and the TLA+ checker.
A project that writes no invariant document sees no change.

### Size

Three dependent waves: the kind with rule IDs and evidence, the writing guidance with the ownership split and the model
checks, and the request ownership subject with its model.

### Non-goals

- **The checker inside a devkit package.** No wheel ships `tla2tools.jar` or requires Java.
- **Alloy, Z3 or Lean support.** Propose it when a subject needs what TLA+ and tests cannot check.
- **Moving every capability rule.** The repository has 1135 of them.
- **Invariant documents under a capability.** Shared rules would have no single place, and gaps between features would
  stay outside every document.
- **The name `docs/rules/`.** `devkit rules`, the `[rules]` configuration and the bundles' `rules/` directories already
  use the word for automated checks.
- **The pickup retry defect and the wave completion gap.** They are separate fixes and do not wait for this proposal.

## 4. Lifecycle & Retirement Criteria

Settle Q4 to Q9 before acceptance. Stop before adding the kind if one of these holds:

- The two agents keep disagreeing on the sorting question after its wording is revised.
- The statements that a collected document replaces cannot be removed.
- Agents answer less accurately with the draft than with the current documents.

In that case keep the model beside the capabilities, citing their rule IDs, and leave ownership unchanged.

After delivery, review the first three subjects. Count the gaps found while collecting them, the rules that later
appeared outside their document and the capabilities that had to merge. If collecting finds no gaps and rules keep
appearing in both kinds, return the rules to their capabilities and retire the kind.
