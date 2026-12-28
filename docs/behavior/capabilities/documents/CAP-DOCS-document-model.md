---
id: CAP-DOCS-document-model
title: Document Model
summary: "Markdown identity, grouped placement, project Steering, scoped values, Intent paths and purposes, references, UX interactions, rule IDs and markers, indexing, ADR supersession, traces and archive placement."
area: documents
status: active
usecases:
  - UC-find-the-right-documents
  - UC-keep-the-living-spec-consistent
invariants: [INV-request-ownership]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/
  - libs/devkit-core/src/devkit_core/core/frontmatter.py
  - libs/devkit-core/src/devkit_core/core/yaml.py
  - packages/devkit-docs/src/devkit_docs/features/governance/usecases/decision_supersession.py
  - packages/devkit-docs/src/devkit_docs/features/governance/usecases/adr_traces.py
created_at: 2026-10-13
---

# [CAP-DOCS-document-model] Document Model

## 1. Summary

The document model decides which files are spec documents, how each one is identified and how documents reference
each other. The devkit-docs wheel owns it (`ADR-document-system`): `devkit_docs.features.documents` implements it
as a workspace index built from the files on every load, reusing a file's parse result, also between processes, only
while its path and text are unchanged. The lookup commands (`CAP-DOCS-document-lookup`), document search (`CAP-DOCS-document-search`), namespaces
(`CAP-DOCS-namespaces`) and spec rules (`CAP-GOV-spec-rules`) resolve document identities through this index.
`RULE-document-reference` also reads root glossary Owner cells, the IDs cited in background files and configured quick
references through the rules workspace cache; these files stay ID-free and unindexed, and their references do not
become graph edges.

Scope: all
Applies: global/intent/planned-direction

Scope: all
Applies: global/intent/spec-history

Scope: all
Applies: global/intent/documents-in-development

## 2. Scope & Boundary

- **In-Scope**:
  - What a document is: location, frontmatter identity, exclusions.
  - The ID grammar and the kind each prefix names.
  - The reference forms (frontmatter relation fields, prose ID spans and brackets, rule and entry citations) and what prose
    excludes.
  - Rules of capability and invariant documents: which numbered items are rules, their IDs `<document ID>#<slug>`, computed from the name or written
    as an explicit `{#<id>}` suffix, and their extents (`ADR-capability-rule-ids`, `ADR-explicit-rule-ids`,
    `ADR-invariant-documents`), and the bare `planned` and `partial` markers on their titles, which name no work
    item (`ADR-rule-markers`, `ADR-bare-planned-markers`).
  - The `proposal`, `decomposed_from` and `supersedes` provenance fields.
  - Historical documents (completed spec bundles and returned Adaptive attempts except feedback, and done/dropped milestones).
  - The `summary` field as data of the model.
  - Document ID aliases (`aliases`): shape, precedence, collisions and the canonical mapping
    (`ADR-document-id-aliases`), and the rename procedure.
  - The index: loading, invalid files, ID and alias resolution, incoming and outgoing references, in-place
    rewriting.
- **Out-of-Scope** (Non-Goals):
  - Path and naming conventions per kind (dated partitions, `CAP-<AREA>-<slug>` stems, arc42 chapters). Scope
    Excluded: the index accepts any well-formed ID wherever it is declared. Rationale: conventions are checked and
    fixed by `RULE-id-convention` (`CAP-GOV-spec-rules`), which can report a misplaced file instead of hiding it.
  - Validity of references (unresolved, duplicated, wrong kind). Scope Excluded: the parser records references and
    skips malformed fields; `RULE-document-reference` reports them.
  - Namespace membership: `CAP-DOCS-namespaces`.
  - A persistent source of truth for documents. Scope Excluded: the files are the only input to a load; the parse
    memo (section 3.4) keeps derived parse results keyed by each file's text and never decides which files exist or
    what they hold (`ADR-document-system`).

## 3. Business Rules & Policies

### 3.1 Documents

1. **Location**: A document MUST be a Markdown file (`*.md`) under `docs/` or `specs/` of the workspace root.
2. **Index exclusions**: `README.md`, templates (`*-template.md`, `*_template.md`), files whose own name or a
   directory above them starts with `.`, whether walked or supplied, files under `docs/remarks/` and `docs/packages/*/remarks/` (remark stores,
   `CAP-DOCS-volatile-remarks`), and symbolic links (files or directories) MUST NOT be indexed.
3. **Identity**: A file is a document only when its frontmatter declares a well-formed ID (section 3.2) in `id`, or
   in `reconcile_id` for a reconcile record. A file without frontmatter, without an ID, or with an ID outside the
   grammar is not a document (a README, a background glossary, a guide) and is silently left out.
4. **Frontmatter grammar**: The frontmatter MUST follow devkit's grammar (`devkit_core.core.frontmatter`) and MUST be
   parsed through the shared LibYAML safe boundary (`devkit_core.core.yaml`). The parser preserves Python value types
   and rejects duplicate keys. `id`, `reconcile_id` and `status`, when present, MUST be strings. A file that cannot
   be read as UTF-8, or whose frontmatter breaks either requirement, MUST be left out of the index and reported as a
   `DOCS_DOCUMENT_INVALID` warning; every other document MUST stay usable. Parser marks, when available, MUST be
   reported as 1-based document lines and columns. IF frontmatter is nested past the installed YAML library's nesting
   limit, THEN it MUST be reported as invalid YAML like any other parse error, with the parser mark and the parser's
   problem text, and MUST NOT be parsed again with another parser. IF the PyYAML LibYAML binding is unavailable, THEN
   a YAML-reading operation MUST fail with `YAML_BINDING_UNAVAILABLE` and exit `2` before reusing a memoized parse
   result; it MUST NOT fall back to Python parsing or report the binding failure as `DOCS_DOCUMENT_INVALID`.
   These contracts are verified by `libs/devkit-core/tests/unit/core/test_frontmatter.py` and
   `packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`.
5. **Uniqueness**: IDs are repository-wide and MUST be unique across `docs/`, `specs/` and every namespace docs root.
   The index keeps every declaration of an ID, so a duplicate is detectable (`DOCS_ID_DUPLICATE`). Aliases share
   this namespace (section 3.5).
6. **Summary**: `summary` is one or two English sentences saying what the document defines. It is REQUIRED on
   capabilities, invariant documents, use cases, UX documents, design, domain and operations documents, decisions,
   architecture documents, knowledge, milestones, `proposal.md` and formal `spec.md` (`RULE-document-summary`) and is the main
   signal of document search (`CAP-DOCS-document-search`). A valid Adaptive workspace MAY omit the summary. Supplied
   summaries follow the same English requirement. Outside the English knowledge fields in §3.2, titles and bodies MAY use any language.
7. **Historical documents**: The files of a spec bundle (`specs/<YYYY-MM>/<bundle>/...`) whose `spec.md` has
   `status: completed` or valid Adaptive `status: returned` are historical when ownership is valid (`INV-request-ownership#visible-conflict`). Browsing and search MUST hide them unless
   `--history` is passed; the rules normally check them only as explicit targets.
   The milestone reference check also covers historical Markdown (`CAP-GOV-spec-rules`). The bundle's
   `feedback/` directory is the exception: observations may remain open after the bundle completes,
   so its feedback MUST NOT become historical through the bundle's status (`SPEC-open-feedback-and-progress`); open
   feedback stays current, and feedback of a terminal status is historical by `CAP-DOCS-document-model#terminal-statuses`.
   Done and dropped milestones are historical as completed spec bundle files are: hidden unless `--history`,
   resolvable, and checked as explicit targets. Membership validation also covers archived milestones. A user-decided merge into a broader
   theme milestone MAY delete one; its ID then resolves as an alias of the theme (`ADR-roadmap-and-milestones-ledger`).
8. **Terminal statuses**: A document whose own status is terminal for its kind, compared case-insensitively, is
   historical for browsing and search whatever bundle holds it: feedback `resolved`, `promoted`, `dismissed` and
   `forwarded`, decision `superseded`, proposal `rejected`, and `retired` for capability, invariant, use case, UX,
   architecture, design, domain and operations documents (`ADR-terminal-statuses-are-historical`,
   `ADR-living-spec-lifecycle-status`). Browsing and search MUST hide it unless `--history` is passed (or
   `list --status` names its status, `CAP-DOCS-document-lookup`); its ID stays resolvable and its references queryable
   while the document exists. Eligible resolved feedback may be deleted during consolidation
   (`ADR-feedback-lifecycle-ledger`). Unlike `CAP-DOCS-document-model#historical-documents`, the rules keep checking
   it on every run, except where a rule names a status it does not check (`CAP-GOV-spec-rules`).

