---
name: invariant-writing
description: Read before writing or editing an invariant document or its model (direction/invariants/ under a docs root), or moving behavior rules out of capabilities. Defines when a subject gets one, the sorting question, a complete move, open cases and TLA+ models.
---

# Invariant Writing

An invariant document holds every behavior rule of one subject: the rules that together decide one shared state or
result.

## When a subject gets a document

- Write one for a new subject, or for the subject your task is about, if several features depend on the same state or
  result, its rules stand in more than one place, several sessions change its state or its work resumes after an
  interruption.
- If your task only changes a rule of a subject without a document, change the rule in its capability. Move no subject
  on the side.
- Decide this yourself, under the project's development approach.

## Which document owns a statement

Ask: does changing this sentence change which states or results are allowed? If yes, it belongs to the invariant
document. If it changes only how the result is presented, it belongs to the capability.

| Sentence | Owner |
| --- | --- |
| Another user cannot edit a locked order. | Invariant document |
| A refused edit exits `2` with `ORDER_LOCKED`. | Capability |

- A domain document owns what a state means; the invariant document owns which changes are allowed. If no domain
  document defines the states, define them in the `Subject` section; otherwise cite the definition.
- If a rule needs a state that another document owns, cite that document and copy nothing.

## Write the document

1. Start from the `invariant` template at `direction/invariants/<area>/INV-<slug>.md`, also when only one capability
   follows it.
2. Write names, sentences, markers and IDs of the rules as `capability-writing` states.
3. List the document in `invariants:` of each capability that follows it. Name no follower and no `entrypoints` in the
   invariant document; `devkit docs refs <INV ID> --direction in` lists the followers.
4. If an instruction restates the rules, compare both texts in the same change whenever either changes.

## Move a subject

Move all rules of the subject in one change, the simple ones included. A part of the rules hides what is missing.

1. Collect every statement of the subject from capabilities, designs, domain documents and instructions. List each
   difference between the sources and between them and your text.
2. Judge each difference by its effect: a mistake, an open case or a disagreement.
3. Correct the mistakes and settle the rest as below.
4. Compare the corrected rules with every source. In SDD a separate reviewer does this; elsewhere it is a
   recommendation.
5. Remove the previous statements. If a capability keeps only purpose and scope, merge it into the nearest one.
6. Update every citation of a moved rule in current documents, accepted ADRs, tests, instructions and source comments;
   no alias keeps an old ID. Leave completed specs and materials as written. List the old and new IDs in the work
   record.

## Settle open cases

1. Look for the answer in the human decisions in force: ADRs, Intent records and explicit instructions. Apply it, name
   the source and do not ask.
2. Ask only about what these leave open and `living-spec-writing` ("Who can change a commitment?") or `intent-writing`
   ("Act on a record") names as a reason to ask. Put all such cases into one round and keep
   the answers as `intent-writing` ("Keep a new answer") states.
3. Never fill a gap with a rule that is merely plausible. Leave a case that stays open out of the rules and report it.

## Model a subject with states

A subject with states gets a TLA+ model by default; a subject without states gets none. Use no Lean or other checker
unless the project has chosen it.

- **Decisions**: give every combination of state and event an outcome and the rules that decide it. The check fails on
  a missing or conflicting one.
- **Behavior**: add this part when several sessions change the state or work resumes after an interruption.

Keep the `.tla` and `.cfg` files and `model.toml` in `INV-<slug>/model/` beside the document:

```toml
[rules]
model = ["INV-<slug>#one-owner"]          # the slug must occur in a .tla file
uncovered = ["INV-<slug>#named-owner"]    # every other rule; a [planned] rule may be missing

[[run]]                                   # one entry per .cfg file
config = "Holds.cfg"
module = "Ownership"
expect = "holds"

[[run]]                                   # the rule left out, to show that the check can fail
config = "WithoutOneOwner.cfg"
module = "Ownership"
expect = "invariant"
violates = "OneOwner"
```

Use `expect = "temporal"` for a configuration whose single temporal property must fail.

1. When a modelled rule changes, carry the change into the model first. A run on the old model proves nothing about the
   new text.
2. Run `uv run devkit docs model check <INV ID>`. It needs Java and the checker file that `[tool.docs.models]` of
   `.devkit/config.toml` pins. If the project pins no checker, commit the document without `model/` and its `Model`
   section and report that the subject has no model yet. If a pinned checker or Java is missing, do not commit the change
   to a modelled rule, because `RULE-invariant-model` refuses it; report it. Ask nobody to skip the check.
3. Commit the `record.json` that a passing run writes. Never edit it by hand.
4. Compare the model with the rules; the reviewer is chosen as in step 4 of "Move a subject". A record proves neither that they agree nor that the code
   follows the rules.

| Change | New run |
| --- | --- |
| A rule in `model`, the `Subject` section, a `.tla` or `.cfg` file, the `model` list, a `[[run]]` entry or the checker | Yes, also after a merge of two such changes |
| Line breaks, a marker, a `Replaces` sentence or the ID of another document | No |
| A rule that no model represents | No; list a new one in `uncovered` |

When a planned rule in `model` replaces an active one, list the active rule in `uncovered`. On delivery the
replacement keeps its own name, because the model names its ID, and the citations of the old rule move to it.

## Check

Run `uv run devkit rules check` and fix what it reports. `RULE-invariant-model` names a stale model and the command to
run.
