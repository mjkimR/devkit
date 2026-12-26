---
id: DESIGN-choice-identity
title: "Identifying choice owners and passages"
status: active
summary: "How a scoped lookup maps declarations to source records, links each feature to its adopted choices and explains overlapping paths and wider purposes for each physical passage."
area: documents
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup, CAP-DOCS-namespaces]
related_usecases: [UC-find-the-right-documents]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py
  - packages/devkit-docs/src/devkit_docs/features/documents/models/choices.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/choices.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/choice_paths.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/purposes.py
---

# [DESIGN-choice-identity] Identifying choice owners and passages

A heading can contain a rule. A feature can adopt a clause under either name.
`ChoicesUseCase` needs to recognize one passage while keeping the modes in which it
applies distinct. It reads declarations and positions from the same text that builds the
document index. The identities below last for that lookup.

## From source to owner

Use the physical path for evidence. For classification, remove the docs root
(`docs/` or `docs/packages/<name>/`) and match the remaining grouped path directly.
Keep the root name separately, using `global` for the project and the registered namespace
for a package.

- A file at `behavior/capabilities/<area>/<file>` or `behavior/usecases/<area>/<file>` is
  a feature when its indexed ID matches its filename stem. Use that ID after resolving
  aliases repository-wide.
- A shared or area record under `direction/steering/` uses `<root>/steering/<stem>`.
  An area record under `direction/intents/` uses `<root>/intent/<stem>`. Omitting the area
  preserves the key across an area move.
- At `direction/invariants/<area>/<file>`, use the `INV-` filename stem directly.
  Reading the declaration there requires no additional indexed kind.

A subject is the pair of root and declared subject key. Only a capability can supply
`invariants` links. The reader checks each list entry independently before adding an
invariant document ID to the `Applies` targets of every declaration. A typed link requires
a valid invariant ID. If the index knows the target ID or file, the resolved ID and path
must agree. A path alone suffices for an unindexed invariant. With no declaration,
it creates an in-memory adoption in mode `all`. A malformed field or entry contributes a
diagnostic. Valid siblings and explicit `Applies` links stay usable. An invariant document
without a declaration adds nothing.

Each feature and mode collects its own adoptions.
The path and first line of a declaration identify it on the route, so revisiting it reveals
a cycle. An exact passage link stops at its target.

## Two locators for one clause

Within a source, resolve a fragment to a rule or heading range. For a literal clause,
find its unique occurrence inside that range. A passage uses the source path, zero-based
character offset in the decoded text and exact selected text. The inclusive line range
locates the passage for display. The containing rule supplies the canonical fragment
when the selection falls entirely inside that rule.

For example, the adaptive capability in the test fixture contains this passage.

```markdown
## Authority

Intro.

1. **Host**: Host chooses.
```

Both `#authority | Host chooses.` and `#host | Host chooses.` locate the same characters.
The reader appends `#host` to the capability ID. A shared declaration and an adaptive one
with the same basis yield one result for that subject in `global/adaptive`. Two declarations
in the same scope instead give a duplicate declaration warning. A different applicable
scope keeps a separate result.

## Intent declarations and file membership

A record is UTF-8 Markdown under `<docs-root>/direction/intents/<area>/<stem>.md`.
The existing header can include a YAML sequence. For example, the following additions
to the shop cart record describe two paths and two wider purposes.

```yaml
paths:
  - "packages/shop/src/cart/**"
  - "packages/shop/tests/cart/**"
```

```markdown
## Purpose

Advances: global/intent/access
Advances: shop/intent/price
```

Use the whole workspace path, including the package prefix. Split on forward slashes.
Match each ordinary segment in full, case-sensitively, including leading dots. A single
`*` consumes zero or more characters in that segment. A whole `**` segment consumes zero
or more segments. The matcher keeps the possible positions after each segment, including
the current position for a globstar. No filesystem enumeration is needed.

Read a path's registered docs root first, then its proposal or spec anchor, including for
supporting files absent from the index. A single-file proposal is its own anchor. A missing
or unknown namespace, project docs and month-level feedback are global. For ordinary source
files choose the longest registered directory prefix on a segment boundary.

## Reasons for a passage

In an explanation the requested mode joins shared and exact declarations before projection.
Collect each positive route in order, with the source key and location of each adoption.
A step ends in a one-based Markdown line or a zero-based `invariants` index. The reason carries the
passage status unless a planned source on the route makes it planned. A refinement
also carries its parent's qualifying route. Path coverage attaches the pattern's zero-based
`paths` index and the file to the source declaration. A path contributes no adoption edge.

Merge reasons under the physical identity above plus subject, source root and application.
Keep the basis on every reason, even when several declarations select the same characters.
Sort by kind, path, position, route, pattern and file, comparing numeric positions numerically.
When a shop feature adopts cart and its source and test both match, that passage has three
reasons in shop/adaptive. Two broader records covering both files contribute two reasons
each. Repeating the source changes no count.

## Purpose ancestry

Strip the fragment from each selected Intent owner. Follow visible declarations from that
record, including when a parent has another mode. The child, parent and physical link
location identify each edge. Visit each reachable record once. Group mutually reachable
records and remove links internal to each cyclic group, including self-links. Trace again
from the page owners, so a valid link behind a removed link needs another route to appear.
Sort the result by child, parent, source path and numeric line.

For example, if access and price both advance common, the page keeps both links and shows
the chain from common only once. Inserting a Purpose section before Priority shifts the
selected offset. Moving cart to a different area changes the evidence path. Neither change
alters the owner key or makes a parent a consumer.

## Authority boundary

`CAP-DOCS-document-model#scoped-adoption` owns the explicit link requirement.
`CAP-DOCS-namespaces` owns root visibility. `CAP-DOCS-document-lookup#choice-selection` and
`CAP-DOCS-document-lookup#partial-selection` own the results and incomplete selections.

`CAP-DOCS-document-model#intent-path-declarations`, `CAP-DOCS-document-model#declared-purposes`
and `CAP-DOCS-document-model#purpose-ancestry` own the declarations.
`CAP-DOCS-document-lookup#match-evidence`, `CAP-DOCS-document-lookup#adoption-boundary` and
`CAP-DOCS-document-lookup#purpose-explanation` own the explained result.

## Update triggers

Recheck this derivation when the area depth, record key, `invariants`, `Choice`, `Applies`, `paths`, `Advances` or
the result identity of `ChoicesUseCase` changes. Run the worked example and the typed adoption
case with the following command.

```bash
uv run pytest packages/devkit-docs/tests/integration/features/documents/test_choices.py -k 'one_physical_identity or typed_adoption or typed_invariant_links or typed_links_check_the_document or checkout_explains or purpose_ancestry'
```
