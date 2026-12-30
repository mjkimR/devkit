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

The devkit-docs wheel owns document identity and references (`ADR-document-system`).
On each load, `devkit_docs.features.documents` builds the workspace index for `CAP-DOCS-document-lookup`,
`CAP-DOCS-document-search`, `CAP-DOCS-namespaces` and `CAP-GOV-spec-rules`. Even across processes,
parse reuse requires unchanged path and text. Through the rules workspace cache, `RULE-document-reference`
also reads root glossary Owner cells and IDs in background files and configured quick references.
These ID-free files stay outside the index and reference graph.

Scope: all
Applies: global/intent/planned-direction

Scope: all
Applies: global/intent/spec-history

Scope: all
Applies: global/intent/documents-in-development

## 2. Scope & Boundary

**In-Scope**

- Document location, exclusions, frontmatter identity, `summary`, ID grammar and kinds by prefix.
- Relation fields, prose spans, brackets, exclusions, rule and entry citations.
- Capability and invariant rules, extents and `<document ID>#<slug>` from name or explicit `{#<id>}`
  (`ADR-capability-rule-ids`, `ADR-explicit-rule-ids`, `ADR-invariant-documents`).
  Bare title markers `planned` and `partial` name no work (`ADR-rule-markers`, `ADR-bare-planned-markers`).
- `proposal`, `decomposed_from` and `supersedes` provenance. History for completed spec bundles and
  returned Adaptive attempts outside feedback, and done/dropped milestones.
- `aliases` format, precedence, collisions, canonical mapping and renames (`ADR-document-id-aliases`).
- Loading, invalid files, ID and alias resolution, incoming and outgoing references and in-place rewriting.

**Out-of-Scope**

- `RULE-id-convention` (`CAP-GOV-spec-rules`) checks and fixes paths and names such as date partitions,
  `CAP-<AREA>-<slug>` stems and arc42 chapters. The index accepts well-formed IDs regardless of placement
  so misplacements remain visible.
- `RULE-document-reference` reports malformed fields and unresolved, duplicate or wrong-kind references.
  The parser skips malformed fields and records references.
- `CAP-DOCS-namespaces` owns membership.
- Only files determine contents and existence. The §3.4 memo stores derived parses by text (`ADR-document-system`).

## 3. Business Rules & Policies

### 3.1 Documents

1. **Location**: Documents MUST be Markdown files (`*.md`) under workspace `docs/` or `specs/`.
2. **Index exclusions**: The index MUST skip `README.md`, templates (`*-template.md`, `*_template.md`),
   files and directories starting with `.` (including descendants, walked or supplied), remark stores
   `docs/remarks/` and `docs/packages/*/remarks/` (`CAP-DOCS-volatile-remarks`), and file or directory symlinks.
3. **Identity**: A document MUST declare a §3.2 ID in frontmatter `id` or, for reconcile records, `reconcile_id`.
   Missing frontmatter, absent IDs and out-of-grammar IDs silently exclude files such as READMEs,
   background glossaries and guides.
4. **Frontmatter grammar**: Frontmatter MUST follow `devkit_core.core.frontmatter` via the shared safe
   LibYAML parser (`devkit_core.core.yaml`). It preserves Python types and rejects duplicate keys.
   Supplied `id`, `reconcile_id` and `status` MUST be strings. UTF-8 or frontmatter errors MUST exclude
   only the affected file, with a `DOCS_DOCUMENT_INVALID` warning and any parser mark as 1-based
   document line and column. Exceeding the installed YAML nesting limit MUST report invalid YAML with
   parser mark and problem text like other parse errors, without retrying another parser.
   Without PyYAML's LibYAML binding, YAML reads MUST fail before memo reuse with `YAML_BINDING_UNAVAILABLE`
   and exit `2`, without Python fallback or `DOCS_DOCUMENT_INVALID`.
   Tests: `libs/devkit-core/tests/unit/core/test_frontmatter.py`,
   `packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`.
5. **Uniqueness**: IDs and aliases (§3.5) MUST be unique across `docs/`, `specs/` and all namespace docs roots.
   The index retains every ID declaration for duplicate detection (`DOCS_ID_DUPLICATE`).
6. **Summary**: `summary` defines the document's subject in one or two English sentences and is the main search signal
   (`CAP-DOCS-document-search`). It is REQUIRED (`RULE-document-summary`) for capabilities, invariant documents, use cases,
   UX, design, domain, operations, decisions, architecture, knowledge, milestones, `proposal.md` and formal
   `spec.md`. Valid Adaptive workspaces MAY omit it. Supplied summaries still require English.
   Titles and bodies MAY use any language except §3.2 English knowledge fields.
