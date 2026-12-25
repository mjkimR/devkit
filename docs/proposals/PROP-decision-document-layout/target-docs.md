---
id: PROP-decision-document-layout-target
title: Target Living Spec Structure for PROP-decision-document-layout
status: draft
proposal: PROP-decision-document-layout
created_at: 2026-12-25
targets:
  - file: docs/README.md
  - file: docs/architecture/README.md
  - file: docs/architecture/ARCH-01-introduction-and-goals.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/background/glossary.md
  - file: docs/background/glossary.yaml
  - file: docs/background/ux-objects.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-release-handbook.md
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-search.md
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/decisions/2026-10/20261022-writing-and-terminology-guidance.md
  - file: docs/decisions/2026-11/20261102-document-system.md
  - file: docs/decisions/2026-11/20261102-steering-documents.md
  - file: docs/decisions/2026-11/20261102-ux-screens.md
  - file: docs/decisions/2026-11/20261104-namespace-steering-directories.md
  - file: docs/decisions/2026-11/20261104-namespace-steering-registers.md
  - file: docs/development/reference/docs.md
  - file: docs/domain/delivery/DOMAIN-feedback-lifecycle.md
  - file: docs/domain/distribution/DOMAIN-override-lifecycle.md
  - file: docs/steering/glossary.md
  - file: docs/steering/glossary.yaml
  - file: docs/steering/ux-objects.md
  - file: docs/usecases/documents/UC-find-the-right-documents.md
  - file: docs/ux/README.md
---

# [Blueprint] PROP-decision-document-layout: Find project and package decisions by subject

## 1. Capability rule drafts

### `CAP-DOCS-document-model`

1. **Background at each docs root**: Replaces **Steering documents**. The docs bundle MUST treat
   `background/` directly under each docs root as its flat directory of ID-free background under
   the existing title, summary, optional register, per-directory limit and citation rules.
2. **Direction placement**: WHERE Steering applies across areas, authors MUST place its single
   source directly in `direction/steering/` at the owning docs root.
3. **Area guidance**: WHERE guidance belongs to one area, authors MUST place Steering in
   `direction/steering/<area>/` and Intent in `direction/intents/<area>/` at the owning root.
4. **Direction ownership**: Authors MUST keep one source per root, kind and stable record key
   across area changes, allowing several records to address the same subject.
5. **Adoption**: WHEN a feature adopts a choice outside its own document, the consumer MUST
   identify its owner and applicable scope through a direct adoption link or an existing relation
   with that meaning.
6. **Local additions**: WHEN a package narrows or supplements a project choice, its author MUST
   link the local passage to its project owner while keeping the addition in the package.
7. **Subject area**: Authors MUST designate one source for the owning area or explicit
   area-free scope of each subject within a root, using its invariant after transfer.

Use the file stem as the direction record key. Resolve subject membership from the owning
record's declared subject or subjects, independently of the key and applicable scope.
For example, both coordinator and review can address delegation while only coordinator
applies to explicit orchestration. A project-wide record and its mobile addition can
share a key because the root distinguishes them. Keep one owning area for an Intent used
across areas. Link to it from each consumer.

Carry the glossary, synonyms and UX register, optionality, package-local meaning, shared reads and
context summary behavior of `CAP-DOCS-document-model#steering-documents` forward unchanged.
Keep this rule's ID for the relocation. The files in background have no index identity.
No new formal document kind or archive policy is required for locating an optional direction passage.

### `CAP-DOCS-document-lookup`

1. **Choice selection**: WHEN asked for choices by feature, invariant, area, subject or package,
   the reader MUST return each declared applicable protected passage once per scope, grouped by
   subject and source scope, with its owner, current location and governing evidence.
2. **Choice separation**: The reader MUST distinguish package additions and proposed direction
   from current project choices.
3. **Incomplete evidence**: IF a selected owner, passage, protection basis or scope cannot be
   established uniquely, THEN the reader MUST identify the unresolved source and reason in a
   partial result.
4. **Choice freshness**: WHEN a passage or adoption changes, the next lookup MUST derive results
   from the current source texts and links.
