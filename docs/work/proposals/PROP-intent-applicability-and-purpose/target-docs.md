---
id: PROP-intent-applicability-and-purpose-target
title: Target Living Spec Structure for PROP-intent-applicability-and-purpose
status: draft
proposal: PROP-intent-applicability-and-purpose
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
  - file: docs/system/designs/documents/DESIGN-choice-identity/design.md
  - file: docs/system/architecture/ARCH-05-2-components.md
  - file: docs/reference/development/reference/docs.md
---

# Target contracts for Intent applicability and purpose

## 1. System Capabilities Plan

### `CAP-DOCS-document-model`

Append to Purpose and direction. Retain `CAP-DOCS-document-model#scoped-adoption`,
`CAP-DOCS-document-model#local-addition` and `CAP-DOCS-document-model#intent-record-form`.

1. **Intent path declarations**: An Intent author MAY declare workspace-relative file patterns in
   an optional nonempty `paths` sequence independently of `Scope`.
2. **Declared purposes**: WHEN declaring a broader purpose, the author MUST name a distinct
   Intent record on a visible `Advances: <root>/intent/<stem>` line under `## Purpose`.
3. **Purpose ancestry**: The declared links MUST form a directed acyclic graph.
4. **Association basis**: Authors MUST ground each path and purpose association in the named human
   decision covering the record (`ADR-intent-records`).

Use the existing safe frontmatter parser. Each pattern is a nonempty string anchored at the workspace
root. Match the complete path case-sensitively, including dotfiles. A slash separates segments.
A single `*` consumes zero or more characters in its segment. A whole `**` segment consumes zero
or more complete segments. Permit other literal characters except control characters, backslashes,
`?` and brackets. Reject embedded `**`, empty segments, `.`, `..`, leading drive names and absolute paths.
Repeated identical lines remain distinct evidence at their own locations.

Use one optional level-two Purpose section, separate from the five required sections.
Parse only unindented visible declarations directly inside it, one qualified key per line.
Ignore examples in code, comments, struck text, ordinary prose and other sections. Diagnose malformed
declarations and duplicate sections. Preserve the ID-free owner across area moves. A record can advance
a purpose in its own root or in `global` across areas. Both ends need unique current owner keys.
A planned parent remains identified as planned evidence only. A retired parent is missing.
Check association support in author review. A parser cannot infer whether prose entails an association.

### `CAP-DOCS-document-lookup`

Append under Choices by subject. No replacement of the existing selection, paging or graph rules.

1. **Mode explanation**: WHEN a planner supplies a concrete mode, the reader MUST explain each
   selected passage for that mode using only compatible declarations and adoptions.
2. **Combined selection**: WHEN a planner supplies paths, the reader MUST union the matching
   Intent passages with the optional feature selection once per subject, physical passage,
   source scope and applicable scope.
3. **Match evidence**: The reader MUST preserve every distinct selecting reason and its source
   for an explained passage before paging.
4. **Adoption boundary**: The reader MUST keep path matches and purpose links out of adoption,
   refinement authority and reverse consumer derivation.
5. **Purpose explanation**: WHEN explaining a selected Intent passage, the reader MUST return all
   reachable valid purpose edges independently of the optional graph engine.
6. **Invalid declarations**: IF coverage or ancestry is incomplete, THEN the reader MUST report
   `DOCS_CHOICES_INCOMPLETE` with the affected source, reason and remedy alongside usable results.
7. **Explanation arguments**: IF a mode or path input violates the interface, THEN the command
   MUST exit `2` with `ARGUMENT_INVALID` before reading documents.

#### Interface additions

- Keep existing forms unchanged. `--mode KEY` takes one concrete mode in the existing scope-key
  grammar, excluding `all`. It includes `all` and exact mode on every applicable link.
  Preserve the rules for factual premises across modes. Apply the requested mode before merging.
  Keep planned evidence distinct and out of current authority.
- Without paths, add `--mode` to a valid existing query. With one or more `--path FILE`,
  require `--mode`. Allow zero other seeds or one feature `--owner`. Reject a subject, area or
  non-feature owner in that combination. Existing namespace, text, output and page options apply.
  A file is a canonical literal workspace-relative path using the pattern grammar without stars.
  Require no file existence. Match path strings without expanding the filesystem.
- Apply `CAP-DOCS-namespaces` §3.2 membership before §3.3 visibility. Use the registered docs
  root first. For a recognized proposal or spec use its anchor's namespace, including supporting
  files and single-file proposals. Keep unknown names and month-level feedback global.
  Use the deepest registered source directory for ordinary source files, otherwise `global`.
  Match the full workspace path even for a package-owned bundle outside its source directory.
  Apply a global pattern to each visible application root it covers. A package pattern
  contributes only in its own root. When the package root is outside the view, evaluate only
  visible global matches in `global` and emit `DOCS_CHOICES_INCOMPLETE` naming the namespace to request.
  Split applications across roots. A declared feature adoption retains its own consuming root.