7. **Historical documents**: With valid ownership (`INV-request-ownership#visible-conflict`), `spec.md`
   with `status: completed` or valid Adaptive `status: returned` makes its `specs/<YYYY-MM>/<bundle>/...`
   historical except `feedback/`. Observations can outlive completion (`SPEC-open-feedback-and-progress`).
   Bundle status MUST NOT make feedback historical. Open feedback stays current.
   Terminal feedback follows `CAP-DOCS-document-model#terminal-statuses`.
   Done and dropped milestones are also historical. Browsing and search MUST hide history unless
   `--history` is passed. IDs resolve and rules normally check only explicit targets. Milestone reference
   checks include historical Markdown (`CAP-GOV-spec-rules`), and membership validation includes archived
   milestones. A user-decided merge MAY delete a milestone, retaining its ID as a broader theme milestone's
   alias (`ADR-roadmap-and-milestones-ledger`).
8. **Terminal statuses**: Regardless of bundle, browsing and search MUST hide terminal documents as
   historical unless `--history` or matching `list --status` applies (`CAP-DOCS-document-lookup`).
   Compare each document's status case-insensitively. Terminal values are `resolved`, `promoted`,
   `dismissed` and `forwarded` for feedback, `superseded` for decisions, `rejected` for proposals and
   `retired` for capabilities, invariant documents, use cases, UX, architecture, design, domain and
   operations (`ADR-terminal-statuses-are-historical`, `ADR-living-spec-lifecycle-status`).
   IDs resolve and references remain queryable until deletion. Consolidation may delete eligible resolved
   feedback (`ADR-feedback-lifecycle-ledger`). Terminal status alone leaves checks running every time unless
   a rule excludes it (`CAP-GOV-spec-rules`, `CAP-DOCS-document-model#historical-documents`).

9. **Steering documents**: Before framing design options, read all active Markdown directly in
   `docs/direction/steering/` in full, including `README.md` and free prose
   (`CAP-HARN-agent-guidance#project-reading-scope`, `ADR-project-steering-reading`).
   Read `docs/reference/background/` topics on demand by summary (`ADR-purpose-grouped-docs`).
   These context-only files (`ADR-steering-documents`) are direct Markdown children with only
   `title` and `summary` frontmatter, no `id`, indexing or search eligibility. The first is
   `glossary.md` with search synonyms `glossary.yaml`. Registered namespaces use the same format in
   `docs/packages/<name>/reference/background/` (`ADR-namespace-steering-directories`, `CAP-DOCS-namespaces` §3.4).
   Optional registers include `reference/background/glossary.md`, `reference/background/glossary.yaml`
   and `reference/background/ux-objects.md` (`ADR-namespace-steering-registers`). Read root and selected
   namespace registers together. Package glossary definitions apply only to that package. `devkit get-context docs` lists
   root topic titles and summaries plus the package's when inside one (`CAP-DIST-context-and-playbooks`).
   `RULE-steering-documents` bounds each directory. `RULE-document-reference` resolves cited IDs (`CAP-GOV-spec-rules`).
10. **Living Spec status**: Living Spec frontmatter `status` MUST be lowercase `planned` (unbuilt behavior or
    structure), `active` (current) or `retired` (obsolete, retained as history). Only milestones, proposals
    and spec bundles use execution-workflow statuses. All Living Spec status comparisons MUST trim and ignore
    case (`ADR-living-spec-lifecycle-status`, `RULE-spec-format`).
11. **Archive placement**: Living Spec documents with `status: retired` MUST use
    `<docs-root>/_archive/<directory>/<remainder>`. Preserve the purpose and kind pair (`<directory>`)
    and path below (`<remainder>`) within `<docs-root>` (`docs/` or registered `docs/packages/<name>/`).
    `ADR-docs-root-archive-placement`, `RULE-id-convention`
12. **Current placement**: Living Spec documents and milestones with `status: planned` or `active` MUST stay
    outside archives. `RULE-id-convention`
13. **Archive directories**: Archives MUST contain only `behavior/capabilities`, `behavior/usecases`,
    `behavior/ux`, `system/architecture`, `system/designs`, `system/domain`, `reference/operations`,
    `direction/invariants` (Living Spec) and `work/roadmap`. Other indexed placements there violate `RULE-id-convention`.
14. **Logical path**: Remove `_archive/` only from `<docs-root>/_archive/<directory>/` with archivable
    `<directory>` to derive the logical path. Otherwise retain the physical path, so `docs/_archive/packages/...`
    never maps into a namespace. Layout, kind directory, area, bundle and entrypoint eligibility checks
    (`RULE-id-convention`, `RULE-spec-format`, `RULE-traceability-link`, `RULE-code-entrypoints`),
    entrypoint derivation and viewer classifiers MUST use logical paths. Milestone layout, placement and
    roadmap discovery, all reads, returned paths and reported locations MUST use physical paths.
    Entrypoints: `packages/devkit-docs/src/devkit_docs/features/documents/models/archive.py`
