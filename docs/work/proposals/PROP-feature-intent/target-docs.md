---
id: PROP-feature-intent-target
title: Target Living Spec Structure for PROP-feature-intent
status: draft
proposal: PROP-feature-intent
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/reference/background/glossary.md
  - file: docs/reference/development/reference/docs.md
---

# [Blueprint] PROP-feature-intent: Target Living Spec Structure

`PADR-intent-records` becomes the ADR. Current rules stay; every draft below is new.

## 1. Capability rule drafts

### `CAP-DOCS-document-model`

Append to "Purpose and direction" in section 3.1:

1. **Intent record form**: An Intent record MUST be a Markdown file without an `id`, with `title` and an English
   `summary` in its frontmatter, one subject declaration and the sections `Situation`, `Priority`, `Left open`,
   `Ask first` and `Examples` (`CAP-DOCS-document-model#direction-placement`).

### `CAP-DOCS-documentation-ownership`

Append to section 3.1.1, "Authority to change a commitment":

1. **Settled trade-off**: WHEN a choice falls within the situation of an Intent record, agents MUST apply its priority
   and accepted cost without asking for the same decision again, also when no example names the case.
2. **Reasons to ask**: WHEN acting on a trade-off that an Intent record covers, agents MUST limit questions about it to a
   change of the commitment (`CAP-DOCS-documentation-ownership#protected-changes`), an unresolved conflict
   (`CAP-DOCS-documentation-ownership#unresolved-authority`) and a choice that the record does not settle and
   `CAP-DOCS-documentation-ownership#ordinary-choices` does not leave to them.
3. **Missing source**: IF the source of an Intent record is missing or superseded, THEN agents MUST follow the current
   rules, report the gap and leave the commitment unchanged.
4. **Sourced statements**: WHEN writing or changing an Intent record, agents MUST write only priorities, costs and
   freedoms that an accepted decision or an explicit decision of the responsible person states, name that source and
   leave their own inferences out.
5. **No repeated confirmation**: WHERE every such statement has a source, agents MAY add or correct an Intent record
   without asking the person to confirm it.
6. **Kept answer**: WHEN the responsible person settles a trade-off for later cases, the change that acts on the answer
   MUST record it at its owner.
7. **Scope in the question**: WHEN asking a person to settle a trade-off that can come back, agents SHOULD name in each
   option the cases it covers.

Other changes:

- Add one row to the fact-type table of `CAP-DOCS-documentation-ownership#fact-type-routing`, and to its copy in the
  `living-spec-writing` instruction. `PROP-invariant-documents` splits the first row of the same table; both edits
  apply in either order.

| Fact type | Owner |
| --- | --- |
| Standing priority, accepted cost and protected choice of a trade-off that recurs | Intent record; the reasons stay in the ADR and the rules with their owners |

### `CAP-DOCS-docs-bundle`

Append to section 3.2:

1. **Intent writing**: The `docs` bundle MUST ship an `intent-writing` instruction and an `intent` template that cover
   drafting from sources, acting on a record and keeping a new answer.

Add `intent` to the template list of section 4.1.

## 2. Docs bundle

- `instructions/intent-writing.md` and `templates/intent.md` with the texts below; `bundle.toml` registers the
  instruction in the `core` preset.
- `AGENTS.md`: add `intent` to the template list.
- `living-spec-writing`: the table row above and one sentence in "Who can change a commitment?" that points to
  `intent-writing`. It repeats none of its rules.

### `instructions/intent-writing.md`

~~~markdown
---
name: intent-writing
description: Read before writing, changing or acting on an Intent record (direction/intents/ under a docs root), or asking a person to settle a trade-off that can come back. Defines sources, sections, when to proceed or ask and how to keep an answer.
---

# Intent Writing

An Intent record holds one trade-off that a person has settled and that features or tasks meet again, so that agents
act on it and the person is not asked twice. If one rule already gives the answer wherever the choice comes up, link
the rule and write no record. Decide yourself whether a record is worth writing.

## Act on a record

- Apply the priority to every case within `Situation`, also when no example names it. Do not ask again.
- Ask the responsible person only in these cases:
  - The change reverses the priority, passes the accepted cost or removes a choice left open, alone or together with
    earlier changes.
  - Governing decisions conflict and none states which comes first.
  - The record does not settle the choice, and the choice is not a reversible one within your task.
