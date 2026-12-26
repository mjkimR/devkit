---
id: ADR-invariant-documents
title: Collect behavior rules in invariant documents
summary: For behavior rules scattered over capabilities that share state, we add an INV document kind that owns every rule of one subject, to make gaps and conflicts visible, accepting a second place to look beside the capability.
proposal: SPEC-invariant-documents
supersedes: [ADR-capability-rule-ids, ADR-rule-references, ADR-docs-root-archive-placement, ADR-living-spec-lifecycle-status]
status: accepted
created_at: 2026-12-25
---

# [ADR-invariant-documents] Collect behavior rules in invariant documents

## 1. Context & Problem Statement

A capability owns both the behavior rules and the interface of one feature. Features that share state therefore each
state part of the same rules. The rules of who owns a backlog request stand in five capabilities, one instruction and one
design (`MAT-invariant-documents-evidence` section 1). No document shows them together, so a missing or conflicting rule
stays unnoticed. Collecting them for a trial exposed open cases and disagreements between the sources
(`MAT-invariant-documents-trial`).

## 2. Decision Drivers

- A missing or conflicting rule must be visible in one place.
- Each statement keeps one owner.
- A project can adopt the layer for one subject at a time, or not at all.
- Rule IDs, evidence and citations keep one mechanism.

## 3. Considered Options

- **A. A document kind `INV` per subject, beside capabilities (selected)**: all rules of a subject in one document that
  several capabilities follow. A reader of a capability has a second document to open.
- **B. Keep the rules in capabilities and cite the owner**: no new kind. Rules of one state stay spread, and no document
  can be checked for completeness.
- **C. Invariant documents below a capability**: short paths. A subject that several capabilities share has no place.
- **D. Put lifecycle rules into domain documents**: an existing kind. It mixes the meaning of a state with the rules for
  changing it, and domain documents have no rule IDs.
- **E. Keep the rules in capabilities and put a model beside them that cites their IDs**: finds missing decisions without a
  new kind. The rules of one state stay in several documents, and a person who changes one sees the others only through
  the model. This is the fallback if the kind is retired.

## 4. Decision Outcome

Chosen option: A, because only one document per subject can show that a rule is missing (first driver), and the fallback to
capabilities keeps adoption gradual.

1. An invariant document owns every behavior rule of one subject and lives at `<docs-root>/direction/invariants/<area>/INV-<slug>.md`.
   → `CAP-GOV-spec-rules` the **Invariant path** draft (MUST).
2. A subject moves completely and in one change; a subject that has not moved stays in its capabilities.
   → `CAP-DOCS-documentation-ownership` the **Complete subject** draft (MUST).
3. A statement belongs to the invariant document if changing it changes which states or results are allowed, and to the
   capability if it changes only the presentation.
   → `CAP-DOCS-documentation-ownership` the **Rule or presentation** draft (MUST).
4. A capability lists the invariant documents it follows; an invariant document lists no follower.
   → `CAP-DOCS-document-model` the **Followed invariants** draft (MAY).
5. Domain documents own the meaning of concepts and states, invariant documents the allowed changes (user).
   → `CAP-DOCS-documentation-ownership` the **Meaning and change** draft (MUST).
6. Rules of an invariant document have IDs, markers, citations and evidence as capability rules have.
   → `CAP-DOCS-document-model` the **Rule-bearing kinds** draft (MUST).
7. A moved rule gets a new ID without an alias, and its current citations change with it.
   → `CAP-DOCS-documentation-ownership` the **Moved citations** draft (MUST).
8. `devkit docs show` names the followed documents and prints none of their rules (user).
   → `CAP-DOCS-contract-evidence` the **Followed invariants in the lookup** draft (MUST).

Supersedes in part `ADR-capability-rule-ids`: clauses 1 and 4, that only capability documents have rules and that a rule ID starts with a capability ID.

Supersedes in part `ADR-rule-references`: clauses 1 and 4 to 8, that only the `CAP` prefix takes a fragment and that rule records, `resolve`, `refs`, their errors and the rule ID check cover capability rules only.

Supersedes in part `ADR-docs-root-archive-placement`: the clauses that list seven Living Spec kind directories and eight archivable directories; `invariants/` joins both lists.

Supersedes in part `ADR-living-spec-lifecycle-status`: the clauses that list the seven kinds with the statuses `planned`, `active` and `retired`; invariant documents join them.

Clause 8 of `ADR-capability-rule-ids`, no rule alias, stays in force and decides clause 7.
`ADR-documentation-ownership-and-linked-design-entries` stays in force: each statement still has one owner, and the routing
table that names the owners is a capability rule.

## 5. Consequences

- Good: a reader or a model can check one document for missing and conflicting rules.
- Good: a project without invariant documents changes nothing in its documents.
- Bad: the `shared-backlog` instruction gains the settled rules (user), so agents in every project with the docs bundle
  follow them, also without an invariant document.
- Bad: `INV-` becomes a document prefix in every project. A code span such as `INV-1001` stays plain text, because an ID
  needs a letter in its first word. A code span such as `INV-ACME-7` is reported as an unresolved ID.
- Bad: a frontend test source that declares its capabilities cannot link a rule of an invariant document.
- Bad: an agent that works on a capability opens one more document. The trial found no gain in answers.
- Bad: moving a subject costs a review against every source. Eight of 54 rules differed from their sources in the trial.
- Bad: bundle text may not cite a project's documents, so an instruction that states the same rules stays a second place. In
  the trial this holds for 79 of 210 rules. A review compares both when either changes.
- Follow-up: after three subjects, or six months after delivery if that comes first (user), compare the gaps found with the rules that appeared outside their document. If no gap
  was found and rules keep appearing in both kinds, retire the kind.

## 6. Confirmation

`RULE-id-convention`, `RULE-capability-rule-ids` and `RULE-document-reference` check paths, rule IDs and citations. Whether
a statement stands in the right kind and whether a subject moved completely is review only.