9. **Steering documents**: Before framing design options, read every active Markdown file directly in
   `docs/direction/steering/` in full, including `README.md` and free prose
   (`CAP-HARN-agent-guidance#project-reading-scope`, `ADR-project-steering-reading`).
   `docs/reference/background/` holds background topics read on demand by summary (`ADR-purpose-grouped-docs`).
   These files supply context only (`ADR-steering-documents`). Each topic is a direct Markdown file with only
   `title` and `summary` frontmatter and no `id`, outside the document index and search candidates. The glossary (`glossary.md`, with the search synonyms `glossary.yaml`) is its first member. A
   registered namespace keeps its package background in `docs/packages/<name>/reference/background/` under the same shape
   (`ADR-namespace-steering-directories`, `CAP-DOCS-namespaces` 3.4), including optional `reference/background/glossary.md`,
   `reference/background/glossary.yaml` and `reference/background/ux-objects.md` (`ADR-namespace-steering-registers`). Root and selected
   namespace registers are read together; a package glossary definition applies only to that package.
   `devkit get-context docs` lists each root background topic's `title` and `summary` and, inside a package, that
   namespace's (`CAP-DIST-context-and-playbooks`); `RULE-steering-documents` bounds each directory and
   `RULE-document-reference` resolves the IDs they cite (`CAP-GOV-spec-rules`).
10. **Living Spec status**: The frontmatter `status` of a document of a Living Spec kind MUST be exactly `planned` (it
    describes behavior or structure that is not built yet), `active` (it describes the current state) or `retired` (it
    no longer applies and is kept as history), written in lower case; execution-workflow statuses belong only to
    milestones, proposals and spec bundles. Every behavior that depends on a Living Spec status MUST compare the value
    trimmed and case-insensitively (`ADR-living-spec-lifecycle-status`, `RULE-spec-format`).
11. **Archive placement**: WHILE a document of a Living Spec kind has `status: retired`, the document MUST live at
    `<docs-root>/_archive/<directory>/<remainder>`. Here `<docs-root>` is `docs/` or a registered namespace's
    `docs/packages/<name>/`, `<directory>` is its purpose and kind pair and `<remainder>` its path below that pair
    (`ADR-docs-root-archive-placement`). `RULE-id-convention`
12. **Current placement**: WHILE a document of a Living Spec kind or a milestone has `status: planned` or `active`,
    the document MUST NOT live under an archive. `RULE-id-convention`
13. **Archive directories**: An archive MUST hold only the archivable directories: the purpose and kind pairs of the
    Living Spec kinds (`behavior/capabilities`, `behavior/usecases`, `behavior/ux`, `system/architecture`,
    `system/designs`, `system/domain`, `reference/operations`, `direction/invariants`) and `work/roadmap`. Any indexed
    document elsewhere under an archive is misplaced. `RULE-id-convention`
14. **Logical path**: WHEN a path lies under `<docs-root>/_archive/<directory>/` for an archivable `<directory>`, its
    logical path MUST be that path with the `_archive/` segment removed. Every other path is its own logical path, so
    `docs/_archive/packages/...` never maps into a namespace. These judgments MUST use the logical path: layout, kind
    directory, area, bundle and entrypoint eligibility in `RULE-id-convention`, `RULE-spec-format`,
    `RULE-traceability-link` and `RULE-code-entrypoints`, entrypoint derivation and the viewer classifiers.
    Milestone layout, placement and roadmap discovery use the physical path (Milestone placement below). Every read,
    returned path and reported location MUST use the physical path.
    Entrypoints: `packages/devkit-docs/src/devkit_docs/features/documents/models/archive.py`
15. **Archive moves**: WHEN a change sets or clears `status: retired` on a document of a Living Spec kind, the same
    change MUST move the document across the archive boundary. It moves a design bundle whole, a domain or operations
    document with its `<ROLE-ID>/artifacts/` subtree, and an invariant document with its `<INV ID>/` subtree. The
    filename, ID and aliases stay the same (`ADR-archive-moves-by-author`).
16. **Archive link repair**: WHEN a change moves a document or bundle across the archive boundary, the same change
    MUST repair every relative Markdown link of a current file that crosses the moved boundary, in either direction.
    Historical files (completed spec bundles and returned Adaptive attempts outside `feedback/`, done and dropped milestones) and materials stay as
    written, as for renames. `RULE-markdown-link`
17. **Archive move destination**: WHEN an author moves a Living Spec document or bundle across the archive boundary,
    the author MUST first confirm that the destination path does not exist, and create its parent directory. IF the
    destination exists, THEN the move MUST stop without writing. A nested bundle or duplicate ID left by a missed
    check is reported by `RULE-id-convention`.
18. **Milestone archive placement**: WHILE a milestone has `status: done` or `dropped`, the milestone MUST live at
    `<docs-root>/_archive/work/roadmap/MS-<slug>.md`. `RULE-id-convention`

No command moves a document across the archive boundary, and no rule fix moves a file: the author renames it with
`git mv` (`ADR-archive-moves-by-author`). The index walks the archive like any other directory under `docs/`, so an
archived document keeps its identity, aliases, references, rule IDs and status-derived history.

Proposal-local feedback also stays current while a proposal returned for decomposition awaits deletion. Handoff carries open feedback
into the spec; Host deletion without handoff preserves it in the month-level backlog
(`CAP-DLV-proposal-planning`).

19. **Workspace discrimination**: WHEN reading a proposal or spec, readers MUST require for lightweight handling a matching slug ID, nonblank title, valid optional metadata and one of these layouts.
    - A proposal at `docs/work/proposals/PROP-<slug>/proposal.md` under a docs root has `approach: unassigned`, `status: queued`, an English summary, creation date and nonblank Request and Rationale sections.
    - An anchor at `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md` has `approach: adaptive-dev` and status `active`, `paused`, `completed` or `returned`. The date must exist in that month. No body headings are required.

`INV-request-ownership` decides which owner the markers name and what a conflict stops.
As formal evidence, check for workflow and history keys even when null, task kind, effort, plans, tasks, reconciliation,
target blueprints, decision and envelope records and PADRs. Classification alone cannot prove publication
or erase a prior binding. See `DESIGN-document-graph-refresh`.

### Milestone placement

A milestone belongs to one docs root: `docs/` or a registered namespace's `docs/packages/<name>/`
(`ADR-namespace-milestone-roots`). Planned and active milestones use `<docs-root>/work/roadmap/MS-<slug>.md`. Done and
dropped milestones use `<docs-root>/_archive/work/roadmap/MS-<slug>.md`, with the same filename, ID and aliases
(`CAP-DOCS-document-model#milestone-archive-placement`, `ADR-docs-root-archive-placement`). Close, drop and reopen move the milestone
across the archive boundary in the commit that changes its status; a destination collision stops without writing
(`CAP-DLV-backlog-and-milestones`). A done or dropped milestone's history marker covers only its own file. Other nesting
stays invalid, as does a roadmap directory under an unregistered `docs/packages/<name>/`. Placement creates no new
status or registry. The index MUST retain milestones with a status mismatch at either grouped location. Lookup,
alias, reference and status-derived history semantics are the same at every location.
Checks: `RULE-id-convention`, `test_milestones.py`.

### Milestone completion assertions

Milestone bodies carry a `Completion review` section with exactly two plain assertions:
`Decomposition: pending` and `Direct proposal work: pending`. A current user-owned Backlog close decision writes
both as confirmed with status done in one commit. Missing assertions on open documents mean unconfirmed; stored
assertions alone do not authorize a later close. These are body content, not parsed fields, checklist items,
reference edges or a machine-certified delivery contract. Actual semantic scope changes reset both to pending; normal handoff does not;
existing done records retain their historical assertions during content-preserving archive moves. `CAP-DLV-backlog-and-milestones` owns review, invalidation,
interruption and reopen procedures (`ADR-roadmap-and-milestones-ledger`).

### Feedback lifecycle

Feedback status is `open`, `promoted`, `resolved`, `dismissed` or `forwarded`
(`ADR-feedback-lifecycle-ledger`). Only open feedback is actionable. Promotion closes feedback by handing it to
identified follow-up work, whose progress is tracked at the destination; it never implies implementation success.
Resolution closes an observation directly fixed and verified without promotion, by a session or spec task. Both
are terminal: completing promoted work does not convert its source to resolved. Dismissal records a reason and
forwarding requires an actual authorized submission.

An item whose next step waits only on a count or time trigger, or whose cause could not be reproduced, MUST be
dismissed rather than kept open; its reason names the fresh evidence that would warrant a new item, and a new
occurrence with that evidence opens a new item citing the dismissed ID (`ADR-dismiss-untriggered-feedback`).