5. **Bounded reading**: WHEN requesting choice text, a reader MUST be able to retrieve the
   matching passage without loading sibling decisions, background bodies or the full index into
   the agent context.

### `CAP-DOCS-docs-bundle`

1. **Legacy directory selection**: WHILE only `steering/` holds background files at a root,
   authors and readers MUST use that directory for background until explicit migration.
2. **Mixed backgrounds**: IF both background locations hold files in a selected root, THEN the
   readers MUST report the conflict and name both paths for manual reconciliation.
3. **Conflicting writes**: IF both locations hold files at one root, THEN register writers
   MUST refuse to modify either copy until the owner reconciles them.
4. **Register destination**: WHEN creating or updating a register, scaffold and reflection
   writers MUST use the same physical directory that the readers select for that root.

Apply selection independently to every root. Treat an empty destination as unused.
If only the legacy location contains content, select it. Otherwise select
`background/` unless both locations hold content, in which case the conflict rules apply.

### `CAP-DOCS-namespaces`

1. **Background provider**: WHEN the declared directory is `docs/background`, the docs
   provider MUST include a selected legacy project directory in its listing even when
   no namespace is registered or selected.
2. **Background mirrors**: WHEN the declared directory is `docs/background`, the docs
   provider MUST use the physical background directory selected independently at each
   registered root for the existing list and mention routes.

Amend §4.5 to limit the existing no-namespace and mirror clauses to ordinary declarations.
For background, distribution still lists the declared project directory. The provider
supplies the legacy project path only when selected, plus the selected package path and
other package hints. A conflict in the selected roots raises a provider failure naming
both paths. Verify the existing `CONTEXT_DOCUMENTS_EXTENSION_FAILED` warning and strict
exit. The declared directory may still appear in that partial result. Resolve the conflict
before using it. Keep the existing malformed-registry and path safety rules.

### `CAP-DOCS-document-search`

1. **Background synonyms**: Replaces **Glossary expansion**. Search MUST expand from the optional
   `background/glossary.yaml` in the project and selected registered roots with the existing
   root-first selection, namespace order, tokenization, cluster union, parser and error behavior
   using the selected legacy path until explicit migration.

Preserve `CAP-DOCS-document-search#glossary-expansion` in full with the path substitution,
including selected-file diagnostics and errors for unavailable YAML bindings. Update examples.

### `CAP-DLV-delivery-workflows`

1. **Reflection with relocated registers**: Replaces **Living Spec before `dev-integration`**.
   Before the integration gate the workflow MUST require the complete reflection, reconciliation
   and completed anchor with applicable glossary and UX rows in the owning root's selected background directory.

Preserve every condition, formal assessment, evidence and review requirement of
`CAP-DLV-delivery-workflows#living-spec-before-dev-integration`. Change only the two register
destinations, including the legacy fallback.

## 2. Discovery and examples

Extend `UC-find-the-right-documents` with the cases from `MAT-decision-layout-trials`.
The docs reference owns syntax. Add the interface to `CAP-DOCS-document-lookup` and selection
to `CAP-DOCS-namespaces`. The following examples illustrate the proposed interface.

```text
uv run devkit docs choices --owner CAP-DLV-adaptive-development --namespace global
uv run devkit docs choices --subject delegation --namespace mobile --text
uv run devkit docs choices --area delivery --all-namespaces
uv run devkit docs choices --namespace mobile
```

Use at most one seed. A package alone lists choices in its scope. Inherit list selection,
pagination and text/JSON conventions. Keep each package group distinct in an all-namespace view.
Resolve IDs globally before applying visibility. For adoption, select a package's own
choices and applicable project choices.
Ordinary cross-package references remain valid and confer no adoption.
A project-wide value applies to every covered package. An adoption limited
to one feature follows that feature only. For area lookup, union features in that area with
subjects owned there and label the route. Use the subject owner described
below. The area query is distinct from the existing document rollup. For a subject, group its choices by applicability.
Use exact subject keys within each root. A local namesake cannot shadow a project owner.

