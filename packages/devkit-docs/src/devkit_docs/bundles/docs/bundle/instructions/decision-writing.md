---
name: decision-writing
description: Read before writing or editing an ADR (docs/direction/decisions/) or a proposal's PADR. Defines when a decision warrants one, the Y-statement summary, context, options, outcome clauses with their restatement trace, consequences, the Confirmation section and supersession.
---

# Decision Writing

An ADR records one decision and its reasons. Start from the `decision` template; a PADR has the same sections.

## When to Write

Apply the same test to an ADR and to a PADR. Keep any record the project's revision or exception procedure
requires, including a supersession when changing an accepted ADR decision.

Otherwise write one only for lasting technical rationale that current contracts and Intent leave unexplained.
Ask what a future maintainer would need to reconsider a decision that is costly to reverse, a cross-cutting
trade-off or a rejected alternative that future maintainers would revisit. Counting options, changed files or packages cannot decide this.

Keep a recurring human answer by `intent-writing`. Keep a local choice in the selected development approach's
work record. If both Intent and an ADR apply, link the technical reason to the choice without repeating the answer.

## Summary

- Write `summary` as a compact Y-statement within the 300 characters of `RULE-document-summary`:
  "For <context or concern>, we <decision>, to <achieved quality>, accepting <downside>."
- Name the decision, not the topic: "we keep terminology in `living-spec-writing`", not "terminology placement".

## Sections

- **Frontmatter**: state status, date and whole supersession only in `status`, `created_at` and `superseded_by`.
  Write no Status, Date, Deciders or Involved Components line in the body; cite an involved document by ID where the
  body discusses it.
- **Context & Problem Statement**: the forces that require a decision: constraints and the current failure or cost,
  and any recurring cost or lock-in the current state carries. Leave out how the problem was discovered.
- **Decision Drivers**: one line per criterion the options are judged by. Weigh reversibility, structural coherence
  and recurring cost against immediate cost beside the immediate need, naming only those that bear on the decision.
- **Considered Options**: one or two lines per option with its main trade-off against the drivers; mark the selected
  option `(selected)`. Include keeping the current state when it was viable. When both a minimal change and a
  structural change are viable, include both.
- **Decision Outcome**: the chosen option first, then the reason tied to named drivers, in the clause format of
  Decision Outcome Clauses.
- **Consequences**: positive, negative or risks, and follow-ups; a follow-up names what triggers it.
- **Confirmation**: how compliance is checked: a rule ID, a test path, a review step or the restating IDs of
  Decision Outcome. Write "Review only" when no check exists, so the gap stays visible.

## Decision Outcome Clauses

Capabilities, invariant documents and architecture documents state the lasting rules; the ADR records what was decided and why.

- Write one list item per clause, as a declarative sentence without an RFC 2119 keyword.
- End a restated clause with `→` and the backticked ID of the section or rule that holds it.
  Example: Exports write UTF-8. → `CAP-<AREA>-<slug>#<rule-slug>`
  For architecture give the document ID and section. Put context and other citations before the arrow.
  Leave no trailing prose or IDs after the target, including on continuation lines.
  Keep MUST, SHOULD and MAY in the capability, invariant or architecture. Existing keyword traces remain valid.
- If a proposal drafts the restating rule in an existing document, write the document's backticked ID followed by the
  draft's bold name: "Exports write UTF-8. → `CAP-<AREA>-<slug>` the **UTF-8 exports** draft." Replace it with
  the rule's backticked trace once the rule is written.
- If a proposal plans a restating document that does not exist yet, name its ID as plain text followed by "(planned)";
  replace it with the backticked trace once the document exists and restates the clause. Mark no trace "(planned)"
  whose document exists.
- Leave the trace off a clause that no document restates; it records rationale or context only.
- If the restating document and the ADR differ, follow the restating document for the current rule and its strength.

## Supersession

- A decision that replaces an earlier ADR names it in `supersedes` and says in Decision Outcome which clauses it
  replaces.
- Set the earlier ADR to `status: superseded` with `superseded_by` only when the new decision replaces all of its
  in-force decisions; a superseded ADR leaves browsing and search.
- Otherwise the earlier ADR stays `accepted`, without `superseded_by`, and gains one line per partial superseder,
  below its heading or at the affected statement: "Superseded in part by `ADR-<new>`: <the replaced clauses>."

For each earlier ADR that is not superseded, write one statement in Decision Outcome, as its own paragraph or list item:

```markdown
Supersedes in part `ADR-<old>`: <the replaced clauses>.
```

The earlier ADR's pointer repeats the statement text, code spans included; only whitespace may differ.
Keep the statement free of trace, source citation, nested list and relative link. For a whole replacement, use
the same statement naming every decision, then set the earlier ADR superseded after handoff; the statement may stay.