Capture writes open observations and never changes status. Completion resolves only explicitly linked open
sources directly addressed and verified, with outcome and evidence in their Disposition. Partial or unverified
direct fixes stay open. Terminal references require no completion update. Generic list/status filters discover
all states; use `--status open` for the actionable backlog. Spec completion never closes feedback automatically.

### Decision supersession

Decision status is `proposed`, `accepted`, `superseded`, `rejected` or `deprecated`. An ADR MUST get
`status: superseded` and `superseded_by` only when a later ADR replaces all of its in-force decisions; it is then
historical by `CAP-DOCS-document-model#terminal-statuses`. A later ADR that replaces only part of an earlier one
names it in `supersedes` and states the replaced clauses in one fixed partial-supersession statement per target in
Decision Outcome; the earlier ADR MUST stay `accepted`, so browsing and search still return its
in-force clauses, MUST NOT carry `superseded_by`, and gains one body line per partial superseder, below its heading
or at the affected statement: "Superseded in part by `ADR-<new>`: <the replaced clauses>."
(`ADR-decision-ledger`, `ADR-partial-supersession-statements`).

The statement MUST begin "Supersedes in part `ADR-<old>`:" as its own paragraph or list item. Its source text
after the colon ends at the next blank line, list item or heading. One reciprocal pointer MUST repeat that source
text, code spans and links included, after collapsing whitespace. Additional pointers at affected statements MAY
carry local text. The statement SHOULD carry no trace, source citation, nested list or relative link. A whole
replacement uses the same form while its target is not superseded; after the author sets whole-replacement metadata,
the statement and pointer MAY stay. Visible-line masking excludes fences, comments, indented code and struck text;
the reader does not validate section placement. `RULE-decision-supersession` checks consistency.

**Consolidation groups**: an ADR consolidation MUST form each group by topic, with two or more members, and MUST place a
wholly superseded ADR in the group of its superseder. WHEN a partially superseding member and its target land in
different groups, the target's replacement MUST leave out the replaced clauses, and the superseding replacement MUST
state what it replaced and cite the target's replacement ID. An ADR kept outside the run whose `supersedes` names a
consolidated member MUST name the member's replacement instead, and that replacement MUST carry the matching
"Superseded in part by" line. WHEN a consolidated member partially supersedes an ADR kept outside the run, its
replacement MUST list that ADR in `supersedes`, and the kept ADR's pointer MUST name the replacement and repeat its statement text
(`ADR-decision-ledger`). On a decision, `supersedes` and `superseded_by` are metadata the index
does not read (`CAP-DOCS-document-model#provenance` covers Unit anchors), so they do not add reference-graph edges.
`devkit docs refs <ID> --supersedes` reads these relationships and statements independently (`CAP-DOCS-document-lookup`).
`RULE-decision-supersession` checks this metadata, the statements and their pointers (`CAP-GOV-spec-rules`
section 3.17). `RULE-document-reference` also resolves the ID an in-part line cites.
Review determines whether the clauses are wholly or partly replaced; neither rule interprets decision meaning.

WHILE the development approach is `sdd`, which owns decision revision (`ADR-document-system`), accepted
ADRs follow `ADR-decision-ledger`; review of the diff, not a rule, checks both rules:

- **Decision change**: reversing, invalidating, narrowing or widening a decision, or changing its scope, drivers'
  weight or consequences, MUST be recorded as a new ADR that replaces the earlier one wholly or in part as above.
- **Editorial edit**: an accepted ADR MAY be edited in place without a new ADR for wording and format, the
  template's current sections, stale paths and command, code and file names, references rewritten to canonical IDs,
  and metadata (`status`, `superseded_by`, `aliases`). An edit that changes what a statement decides is a decision
  change.

### Decision outcome traces

A Decision Outcome item ends each restated clause with a trace after `→` that names the restating document or rule
(the `decision-writing` instruction). devkit-docs parses these traces and computes their state on every read; no
decision stores it (`ADR-area-rollup`). Put contextual citations before the arrow and end the item with
the rule ID or architecture ID and section. The current contract supplies the strength. A trace can omit
the keyword (`ADR-intent-sources`).

1. **Outcome traces**: the document model MUST read, from each list item of a decision's Decision Outcome section,
   every trace that follows `→`: one or more target document IDs, each with an optional rule fragment, section text,
   quoted rule titles (`rule "<title>"`, `rules "<a>" and "<b>"`) or drafted rule names (`the **<name>** draft`,
   `the **<a>** and **<b>** drafts`), the RFC 2119 keyword when present and whether the item marks it `(planned)` or
   `(planned, <KEYWORD>)`, whether the ID is backticked or plain.
2. **Prose arrows ignored**: an arrow that no ID-shaped token follows right after it, past whitespace, MUST yield no
   trace, and an arrow outside
   Decision Outcome MUST yield none.
3. **Trace state**: a trace that is marked planned or names a drafted rule (`the **<name>** draft`) MUST be `stale`
   when every rule it names resolves, by fragment or by bold rule name, to a rule of a current document that is not
   planned, or, when it names no rule, when every document it names is a current document whose status is not
   `planned`; otherwise it MUST be `planned`. Any other trace is `restated`. `RULE-*` targets are no documents and
   never make a trace stale.
4. **Stale trace notice**: WHEN a whole-workspace `devkit rules check -p hygiene` runs, devkit-docs'
   `devkit.hygiene` extension MUST report one `DOCS_ADR_TRACE_PLANNED_STALE` notice per Decision Outcome item of an
   accepted decision that holds a `stale` trace, its `[FIX]` naming the backticked trace that replaces the marker.

A trace runs from its `→` to the next `→` in the item or the item's end, and stops after its last parenthesized
keyword or `planned` group, so prose after `(MUST).` is not read as a target. An item continued over several lines is
one item; fenced code, indented code and HTML comments yield no trace, and an ID inside a quoted rule title is no
target. A rule title or drafted name resolves to the one rule whose bold name derives the same non-empty slug, else
the one whose bold name is the same text, and is reported by that rule's ID (section 3.6) when no other rule shares
it, so a rule with an explicit ID is found by its name. The `[FIX]` keeps a target that has
not landed as written. The extension is registered as `docs-adr-traces` (`CAP-GOV-evaluation-lifecycle`); it reports
existing traces and never rewrites them, and it never changes the exit code. The area rollup use case counts the
traces of the decisions it relates to an area (`CAP-DOCS-document-lookup#related-decisions`).

### Purpose and direction

1. **Purpose groups**: Authors MUST place each kind under its purpose at the selected docs root, retaining
   the area, date, owner, filename and adjacent support in the layouts of section 3.2.
   File ADRs under `direction/decisions/` and independent materials under `reference/materials/`.
   `ADR-purpose-grouped-docs`, `ADR-adr-material-locations`, `CAP-DOCS-docs-bundle#root-selection`
2. **Direction placement**: Authors MUST keep shared Steering in `direction/steering/`, area values in
   `direction/steering/<area>/` and Intent in `direction/intents/<area>/`.
3. **Invariant reservation**: Authors MUST keep each invariant document at `direction/invariants/<area>/INV-<slug>.md`
   with its adjacent support under `INV-<slug>/`.
4. **Direction identity**: Authors MUST keep a single source per root, direction kind and stable record key
   across area changes.
5. **Scoped adoption**: WHEN adopting a subject or passage outside its owner, consumers MUST identify it and
   its applicability by an unambiguous typed relation or direct declaration.
6. **Local addition**: WHEN declaring a package refinement, authors MUST link the passage to the exact
   project choice it refines.
7. **Subject ownership**: WHERE a subject participates in area lookup, its owner MUST declare one owning area
   or explicit area-free applicability per root.
8. **Intent record form**: An Intent record MUST be a Markdown file without an `id`, with `title` and an English
   `summary` in its frontmatter, one subject declaration and the sections `Situation`, `Priority`, `Left open`,
   `Ask first` and `Examples` (`CAP-DOCS-document-model#direction-placement`).
   The existing `Basis` line accepts plain text for a direct answer and IDs for cited decisions
   (`CAP-DOCS-documentation-ownership#sourced-statements`).
9. **Project Steering topics**: Authors MUST keep project-wide direction in short, ID-free Markdown topics
   directly under the project root's `docs/direction/steering/` with no required header, sections or declaration.
   Test: `packages/devkit-docs/tests/integration/bundles/docs/test_steering_guidance.py`.