Within `devkit-docs` reuse the document index, rule extents, namespace selection, current outcome
traces and supersession evidence. Use `invariants:` when available. For an otherwise missing
link, put a scoped reference in the consuming passage, for example `Applies: global/delegation`
inside the feature's explicit orchestration section. A local addition cites the exact parent.
Resolve a direction passage by root, kind, record key and heading. For a formal owner use the
full canonical ID and rule fragment where available. A reference narrows to a unique clause
within the source, with line ranges computed on read. Keep any explicit protection cue beside
that clause or its governing decision. Treat prose that requires interpretation as a review
candidate. Do not infer protection from a keyword, ordinary mention or folder name.

Show the owning location, applicable feature and package, basis, lifecycle and optional passage
from the same snapshot. Expose stable owner or scoped record identity, source path and
range, subject, applicability and diagnostics in JSON for reuse by the Viewer. The
query owns selection. Add no separate index or Viewer screen.
Sort by subject, scope, owner and passage before paging. Report unresolved
references, multiple homes, cycles, conflicting scope, omitted files and partial supersession
whose extent needs judgment. Distinguish “no declared matches” from a coverage claim. A complete
query returns 0. Bad arguments return 2. An incomplete query returns the usable rows and a warning
with source and remedy, failing under `--strict`. Add diagnostics to the docs reference.
Verify kind, scope and alias behavior before and after moves and for both output formats.

### Subject ownership for area lookup

Before transfer, designate a single existing owner passage in each area-scoped subject.
For example, the shared Steering passage S can declare `Subject: delegation` and
`Owning area: delivery` even though the value applies across areas. For writing, the
W passage in the Adaptive capability carries the declaration. Other records link to
the subject key. Only the designated owner declares the area. A genuinely area-free
subject declares that explicitly and reaches areas through consumers alone.

On transfer, move that declaration to the invariant owning the subject. Use its existing
area field and remove the prior declaration in the same change. The Steering value and
its subject link stay in place. Never infer ownership from the areas of consumers or
other Intents. A missing declaration, multiple owners or a conflict produces an incomplete
result naming the candidates and any known source of the unresolved link.

Replay `MAT-decision-layout-trials` with S and W as the initial owners. Transfer writing,
then delegation. Before and after moving the explicit feature, delivery reaches S A W I O U.
Only the feature route moves from distribution to collaboration. Drop the delegation
declaration and then duplicate it with distribution as the area. Both variants must flag
incomplete area coverage without silently assigning the subject to either consumer.

### Selection examples for Development

Use the same evidence as `MAT-decision-layout-trials`. For each feature, read its own clauses first.
An explicitly scoped subject link admits the shared value S. Link I only from the explicit
orchestration branch. For example, the adoption `Applies: global/delegation` identifies a
subject, while `Applies: global/intent/delegation#coordinator` identifies a particular passage.
A subject link alone admits only subject-wide choices. A package can cite that project passage as
the parent of its own addition. A scoped link on an owner is enough. Build reverse navigation
from it without maintaining a reciprocal list.

Take the current rule and its exact trace when that resolves the governing passage. For a mixed
rule, use an owner's explicit subheading or a unique phrase from the clause as a narrower locator.
Keep natural-language judgments with the reviewer. Return an
unresolved candidate when the protection boundary requires reading free text. Show a fully
superseded decision only as history. If a partial replacement cannot be tied to one clause,
retain both locations as unresolved. A choice explicitly scoped to one reader must never be
promoted to a shared value because another reader links the same subject.

## 3. Ownership and verification

- **Design.** Keep traversal in the existing documents feature. Derive owner identity and passage
  ranges from the inputs above without a persisted register. The source owns this mechanism.
  Exercise the twelve rows of `MAT-decision-layout-trials`, aliases, duplicate links, retirement,
  stale fragments and a discretionary sibling. Check two Intents adopting one value.
  Split one Intent, then move a consumer and the owning area separately. Require one
  unchanged value, repaired links and unchanged unrelated owners. Compare expected and
  derived consumers with a missing adoption. Verify text and JSON agree. No new feature dependency.
