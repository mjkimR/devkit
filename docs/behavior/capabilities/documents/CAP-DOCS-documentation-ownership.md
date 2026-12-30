---
id: CAP-DOCS-documentation-ownership
title: Documentation ownership and linked entries
summary: "Assigns one owner per normative statement and requires attribution for direct and cited Intent decisions. Routes readers to observable contracts, formal design, domain and operations documents and their supporting detail."
area: documents
status: active
usecases: []
entrypoints:
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/intent-writing.md
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md
---

# [CAP-DOCS-documentation-ownership] Documentation ownership and linked entries

## 1. Summary

A normative statement has one primary owner. The authority to change it depends on the governing human decision.
Domain meaning, current implementation design and operations
composition are distinct roles alongside architecture and behavioral contracts. All three have formal indexed Kinds and prefixes. `ADR-formal-role-document-identities` records the representation decision, and `ADR-area-scoped-design-bundles` the design bundle and domain area paths.

Scope: all
Applies: global/intent/documents-in-development

Scope: all
Applies: global/intent/docs-direction

Scope: all
Applies: global/intent/docs-steering

Scope: all
Applies: global/intent/docs-intents

Scope: all
Applies: global/intent/docs-decisions

Scope: all
Applies: global/intent/docs-invariants

Scope: all
Applies: global/intent/docs-behavior

Scope: all
Applies: global/intent/docs-capabilities

Scope: all
Applies: global/intent/docs-usecases

Scope: all
Applies: global/intent/docs-ux

Scope: all
Applies: global/intent/docs-system

Scope: all
Applies: global/intent/docs-domain

Scope: all
Applies: global/intent/docs-architecture

Scope: all
Applies: global/intent/docs-designs

Scope: all
Applies: global/intent/docs-reference

Scope: all
Applies: global/intent/docs-materials

Scope: all
Applies: global/intent/docs-knowledge

Scope: all
Applies: global/intent/docs-background

Scope: all
Applies: global/intent/docs-development

Scope: all
Applies: global/intent/docs-operations

Scope: all
Applies: global/intent/docs-work

Scope: all
Applies: global/intent/docs-roadmap

Scope: all
Applies: global/intent/docs-proposals

## 2. Scope & Boundary

- **In-Scope**: shared semantic ownership, authority to change individual commitments, architecture overlap and question-specific formal design, domain and operations navigation.
- **Out-of-Scope**: identity/index/placement grammar (`CAP-DOCS-document-model`), search
  (`CAP-DOCS-document-search`), lookup (`CAP-DOCS-document-lookup`) and namespaces (`CAP-DOCS-namespaces`).
  Delivery integration belongs to `CAP-DLV-delivery-workflows`; viewer reading belongs to `CAP-VIEW-repository-viewer`.

## 3. Business Rules & Policies

### 3.1 Ownership

1. **Unique authority**: Authors MUST assign each normative statement one primary owner.
2. **Orientation**: WHEN repeating a concise non-normative summary, authors SHOULD cite its authoritative owner.
3. **Transfer**: WHEN transferring a normative statement, authors MUST remove or replace the previous normative
   restatement in the same change while naming the receiving owner.
4. **Role separation**: Authors MUST retain domain meaning, implementation design and operations composition as
   distinct responsibilities without imposing a fixed authoring order.
5. **Fact-type routing**: Authors SHOULD route each fact by its type to the owner in the table below; a fact with two
   parts splits between the owners named. An order or tie-break a consumer can observe is a rule of the capability or
   invariant document that owns the subject; an internal order is design. The docs bundle's `living-spec-writing`
   instruction carries the same rows for agents.