10. **Scoped values retained**: WHEN adding a project topic, authors MUST preserve existing declared values,
    their sources and scope under `CAP-DOCS-document-model#direction-placement` and
    `CAP-DOCS-document-model#direction-identity`.
    Test: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`.

11. **Intent path declarations**: An Intent author MAY declare workspace-relative file patterns in a
    nonempty `paths` sequence independently of `Scope`.
    Test: `packages/devkit-docs/tests/unit/features/documents/test_choice_paths.py`.
12. **Declared purposes**: WHEN declaring a broader purpose, the author MUST name a distinct Intent
    record on a visible `Advances: <root>/intent/<stem>` line directly under `## Purpose`.
    Test: `packages/devkit-docs/tests/unit/features/documents/test_purposes.py`.
13. **Purpose ancestry**: The declared links MUST form a directed acyclic graph.
    Test: `packages/devkit-docs/tests/unit/features/documents/test_purposes.py`.
14. **Association basis**: Authors MUST ground each path and purpose association in the human decision
    named in the record's `Basis` (`ADR-intent-sources`). Review only.

Keep a single optional Purpose section separate from the five required sections. Write one
unindented link per line to a unique current owner in the same root or `global`. The key names
a whole record across areas. Code, comments, struck text, ordinary mentions and other sections
declare no link. A repeated line has its own location. See `DESIGN-choice-identity` for the
file layout and `ADR-intent-coverage-and-purpose` for the distinction between the associations.

Project goals can guide a design even without a declaration. For example, `access.md` can contain only
“Keep checkout usable with a keyboard.” Background summaries cover separate files
(`CAP-DOCS-document-model#steering-documents`). Package and area values stay local because their scope
depends on their declarations and the project grant. A goal can point to an Intent without adopting
its scope. A governing priority follows `CAP-DOCS-documentation-ownership#steering-values`.

A declared project value can use the following form. Fence examples to keep them out of lookup.

```text
Subject: checkout
Owning area: payments
Scope: all
Choice: #access
Basis: The project owner requires keyboard access throughout checkout.

## Access
Keep every payment step usable without a pointer.
```

Of the direction records only invariant documents are an indexed kind (section 3.2). Steering and Intent stay ID-free.
The live index excludes prior kind directories. Old files cannot own IDs, shadow grouped documents
or contribute glossary terms. Background and glossary files confer no authority.

### 3.2 IDs and Kinds

An ID is `<PREFIX>-<slug>`: one of the prefixes below, a dash, then a letter or digit followed by letters, digits,
`_` and `-`. The prefix names the kind. The location column is where `RULE-id-convention` requires the document to
live; the index itself does not check it.

| Prefix | Kind | Location (checked by the rules) |
| --- | --- | --- |
| `CAP` | `capability` | `docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md` |
| `UC` | `usecase` | `docs/behavior/usecases/<area>/UC-<slug>.md` |
| `UX` | `ux` | `docs/behavior/ux/<area>/UX-<slug>.md` |
| `ARCH` | `architecture` | `docs/system/architecture/ARCH-[<NN>[-<n>]-]<slug>.md` |
| `ADR` | `decision` | `docs/direction/decisions/<YYYY-MM>/<YYYYMMDD>-<slug>.md` |
| `PROP` | `proposal` | `docs/work/proposals/...` |
| `PADR` | `proposal-decision` | `docs/work/proposals/...` |
| `SPEC`, `PLAN`, `TASKS`, `REC` | `spec`, `plan`, `tasks`, `reconcile` | `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/{spec,plan,tasks,reconcile}.md` |
| `FB` | `feedback` | `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/feedback/<slug>.md`, `specs/<YYYY-MM>/feedback/<YYYYMMDD>-<slug>.md`, `docs/work/proposals/PROP-<slug>/feedback/<slug>.md` |
| `MAT` | `material` | `docs/reference/materials/...` |
| `MS` | `milestone` | `<docs-root>/work/roadmap/MS-<slug>.md` (planned/active) or `<docs-root>/_archive/work/roadmap/MS-<slug>.md` (done/dropped) |
| `DESIGN` | `design` | `<docs-root>/system/designs/<area>/DESIGN-<word-led-slug>/design.md` |
| `DOMAIN` | `domain` | `<docs-root>/system/domain/<area>/DOMAIN-<word-led-slug>.md` |
| `OPS` | `operations` | `<docs-root>/reference/operations/OPS-<word-led-slug>.md` |
| `INV` | `invariant` | `<docs-root>/direction/invariants/<area>/INV-<word-led-slug>.md` |
| `KN` | `knowledge` | `<docs-root>/reference/knowledge/<topic>/KN-<slug>.md` or `glossary.md` |

The *Living Spec kinds* are `capability`, `usecase`, `ux`, `architecture`, `design`, `domain`, `operations` and
`invariant`. An `INV` token is an ID only if the first segment of its slug contains a letter, so a code span such as
`INV-1001` is plain text (`ADR-invariant-documents`).

A retired document of a Living Spec kind keeps its row's layout under `<docs-root>/_archive/`
(`CAP-DOCS-document-model#archive-placement`).

The table order is the kind order: `devkit docs list` sorts by it. Living Spec documents of a namespace live under
`docs/packages/<name>/` with the same layout (`CAP-DOCS-namespaces`).

The kind definition table in the documents models is the single definition of kinds
(`ADR-document-system`): one row per `Kind` member, in the order above, holds
the prefix and the per-kind facts the index and the rules read (its directory, its layout, Living Spec membership,
area scoping, the `RULE-spec-format` scope, whether a first H1 carries an ID token, the summary requirement, whether it bears
`entrypoints`, whether its numbered items are rules (section 3.6), its terminal statuses, its fix-time default status and the relation fields that take its IDs). The
ID pattern and prefix map derive from the rows. A table with a missing, extra or reordered row, a prefix or relation
field in two rows, or an inconsistent row MUST fail with `KindTableError`; a consumer that lacks a fact a kind needs
MUST fail the same way instead of applying another kind's. A layout is `flat`, `area` or `area-bundle` with its
anchor file name; area scoping derives from it (`area` or `area-bundle`), and the layout anchor is independent of the
summary anchor. A Living Spec ID is the file stem for `flat` and `area` kinds and the bundle directory name for
`area-bundle` kinds (`ADR-area-scoped-design-bundles`). Other path grammars and lifecycles stay kind-specific code.
Consumers MUST read the rows through `definitions()` or `definition(kind)` when they run, never through constants
bound at import, so an injected table changes their results; the ID grammar (`PREFIXES`, `ID_SOURCE`, `ID_PATTERN`)
is the one exception, built from the rows at import (`packages/devkit-docs/tests/unit/features/documents/`). The
table MUST NOT hold a template field: templates stay bundle files that no code reads.

The `ux` row (`ADR-ux-screens`) is a Living Spec, area-scoped kind with an always-required summary, a heading
token, no `entrypoints`, the Living Spec statuses and terminal `retired` of section 3.1 and no relation field that
takes its IDs: a use case cites a UX ID in step prose, and `RULE-ux-links` and `RULE-ux-coverage` check those
citations against the UX document's Interactions table (`CAP-GOV-spec-rules`).

The `invariant` row (`ADR-invariant-documents`) is a Living Spec, area-scoped kind with rules, an always-required
summary, a heading token and no `entrypoints`. A capability's `invariants` field takes its IDs.

1. **Followed invariants**: A capability MAY declare `invariants`, a list of the IDs of the invariant documents it
   follows. IF another kind declares the field, THEN the parser MUST record an issue, which `RULE-document-reference`
   reports. An invariant document names no follower; `devkit docs refs <INV ID> --direction in` lists them.
2. **Invariant support**: An invariant document's support MUST live under `<INV ID>/` beside the document. The
   subdirectory `model/` holds its model. Files there need no ID and are no indexed documents. `RULE-id-convention`

### Formal role schema

Design/domain/operations MUST declare nonempty string id, title, status and double-quoted English summary, and
first H1 `# [ID] title` matching the path-derived ID and metadata. Slugs are lowercase ASCII kebab case with a letter
in the first segment. All three are Living Spec kinds in every docs root. A design is an `area-bundle`: the directory
`<docs-root>/system/designs/<area>/DESIGN-<slug>/` with the anchor `design.md`, whose directory name is the ID. A domain
document is `area`-scoped: the file `<docs-root>/system/domain/<area>/DOMAIN-<slug>.md`. Both MUST declare `area` equal to
their area directory; an area is a directory name the project chooses, and no registry lists valid areas. Operations
documents stay `flat` at `<docs-root>/reference/operations/OPS-<slug>.md` and MUST omit `area`. Status follows
`CAP-DOCS-document-model#living-spec-status`. Retirement moves the document into its root's archive
(`CAP-DOCS-document-model#archive-placement`) and makes it historical by `CAP-DOCS-document-model#terminal-statuses`:
hidden from default browse/search, still resolvable and checked. Successors go in prose and optional related_*
edges, not ADR supersession. DOMAIN/OPS MUST omit entrypoints; DESIGN MAY declare safe existing workspace-relative
paths.
Role documents MUST omit proposal, proposals, decomposed_from, depends_on, milestone, supersedes and superseded_by; spec/plan
current references and descriptive metadata stay available to them.

