---
id: DESIGN-choice-identity
title: "Identifying choice owners and passages"
status: active
summary: "How a scoped lookup maps declarations to source records, links each feature to its adopted choices and recognizes one passage across different locators."
area: documents
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup, CAP-DOCS-namespaces]
related_usecases: [UC-find-the-right-documents]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py
  - packages/devkit-docs/src/devkit_docs/features/documents/models/choices.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/choices.py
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

## Authority boundary

`CAP-DOCS-document-model#scoped-adoption` owns the explicit link requirement.
`CAP-DOCS-namespaces` owns root visibility. `CAP-DOCS-document-lookup#choice-selection` and
`CAP-DOCS-document-lookup#partial-selection` own the results and incomplete selections.

## Update triggers

Recheck this derivation when the area depth, record key, `invariants`, `Choice`, `Applies` or
the result identity of `ChoicesUseCase` changes. Run the worked example and the typed adoption
case with the following command.

```bash
uv run pytest packages/devkit-docs/tests/integration/features/documents/test_choices.py -k 'one_physical_identity or typed_adoption or typed_invariant_links or typed_links_check_the_document'
```
