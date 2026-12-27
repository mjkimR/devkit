---
id: ADR-formal-document-structure
title: "Open formal documents with the problem and close with maintenance triggers"
summary: "For design, domain and operations documents, we state the problem first and close with applicable limits and update triggers to avoid repeating the body, accepting review of focus without a question section."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-problem-first-formal-document-openings
  - ADR-formal-document-closings
supersedes: [ADR-linked-domain-relationship-views]
---

# [ADR-formal-document-structure] Open formal documents with the problem and close with maintenance triggers

## 1. Context & Problem Statement

A question heading often repeats the summary. Design, domain and operations documents each serve one reader
question, but readers need different information at the end. A stock disclaimer or a repeated list of owners
hides the circumstances that require an update.

## 2. Decision Drivers

- Each opening sentence adds information beyond `summary`.
- A document stays focused on one reader question.
- Templates, writing instructions and the capability state one consistent shape.

- Every closing sentence holds a fact the frontmatter, the table and the body do not.
- A section name predicts its content, so body facts stay in the body.
- A shared authoring step has one owner.

## 3. Considered Options

### Problem-first formal document openings (ADR-problem-first-formal-document-openings)

1. **Keep the question section.** No change, but the duplication stays and the operations template remains the
   exception.
2. (selected) **Problem-first opening with a scoping step.** The body opens with the problem per kind; settling the one
   question becomes an authoring step in the writing instruction.
3. **No opening section.** Rely on `summary` and start with the mechanism, concepts or symptom table. A document
   read without its frontmatter then has no framing.

### Formal document closings state limits and update triggers (ADR-formal-document-closings)

1. **Keep both sections and tighten the comments.** Least churn, but a required section with nothing new to say
   still invites a stock sentence.
2. (selected) **Narrow both sections and state shared steps once.** The boundary keeps only limits and owners the body lacks,
   and `## Update triggers` keeps only the source changes that make the document stale; shared steps move to
   `living-spec-writing`.
3. **Drop both sections.** The update trigger, which nothing else records, would be lost or scattered.

## 4. Decision Outcome

### Opening

- A formal design, domain or operations document opens with the problem it answers: the problem the mechanism
  solves (design), the concepts readers confuse (domain) or the observed symptom (operations). It has no
  question section or label; at most one sentence of the problem statement is phrased as a question.
  (ADR-problem-first-formal-document-openings) → `CAP-DOCS-documentation-ownership` §3.3 Independent usefulness
- Before writing, the author settles the one reader question the document answers and splits or drops a document
  that has none. (ADR-problem-first-formal-document-openings) → `CAP-DOCS-documentation-ownership` §3.3
  Independent usefulness

### Closing

- A formal design document closes with `## Authority boundary` and `## Update triggers`; a domain or operations
  document closes with `## Update triggers`, preceded by `## Authority boundary` when it has content.
  (ADR-formal-document-closings) → `CAP-DOCS-documentation-ownership` §3.3 Independent usefulness
- A design's authority boundary names the rules it explains and their owners by full ID, also when the body
  cites them inline. A domain or operations boundary names only owners its table and body do not name, and what
  the document or its evidence cannot conclude, and is omitted when nothing remains. No boundary states that the
  document transfers no normative statement or owns no recovery. (ADR-formal-document-closings) →
  `CAP-DOCS-documentation-ownership` §3.3 Independent usefulness
- `## Update triggers` names the source changes that make the document stale, by public entry point, use case,
  field, code or capability section, and a command that rechecks a worked example when there is one. Each route
  a next-read sentence held stays in the body or in `related_*`; an operations fallback for evidence that
  matches no row belongs under `## Routing`. (ADR-formal-document-closings) → `CAP-DOCS-documentation-ownership`
  §3.3 Independent usefulness
- `living-spec-writing` states the authoring steps the three kinds share, the scoping step included; each kind's
  writing instruction keeps only its path, lead focus, body sections, closing and support location.
  (ADR-formal-document-closings)

Supersedes in part `ADR-linked-domain-relationship-views`: the clauses that an entry gives its question, authority boundary and next useful step. Its relationship overview remains.

## 5. Consequences

- Good: the opening carries new information; the three kinds share one opening and closing shape.
- Bad: the question is no longer visible to a reviewer, who checks focus against the scoping step instead.
- Neutral: no rule checks sections; Review keeps judging semantic usefulness as before.

- Good: closings shrink to facts a reader acts on, and misplaced routing and owner lines return to the body.
- Bad: a reader who wants a "what next" pointer follows `related_*`, the table or a body link instead of a closing
  line, and a domain or operations document may end without a boundary.
- Neutral: no rule checks sections; Review keeps judging whether a closing sentence adds a fact.

## 6. Confirmation

Compare the design, domain and operations templates and instructions with
`CAP-DOCS-documentation-ownership#independent-usefulness`. Review only for a focused lead, the boundary
appropriate to the document and actionable triggers.