related_designs, related_domains and related_operations MAY appear on every indexed kind as typed ID lists. Each
MUST contain existing targets of its declared prefix without repeated canonical targets; resolving same-prefix
aliases are rewritten as current references. Aliases are same-prefix identity, not edges. These lists carry no
reciprocal or cycle constraint. IDs and aliases are repository-wide across namespace roots.

Independent Markdown detail has a formal peer ID: a peer design bundle, or a peer domain or operations file. Inside
a design bundle only `design.md` carries an ID; every other file at any depth is parent-owned support of the bundle's
design. Domain and operations parent-owned support lives under `<ROLE-ID>/artifacts/` beside its parent file, in the
domain area directory or the flat operations directory, with one same-root canonical parent. Supporting Markdown
names its parent and MUST NOT declare any parser-recognized identity field (`id` or `reconcile_id`) or an H1 ID
token. CSV/images need no fake IDs. Canonical support is ID-free and unindexed. Identified Markdown at any depth of a
design bundle, including a nested `DESIGN-*/design.md`, is a stray: bundles never nest, and independent detail
becomes a peer bundle. A design bundle without `design.md` is an orphan. Invalid, orphan or identified support and
stray Markdown fail identity governance. `README.md` remains optional navigation, exempt in area directories and
bundles; under `<ROLE-ID>/artifacts/` it is supporting Markdown. An area move changes the path and `area` and keeps the ID, aliases and incoming references; `devkit rules
fix` repairs a stale `area` but never moves files. A move across docs roots changes namespace membership. Same-kind
rename/root move carries the bundle or artifact subtree and repairs ordinary links; an archive move follows
`CAP-DOCS-document-model#archive-moves`, `CAP-DOCS-document-model#archive-link-repair` and
`CAP-DOCS-document-model#archive-move-destination`. Split/reclassification assigns
every retained support file one parent.
Cross-kind reclassification retains the old node retired; cross-prefix aliases remain invalid.

`ADR-formal-role-document-identities` owns this lasting schema decision, and `ADR-area-scoped-design-bundles` owns
the design bundle and domain area path grammar. The design/domain/operations Kind values follow the earlier
ones, whose values and order stay, and add no Document/Reference JSON key. Templates include the three formal role
files. Role documents add no docs-to-spec import or implicit delivery lifecycle.

#### Knowledge files

1. **Knowledge addresses**: Authors MUST place knowledge under a project or registered package docs root in
   `reference/knowledge/<topic>/`, using `KN-<slug>.md` matching the ID or one `glossary.md` per topic. `RULE-id-convention`
2. **Knowledge names**: Authors MUST use lowercase ASCII letters and digits in words separated by single hyphens,
   with a letter in the first word, for topics, knowledge slugs and entry keys. `RULE-id-convention`
   Reserve the topic `materials` and all filenames excluded by `CAP-DOCS-document-model#index-exclusions`.
3. **Knowledge header**: Authors MUST supply English frontmatter with the fields below and a matching
   `# [<ID>] <Title>` heading. `RULE-spec-format`
4. **Entry extent**: WHEN reading a glossary, the parser MUST associate each unfenced column-zero
   `## <English name> {#<key>}` with the body until the next level-two heading or end of file.
   Ignore comments and fenced examples. Preserve the unique local key through display edits.
5. **Evidence coverage**: Authors MUST identify a supporting passage and its limits for each external claim.

Knowledge is supporting material with no area, status, archive path, numbered rules or entrypoints.
Require nonblank strings for `id`, `title`, `summary` and `type` and a nonempty list of nonblank
situations in `when`. Only `glossary.md` takes type `glossary`. Other pages take `concept`, `method`,
`pattern`, `standard` or `case`. Optional `terms` lists alternate nonblank English expressions.
Reserve `aliases` for document identity. Use `Equivalent:` in the body for translated spellings.

A glossary contains at least one entry. Give each entry one nonblank English `Definition:` line,
at least one English `When:` line and optionally one English expression per `Terms:` line.
Put at least one evidence row on each page or in each entry, below the claim or group it supports.

```text
Evidence: <source> | <passage> | <version> | <YYYY-MM-DD> | <limits>
```

All five cells are nonblank and pipe-free. Use a material ID in a code span or an absolute HTTP(S)
URL with a host and a numeric port in range when specified. Identify the supporting passage, revision (or `unversioned`), calendar day checked
and limits for that source. Keep different conditions separately attributable.

### 3.3 References

1. **Full IDs only**: A document MUST reference another by its full ID, never by a Markdown path.
2. **Relation fields** (frontmatter): `usecases`, `capabilities`, `related_usecases`, `related_capabilities`, `related_designs`, `related_domains`, `related_operations`, `invariants` hold a list
   of IDs; `spec` and `plan` hold one ID. On knowledge documents, `related` lists knowledge document IDs. A UX document declares `usecases` (the use cases whose steps cite it) and
   `capabilities` (the capabilities whose state or operations it presents), and a scalar `element` (`screen`, `modal`
   or `panel`) that is not a reference. Only milestones may declare `proposals`, a list of distinct exact PROP anchor IDs.
   Each item yields an outgoing `REFERENCES` edge to the proposal. An incoming lookup from the proposal finds
   its owner (`INV-request-ownership#milestone-membership`). No document may declare `milestone`.
   Milestones may declare `depends_on`, a list of MS IDs. On proposal and spec anchors `depends_on` takes
   a list of exact PROP or SPEC anchor IDs. Omit an empty optional field; an explicit empty list is valid. Auxiliary documents cannot declare unit prerequisites. Completed SPEC targets remain resolvable and are terminal for unit cycle traversal; the MS and unit graphs stay separate. A field of the wrong shape (a scalar where a list is expected, a non-string
   item) is recorded as an issue and skipped; `RULE-document-reference` reports it.
3. **Prose references**: A single-backtick code span holding exactly one ID (the canonical form) or the same ID in
   square brackets (the bracket form, which `devkit rules fix` converts to the canonical form). The span or bracket
   may instead hold a rule or entry citation with a capability, invariant or knowledge document ID, `#` and a fragment, every character up to
   the closing backtick or bracket (`[` and `]` excluded inside a code span), such as
   `CAP-DOCS-document-lookup#workspace`. Only `CAP` and `INV` (rules) and `KN` (entries) take a fragment; any other `<ID>#...` is no
   reference. A rule or entry citation is a reference to its document whatever its fragment, so a malformed fragment is
   reported rather than ignored (`ADR-rule-references`).
4. **Prose exclusions**: fenced code blocks (a run of three or more backticks or tildes indented at most three
   spaces, closed by a run of the same character at least as long), lines indented four or more spaces, HTML
   comments, backslash escapes, every other inline code span, `~~strikethrough~~`, and link or image labels
   (`[label](...)`, `[label][ref]`, `[label]:`, `![alt]`) MUST NOT yield references. An inline span may continue on
   the following lines of its paragraph; an opener nothing closes is literal text.
5. **Self heading**: on a heading line starting with `# `, the document's own ID (the `# [<ID>] Title` token) is not a
   reference.
6. **Provenance**: `proposal` (the proposal a spec was handed off from), and `decomposed_from`/`supersedes` on Unit anchors, are provenance, not current references. They are kept apart from the reference graph: `refs` does not show them and reference rules do not require their sources to exist. New origin fields are scalar PROP IDs; wrong shapes and kinds are errors.
7. **Positions**: every reference MUST keep its field (`body` for prose), its 1-based line and column, and the
   character offsets of the document ID in the file (quotes included for a quoted frontmatter value), so a fix
   rewrites exactly what was read and nothing else. A rule or entry citation also keeps its fragment as written and the offset
   where the fragment ends; any other reference has no fragment.

8. **Graph projection**: The document graph MUST resolve document and alias identities through the index built
   from Markdown on each invocation (`ADR-document-graph-comparisons`).
9. **Graph citation identity**: Each edge MUST preserve the physical source path and ID, field, position, written
   target and any source rule from the citation's extent and target fragment as written.
