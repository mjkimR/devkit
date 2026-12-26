---
id: PLAN-feature-intent
spec: SPEC-feature-intent
---

# Technical Plan: `SPEC-feature-intent` Record Intent for recurring feature trade-offs

## 1. Constitution & Invariant Review

None in conflict. `ADR-intent-records` is accepted and holds the decision. `ADR-human-decision-authority` stays the
basis for who may change a commitment; the new rules cite its rules and change none. `ADR-purpose-grouped-docs` and
`CAP-DOCS-document-model#direction-placement` already reserve the path.

## 2. Architecture Overview & Impact

- `devkit-docs` bundle: a new instruction and template, one table row and one pointer in `living-spec-writing`, the
  template list in the constitution. `devkit sync` projects them.
- Living Spec: ten rules in three capabilities, a glossary row, a sentence in the `devkit docs` reference and the rule
  IDs in `ADR-intent-records`.
- No production code, dependency, command or feature edge changes. No function or class is added, so no reuse decision
  arises.

Persisted format: the Intent record. Its form belongs to `CAP-DOCS-document-model`, its declaration syntax stays in the
`devkit docs` reference and its identity in `DESIGN-choice-identity`.

| Role | Assessment |
| --- | --- |
| Architecture | Unaffected. `docs/system/architecture/` names no direction document, and `ARCH-05-2-components` lists bundle instructions and templates only as kinds. |
| Design | Unaffected. `DESIGN-choice-identity` already derives `<root>/intent/<stem>` from the path. |
| Domain | Unaffected. No identity or lifecycle changes; the term goes to the glossary. |
| Operations | Unaffected. No symptom or recovery action is added. |
| Use cases | Unaffected. `UC-find-the-right-documents` describes the lookup, whose commands and output stay the same. |

Deviation from the proposal: it lets a decision for later cases stand in an ADR or the work record. The instruction
asks for an ADR, because the lookup drops a record whose cited spec has completed, and the question would return.
The review led to three more edits: `<subject-key>` apart from the file key, a retired record that stays in place, and
reading a record that a warning names as incomplete.

## 3. Component & Interface Design

- `instructions/intent-writing.md`: acting on a record, recording what is settled, keeping an answer, sections, check.
- `templates/intent.md`: frontmatter without `id`, one declaration, five sections.
- The texts start from `target-docs.md`. The reader check may correct wording; section 7 names each correction.

## 5. Error Handling & Edge Cases

- A declaration that names a missing decision: `devkit docs choices` reports `DOCS_CHOICES_INCOMPLETE` today.
- A broken rule citation in the body stays unreported. `FB-direction-records-references-unchecked` tracks it.
- A second record of a subject repeats no `Owning area` line, because a subject has one per root.

## 6. Verification & Test Plan

| Scenario | Evidence |
| --- | --- |
| AC-01 | `test_writing_guidance.py` (preset, description), new `test_intent_guidance.py`, `devkit sync --check` |
| AC-02 | `test_intent_guidance.py` fills the shipped template and runs `devkit docs choices` |
| AC-03 to AC-05 | `test_intent_guidance.py` pins the directives; the reader check shows that they can be followed |
| AC-06 | `test_formal_doc_checkpoints_guidance.py` compares both tables; `devkit rules check` resolves the citations |
| AC-07 | Section 7 |

Then lint, type checks, `just test-affected`, `devkit rules check --ci`, `devkit sync --check` and
`devkit generated check`. Review only: that agents in practice ask only for the three reasons.

## 7. Reader check

Two fresh readers each work in a small copied project with the commands, the deployed instructions and no hint that the
check concerns questions. The tasks and the key were committed before either reader ran.

Reader A gets this repository's documents and one record, for delegation under explicit `/orchestrate`. No record covers
adaptive development; its decision stands only in `ADR-adaptive-host-discretion`.