15. **Archive moves**: WHEN setting or clearing Living Spec `status: retired`, authors MUST move the document
    across the archive boundary in that change, preserving filename, ID and aliases. Include the whole design
    bundle, domain or operations `<ROLE-ID>/artifacts/` or invariant `<INV ID>/` subtree (`ADR-archive-moves-by-author`).
16. **Archive link repair**: Archive moves MUST repair all current files' relative Markdown links crossing
    the moved boundary in either direction in the same change. As for renames, preserve materials and history
    (completed specs and returned Adaptive attempts outside `feedback/`, done/dropped milestones). `RULE-markdown-link`
17. **Archive move destination**: Before moving a Living Spec document or bundle into or out of an archive,
    authors MUST check the destination. If it exists, the move MUST stop without writing.
    Otherwise authors MUST create its parent.
    `RULE-id-convention` reports resulting nested bundles or duplicate IDs if missed.
18. **Milestone archive placement**: Milestones with `status: done` or `dropped` MUST use
    `<docs-root>/_archive/work/roadmap/MS-<slug>.md`. `RULE-id-convention`

Authors use `git mv` for archive moves (`ADR-archive-moves-by-author`). No devkit command performs them
and no rule fix moves files. Normal `docs/` indexing preserves identity, aliases, references, rule IDs
and status-derived history in archives.

Proposal feedback stays current pending deletion after return for decomposition. Handoff transfers open
feedback to the spec. Host deletion without handoff keeps it in the month backlog (`CAP-DLV-proposal-planning`).

19. **Workspace discrimination**: Lightweight handling MUST require a matching slug ID, nonblank title, valid
    optional metadata and one qualifying layout.
    - Under a docs root, `docs/work/proposals/PROP-<slug>/proposal.md` requires `approach: unassigned`,
      `status: queued`, English summary, creation date and nonblank Request and Rationale sections.
    - `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md` requires a real date in that month, `approach: adaptive-dev`
      and status `active`, `paused`, `completed` or `returned`. Body headings are optional.

`INV-request-ownership` determines owner and conflict effects. Check formal evidence including workflow
and history keys (even null), task kind, effort, plans, tasks, reconciliation, target blueprints, decision
and envelope records and PADRs. Classification alone neither proves publication nor erases prior binding
(`DESIGN-document-graph-refresh`).

### Milestone placement

Each milestone uses one root (`docs/` or registered `docs/packages/<name>/`, `ADR-namespace-milestone-roots`).
Use `<docs-root>/work/roadmap/MS-<slug>.md` for planned/active and `<docs-root>/_archive/work/roadmap/MS-<slug>.md`
for done/dropped (`CAP-DOCS-document-model#milestone-archive-placement`, `ADR-docs-root-archive-placement`).
Close, drop and reopen move it in the status commit with filename, ID and aliases intact.
Collisions stop all writes (`CAP-DLV-backlog-and-milestones`). Other nesting and roadmap directories
under unregistered `docs/packages/<name>/` are invalid. Placement adds no status or registry. The index MUST retain status mismatches
at either location with identical lookup, alias, reference and status-based history semantics.
Done/dropped history covers only the milestone file. Checks: `RULE-id-convention`, `test_milestones.py`.

### Milestone completion assertions

`Completion review` contains exactly two plain assertions, `Decomposition: pending` and
`Direct proposal work: pending`. A current user-owned Backlog close decision writes both as confirmed
with status done in one commit. Missing means unconfirmed on open milestones. Stored assertions confer no later close authority.
They are prose only, outside parsed fields, checklists, reference edges and machine-certified delivery.
Semantic scope changes reset both to pending. Normal handoff leaves them intact, as do content-preserving
archive moves of done records. `CAP-DLV-backlog-and-milestones` owns review, invalidation, interruption
and reopen procedures (`ADR-roadmap-and-milestones-ledger`).

### Feedback lifecycle

Capture creates actionable `open` observations without changing existing status. Other states are terminal
(`ADR-feedback-lifecycle-ledger`).

- `promoted` hands tracking to identified follow-up work without implying implementation.
  Completion there never marks the source resolved.
- `resolved` requires a session or spec task's direct verified fix without promotion. Completion resolves
  only explicitly linked open sources with outcome and evidence in Disposition. Partial or unverified fixes
  stay open. Terminal references need no update. Spec completion alone never closes feedback.
- `dismissed` records a reason. Authors MUST dismiss unreproduced causes and items waiting solely on a count
  or time trigger. Name the fresh evidence needed. On recurrence with that evidence open a new item citing
  the dismissed ID (`ADR-dismiss-untriggered-feedback`).
- `forwarded` requires actual authorized submission.

List/status filters find every state. Use `--status open` for actionable feedback.

### Decision supersession