| Fact type | Owner |
| --- | --- |
| Which states, results or changes are allowed: conditions, precedence, defaults, limits, order or tie-break | Invariant document of the subject; without one, the capability |
| Purpose and scope of a feature, its interface and how it presents a result | Capability |
| That a code is raised, and when, as a guarantee | Capability rule; trigger condition, level and fix in a reference code table |
| Command, flag, API, configuration key or payload field syntax | Reference; the capability lists the interface |
| Data that a later run, another process or another tool reads back: location pattern, encoding, fields, example | Design datasheet; a format consumers author or parse is also a capability interface |
| How an ID, key, hash, token or name is derived | Design; what the identity means belongs to the domain model |
| Local mechanism, internal processing order, algorithm, pseudocode or worked example | Design, or the source alone |
| Concept meaning, identity and relationships, and what each lifecycle state means | Domain model; glossary for terms |
| Lasting technical rationale and rejected alternatives missing elsewhere | ADR |
| Recurring human decision, scope, reason, accepted cost and freedoms | Intent record as the original or a summary governed by its cited decision |
| Measurement, experiment or assumption | Materials |
| Reusable internal or external finding or term in a specific sense | Knowledge page or topic glossary entry |
| Actor goal, scenario and success contract | Use case |
| Human interface element and interaction | UX |
| System structure, interactions, deployment and architectural constraints | Architecture |
| Symptom and evidence routed to an existing action owner, and normal-state observation | Operations |
| Executable recovery steps and permissions | The existing instruction, playbook, advisory or executable owner |
| Contributor development activity | Development guide |

6. **Operational authority**: Operations compositions MUST route actions to their existing owners rather than
   introduce duplicate recovery procedures or permissions.
7. **Observable contract**: A capability SHOULD state its purpose, its scope, the invariant documents it follows and
   the interface a consumer can rely on: commands, inputs, output formats and codes. For a subject without an
   invariant document it SHOULD also state the behavior rules. It SHOULD leave out implementation pseudocode, internal
   algorithm steps, formats only the implementation reads back and paragraphs another document owns, routing them by
   `CAP-DOCS-documentation-ownership#fact-type-routing`. The docs bundle's `capability-writing` instruction ("What
   Stays Out") and capability template carry this guidance; no check enforces it.

Domain meaning supplies a conceptual basis; it is not a prerequisite document layer. Design may include diagrams,
examples and numerical datasheets as the question needs. Document length and numerical content do not route ownership.

8. **Rule or presentation**: WHEN a subject has an invariant document, authors MUST put a statement into it if
   changing the statement changes which states or results are allowed, and into the capability if it changes only how
   a result is presented (`ADR-invariant-documents`).
9. **Complete subject**: WHEN a change creates an invariant document for a subject, the same change MUST move every
   behavior rule of that subject into it and remove the previous statements. A subject that has not moved stays in its
   capabilities.
10. **Moved citations**: WHEN a rule moves to another document, the same change MUST update every citation of its old
    ID in current documents, accepted ADRs, tests, bundle text and source comments. Completed specs and materials stay
    as written. The spec that moves the rule lists the old and new IDs.
11. **Meaning and change**: A domain document MUST own what a concept or state means and how concepts relate. An
    invariant document MUST own which changes are allowed. IF no domain document defines the states of a subject, THEN
    its invariant document defines them; otherwise it cites the definition.
12. **Knowledge senses**: Authors MUST keep each verified, reusable sense in one Knowledge page or topic glossary entry, whether the finding comes from internal or external sources.
13. **Adoption boundary**: WHEN a project adopts or narrows a sense, authors MUST cite the project owner of that decision.
14. **Promotion**: WHEN moving an entry to a page, authors MUST transfer the explanation and evidence and repair current citations in the same change.

Keep raw evidence in Materials without requiring a judgment about need or reuse at collection.
Check the supporting passages and limits before reusing a claim (`ADR-knowledge-evidence-scope`). Preserve conflicting observations with separate limits.
Keep project definitions in the domain model or project glossary. Retire an entry key with its sense.
A historical reference may retain the old spelling.

#### 3.1.1 Authority to change a commitment

The statement's owner tells a reader where to edit. The human decision and its limits determine who
may change what the statement protects (`ADR-human-decision-authority`). A background summary, glossary
entry or UX register can point to that decision. Its location confers no authority.

1. **Steering values**: WHEN recording a human priority for a project or package, authors MUST distinguish
   it from background by stating who set it, where it applies, its precedence in conflicts and the
   discretion it grants over risk and cost.
2. **Package discretion**: WHEN applying a package choice, agents MUST preserve project commitments
   except where the project explicitly leaves that choice to the package.
3. **Authority at the owner**: WHEN a commitment leaves its basis unclear, authors MUST identify the
   applicable decision, delegated limits or premises at the statement's owner, regardless of document kind
   or location.