- **Domain.** The glossary owns the distinction between background and direction. Preserve the
  separate authority decision. Repair the glossary references of `DOMAIN-feedback-lifecycle` and
  `DOMAIN-override-lifecycle`, verifying their original destinations. Their lifecycles stay intact.
- **Operations.** `OPS-search-mode-and-model-routing` routes engine selection and already forwards
  `DOCS_GLOSSARY_INVALID` to the reference. Neither routing nor recovery changes. Verify the error
  names the selected physical path.
- **Architecture.** Update the glossary pointer, the package goal reference in
  `ARCH-01-introduction-and-goals` and the existing documents command and context description
  in `ARCH-05-2-components`. Preserve package responsibility under `ARCH-04-1-ecosystem-boundaries`.
  Check the partial supersession pointers for `PADR-direction-by-kind`.

## 4. Path consumers and migration

Move the three files under `docs/steering/` together. No live package root exists in this checkout.
Test a registered package, a sibling and an unregistered directory. Include a package-only glossary,
source-directory detection, explicit selection, all namespaces, invalid synonyms and no glossary.

- `CAP-DOCS-docs-bundle` owns the declared context directory, skeleton, templates and writing
  guidance. Switch the manifest (`bundle.toml:6`) and seed destinations. Keep generic directory mirroring in the provider
  (`context_documents.py:37-46`) for other declarations and verify `CAP-DIST-context-and-playbooks` listing and hints.
  Update its path sort example. Keep summaries bounded and direction lookup on demand.
- Update `search.py:40,232` and `document_reference.py:391-442,635-647`. In
  `CAP-GOV-spec-rules` and `CAP-DOCS-namespaces` update the background path, checks, glossary
  Owner validation and alias repairs. Retain `RULE-steering-documents` and its existing caps.
  Report old placements for manual migration. Check duplicate record keys within a root and kind and unresolved
  adoption links in both roots. Run `uv run devkit rules check` and inspect fragment destinations.
- Update `CAP-DLV-proposal-planning` screen register examples, scaffold and source skills for UX
  review and sync. Update catalog guidance, guide and test assertions. Keep optional inputs
  optional. The viewer handbook fixture needs an explicit current or historical path.
- `CAP-DLV-release-handbook` keeps pinned reads. Try the background glossary first and retain both
  historical paths in `scripts/handbook.py`. Test all three source revisions and the missing-file
  remedy. See the scout evidence in `envelopes/scout-01.yaml`.
- Update the docs and UX entry guides. Preserve project-owned content across an upgrade. Detect a
  legacy tree before seeding or switching readers. Keep the old tree readable pending explicit
  migration and refuse a mixed destination until reconciled. Exercise failure and rollback from
  the same fixture baseline. No automatic rewrite of installed projects or historical snapshots.

### Upgrade cases

1. On a fresh install use the new skeleton. With an existing project, inspect the old directory
   before the first sync selecting the relocated skeleton. Move it explicitly first or leave
   `docs:docs-skeleton` unselected until migration. A selected preset can otherwise seed a second
   glossary because the target is absent (`CAP-DIST-workspace-ownership`, seeded files).
   Test both routes and an upgrade where a prior sync already created a collision.
2. For each root with only legacy files, the docs provider contributes that root's actual path
   when the declared background directory holds no files. Use the same per-root selection for
   synonyms, register reads and writes, scaffold hints, reflection and rule checks.
   Preserve normal selection in another root even when one package still uses the old location.
3. A mixed tree is a migration conflict. Report both physical paths for manual reconciliation.
   Preserve both copies, make no scope or completeness claim and never silently combine terms.
   Check context warnings, selected-file search diagnostics and a refused write with both
   copies unchanged. Verify a clean read after repair.
4. Without any registered package, read a legacy project with the skeleton disabled.
   Add a term and update the UX register. Check that context lists both summaries,
   reflection reads the same files and no second tree appears. Repeat with a legacy
   package and current project. Test the selected and mentioned package paths and an
   unrelated directory declaration. After migration, repeat against the new location.