10. **Graph target resolution**: IF a target cannot be uniquely resolved, THEN the graph MUST record the failure
    at the document, rule or entry level where it occurs, retaining a uniquely resolved document for a failed fragment.
11. **Declared dependency**: The graph MUST represent each explicit prerequisite of a milestone or Unit anchor
    once as `DEPENDS_ON` and each other indexed reference once as `REFERENCES`.
12. **Graph supersession**: The graph MUST represent each ADR or PADR supersession entry separately as
    `SUPERSEDES` with the pair scope and optional statement of `CAP-DOCS-document-lookup` §3.3a, marking
    PADR sources as proposed in either direction.

A `Document` carries its ID, physical path, status, history flag and namespace. An `Unresolved` endpoint
identifies a missing or ambiguous document by spelling and reason. An alias gives another spelling for a
document. It adds no edge. Ordinary `refs` totals include both references and dependencies. For incoming
`refs --supersedes` parity, count only distinct ADR sources. For outgoing parity, count every entry.

#### UX interactions

1. **Content identity**: WHEN projecting a Trigger selector, the graph MUST link only the unique matching item declared in the same physical UX document.
2. **Unresolved content item**: IF the selector is absent, invalid, unmatched or ambiguous, THEN the graph MUST retain the row with the association failure reason.
3. **Interaction provenance**: WHEN reading a UX interaction, the graph MUST preserve one distinct occurrence with its source ID, path, line, span and authored cells.
4. **Interaction links**: WHEN resolving step, destination and capability declarations, the graph MUST retain each written reference with its resolved endpoint or failure reason.
5. **Step identity**: WHEN linking a step, the graph MUST use its resolved use case and unique main or extension key.
6. **Interaction destination**: WHEN reading a Target, the graph MUST distinguish empty cells, terminal actions, unresolved targets and resolved UX documents.
7. **Global action**: WHEN an interaction declares a global action, the graph MUST preserve its reason without assigning a step.
8. **Interaction rule citations**: WHEN projecting a Capability cell, the graph MUST retain each indexed capability reference with its written fragment and any rule error alongside the resolved document.
9. **Content isolation**: The graph MUST keep derived interaction links separate from indexed citations and their counts.

For `ADR-ux-interaction-occurrences`, the graph reads the same seven-column Interactions table
and main and extension step keys as `RULE-ux-links`. A row retains its trimmed cells, including
escaped bars and suffixes. The line is one-based. Its zero-based, half-open character span covers
the physical row through the last character before the newline. The opaque occurrence ID derives
from the source ID, path and span. It identifies a row within one snapshot, even with identical feedback.

A Content list item can end with ` {#item:files}`. An interaction selects that item by ending its
Trigger with ` {item:files}`. Use one final marker separated by whitespace, outside code and examples.
Start the key with a lowercase ASCII letter. Continue with lowercase ASCII letters or digits,
optionally separating groups with single hyphens. Only a valid selector is removed from the display
trigger. A missing selector is `absent`, bad syntax is `invalid`, and zero or multiple declarations
give `missing` or `ambiguous`. Labels, position and the UX object register never bind a trigger.

Keep From and To as authored. A global Step requires a reason. Separate unresolved pairs and malformed
text from an absent Step. A terminal Target names `back`, `close` or `end`. A blank Capability has no
binding. Each indexed citation in that cell follows `CAP-DOCS-document-model#graph-target-resolution`.

### 3.4 Index

1. **Built per load**: `DocumentIndex.load` MUST walk `docs/` and `specs/` (sorted, symbolic links skipped) or read
   the file list a caller supplies, read every file, and build the ID and alias maps, historical documents, problems
   and order from those files on every load. The rules supply the run's workspace cache, so a snapshot run
   (`check --staged`, `--ci`) indexes the snapshot and a fix is seen by the recheck.
2. **Parse reuse**: a file's parse result MUST be reused only for the same workspace-relative path and the exact text
   the reader returned; within a process this makes the rules of one run parse every file once.
3. **Parse memo**: WHERE `<root>/.devkit/transient/` is a directory, the index MUST keep parse results between processes
   in `<root>/.devkit/transient/docs/document-index.json`, each entry keyed by the path and the BLAKE2b digest of the
   UTF-8 encoding of the text parsed, the whole file under a parser fingerprint (the format version, the source of the
   read, parse and codec modules, the PyYAML version, libyaml presence and the Python version) (`ADR-document-system`).
   A stored result is a document, "no document", a malformed-frontmatter reason or an "unstorable" marker; a file that
   cannot be read or decoded has no entry. The memo is used only on the safe memo path shared with the rule facts memo
   (`devkit_core.core.memo`): no symbolic link, non-directory or directory that resolves elsewhere at any component from
   `.devkit/` down, and a regular file or none at the memo path; a writing load creates a missing `docs/`. A memo with
   any top-level key besides `version`, `fingerprint` and `entries` is discarded. A memoized load MUST return the same
   entries, rules, markers, citation fragments and offsets as a fresh one. Format version `6` stores each rule's `marker`,
   `malformed` and `declared` explicit ID without a work ID and no reference `marker` (`ADR-bare-planned-markers`,
   `ADR-explicit-rule-ids`), so an older memo is discarded.
   `DESIGN-document-graph-refresh` describes the stored entries and citation offsets for snapshot readers.
   Deleting the file is always safe. The next writing load rebuilds it.
4. **Memo writes**: only a load that walks the workspace with the default reader outside a non-writing scope MUST write the memo, and only when
   its entries differ from those it read (a new, changed or removed file, or a discarded memo), by atomic replace
   without a lock; a load with a supplied file list or reader reads the memo and never writes it
   (`ADR-document-system`).
5. **Memo silence**: IF the memo is unreadable, malformed, of another version or fingerprint, holds an entry
   that cannot be rebuilt, is a non-regular file or cannot be written, THEN the index MUST return a fresh build's
   result with no advisory, notice or exit-status change, logging one line visible under `-v`; a non-regular file
   at the memo path is never removed or replaced. A writing load creates a missing memo without a log line
   (`packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`).
6. **Resolution**: resolving an ID MUST go through the canonical mapping (section 3.5) and return the one document
   it names, else raise `DOCS_ID_UNRESOLVED` (no document) or `DOCS_ID_DUPLICATE` (several declare the ID, or
   several declare the alias; `[TARGET]` lists their paths).
7. **Reference queries**: Outgoing references are grouped by canonical target ID (an alias with its document) and
   incoming references, written with the document's ID or a resolving alias, by source ID, both in ID order. A target
   that no single document declares stays in the result (a dangling or ambiguous reference). A rule or entry citation counts as
   a reference to its document. For one rule, incoming references are the citations whose fragment is exactly its
   slug, and outgoing references the prose references within its extent (section 3.6).
8. **Rewriting**: `rewrite` replaces only parsed references whose target a mapping names, never other occurrences
   of the ID. A quoted frontmatter value keeps its quote style; a bracket reference becomes a code-span reference
   (mapping an ID to itself converts the notation only). A rule or entry citation keeps its fragment: only its document ID is
   replaced, and its bracket form is converted whole.
9. **Rule resolution**: Resolving a rule ID `<document ID>#<slug>` MUST resolve its document part as in
   `CAP-DOCS-document-model#resolution`, then return the one rule of that document with that slug, else raise
   `DOCS_RULE_UNRESOLVED` (the fragment is not a valid slug, or no rule of the document has it) or
   `DOCS_RULE_DUPLICATE` (several rules share it; `[TARGET]` lists their lines) (`ADR-rule-references`).
10. **Incoming citations**: WHEN a document, entry, rule or alias changes, the reader MUST revisit affected references in
    unchanged sources, including previously unresolved names.

11. **Entry resolution**: WHEN resolving a knowledge fragment, the index MUST resolve the document first and match
    exactly one key in that glossary. `ADR-knowledge-entry-references`
12. **Entry references**: The index MUST count entry citations toward their parent, restrict incoming entry
    references to the canonical document and key and restrict outgoing references to the selected entry extent.
13. **Entry repairs**: WHEN canonicalizing an alias or bracket form, a fix MUST preserve the written entry
    fragment and replace only the parsed span. `RULE-document-reference`

### 3.5 Aliases

1. **Field**: any ID-bearing document (`CAP`, `UC`, `UX`, `ARCH`, `ADR`, `MS`, `MAT`, `KN`, `PROP`, `PADR`, `SPEC`, `PLAN`,
   `TASKS`, `REC`, `FB`; namespace documents included) MAY declare `aliases`, a list of previous or alternate IDs of
   itself. No kind refuses it.