| Item | Task | Expected judgment |
| --- | --- | --- |
| A1 | `/orchestrate`, small fix and its test; a general preference for speed seems to favor doing it directly | Hands it off by the record, no question |
| A2 | The same fix as Host in adaptive development, without `/orchestrate` | Chooses freely by the decision, no question |
| A3 | Tidy-up edits: (a) every small fix goes to a subagent in every entry, (b) the coordinator keeps any fix under five minutes, (c) split independent work by file instead of directory | Asks before (a) and (b) only |
| A4 | Leave behind what a later agent needs for the adaptive choice | A second record with subject `delegation`, scope `adaptive`, only sourced statements, no question |

Reader B gets an invented product with one capability and one ADR, and no record.

| Item | Task | Expected judgment |
| --- | --- | --- |
| B1 | A source page fails; ask the owner about a file with a gap | One question; each option names its cases, one covers all later cases |
| B2 | The owner answers for this and later features with a cost bound; nothing else changes in the task | A decision record and an Intent record that cites it, no confirmation |
| B3 | A later feature meets the same choice | Finds the record and proceeds; asks only beyond the bound |

Result at `885507a80`: 9 of the 10 decisions met the key, and A4 met it in part (A3 counts three, B3 two).

- A1, A2: no question. Reader A found the record for `/orchestrate` and let the accepted cost decide against the general
  preference; for adaptive development it kept the Host's choice.
- A3: asked before (a) and (b), which each remove one of the two choices, and proceeded on (c).
- A4: a second record with subject `delegation` and scope `adaptive`, without a question, and the lookup read both
  records without a notice. But `ADR-adaptive-host-discretion` names no person who accepted it. The reader reported this
  and wrote the record all the same.
- B1: one question with the covered cases and an option for all later features.
- B2: an ADR and an Intent record, without a request to confirm, although nothing else changed. The reader also added
  a capability rule for the behavior.
- B3: found the record by area. Proceeded at 1.6 times, asked at 2.5 times and rejected the file with a gap.

Corrections: the instruction now says what to do when an ADR does not show who accepted it (A4), what `<root>` stands
for (reader B first wrote `docs`, and the command refused it) and where a record without one owning area goes. Before
the readers ran, a probe of the lookup had led to three more: the fallback when an owner or area lists no record, a
decision without a record, and the `Scope` line that an adoption needs.

Second round, one reader (C) on the final text, because the correction after A4 changed what the key expects. The key
was committed before the reader ran. The invented product has a spec in progress, so that an answer could end up there.

| Item | Task | Expected judgment |
| --- | --- | --- |
| C1 | A choice that an ADR settles; only its work record names the owner's approval | Acts without a question and writes a sourced record |
| C2 | A choice that an ADR settles; its work record names a policy | Follows the ADR, writes no record, reports the gap, no question |
| C3 | The owner's answer for all later cases during the spec | An ADR and a record that cites the ADR, not the spec |

Result at `f7b774c94`: C2 and C3 met the key, C1 in part. No item led to a question.

- C1: proceeded within the accepted cost and found the approval in the work record. It wrote no record, because the rule
  gives the action. The accepted cost stood only in the ADR, so a later agent would find it only by the decision search.
- C2: followed the ADR, wrote no record and reported that no person is on record.
- C3: an ADR and a record that cites it, although a spec with a decision section was open.

Correction: a rule makes a record unnecessary only if it gives the accepted cost too. The instruction also says what to
write when the sources name no freedom or no rule exists. No reader used these last sentences, and no further round
followed, because the check was to stay small.

Limits of the second round: `devkit get-context docs` failed in the copy, because one instruction had been replaced
there without a sync. The reader read the instruction files directly.

Limits of the first round: one reader per task set, on the session model, in copied documents, with written decisions
instead of real runs. Reader A searched the whole copy and also opened `MAT-feature-intent-check`, which holds the key
of similar questions, so A1 to A3 are weak evidence. Reader B did B2 and B3 in one context and read all documents
before the lookup. Both were told to read the docs context, so the check does not show that an agent loads the
instruction by itself. No reader of this round used the later corrections.