4. **Protected changes**: WHEN a change alone or together with earlier changes would alter a protected
   outcome or freedom, agents MUST preserve the last applicable human decision unless the responsible
   person explicitly authorizes that particular effect and its extent.
5. **Ordinary choices**: WHERE a reversible choice stays within the agreed task, commitments and delegated
   exposure, agents MAY choose or revise the means without another decision.
6. **Derived consequences**: WHEN relying on an inference, agents MUST show why the conclusion follows
   from the applicable premises and reassess it whenever a premise changes.
7. **Unresolved authority**: IF conflicting or insufficient evidence leaves a change to a commitment or
   exposure unjustified, THEN agents MUST refer only the unresolved effect to the responsible person
   with the governing limits, affected parties, cost and options for reversal.
8. **Temporary exceptions**: WHEN a person authorizes a one-off departure, authors MUST limit its record
   and application to the approved task, effect and duration.
9. **Lasting revisions**: WHEN a person explicitly changes a commitment for future work, authors MUST
   update the governing choice and affected contracts at their respective owners under the applicable
   revision procedure.
10. **Settled trade-off**: WHEN a choice falls within the situation of an Intent record whose source is in force, agents
    MUST apply its priority and accepted cost without asking for the same decision again, also when no example names the
    case.
11. **Reasons to ask**: WHEN acting on a trade-off that an Intent record covers, agents MUST limit questions about it to a
    change of the commitment (`CAP-DOCS-documentation-ownership#protected-changes`), an unresolved conflict
    (`CAP-DOCS-documentation-ownership#unresolved-authority`) and a choice that the record does not settle and
    `CAP-DOCS-documentation-ownership#ordinary-choices` does not leave to them.
12. **Source before record**: IF an Intent record differs from the human decision it cites, or a later decision replaces
    that one, THEN agents MUST follow the decision in force and correct the record.
13. **Missing source**: IF the source of an Intent record cannot be found, THEN agents MUST follow the current rules,
    report the gap and leave the commitment unchanged.
14. **Sourced statements**: WHEN recording a recurring human choice, authors MUST identify the decision maker and
    explicit decision in `Basis` directly or cite the governing source for each part.
    State scope, priority, reason, accepted cost, freedoms and the basis of revisions as given.
    Mark missing limits as unstated. Illustrations, inferences and gate policy confer no human authority.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`.
15. **No repeated confirmation**: WHERE every such statement has a source, agents MAY add or correct an Intent record
    without asking the person to confirm it.
16. **Kept answer**: WHEN the responsible person settles a trade-off for later cases, the agent that received the answer
    MUST keep it in Intent before its task ends, even without another change, an ADR or a surviving work log.
17. **Scope in the question**: WHEN asking a person to settle a trade-off that can come back, agents SHOULD name in each
    option the cases it covers.
18. **Evidence for applicability**: WHEN citing a human decision as authority for an effect, agents MUST
    ground the claim in the original clause in force for the affected actor, entry and scope.
19. **Limits of a negative finding**: WHEN reporting that no decision applies, agents MUST limit the
    conclusion to the scope whose owners, sources and relevant exceptions they verified.
20. **Reconciling drift**: WHEN the applicable decision settles a disagreement between code and documentation,
    agents authorized to make the correction MUST repair the stale document or the code that violates the
    decision without asking the person to decide again (`ADR-reconcile-settled-intent`).

21. **Technical rationale**: Unless a specific revision or exception procedure requires a record, authors SHOULD
    reserve ADRs and PADRs for durable technical rationale missing from current contracts and Intent, such as
    costly reversal, a cross-cutting trade-off or a rejected alternative likely to recur.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py`.

Scope: all
Applies: global/intent/recurring-decisions

Scope: all
Applies: global/intent/documentation-drift

A clear clause reference suffices. When a subject transfers, its rules and their bases travel together.
An existing decision can authorize a particular effect. A plan approval, gate policy or passing model
alone cannot establish permission to remove a protected choice. Independent work can continue.
A temporary exception retains any applicable ADR requirement.

### 3.2 ARCH boundary

1. **System responsibility**: Authors SHOULD keep system structure, system interactions, deployment, architectural
   constraints, cross-cutting technical concepts, quality scenarios and risk in architecture.