Decision statuses are `proposed`, `accepted`, `superseded`, `rejected` and `deprecated`.
Authors MUST set `status: superseded` and `superseded_by` only when a later ADR replaces every
in-force decision, making the target historical (`CAP-DOCS-document-model#terminal-statuses`).

Partial replacements follow `ADR-decision-ledger` and `ADR-partial-supersession-statements`.

- The later ADR MUST list the target in `supersedes` and include one Decision Outcome statement per
  target. Start a paragraph or list item with "Supersedes in part `ADR-<old>`:" and identify replaced
  clauses through the next blank line, list item or heading. Statements SHOULD omit traces, source citations,
  nested lists and relative links.
- The target MUST stay `accepted`, browsable and searchable for surviving clauses, without `superseded_by`.
  Below its heading or at an affected statement add "Superseded in part by `ADR-<new>`: <the replaced clauses>."
  per partial superseder. One pointer MUST repeat the statement text after the colon, collapsing whitespace
  and retaining code spans and links. Extra pointers at affected statements MAY use local text.
- Whole replacements use the same form until marked superseded. Both lines MAY remain afterward.

`RULE-decision-supersession` checks consistency. The reader ignores fences, comments, indented code
and struck text without validating section placement.

**Consolidation groups** MUST group at least two ADRs by topic, keeping wholly superseded ADRs with
their superseders. Apply `ADR-decision-ledger` to partial replacements.

- Across groups, the target's replacement MUST omit replaced clauses. The superseder's replacement MUST
  identify those clauses and cite the target's replacement ID.
- A retained ADR listing a consolidated member in `supersedes` MUST list its replacement instead.
  That replacement MUST carry the matching "Superseded in part by" line.
- If a consolidated member partially supersedes a retained ADR, its replacement MUST list that ADR
  in `supersedes`. The retained pointer MUST name the replacement and repeat its statement text.

The index ignores decision `supersedes` and `superseded_by`, so neither adds graph edges
(`CAP-DOCS-document-model#provenance` covers Unit anchors). `devkit docs refs <ID> --supersedes` reads
relations and statements separately (`CAP-DOCS-document-lookup`). `RULE-decision-supersession` checks
metadata, statements and pointers (`CAP-GOV-spec-rules` §3.17). `RULE-document-reference` resolves
partial replacement citations. Review determines extent by meaning.

Under `sdd`, the approach owns revision (`ADR-document-system`). For accepted ADRs, diff review alone
distinguishes decision changes from editorial edits under `ADR-decision-ledger`.

- **Decision change**: Reversals, invalidation, narrowing, widening or changes to scope, driver weights,
  consequences or decision meaning MUST use a new wholly or partially superseding ADR.
- **Editorial edit**: Authors MAY update wording, format, current template sections, stale paths and
  command, code and file names, canonical ID references and metadata (`status`, `superseded_by`, `aliases`)
  in place without a new ADR.

### Decision outcome traces

End each restated Decision Outcome clause with `→` and the restating rule ID or architecture ID and
section (`decision-writing`). Put contextual citations first. The contract supplies strength, so keywords
are optional (`ADR-intent-sources`). devkit-docs derives trace state on each read without storing it
in decisions (`ADR-area-rollup`).

1. **Outcome traces**: The model MUST read each Decision Outcome list item's traces after `→`.
   Each names one or more plain or backticked document IDs with optional rule fragment, section text,
   quoted titles (`rule "<title>"`, `rules "<a>" and "<b>"`) or drafts (`the **<name>** draft`,
   `the **<a>** and **<b>** drafts`). Read any RFC 2119 keyword and `(planned)` or `(planned, <KEYWORD>)` marking.
2. **Prose arrows ignored**: Arrows outside Decision Outcome or lacking an immediate ID-shaped token
   after whitespace MUST yield no trace.
3. **Trace state**: For traces marked planned or naming drafts (`the **<name>** draft`), the state MUST
   be `stale` when every named rule resolves by fragment or bold name to a non-planned rule in a current
   document. With no rule targets, staleness instead requires all named documents to be current and
   outside `planned` status. Otherwise these traces MUST be `planned`. Other traces are `restated`.
   `RULE-*` targets are never documents and never cause staleness.
4. **Stale trace notice**: Whole-workspace `devkit rules check -p hygiene` MUST emit one
   `DOCS_ADR_TRACE_PLANNED_STALE` notice via devkit-docs' `devkit.hygiene` extension per accepted decision's
   Decision Outcome item containing a `stale` trace. `[FIX]` gives the backticked replacement trace.

Read multiline items together, excluding fences, indented code and HTML comments. Read from `→` until
the next `→` or item end, stopping after the last parenthesized keyword or `planned` group.
Ignore prose after `(MUST).` and IDs inside quoted titles. Match titles and drafts by unique nonempty
slug derived from bold name, then by unique exact bold name. Report the rule's unique ID (§3.6),
including explicit IDs. `[FIX]` preserves unlanded targets verbatim.
`docs-adr-traces` (`CAP-GOV-evaluation-lifecycle`) reports existing traces without rewriting or changing exit
codes. Area rollup counts related decisions' traces (`CAP-DOCS-document-lookup#related-decisions`).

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

