---
id: PROP-human-decision-authority-target
title: Authority to change a documented commitment
status: draft
proposal: PROP-human-decision-authority
created_at: 2026-12-25
targets:
  - file: docs/capabilities/documents/CAP-DOCS-documentation-ownership.md
---

# [Blueprint] PROP-human-decision-authority

## 1. System Capabilities Plan

### `CAP-DOCS-documentation-ownership`

Extend the summary and scope to distinguish the person who controls a change from
the document that states a rule. Append these drafts under a separate heading
after Ownership. Existing routing and transfer rules remain in force.

1. **Steering values**: WHEN recording a human choice of project or package values, authors MUST distinguish it from background by stating who sets it, where it applies, its priority in conflicts and the discretion it grants over risk and cost.
2. **Package discretion**: WHEN applying a package choice, agents MUST respect project commitments except to the extent that the project explicitly leaves that choice to the package.
3. **Authority at the owner**: WHEN the authority to change a commitment is unclear from its text, authors MUST identify at its owner the applicable decision, delegated limits or premises for the particular statement, independent of its location or document kind.
4. **Protected changes**: WHEN a change alone or together with earlier changes would alter a protected outcome or freedom, agents MUST preserve the last applicable human decision unless the responsible person explicitly authorizes that particular effect and its extent.
5. **Ordinary choices**: WHERE a reversible choice stays within the agreed task, commitments and delegated exposure, agents MAY choose or revise the means without another decision.
6. **Derived consequences**: WHEN relying on an inference, agents MUST show why the conclusion follows from the applicable premises and reassess it when a premise changes.
7. **Unresolved authority**: IF evidence conflicts or fails to justify a change to a commitment or exposure, THEN agents MUST refer the unresolved effect to the responsible person with the governing limits, affected parties, cost and options for reversal.
8. **Temporary exceptions**: WHEN a person authorizes a one-off departure, authors MUST limit its record and application to the approved task, effect and duration.
9. **Lasting revisions**: WHEN a person explicitly changes a commitment for future work, authors MUST update the governing choice and affected contracts at their respective owners under the applicable revision procedure.

## 2. Use Cases Plan

No actor workflow, command or screen changes. Use `MAT-authority-cases` as a review
exercise. Compare the two readers' answers about scope, authority and permitted action.
Require each to distinguish the protected choice from the derived consequence under
both owners and to leave unrelated delegated work free to proceed.

## 3. Architecture & Decision Impact

Promote `PADR-human-decision-authority` through the normal handoff and replace its draft
traces when the capability rules are written. It adds a semantic distinction.
`ADR-steering-documents` and `ADR-namespace-steering-directories` still govern
background discovery. No file acquires decision authority through that mechanism.

An architecture search for Steering, decision authority, human-held and delegated
choices, decisions or authority found the mission citation in `ARCH-01-introduction-and-goals`,
bundle ownership in `ARCH-05-2-components` and lifecycle roles in `ARCH-04-delivery-strategy`.
These keep their scope. `ARCH-04-2-delivery-policy` still separates gate policy from
human consent. No architecture edits.

## 4. Development Conventions & Governance

In the docs bundle's `instructions/living-spec-writing.md`, teach an author to
identify the actual change and its basis at the existing owner. Illustrate one mixed
case and one scoped exception. A full ID and clause or a stable reference to a
human decision can suffice. A summary or glossary entry alone cannot. Explain
how to check the project grant before a package restriction. Refer to existing
decision revision guidance for durable policy changes. Keep schema, listing, search,
delivery procedures, feature dependencies and enforcement unchanged.

## 5. System Before & After Comparison

`CAP-DOCS-documentation-ownership#unique-authority` identifies where to edit.
After this change the reader can also determine whether an edit changes a human
decision. Review the cases with an ordinary link first. Add explanation only where
that link fails to distinguish authority. Run `devkit rules check` and check
the delivered docs instruction against the capability by inspection.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Source and judgment | Verification |
| --- | --- | --- |
| Domain | The distinction concerns permission to revise prose. Request identity and lifecycle in `DOMAIN-delivery-relationships` remain unchanged. The ownership capability defines the authoring rule. | Compare the pause and return cases with `CAP-DLV-adaptive-development`. |
| Design | No new format, index or lookup. `CAP-DOCS-document-model#steering-documents` retains the background file contract. `DESIGN-proposal-handoff` keeps its pickup evidence. | Check unchanged frontmatter and absence of a second record for the decision. |
| Operations | The guidance introduces no incident, recovery command or change to the action owner. `CAP-DOCS-documentation-ownership#operational-authority` still routes readers to existing procedures. | Check that reasoning about a disputed end grants no authority to repair the record. |