2. **Local mechanism**: Authors SHOULD place local implementation mechanisms in design unless the statement
   itself establishes a system responsibility or architectural constraint.

### 3.3 Formal roles and useful detail

1. **Formal standing**: Authors MUST give independently maintained design, domain and operations Markdown its own
   DESIGN, DOMAIN or OPS ID and canonical path in the corresponding global or registered package docs root: a design
   bundle `system/designs/<area>/DESIGN-<slug>/design.md`, a domain file `system/domain/<area>/DOMAIN-<slug>.md` or a flat
   operations file `reference/operations/OPS-<slug>.md` (`CAP-DOCS-document-model`, `RULE-id-convention`).
2. **Independent usefulness**: Before writing, authors SHOULD settle the one reader question a document answers and
   split or drop a document that has none. The document SHOULD open with the problem it answers (the problem the
   mechanism solves, the concepts readers confuse or the observed symptom) with no question section or label
   (`ADR-formal-document-structure`). A design SHOULD close with `## Authority boundary`, naming the
   rules it explains and their owners by full ID, also when the body cites them inline, and `## Update triggers`. A
   domain or operations document SHOULD close with `## Update triggers`, preceded by `## Authority boundary` only for
   owners its table and body do not name and what the document or its evidence cannot conclude. A boundary SHOULD
   NOT state that the document transfers no normative statement or owns no recovery, since
   `CAP-DOCS-documentation-ownership#operational-authority` and the closing paragraph of this section already say so.
   `## Update triggers` names the source changes that make the document stale, by public entry point, use case, field,
   code or capability section, and a command that rechecks a worked example when there is one. A route to another
   document belongs in the body or `related_*`, not in a closing; an operations fallback for evidence that matches no
   row belongs under `## Routing` (`ADR-formal-document-structure`). An independent detail, worked example or datasheet
   has its own question/update seam and formal peer ID.
3. **Supporting artifacts**: A design's parent-owned support MUST live inside its bundle beside `design.md`, at any
   depth; domain and operations support MUST live under `<PARENT-ID>/artifacts/` beside the parent file, with one
   canonical same-kind parent in the same root. Supporting Markdown MUST be ID-free and name that parent;
   non-Markdown files need no fake identity. Independent detail is a peer bundle or file with its own ID; design
   bundles never nest. An alias does not authorize an orphan old-ID subtree or bundle (`RULE-id-convention`).
4. **Maintenance**: WHEN renaming, moving areas or roots, splitting or reclassifying content, authors MUST retain one
   canonical support owner and repair ordinary links; an area move keeps the ID and updates `area`; a cross-kind
   predecessor remains retired with its replacement named. A document folded into another of the same kind is
   deleted, and the receiving document keeps the folded ID in `aliases`. Authors SHOULD regenerate a support artifact
   only when its actual source changed, and SHOULD inspect a support file's other users before moving or removing it,
   keeping every retained artifact under one live or retired canonical parent or in historical materials with its
   provenance. WHEN retiring a design, domain or operations document, authors SHOULD keep its source provenance and
   write removed source coordinates only in explicitly historical prose with the source commit.
5. **Navigation**: Authors SHOULD use selected full-ID links or typed related_* lists for the reader's question;
   no reciprocal registry, all-pairs links, whole-layer prerequisite or fixed hop count is required.
6. **Datasheets**: WHEN a mechanism writes data that a later run, another process or another tool reads back, its
   design SHOULD carry a datasheet stating the location pattern, encoding, fields or layout, identity derivation,
   ordering and one example. No section is required, because no check can tell a datasheet from prose.

Domain owns conceptual knowledge alongside structure and contracts. Design owns implementation explanation,
examples and datasheets. Operations selects existing diagnosis/action owners from evidence and normal-state
observations; it does not gain their recovery authority. A normative behavioral statement keeps its existing owner
unless transferred explicitly under §3.1.

## 4. Interfaces & Data Contracts

The docs bundle supplies the templates and writing instructions. Formal nodes participate directly
in index/list/search/resolve/refs with `CAP-DOCS-document-model` identity and typed relation rules. Semantic ownership,
source agreement and ordinary artifact/source link destinations are Review only; applicable structural rules do
not prove those semantic or ordinary-link properties.