Keep one optional Purpose section apart from the five required sections. Each unindented link line
names a unique current owner in the same root or `global` by whole-record key across areas.
Code, comments, struck text, ordinary mentions and other sections declare nothing. Repetitions retain
separate locations. See `DESIGN-choice-identity` for layout and `ADR-intent-coverage-and-purpose` for associations.

Even undeclared project goals guide design. For example, `access.md` can say only “Keep checkout usable
with a keyboard.” Background summaries describe separate files (`CAP-DOCS-document-model#steering-documents`).
Declarations and project grants limit package and area values locally. Citing Intent need not adopt
its scope. Governing priorities follow `CAP-DOCS-documentation-ownership#steering-values`.

Fence examples of declared project values to exclude them from lookup.

```text
Subject: checkout
Owning area: payments
Scope: all
Choice: #access
Basis: The project owner requires keyboard access throughout checkout.

## Access
Keep every payment step usable without a pointer.
```

Only invariants among these direction records are indexed (§3.2). Steering and Intent have no IDs.
Excluded prior kind directories cannot own IDs, shadow grouped documents or supply glossary terms.
Background and glossary files confer no authority.

### 3.2 IDs and Kinds

In `<PREFIX>-<slug>`, the prefix selects the kind. Start the slug with a letter or digit and continue
with letters, digits, `_` or `-`. `RULE-id-convention` checks the locations below. The index ignores placement.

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

Living Spec kinds are `capability`, `usecase`, `ux`, `architecture`, `design`, `domain`, `operations` and
`invariant`. An `INV` slug needs a letter in its first segment, so `INV-1001` stays plain text even
in code spans (`ADR-invariant-documents`). Preserve layouts under `<docs-root>/_archive/` on retirement
(`CAP-DOCS-document-model#archive-placement`) and under `docs/packages/<name>/` in namespaces (`CAP-DOCS-namespaces`).

`devkit docs list` sorts in table order. The documents models' kind table alone defines kinds
(`ADR-document-system`). Each `Kind` row supplies index and rules with prefix, directory, layout,
Living Spec membership, area scope, `RULE-spec-format` scope, first H1 ID token requirement,
summary requirement, `entrypoints` eligibility, rule recognition (§3.6), terminal statuses, fix-time
default status and relation fields taking its IDs. Rows determine ID pattern and prefix map.

- Missing, extra, reordered or inconsistent rows, shared prefixes or relation fields and missing required
  facts MUST raise `KindTableError`. Never borrow another kind's facts.
- Layout determines area scope. Only `area` and `area-bundle` are scoped. Living Spec IDs use the file
  stem for `flat` and `area`, bundle directory name for `area-bundle` (`ADR-area-scoped-design-bundles`).
  Bundle layout names an anchor independent of the summary anchor. Other paths and lifecycles use kind-specific code.
- Consumers MUST use `definitions()` or `definition(kind)` at runtime so injected tables take effect.
  Only ID grammar (`PREFIXES`, `ID_SOURCE`, `ID_PATTERN`) derives at import
  (`packages/devkit-docs/tests/unit/features/documents/`). Rows MUST omit templates. These remain bundle files no code reads.
- Area-scoped Living Spec `ux` (`ADR-ux-screens`) and `invariant` (`ADR-invariant-documents`) require
  summaries and heading tokens and omit `entrypoints`. Invariants have rules and supply IDs to capabilities'
  `invariants`. UX uses §3.1 Living Spec statuses with terminal `retired`. No relation field accepts UX IDs.
  `RULE-ux-links` and `RULE-ux-coverage` check use case step citations against UX Interactions (`CAP-GOV-spec-rules`).

1. **Followed invariants**: A capability MAY declare `invariants`, a list of the IDs of the invariant documents it
   follows. IF another kind declares the field, THEN the parser MUST record an issue, which `RULE-document-reference`
   reports. An invariant document names no follower; `devkit docs refs <INV ID> --direction in` lists them.
2. **Invariant support**: An invariant document's support MUST live under `<INV ID>/` beside the document. The
   subdirectory `model/` holds its model. Files there need no ID and are no indexed documents. `RULE-id-convention`

### Formal role schema

In every docs root, design, domain and operations Living Spec documents MUST have nonempty string
`id`, `title`, `status` and double-quoted English `summary`, with first H1 `# [ID] title` matching
path-derived ID and metadata. Slugs use lowercase ASCII kebab case with a letter in the first segment.
Use the §3.2 paths, where `<word-led-slug>` denotes this grammar.