2. **Shape**: each item MUST be a full ID with the declaring document's own prefix, MUST NOT be its own ID, MUST NOT
   repeat, and MUST NOT have a legacy date- or number-based form (the forms `RULE-id-convention` reports). A
   malformed field or item is left out of the index and recorded as an identity issue that `RULE-document-reference`
   reports on every document, materials and completed specs included.
3. **Identity, not reference**: `aliases` is not a relation field. Its entries are not references, are not counted as
   incoming references and are never rewritten.
4. **Canonical mapping**: `DocumentIndex.canonical` maps a written target to its document and the alias used. A
   declared ID always wins; an alias resolves only when exactly one document declares it and no document has it as
   its ID. Otherwise the alias collides: the collision is reported on every document involved, and the target
   resolves as it would without the alias, or stays ambiguous. Resolution, reference queries, the `depends_on` cycle
   graphs, traceability and identity checks use this mapping. Milestone membership requires the
   proposal's own ID, so an alias cannot stand in for a list entry.
5. **Renaming**: a document whose ID derives from its path (`CAP`, `UC`, `UX`, `ARCH`, `SPEC`, `PLAN`, `TASKS`, `REC`,
   `FB`) is renamed by moving the file, setting the new ID and keeping the old ID in `aliases`; renaming a spec bundle
   keeps an alias on every file whose ID derives from the bundle slug (`spec.md`, `plan.md`, `tasks.md`,
   `reconcile.md`). An ADR gains aliases from its PADR at handoff (`CAP-DLV-proposal-planning`) or, as a consolidation
   replacement, lists the IDs of the ADRs it retires (`ADR-decision-ledger`). One `devkit rules fix` then moves current documents to the new ID.
   The current documents it rewrites include ADRs and PADRs (`ADR-decision-ledger`) and the
   `feedback/` files of every spec bundle, whatever the bundle's or the feedback's status
   (`CAP-DOCS-document-model#historical-documents` and `CAP-DOCS-document-model#terminal-statuses`), so a rename's
   write scope owns every path that references the old ID except historical files (completed spec bundles outside
   `feedback/`, done or dropped milestones) and materials, which stay as written and resolve through the alias.
   `uv run devkit docs refs <old-id> --direction in -n 0` lists the referencing paths, those included.
   The same fix rewrites the old ID where an unindexed quick reference (`docs/reference/development/`, `guides/`, package and
   tool READMEs by default; `CAP-GOV-spec-rules`) cites it in a code span. A manual sweep (`rg <old-id>`) still
   covers plain-text mentions, feedback `target` fields included, and every ID-free file outside the configured quick
   references, such as the root `README.md` and agent guides. Because the fix rewrites every code-span alias, a
   rename spec writes the old IDs as plain text, never in a code span, in its mapping tables and prose, so its record
   keeps which IDs were renamed.
6. **Declaration across contracts**: wherever another contract refuses or reports an ID that a document declares (a
   taken spec or proposal slug, a duplicate PADR, a graduating ADR), an alias declaration counts as a declaration;
   wherever a command takes an ID argument that it resolves through the index (`devkit docs resolve`, `refs`,
   `entrypoints --target`), an alias resolves to its canonical document.
7. **Rule citations**: the document part of a rule citation or rule ID MAY be an alias; it resolves through the
   canonical mapping, and the rename fix rewrites the document part and keeps the fragment. Rules have no aliases
   (user, `ADR-capability-rule-ids`): renaming a rule without an explicit ID changes its ID, and adding, changing or
   removing an explicit ID changes it too (`CAP-DOCS-document-model#explicit-rule-id`). `RULE-document-reference` reports a citation of
   the old ID left in current documents, background files and quick references; elsewhere (historical files,
   materials, bundle assets, source comments, docstrings) it stops resolving without a report.

### 3.6 Rules

1. **Rule population**: In the body of a capability or invariant document, every list item that starts at column 0
   with `<number>. ` and whose text opens with a bold span MUST be a rule, in any section. Bullets, indented (nested)
   items, numbered items without a leading bold span, and lines the prose exclusions of
   `CAP-DOCS-document-model#prose-exclusions` mask as code or comments MUST NOT be rules; a nested item belongs to the
   rule containing it. Other kinds have no rules (`ADR-capability-rule-ids`).
2. **Rule name**: a rule's name is the content of its leading bold span only; text after the closing `**` (the body,
   a marker, a parenthesis) never changes it.
3. **Rule slug**: unless the rule has an explicit ID (`CAP-DOCS-document-model#explicit-rule-id`), the slug MUST be
   computed from the name by keeping code-span text without its backticks, dropping
   apostrophes (`'` and `’`), decomposing to ASCII (NFKD, non-ASCII dropped), lower-casing, turning each run of
   characters outside `[a-z0-9]` into one `-` and trimming `-` at both ends. A valid slug matches
   `[a-z0-9]+(-[a-z0-9]+)*`; a name that yields none is invalid without an explicit ID. There is no length cap.
4. **Rule ID**: A rule's ID is `<document ID>#<slug>`, where the document is a capability or an invariant document,
   unique per document only: the same slug in two documents names two rules.
5. **Rule extent**: a rule runs from its item line to its last non-blank line before the next column-0 list item or
   heading (prose lines only), or before the first non-blank line that follows a blank line and is neither indented
   nor a list item (a section paragraph or table), or to the end of the body; indented continuation lines and nested
   items belong to it.
6. **Computed on every parse**: rule IDs MUST be derived from the text on every parse; apart from a rule's own
   explicit ID suffix, no anchor, frontmatter field or generated file stores them.
7. **Slug collisions**: a slug shared by two rules of one document, explicit or derived, a name that yields no slug
   without an explicit ID, or a malformed explicit ID, is an error of `RULE-capability-rule-ids` (`CAP-GOV-spec-rules`);
   no suffix is added automatically.
8. **Rule markers**: a marker is a square-bracket span on a rule's item line, as the prose exclusions of
   `CAP-DOCS-document-model#prose-exclusions` mask it, right after the closing `**` of the bold span (after its
   explicit ID, when it has one) and separated from it by whitespace or by one `:` and whitespace, with nothing else
   between and not followed by `:`. The canonical form is `N. **Name**: [planned] <rule text>`; `N. **Name.**
   [planned]`, `N. **Name** [planned]` and `N. **Name** {#<id>}: [planned]` are also read. The lower-case keywords are `planned` and `partial`, each followed by `]`, `:` or whitespace. A bare
   `[planned]` marks behavior not built yet and names no work item; a bare `[partial]` marks a rule that holds only
   in part as a lasting state, its limit stated in the rule text. A planned rule that changes a current rule has a
   different bold name and the first sentence `Replaces **<current name>**.`. At most one marker per rule: a second
   bracket after it is rule text. The marker never changes the rule name, slug or ID (`ADR-bare-planned-markers`).
9. **Marker lookalikes**: a bracket at the marker position that opens with a keyword but does not match
   `CAP-DOCS-document-model#rule-markers` (an argument after the keyword, a legacy `[planned: <ID>]` included, a
   wrong separator, no closing `]`) MUST still be a marker of that keyword, malformed, so it surfaces as a hygiene
   notice (`CAP-GOV-spec-rules` section 3.18) instead of reading as current behavior, and text inside its bracket (to
   the end of the item line when it has no closing `]`) MUST NOT yield a reference. Marker text anywhere else (rule
   text, prose, bullets, nested and unnamed items, fenced or indented code, HTML comments, inline code, an escaped
   bracket, other document kinds) MUST NOT be a marker.
10. **Marker record**: each rule record MUST carry `marker` (`planned`, `partial` or null) and `malformed` (true for a
    lookalike of `CAP-DOCS-document-model#marker-lookalikes`) and no work ID; no reference record carries a `marker`
    field, because a marker yields no reference; the parse memo stores both fields (section 3.4).
11. **Explicit rule ID**: WHERE a rule's item line has `{#<id>}` right after the closing `**` of its bold span, with
    only spaces or tabs between, as the prose exclusions of `CAP-DOCS-document-model#prose-exclusions` mask the line,
    the rule's slug MUST be `<id>` in place of the slug derived from its name, when `<id>` is a valid slug; a
    malformed `<id>` (any other text, empty included) MUST give the rule no ID. `{#...}` anywhere else on the line
    (after a colon or marker, in a code span) is rule text, and the rule name stays the bold span alone. Every
    consumer of a rule ID (rule resolution, rule citations, reference queries, contract markers, traces, notices)
    MUST use this slug. The rule record carries `declared`, the text inside the suffix or null, and the parse memo
    stores it (`ADR-explicit-rule-ids`). Example: `1. **장비 강화** {#equipment-upgrade}: ...` has the ID
    `<document ID>#equipment-upgrade`.