- Evaluate each path hit through the current source, passage, status, basis and scope checks.
  Treat a path as direct coverage for discovery only. A package refinement still needs the
  exact project passage adopted for the same subject, consumer and mode, with `Within`.
  For path-only selection use existing package selection evidence and keep its qualifying
  consumer identifiable. For a named feature require that feature's own valid adoption.
  Exclude a failed refinement, retain the project passage and diagnose the gap.
  Preserve valid independent rows even when a declaration cannot be parsed.
- Retain existing row order, with physical offset breaking ties. In explained JSON each item adds
  `reasons` with the selecting kind (selector, adoption, refinement or path), declaration locator,
  contributing route, basis and, for a path, pattern and file. Use physical path plus line or
  YAML item index for each locator. Merge repeated inputs, keep every distinct route and
  source. Associate an Intent row via its existing owner key before the fragment.
- Add a page-level `purposes` edge list with child, parent, link location, parent source and
  status. Share ancestors across page items. Keep both edges to a shared node. Sort reasons
  by kind, locator, route, pattern and file and edges by child, parent and locator, lexically
  with numeric positions. Use `[MATCH]` and `[PURPOSE]` facts in text, identifying the row
  by its page position for a match. Preserve the selector, mode and paths in continuation commands.
  Return exact selected prose only with `--text`. Keep notices and consumers separate.
- Diagnose invalid visible selectors that could hide a hit, including unreadable sources.
  For reachable missing, ambiguous, disallowed or malformed targets, omit the bad edge.
  For cycles, report every participating link location and omit internal edges of each cyclic
  component. Return valid edges still reachable from the selection. A bad parent never drops
  its child passage. Keep notices deterministic and scope them to the full query before paging.
  Preserve existing warning handling (exit `0` normally, `1` under `--strict`).
  Check `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`.

## 2. Use Cases Plan

Extend `UC-find-the-right-documents` extensions 1g and 1h. Walk from feature or subject to a
source and test, verify Situation and Basis, trace both parents and handle a broken edge or
conflicting priority. Keep 1b and 1c literal. Exercise AC-01 through AC-04 as worked cases.

## 3. Architecture Impact

Add the scoped choice reader and `docs choices` to the existing documents row in
`ARCH-05-2-components`. Keep `ARCH-05-1-containers`' optional graph extra and the existing
entrypoint owner for Adaptive planning. No added feature edge, package or engine dependency.
Promote `PADR-intent-coverage-and-purpose` at handoff and repair draft traces on delivery.

## 4. Development Conventions and Governance

Document flags, output and fixes in `docs/reference/development/reference/docs.md` and add
a short usage example to `packages/devkit-docs/README.md`. Update the docs bundle's
`intent-writing` instruction and template with optional declarations, evidence and move checks.
In the development bundle's `settled-decisions.md`, add the opt-in path example beside
owner and subject discovery. Retain the source and exception checks and Adaptive discretion
in AC-05. Verify the guidance in both packages. No workflow, new rule checker or approval.

## 5. Before and After

An adoption alone explains how a feature acquired a passage. The extended reader adds declared
path evidence alongside adoption and traces purposes separately from both. Without a declaration,
no path or purpose is inferred. No author must convert an existing record.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Sole owner and source | Action and verification |
| --- | --- | --- |
| Domain | `ADR-intent-records` §4 keeps the same human trade-off, owner and discretion. The two additions describe source selection and explanation for one lookup. | No independent lifecycle or shared domain state changes. Verify the same record and commitment after the area move in AC-04. |
| Design | `DESIGN-choice-identity` owns derivation from `ChoicesUseCase` and its current snapshot, including passage identity within a snapshot, refreshed coordinates after source changes, namespace membership, reasons and ancestry. | Extend the example with AC-01 and AC-04, edge provenance, deduplication before paging, cycle isolation, update triggers and the authored field layout. No new persistent index or support artifact. |
| Operations | The choice reader already returns `DOCS_CHOICES_INCOMPLETE` to the author for a source repair. | AC-04 verifies the remedy and clean reread. There is no additional operator, recovery step or routing decision. |

Run the documents tests in `packages/devkit-docs/tests/{unit,integration,e2e}/features/documents/`,
including `test_choices.py` at each tier, and guidance checks. Compare the schema and existing
choice fixtures with the engine available and unavailable. Run the repository's lint, type checks,
`just test-affected` and `uv run devkit rules check` at delivery.
