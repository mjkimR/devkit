---
id: SPEC-knowledge-documents
title: Organize external knowledge and terminology by topic
summary: Give reusable external concepts and glossary entries stable references, evidence and limits alongside raw materials.
status: in-progress
created: 2026-12-28
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup, CAP-DOCS-document-search, CAP-DOCS-contract-evidence, CAP-DOCS-docs-bundle, CAP-DOCS-documentation-ownership, CAP-DOCS-namespaces, CAP-GOV-spec-rules]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-knowledge-documents] Organize external knowledge and terminology by topic

## 1. Problem Statement & Motivation


- **Preserved materials**: `docs/reference/materials/2026-12/20261228-knowledge-documents`
- Target Docs Blueprint: `PROP-knowledge-documents-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Agents need a consistent way to curate external terms, methods and patterns by topic.
A collection that requires keeping a separate index up to date would miss the goal.
Assumed: Readers need to trace each claim to its source and tell where the evidence ends.

### 1. Background & Hypothesis

An agent investigating a character's sliding feet can encounter *pivot* in a sprite export
or a machine manual. A short definition needs a citable context and a route back to the
passage that supports it. Longer methods need room for assumptions and counterexamples.

`CAP-GOV-spec-rules#materials` protects free-form research. `CAP-DOCS-document-model#steering-documents`
keeps project background ID-free and listed by summary. Neither supplies a checked address for
each external meaning. Keep both intact. Under `CAP-DOCS-documentation-ownership#unique-authority`,
project rules, glossary terms and adoption decisions stay at their existing owners.

## 2. User Stories

- **US-1**: As an agent debugging a symptom, I need the right sense and its limits even after an author edits its heading.
- **US-2**: As an author, I need to distinguish the source of a claim from the decision to adopt it.
- **US-3**: As a maintainer, I need to find every current reference affected by a promotion.

## 3. Non-Goals

- **Scope Excluded** — Ranking, term browsing, query expansion and collection workflows.
  `PROP-knowledge-retrieval` and `PROP-knowledge-curation` cover those questions.
- **Scope Excluded** — Bulk migration, changes to project authority, new project glossary entries,
  generated catalogs, external fetches during validation and agreement between independent sources.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Distinguish two senses of a term

Read `CAP-DOCS-namespaces` and `ADR-knowledge-entry-references` first. Given the two pivot
fixtures in different namespaces, an agent lists the selected topic plus applicable global results.
An unknown valid topic returns an empty page. At both roots, reject the topic `materials`
in paths and arguments before exemptions apply. A registered package of that name
still accepts an ordinary topic. Reject page names ending in `-template.md`.
Both full addresses resolve globally. Rename a heading
and confirm the same entry, path, line and evidence in text and JSON. A fenced example contributes
no entry. Duplicate IDs across roots and duplicate keys within one glossary report both locations.
A missing entry fails explicitly even if another glossary has that key.

### [AC-02] Separate English metadata from local vocabulary

Apply the user's English frontmatter and raw evidence requirements and `ADR-devkit-deterministic-checks`
Decision Outcome. Parse both templates, then check missing situations, malformed dates, an absent
material, an empty limit, and a translated spelling moved from the body into metadata. Each
deterministic violation blocks the affected change. Review a Latin-script non-English title and
an unsupported generalization manually. Trace both versions to their passages without altering
the evidence or the project glossary. A project choice still needs its own authority under
`CAP-DOCS-documentation-ownership#unique-authority`.

### [AC-03] Promote a definition without losing references

Follow `global/intent/documents-in-development` Priority and `ADR-document-system` Parse memo.
Promote one sense in the fixture, updating current incoming citations. Check `refs` both ways,
the broken former key, the surviving sibling, and the page after a topic move. Verify one
maintained explanation. Leave history untouched. In staged fixtures remove the cited key, delete the last glossary and
remove a cited material ID separately. Leave an indexed citation or configured quick
reference unchanged. Verify each broken link is reported on the selected change with
the untouched location in the diagnostic. Keep the untouched file byte-identical.
Restoring resolution clears the finding. A full check reports dangling citations at source.

Check cold, warm, stale and malformed memo inputs after an edit. Monitor creation, replacement
and writes through each direct lookup, built-in overlays and generic `search --kind knowledge`.
Expect current results, no generated index or memo writes and unchanged default loader behavior.
Verify mixed requests and their recovery as specified in the blueprint.

## 5. Interface and failure contracts

Apply the fields and cases in `PROP-knowledge-documents-target`. Invalid topic filters and mixed knowledge
and rule collection exit 2 with `ARGUMENT_INVALID`. Resolve documents before keys. Keep partial resolve
success and distinguish `DOCS_ENTRY_UNRESOLVED` from `DOCS_ENTRY_DUPLICATE` (exit 2).
A `KNOWLEDGE_ENTRY` result names the canonical address, parent, path, line, name and any alias.
A `KNOWLEDGE` result gives the selected Markdown, topic, type and parent active work.
Check text against JSON. The existing goal of `UC-find-the-right-documents` remains unchanged.