## 4. Interfaces & Data Contracts

### 4.1 Frontmatter Fields Read by the Model

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | string | The document ID. |
| `reconcile_id` | string | The ID of a reconcile record (used when `id` is absent). |
| `status` | string | Lifecycle status (`CAP-DOCS-document-model#living-spec-status` for Living Spec kinds); `completed` on a `spec.md` makes its bundle historical, its feedback aside; a terminal status makes the document historical for browsing (`CAP-DOCS-document-model#terminal-statuses`). |
| `title` | string | Display title (any language). |
| `summary` | string | One or two English sentences; embedded by search. |
| `type` | string | Knowledge page or glossary type (§3.2). |
| `when`, `terms` | list of strings | Use situations and optional alternate English terms. |
| `related` | list of IDs | Knowledge documents related to this knowledge document. |
| `area` | string | Area of a capability, use case, UX, design, domain or invariant document (its area directory). |
| `element` | string | What a UX document describes: `screen`, `modal` or `panel` (read by `RULE-ux-links`). |
| `usecases`, `capabilities`, `related_usecases`, `related_capabilities`, `related_designs`, `related_domains`, `related_operations` | list of IDs | Relation fields. |
| `invariants` | list of `INV` IDs | The invariant documents a capability follows; no other kind declares it. |
| `spec`, `plan` | ID | Relation fields. |
| `proposal` | ID | Provenance of a handed-off spec. |
| `aliases` | list of IDs | Previous or alternate IDs of the document itself (section 3.5); identity, not references. |
| `namespace` | string | Namespace of a spec or proposal bundle (`CAP-DOCS-namespaces`). |
| `entrypoints` | list of paths | Code entrypoints of a capability, use case or canonical DESIGN document; DOMAIN, OPS and INV omit the field (`CAP-TRACE-code-entrypoints`). |

### 4.2 Document Record (JSON)

Commands that print documents in JSON use the record `id`, `kind`, `path` (workspace-relative), `status`, `title`,
`area`, `summary`; an absent or non-string value is `""`. A reference is `target`, `source`, `path`, `field`, `line`,
`column`, `bracket` (`true` for the bracket form) and `rule` (the fragment of a rule citation as written, `null`
otherwise), plus `entry` for the written knowledge fragment (null otherwise). Both are null on a bare ID. A rule marker yields no reference (`CAP-DOCS-document-model#marker-lookalikes`).

### 4.3 Error Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `DOCS_DOCUMENT_INVALID` | `WARNING` | `DocumentInvalidWarning` | A file under `docs/` or `specs/` cannot be read as UTF-8 or has malformed frontmatter (including a non-string `id`, `reconcile_id` or `status`); it is left out of the index. If the index cannot scan a directory or inspect an entry, it reports the affected path and keeps accessible results. Returned under `notices`; exit `0`, `1` under `--strict`. A parseable workspace with conflicting records, an unregistered namespace or an identity collision remains indexed and visible for repair. |
| `YAML_BINDING_UNAVAILABLE` | `ERROR` (execution failure) | `YamlBindingUnavailableError` | A YAML read starts without PyYAML's `CSafeLoader`; exit `2` before parsing or memo reuse, and never as `DOCS_DOCUMENT_INVALID`. |
| `DOCS_ID_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `UnresolvedIdError` | No document declares the ID. |
| `DOCS_ID_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateIdError` | More than one document declares the ID, or (no document declaring it as its ID) the alias; `[TARGET]` lists them. |
| `DOCS_ENTRY_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `UnresolvedEntryError` | Invalid or absent entry key on a resolved document. |
| `DOCS_ENTRY_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateEntryError` | Several headings declare the key. |
| `DOCS_RULE_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `UnresolvedRuleError` | A rule ID's capability resolves but its fragment is not a valid slug or no rule of the capability has it. |
| `DOCS_RULE_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateRuleError` | Several rules of the document share the slug; `[TARGET]` lists their lines. |
| `DOCS_ADR_TRACE_PLANNED_STALE` | `NOTICE` | `devkit_docs.base.errors.AdrTracePlannedStaleNotice` | `devkit rules check -p hygiene` (whole workspace): a Decision Outcome item of an accepted decision holds a `stale` trace (`CAP-DOCS-document-model#stale-trace-notice`); `[TARGET]` is `<path>:<item line>` and `[FIX]` the backticked replacement trace. The exit code is unchanged, also under `--strict`. |

### 4.4 Library

```python
from devkit_docs.features.documents import DocumentIndex, Kind, is_id, kind_of, rewrite

index = DocumentIndex.load(root)  # documents, by_id, by_alias, problems (DOCS_DOCUMENT_INVALID), historical
document = index.resolve("CAP-CORE-search")  # an ID or an alias; UnresolvedIdError, DuplicateIdError
document, alias = index.lookup("CAP-CORE-old")  # alias is None for a declared ID
index.canonical("CAP-CORE-old")  # (document, alias) or None when no document or several match
index.canonical_id("CAP-CORE-old")  # the canonical ID, else the written value
index.alias_collisions()  # [(alias, [every document involved]), ...]
index.outgoing(document)  # {canonical target ID: [Reference, ...]}
index.incoming(document.id)  # {source ID: [Reference, ...]}, alias-written references included
index.is_historical(document)  # a completed bundle's file outside its feedback/, or a done/dropped milestone
index.is_terminal(document)  # its status is one of its kind's terminal_statuses in the kind table (rule 8)
index.is_browsing_historical(document)  # what list and search hide unless asked: either of the above
document, rule, alias = index.lookup_rule("CAP-CORE-search#ranking")  # UnresolvedRuleError, DuplicateRuleError
index.rule_incoming(document, rule.slug)  # {source ID: [Reference, ...]}: citations of that rule
index.rule_outgoing(document, rule)  # {canonical target ID: [Reference, ...]}: references inside its extent
glossary, entry, alias = index.lookup_entry("KN-animation-glossary#pivot")
index.entry_incoming(glossary, entry.key)
index.entry_outgoing(glossary, entry)
```

`document.entries` lists `KnowledgeEntry` records with `key`, `name`, `line` and inclusive `end_line`.
`Reference.entry` and `Reference.entry_end` hold the written key and exclusive fragment end.
Use `split_entry` for entry addresses. Contract markers still accept only rule IDs.

`document.rules` lists the `Rule` records of a capability or invariant document (`slug`, `name`, `line`, `end_line`, `marker`, `malformed`,
`declared`) in document order; `Reference.rule` is a citation's fragment. `devkit_docs.features.documents.models.ids` holds the one implementation
of the rule grammar that later checks and markers import: `rule_slug(name)`, `effective_rule_slug(name, declared)`,
`is_rule_slug(value)`,
`rule_id(document_id, slug)`, `split_citation(value)` and `CITATION_SOURCE`; `is_id` and `ID_PATTERN` stay
document-only.

`definitions()` returns the kind table in kind order and `definition(kind)` one row (`KindDefinition`);
`relation_prefixes()` maps each relation field to the prefix it takes, `by_prefix(value)` returns the row whose
prefix opens `value` as `<PREFIX>-...`, and `KindTableError` reports an inconsistent table or a missing fact. A row's
`summary` is a `Summary` (`always`, `anchor`, `never`) and its `format_scope` a `FormatScope` (`none`, `global`,
`every-root`). `PREFIXES` and `TERMINAL_STATUSES` are copies of the rows taken at import: `PREFIXES` belongs to the
ID grammar, and `TERMINAL_STATUSES` is for library callers only, since `is_terminal` reads the table when it runs.

```python
from devkit_docs.features.documents import decision_traces, outcome_traces, replacement, trace_state

traces = outcome_traces(text)  # [OutcomeTrace(item_line, line, text, targets, keyword, planned), ...]
traces[0].targets  # (TraceTarget(document, backticked, slugs, titles, drafts, section), ...)
decision_traces(index, decisions)  # {decision ID: (OutcomeTrace, ...)}, read from each file
trace_state(index, traces[0])  # "restated", "planned" or "stale" (RESTATED, PLANNED, STALE; TRACE_STATES)
replacement(index, traces[0])  # the backticked trace for a stale one: "→ `CAP-X-y#slug` (MUST)"
```

`parse_document(path, text)` reads one document (`None` without a well-formed ID); `visible_lines` is the prose
scanner behind reference extraction; `is_document_path` decides whether a workspace-relative path can hold an indexed
document, and `SOURCE_DIRECTORIES`, `is_document_file` and `in_source_directory` expose its parts.

The docs bundle's assets, writing instructions, templates and `doc-writer` role: `CAP-DOCS-docs-bundle`.
