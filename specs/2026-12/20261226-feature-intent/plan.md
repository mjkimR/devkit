---
id: PLAN-feature-intent
spec: SPEC-feature-intent
---

# Technical Plan: `SPEC-feature-intent` Record Intent for recurring feature trade-offs

## 1. Constitution & Invariant Review

None in conflict. `ADR-intent-records` is accepted and holds the decision. `ADR-human-decision-authority` stays the basis
for who may change a commitment; the new rules cite its rules and change none. `ADR-purpose-grouped-docs` and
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

Pending; task 3 records the result here.