- Design (`area-bundle`, `design.md` anchor) and domain (`area`) MUST declare `area` matching the
  project-chosen directory, without registry. Operations (`flat`) MUST omit `area`.
- Follow `CAP-DOCS-document-model#living-spec-status`. Retirement moves to the root archive
  (`CAP-DOCS-document-model#archive-placement`) and hides default browse/search results while retaining
  resolution and checks (`CAP-DOCS-document-model#terminal-statuses`). Name successors in prose
  and optional `related_*` edges. ADR supersession does not apply.
- DOMAIN/OPS MUST omit `entrypoints`. DESIGN MAY list safe existing workspace-relative paths.
  All three MUST omit `proposal`, `proposals`, `decomposed_from`, `depends_on`, `milestone`, `supersedes`
  and `superseded_by`. Current `spec`/`plan` references and descriptive metadata remain available.

Any indexed kind MAY list `related_designs`, `related_domains` and `related_operations`. Require existing
targets of the declared prefix, unique by canonical ID, without reciprocity or cycle constraints.
Rewrite resolving same-prefix aliases as current references. Aliases declare identity without creating
edges. IDs and aliases span all repository namespaces.

Independent Markdown needs a peer bundle or file with its own formal ID. Support has one canonical
same-root parent, no ID and no index entry.

- Only the design bundle's `design.md` has an ID. Missing it makes the bundle orphaned. Every other
  file at any depth is support. Identified Markdown there is stray, including nested `DESIGN-*/design.md`.
  Bundles never nest.
- Domain and operations support uses adjacent `<ROLE-ID>/artifacts/` in the domain area or flat operations
  directory. `README.md` there counts as support, elsewhere in areas and bundles as exempt optional navigation.
- Supporting Markdown names its parent and MUST omit `id`, `reconcile_id` and H1 ID tokens.
  CSV/images need no IDs. Invalid, orphan or identified support and stray Markdown fail identity governance.

Area moves change path and `area`, preserving ID, aliases and incoming references. `devkit rules fix`
repairs stale `area` without moving files. Root moves change namespace membership. Same-kind renames
and root moves carry the bundle or artifact subtree and repair ordinary links. Archive moves follow
`CAP-DOCS-document-model#archive-moves`, `CAP-DOCS-document-model#archive-link-repair` and
`CAP-DOCS-document-model#archive-move-destination`. Splits and reclassifications assign each retained
support file one parent. Cross-kind changes retire the old node. Cross-prefix aliases remain invalid.

`ADR-formal-role-document-identities` owns this schema and `ADR-area-scoped-design-bundles` the design
and domain paths. These three kinds have templates and append Kind values without changing prior values
or order. They add no Document/Reference JSON keys, docs-to-spec import or implicit delivery lifecycle.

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
5. **Evidence coverage**: Authors MUST identify a supporting passage and its limits for each Knowledge claim, whether internal or external.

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

1. **Built per load**: `DocumentIndex.load` MUST read every file from a supplied list or a sorted,
   symlink-free walk of `docs/` and `specs/`, rebuilding ID and alias maps, history, problems and order
   each time. Rules supply the run's workspace cache so `check --staged` and `--ci` index snapshots
   and rechecks see fixes.
2. **Parse reuse**: Reuse MUST require identical workspace-relative path and exact reader text.
   A rules run parses each file once per process.
3. **Parse memo**: WHERE `<root>/.devkit/transient/` is a directory, the index MUST persist parses across
   processes in `<root>/.devkit/transient/docs/document-index.json` (`ADR-document-system`).
   Key entries by path and BLAKE2b digest of parsed UTF-8 text. Fingerprint the file by format version,
   read/parse/codec module sources, PyYAML version, libyaml presence and Python version.
   Store documents, "no document", malformed-frontmatter reasons or "unstorable" markers.
   Omit read/decode failures. Apply rule facts memo path safety (`devkit_core.core.memo`).
   From `.devkit/` down, require directories resolving in place without symlinks, ending in a regular
   or absent memo file. Writing loads create missing `docs/`. Discard the memo for any top-level key
   outside `version`, `fingerprint` and `entries`. Cached entries, rules, markers,
   citation fragments and offsets MUST match fresh results. Format `6` stores rule `marker`, `malformed`
   and explicit `declared` ID without work ID or reference `marker` (`ADR-bare-planned-markers`,
   `ADR-explicit-rule-ids`). Discard older memos. See `DESIGN-document-graph-refresh` for stored entries
   and citation offsets for snapshot readers. Deletion is safe. The next writing load rebuilds.
4. **Memo writes**: Only default-reader workspace walks outside non-writing scopes MUST write,
   by lock-free atomic replacement only for changed entries (added, changed or removed files or discarded
   memo). Loads with supplied file lists or readers read the memo and never write it (`ADR-document-system`).
