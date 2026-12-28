---
id: SPEC-knowledge-documents
title: Organize external knowledge and terminology by topic
summary: Give reusable external concepts and glossary entries stable references, evidence and limits alongside raw materials.
status: planned
created: 2026-12-28
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-knowledge-documents] Organize external knowledge and terminology by topic

## 1. Problem Statement & Motivation

Handed off from proposal PROP-knowledge-documents on 2026-12-28.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261228-knowledge-documents`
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

- **US-1**: As a developer/agent, I want to implement Organize external knowledge and terminology by topic so that system capabilities are extended.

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

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Results

The [template exercise](../../../docs/reference/materials/2026-12/20261228-knowledge-documents/entry-trial.md) traces two meanings, a heading edit, a promotion
and a topic move. The examples are fixtures. Development checks the actual commands.

#### Planning decisions

- **Minimal change considered here.** Use heading text as the key. Editing *Pivot* to *Sprite pivot*
  breaks an incoming reference. A heading that must never change binds authors to their first wording.
- **Selected structure.** Require a separate key written once per entry, as in `## Pivot {#pivot}`.
  This costs one short suffix and preserves the agent's address across edits and translations.
  The need for separately citable meanings decides this tradeoff. `ADR-knowledge-entry-references`
  extends the prose grammar. Promotion or a key change requires reference repairs.
- **One resolution path.** Reuse global resolution and the supplied-reader route of
  `CAP-DOCS-document-model#memo-writes`. Existing matching memo entries can accelerate a load.
  An independent topic scanner would duplicate alias handling and miss cross-package collisions.
  `ADR-document-system` keeps default loads and snapshot inputs intact. The [loader trace](../../../docs/reference/materials/2026-12/20261228-knowledge-documents/entry-trial.md)
  covers nested loads and the mixed-command exception.
- **Checks follow evidence.** Validate structure, local target identity and disallowed scripts.
  Leave language and source meaning to review under `ADR-devkit-deterministic-checks`.
  A Latin-script sentence can still be in the wrong language.

### 3. Proposed Design & Impact

#### Give each meaning one home

Add the supporting kind `knowledge` under `reference/knowledge/<topic>/` at the project or
a registered package docs root. Scope browsing under `CAP-DOCS-namespaces`. Give every page and
each optional topic `glossary.md` a repository-wide `KN-<slug>` ID. Derive the topic from the path.
The blueprint `PROP-knowledge-documents-target` specifies the two templates, authoring checks and outputs.

Use English frontmatter. Describe the meaning in `summary` and situations in `when`.
Keep alternate English spellings in `terms` and translated equivalents in the body.
Use `related` for knowledge document IDs and prose for specific entries. Reserve `aliases`
for document identity. A glossary's summary describes its scope without repeating its entries.

| Type | Detail the reader needs |
| --- | --- |
| `concept` | Definition and distinctions from similar terms |
| `method` | Inputs, steps, outputs and a check |
| `pattern` | Problem, conditions, solution, tradeoffs and failure cases |
| `standard` | Issuer, version, applicable clauses and scope |
| `case` | Observations and limits on generalization |
| `glossary` | A short definition, situations and evidence for each sense |

Tie each claim to an identified passage with its checked date, version and limits.
Preserve conflicting observations with their separate conditions. Keep collected evidence in
materials. Link the project owner's definition when a decision adopts or narrows a sense.

#### Keep references usable

Use `devkit docs list knowledge --topic animation` to find pages. Use
`devkit docs show KN-animation-glossary#pivot` to read one meaning. Resolve its exact location and inspect
incoming citations with `refs --direction in` before promotion. Move the explanation, equivalents
and evidence to a page. Repair current citations, including unindexed quick references, in the
same change. Remove the entry and any empty glossary after repairing its document links too.
A historical pointer may retain its old spelling. Never reuse a retired key for another sense.

### 4. Lifecycle & Retirement Criteria

Development takes the contracts and fixtures into their owners. Recheck both templates and
citation round trips on grammar changes. A rollback after authoring must preserve collected
and authored files and identify affected references before disabling lookup. Dropping the
proposal leaves materials and project definitions in place.