- If the source of a record is missing or superseded, follow the current rules, report the gap and leave the commitment
  unchanged.
- If a rule and its ADR differ, follow the rule and report the difference.
- Ask about the unresolved effect only, and continue independent work.

## Record what is already settled

1. Collect the sources: accepted ADRs and explicit decisions of the responsible person. From an ADR take the decision
   outcome and the accepted downside. Drivers explain them and set no priority of their own. A habit, a passing check or
   an agent's note is no source.
2. Write only what a source says and name it in `Basis`. If an ADR names no person, or a policy accepted it, cite the
   ADR and name no person.
3. If the sources state no bound for the cost, write "no bound stated". If they name no bearer, leave the bearer out.
   Do not ask for either unless the present work depends on it.
4. Leave out anything you infer and list it for the caller.
5. If every priority, cost and freedom has a source, add the record without asking for confirmation.

## Keep a new answer

1. In a question to the person, name any rule that an option departs from, and put the cases it covers into each option.
   If the choice can come back, offer an option for all later cases.
2. If the answer covers later cases, record it in the change that acts on it: widen or add one Intent record, and write
   an ADR when `decision-writing` calls for one.
3. If neither the question nor the answer names later cases, apply the answer to this task only. If the same choice
   comes back, ask once more with an option for all later cases.

## Sections

Start from the `intent` template at `direction/intents/<area>/<key>.md`. Keep the record short. Copy no rule; cite its ID.

- `Situation`: who is affected and when, wide enough for later cases that the decision covers.
- `Priority`: which goal comes first and the accepted cost.
- `Left open`: the freedoms that this trade-off touches, not everything the rules leave open.
- `Ask first`: the fixed sentence of the template, which follows from the priority and needs no source. Then name the
  changes most likely to cross it and any further case that a source reserves for the person.
- `Examples`: one ordinary case and one boundary case, each with the governing rule.

If priorities differ between two situations, write two records with the same `Subject` and different `Scope`. Leave
`Owning area` out when another source of the subject declares it, because a subject has one per docs root.

## Check

Run `uv run devkit docs choices --subject <key> --namespace <root> --text`. It lists the sections of the record and
reports a source in `Basis` that does not resolve. A feature that follows the record names it in its own declaration:
`Applies: global/intent/<key>#priority`. Check the rule IDs in the body yourself.
~~~

### `templates/intent.md`

~~~markdown
---
title: <Trade-off in a few words>
summary: Read before <the choice>; states <what is settled>.
---

# <Trade-off in a few words>

Subject: <subject-key>
Scope: <mode-key or all>
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-<slug>` <what it settles>. <Or: Set by <responsible person> in this record.>

## Situation

## Priority

## Left open

## Ask first

Ask <responsible person> before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples: <changes>.

## Examples

- Ordinary: <case and outcome> (`<rule ID>`).
- Boundary: <case where the priority stops> (`<rule ID>`).
~~~

## 3. Reference and glossary

- `docs/reference/development/reference/docs.md`, "Find applicable choices": name the `intent` template as the source of a
  direction record's declaration.
- `docs/reference/background/glossary.md`: one row, **Intent record**: an ID-free record of one settled trade-off that
  recurs, with its priority, accepted cost and open choices; excludes the reasons (ADR), the rules (capability or
  invariant document) and the agreed intent of one task. Owner: the ADR from `PADR-intent-records`.

## 4. Unaffected responsibilities

| Responsibility | Reason |
| --- | --- |
| Use cases | `UC-find-the-right-documents` describes the lookup, whose commands and output stay the same. |
| Architecture | `docs/system/architecture/` names direction documents nowhere. `ARCH-05-2-components` lists the docs bundle's instructions and templates only as kinds. |
| Domain | No identity or lifecycle changes. The term goes to the glossary. |
| Design | `DESIGN-choice-identity` already derives `<root>/intent/<stem>` from the path, and its update triggers do not occur. |
| Operations | No symptom or recovery action is added. |

## 5. Verification

- A bundle test finds the instruction and template in `docs:core` and reads a record made from the template with
  `devkit docs choices` without a warning.
- `uv run devkit rules check` passes for the changed documents.
- Review only: that agents ask only for the three reasons.