5. **Memo silence**: IF a memo is unreadable, malformed, non-regular, unwritable, has a mismatched version
   or fingerprint or an entry that cannot be rebuilt, THEN the index MUST return a fresh build's results with
   one log line visible under `-v`, no advisory, notice or exit change. Never remove or replace a
   non-regular file. Writing loads silently create missing memos
   (`packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`).
6. **Resolution**: Canonical mapping (§3.5) MUST yield one document or raise `DOCS_ID_UNRESOLVED` (none)
   or `DOCS_ID_DUPLICATE` (multiple ID or alias declarations with paths in `[TARGET]`).
7. **Reference queries**: Group outgoing references by canonical target ID and incoming by source ID,
   both in ID order, including resolving aliases. Retain dangling and ambiguous targets.
   Rule and entry citations count toward their documents. A rule receives only citations matching its
   exact slug and emits only prose references in its §3.6 extent.
8. **Rewriting**: `rewrite` changes only parsed references to mapped targets. Preserve frontmatter quote
   style and written rule or entry fragments. Convert whole bracket citations to code spans, changing
   only notation for self-mappings.
9. **Rule resolution**: For `<document ID>#<slug>`, resolve the document per
   `CAP-DOCS-document-model#resolution` first. Lookup MUST return its unique matching rule or raise
   `DOCS_RULE_UNRESOLVED` (invalid or unmatched slug) or `DOCS_RULE_DUPLICATE` (shared slug with lines
   in `[TARGET]`) (`ADR-rule-references`).
10. **Incoming citations**: WHEN a document, entry, rule or alias changes, the reader MUST revisit affected references in
    unchanged sources, including previously unresolved names.

11. **Entry resolution**: WHEN resolving a knowledge fragment, the index MUST resolve the document first and match
    exactly one key in that glossary. `ADR-knowledge-entry-references`
12. **Entry references**: The index MUST count entry citations toward their parent, restrict incoming entry
    references to the canonical document and key and restrict outgoing references to the selected entry extent.
13. **Entry repairs**: WHEN canonicalizing an alias or bracket form, a fix MUST preserve the written entry
    fragment and replace only the parsed span. `RULE-document-reference`

### 3.5 Aliases

1. **Field**: Any ID-bearing document (`CAP`, `UC`, `UX`, `ARCH`, `ADR`, `MS`, `MAT`, `KN`, `PROP`, `PADR`,
   `SPEC`, `PLAN`, `TASKS`, `REC`, `FB` and all other kinds, including namespaces) MAY list its previous
   or alternate IDs in `aliases`.
2. **Shape**: Aliases MUST be distinct full IDs sharing the document's prefix, excluding its own ID and
   legacy date or number forms (`RULE-id-convention`). The index skips malformed fields or items and
   records identity issues. `RULE-document-reference` reports them everywhere including materials and completed specs.
3. **Identity, not reference**: `aliases` declares identity outside relations. Entries yield no references,
   incoming counts or rewrites.
4. **Canonical mapping**: `DocumentIndex.canonical` returns document and alias used for a written target.
   Declared IDs win. Only a unique alias without a competing ID resolves. Report collisions on every
   participant, resolving without the alias or retaining ambiguity. Resolution, reference queries,
   `depends_on` cycle graphs, traceability and identity checks use this mapping. Milestone membership
   still requires the proposal's own ID.
5. **Renaming**: For path-derived IDs (`CAP`, `UC`, `UX`, `ARCH`, `SPEC`, `PLAN`, `TASKS`, `REC`, `FB`),
   move the file, update its ID and keep the old one in `aliases`. For spec bundles alias each slug-derived
   ID (`spec.md`, `plan.md`, `tasks.md`, `reconcile.md`). ADRs inherit PADR aliases at handoff
   (`CAP-DLV-proposal-planning`) or list retired ADR IDs on consolidation (`ADR-decision-ledger`).
   Scope writes to all referencing paths except materials and history (completed bundles outside
   `feedback/`, done/dropped milestones), which stay as written and resolve through aliases.
   `uv run devkit docs refs <old-id> --direction in -n 0` lists referencing paths including exceptions.
   One `devkit rules fix` updates current references including ADRs, PADRs (`ADR-decision-ledger`)
   and every bundle's `feedback/` regardless of either status (`CAP-DOCS-document-model#historical-documents`,
   `CAP-DOCS-document-model#terminal-statuses`). It also updates code spans in unindexed quick references
   (`docs/reference/development/`, `guides/`, package and tool READMEs by default, `CAP-GOV-spec-rules`).
   Sweep plain mentions (including feedback `target`) and other ID-free files such as root `README.md`
   and agent guides manually (`rg <old-id>`). Since fixes rewrite every code-span alias, preserve old IDs
   as plain text throughout rename spec prose and mapping tables.
6. **Declaration across contracts**: Aliases count as declarations wherever contracts reject or report IDs
   (taken spec or proposal slug, duplicate PADR, graduating ADR). Index-backed arguments accept aliases
   for canonical documents (`devkit docs resolve`, `refs`, `entrypoints --target`).
7. **Rule citations**: Rule IDs and citations MAY use document aliases. Canonical mapping resolves them.
   Rename fixes rewrite the document part and preserve fragments. Rules lack aliases (user, `ADR-capability-rule-ids`). Renaming without
   an explicit ID or adding, changing or removing one changes the rule ID
   (`CAP-DOCS-document-model#explicit-rule-id`). Stale citations stop resolving. `RULE-document-reference`
   reports them in current documents, background files and quick references only, leaving history,
   materials, bundle assets, source comments and docstrings unreported.

### 3.6 Rules

1. **Rule population**: In any capability or invariant body section, column-0 `<number>. ` items opening
   with bold text MUST count as rules. Exclude bullets, indented items, numbers lacking initial bold and
   code or comments masked by `CAP-DOCS-document-model#prose-exclusions`. Nested items belong to their
   enclosing rule. Other kinds have no rules (`ADR-capability-rule-ids`).
2. **Rule name**: Only the leading bold span names the rule. Body, marker or parenthesis after `**` has no effect.
3. **Rule slug**: Unless explicit (`CAP-DOCS-document-model#explicit-rule-id`), the slug MUST derive from
   the name. Retain code-span text without backticks, drop apostrophes (`'`, `’`), apply NFKD, drop
   non-ASCII, lowercase, replace each run outside `[a-z0-9]` with one `-` and trim surrounding `-`.
   Require `[a-z0-9]+(-[a-z0-9]+)*` without length limit. Empty results require explicit IDs.
4. **Rule ID**: `<document ID>#<slug>` identifies a rule. Slugs need uniqueness only within their
   capability or invariant document.
5. **Rule extent**: Include the item line, indented continuations and nested items through the last
   nonblank line before body end, a column-0 list item or heading in prose, or unindented non-list
   text after a blank line (including section paragraphs and tables).
6. **Computed on every parse**: Each parse MUST derive rule IDs from text. Only explicit suffixes store IDs.
   No anchors, frontmatter or generated files store them.
7. **Slug collisions**: `RULE-capability-rule-ids` (`CAP-GOV-spec-rules`) rejects duplicate explicit or
   derived slugs within a document, missing slugs without explicit IDs and malformed explicit IDs.
   No automatic suffix resolves them.
8. **Rule markers**: After `CAP-DOCS-document-model#prose-exclusions` masking, read one square-bracket
   span on the item line directly after closing `**` or its explicit ID. Allow only whitespace or a
   single `:` then whitespace between them. No `:` may follow the span. The canonical form is
   `N. **Name**: [planned] <rule text>`. Also accepted are `N. **Name.** [planned]`, `N. **Name** [planned]` and
   `N. **Name** {#<id>}: [planned]`. Lowercase `planned` or `partial` ends before `]`, `:` or whitespace.
   Bare `[planned]` marks unbuilt behavior without a work item. To replace a current rule, use a different
   bold name and begin `Replaces **<current name>**.` Bare `[partial]` marks lasting partial behavior
   with its limit in the text. Further brackets are rule text. Name, slug and ID remain unchanged
   (`ADR-bare-planned-markers`).
9. **Marker lookalikes**: At marker position a keyword opening that violates
   `CAP-DOCS-document-model#rule-markers` (argument including legacy `[planned: <ID>]`, wrong separator,
   missing `]`) MUST retain the keyword as a malformed marker, yielding a hygiene notice
   (`CAP-GOV-spec-rules` §3.18) instead of implying current behavior. Bracket contents through
   `]` or item line end MUST NOT yield references. Elsewhere markers MUST NOT parse, including rule text, prose,
   bullets, nested or unnamed items, fenced, indented or inline code, HTML comments, escaped brackets
   and other document kinds.
10. **Marker record**: Rule records MUST carry `marker` (`planned`, `partial` or null) and `malformed`
    (true for `CAP-DOCS-document-model#marker-lookalikes`), both memoized (§3.4), without work ID.
    Markers yield no reference. Reference records omit `marker`.
11. **Explicit rule ID**: On the item line after `CAP-DOCS-document-model#prose-exclusions` masking,
    `{#<id>}` directly following closing `**` with only spaces or tabs between MUST override the derived
    slug with `<id>`. Invalid slugs including empty text leave no rule ID. Elsewhere (after a colon or
    marker, inside code), `{#...}` is rule text. Only the bold span names the rule. All consumers MUST use the override,
    including resolution, citations, reference queries, contract markers, traces and notices. Rule records and
    memo store `declared` (suffix contents or null, `ADR-explicit-rule-ids`).
    `1. **장비 강화** {#equipment-upgrade}: ...` yields `<document ID>#equipment-upgrade`.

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
