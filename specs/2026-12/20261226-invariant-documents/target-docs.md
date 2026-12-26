---
id: PROP-invariant-documents-target
title: Target Living Spec Structure for PROP-invariant-documents
status: draft
proposal: SPEC-invariant-documents
created_at: 2026-12-25
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-invariant-models.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md
  - file: docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md
  - file: docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md
  - file: docs/direction/invariants/delivery/INV-request-ownership.md
  - file: docs/system/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/system/architecture/ARCH-05-2-components.md
  - file: docs/decisions/records/2026-12/20261203-capability-rule-ids.md
  - file: docs/decisions/records/2026-12/20261203-rule-references.md
  - file: docs/decisions/records/2026-12/20261207-docs-root-archive-placement.md
  - file: docs/decisions/records/2026-12/20261207-living-spec-lifecycle-status.md
  - file: docs/decisions/records/2026-12/20261222-shared-request-ownership.md
  - file: docs/system/designs/delivery/DESIGN-proposal-handoff/design.md
  - file: docs/system/designs/documents/DESIGN-invariant-model-record/design.md
  - file: docs/reference/development/ci-cd.md
  - file: docs/reference/development/setup.md
  - file: docs/reference/development/reference/adaptive.md
  - file: docs/reference/development/reference/docs.md
  - file: docs/reference/development/reference/spec.md
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/system/domain/delivery/DOMAIN-feedback-lifecycle.md
  - file: docs/reference/background/glossary.md
  - file: docs/behavior/usecases/delivery/UC-advance-an-idea.md
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
  - file: docs/behavior/usecases/governance/UC-keep-the-living-spec-consistent.md
---

# [Blueprint] PROP-invariant-documents: Target Living Spec Structure

IDs that this proposal creates stand in plain text. `ADR-invariant-documents` decides the document kind and
`ADR-invariant-models` the model checks. The *Living Spec kinds* are the rows marked so in the kind table: the seven
present ones and `invariant`.

## 1. Capability rule drafts

### `CAP-DOCS-document-model`

1. **Rule-bearing kinds**: Replaces **Rule population**. In the body of a capability or invariant document, every list
   item that starts at column 0 with `<number>. ` and whose text opens with a bold span MUST be a rule, in any
   section. Bullets, indented (nested) items, numbered items without a leading bold span, and lines the prose
   exclusions of `CAP-DOCS-document-model#prose-exclusions` mask as code or comments MUST NOT be rules; a nested item
   belongs to the rule containing it. Other kinds have no rules (`ADR-capability-rule-ids`).
2. **Rule ID per document**: Replaces **Rule ID**. A rule's ID is `<document ID>#<slug>`, where the document is a
   capability or an invariant document, unique per document only: the same slug in two documents names two rules.
3. **Rule resolution per document**: Replaces **Rule resolution**. Resolving a rule ID `<document ID>#<slug>` MUST
   resolve its document part as in `CAP-DOCS-document-model#resolution`, then return the one rule of that document
   with that slug, else raise `DOCS_RULE_UNRESOLVED` (the fragment is not a valid slug, or no rule of the document has
   it) or `DOCS_RULE_DUPLICATE` (several rules share it; `[TARGET]` lists their lines) (`ADR-rule-references`).
4. **Prose references to rules**: Replaces **Prose references**. A single-backtick code span holding exactly one ID
   (the canonical form) or the same ID in square brackets (the bracket form, which `devkit rules fix` converts to the
   canonical form). The span or bracket may instead hold a rule citation: a capability or invariant document ID, `#`
   and a fragment, every character up to the closing backtick or bracket (`[` and `]` excluded inside a code span),
   such as `CAP-DOCS-document-lookup#workspace`. Only the `CAP` and `INV` prefixes take a fragment; any other
   `<ID>#...` is no reference. A rule citation is a reference to its document whatever its fragment, so a malformed
   fragment is reported rather than ignored (`ADR-rule-references`).
5. **Reference queries by document**: Replaces **Reference queries**. Outgoing references are grouped by canonical
   target ID (an alias with its document) and incoming references, written with the document's ID or a resolving
   alias, by source ID, both in ID order. A target that no single document declares stays in the result (a dangling or
   ambiguous reference). A rule citation counts as a reference to its document. For one rule, incoming references are
   the citations whose fragment is exactly its slug, and outgoing references the prose references within its extent
   (section 3.6).
6. **Summary of every kind**: Replaces **Summary**. `summary` is one or two English sentences saying what the document
   defines. It is REQUIRED on capabilities, invariant documents, use cases, UX documents, design, domain and
   operations documents, decisions, architecture documents, milestones, `proposal.md` and formal `spec.md`
   (`RULE-document-summary`) and is the main signal of document search (`CAP-DOCS-document-search`). A valid Adaptive
   workspace MAY omit the summary. Supplied summaries follow the same English requirement. Titles and bodies MAY use
   any language.
7. **Terminal statuses of every kind**: Replaces **Terminal statuses**. A document whose own status is terminal for
   its kind, compared case-insensitively, is historical for browsing and search whatever bundle holds it: feedback
   `resolved`, `promoted`, `dismissed` and `forwarded`, decision `superseded`, proposal `rejected`, and `retired` for
   capability, invariant, use case, UX, architecture, design, domain and operations documents
   (`ADR-terminal-statuses-are-historical`, `ADR-living-spec-lifecycle-status`). Browsing and search MUST hide it
   unless `--history` is passed (or `list --status` names its status, `CAP-DOCS-document-lookup`); its ID stays
   resolvable and its references queryable while the document exists. Eligible resolved feedback may be deleted during
   consolidation (`ADR-feedback-lifecycle-ledger`). Unlike `CAP-DOCS-document-model#historical-documents`, the rules
   keep checking it on every run, except where a rule names a status it does not check (`CAP-GOV-spec-rules`).
8. **Status of a Living Spec kind**: Replaces **Living Spec status**. The frontmatter `status` of a document of a
   Living Spec kind MUST be exactly `planned` (it describes behavior or structure that is not built yet), `active` (it
   describes the current state) or `retired` (it no longer applies and is kept as history), written in lower case;
   execution-workflow statuses belong only to milestones, proposals and spec bundles. Every behavior that depends on a
   Living Spec status MUST compare the value trimmed and case-insensitively (`ADR-living-spec-lifecycle-status`,
   `RULE-spec-format`).
9. **Archive placement of a kind**: Replaces **Archive placement**. WHILE a document of a Living Spec kind has
   `status: retired`, the document MUST live at `<docs-root>/_archive/<directory>/<remainder>`. Here `<docs-root>` is
   `docs/` or a registered namespace's `docs/packages/<name>/`, `<directory>` is its kind directory and `<remainder>`
   its path below that directory (`ADR-docs-root-archive-placement`). `RULE-id-convention`
10. **Current placement of a kind**: Replaces **Current placement**. WHILE a document of a Living Spec kind or a
    milestone has `status: planned` or `active`, the document MUST NOT live under an archive. `RULE-id-convention`
11. **Archive directories of the kinds**: Replaces **Archive directories**. An archive MUST hold only the archivable
    directories: the Living Spec kind directories (`capabilities`, `invariants`, `usecases`, `ux`, `architecture`,
    `designs`, `domain`, `operations`) and `roadmap`. Any indexed document elsewhere under an archive is misplaced.
    `RULE-id-convention`
12. **Archive moves with support**: Replaces **Archive moves**. WHEN a change sets or clears `status: retired` on a
    document of a Living Spec kind, the same change MUST move the document across the archive boundary. It moves a
    design bundle whole, a domain or operations document with its `<ROLE-ID>/artifacts/` subtree, and an invariant
    document with its `<INV ID>/` subtree. The filename, ID and aliases stay the same (`ADR-archive-moves-by-author`).
13. **Followed invariants**: A capability MAY declare `invariants`, a list of the IDs of the invariant documents it
    follows. IF another kind declares the field, THEN the parser MUST record an issue, which `RULE-document-reference`
    reports. An invariant document names no follower; `devkit docs refs <INV ID> --direction in` lists them.
14. **Invariant support**: An invariant document's support MUST live under `<INV ID>/` beside the document. The
    subdirectory `model/` holds its model. Files there need no ID and are no indexed documents. `RULE-id-convention`

Other changes:

- Section 3.2: a row `INV` | `invariant` | `<docs-root>/direction/invariants/<area>/INV-<word-led-slug>.md` after `CAP`. Its kind is
  an area-scoped Living Spec kind with rules, a required summary, a heading token and no `entrypoints`. "seven Living Spec
  kinds" becomes "Living Spec kinds".
- Section 3.2 states the ID grammar with one addition: an `INV` token is an ID only if the first segment of its slug
  contains a letter. `INV-1001` in a code span is then no reference. `INV` does not join the number-based forms that
  `RULE-id-convention` reports.
- The kind table gains the fact whether a kind has rules. The parser and the checks read it instead of naming the
  capability kind.
- Section 3.3 names `invariants` among the relation fields. Section 3.6 is titled "Rules". The prose, error texts and
  examples that say "capability rule" or `<CAP ID>#<slug>` for any rule say "rule" and `<document ID>#<slug>`.

### `CAP-DOCS-documentation-ownership`

1. **Fact-type routing by subject**: Replaces **Fact-type routing**. Authors SHOULD route each fact by its type to the
   owner in the table below; a fact with two parts splits between the owners named. An order or tie-break a consumer
   can observe is a rule of the capability or invariant document that owns the subject; an internal order is design.
   The docs bundle's `living-spec-writing` instruction carries the same rows for agents.
2. **Observable contract of a capability**: Replaces **Observable contract**. A capability SHOULD state its purpose,
   its scope, the invariant documents it follows and the interface a consumer can rely on: commands, inputs, output
   formats and codes. For a subject without an invariant document it SHOULD also state the behavior rules. It SHOULD
   leave out implementation pseudocode, internal algorithm steps, formats only the implementation reads back and
   paragraphs another document owns, routing them by `CAP-DOCS-documentation-ownership#fact-type-routing`. The docs
   bundle's `capability-writing` instruction ("What Stays Out") and capability template carry this guidance; no check
   enforces it.
3. **Rule or presentation**: WHEN a subject has an invariant document, authors MUST put a statement into it if
   changing the statement changes which states or results are allowed, and into the capability if it changes only how
   a result is presented.
4. **Complete subject**: WHEN a change creates an invariant document for a subject, the same change MUST move every
   behavior rule of that subject into it and remove the previous statements. A subject that has not moved stays in its
   capabilities.
5. **Moved citations**: WHEN a rule moves to another document, the same change MUST update every citation of its old
   ID in current documents, accepted ADRs, tests, bundle text and source comments. Completed specs and materials stay
   as written. The spec that moves the rule lists the old and new IDs.
6. **Meaning and change**: A domain document MUST own what a concept or state means and how concepts relate. An
   invariant document MUST own which changes are allowed. IF no domain document defines the states of a subject, THEN
   its invariant document defines them; otherwise it cites the definition.

The first row of the fact-type table splits:

| Fact type | Owner |
| --- | --- |
| Which states, results or changes are allowed: conditions, precedence, defaults, limits, order or tie-break | Invariant document of the subject; without one, the capability |
| Purpose and scope of a feature, its interface and how it presents a result | Capability |

The row "Concept meaning, identity, relationships and lifecycle" becomes "Concept meaning, identity and relationships, and
what each lifecycle state means". Data formats, codes and syntax keep their rows.

### `CAP-DOCS-contract-evidence`

1. **Selection by document**: Replaces **Selection**. An `ID` argument MUST be the ID of a capability or invariant
   document (all its rules) or a rule ID (that rule), resolved before any collection runs; without `ID` every
   capability and invariant document that is not historical or of a terminal status is selected, whatever its
   namespace. `--area` keeps documents whose `area` contains the text (case-insensitive), `--uncovered` the rules with
   no counted test. Rules are reported in document ID order, then in document order, each once.
2. **Rule and document arguments**: Replaces **Rule arguments only**. Every argument MUST be a rule ID or the ID or
   alias of a document of kind `capability`, `invariant`, `usecase`, `ux`, `architecture`, `decision`, `design`,
   `domain` or `operations`, resolved through the shared resolution; all arguments MUST be resolved before any
   collection runs, and every failing argument MUST be reported (the resolution's code, or `ARGUMENT_INVALID` for a
   document of another kind) before the command exits `2` without collecting, and repeated arguments naming the same
   rule or document are shown once, in first-argument order, with the first argument's alias.
3. **Active work of a rule's document**: Replaces **Active work of a rule's capability**. WHEN an argument names a
   rule, the lookup MUST carry the active-work items of the rule's document, the same items a document argument naming
   that document gets, printed once per document whatever the number of its rules shown.
4. **Followed invariants in the lookup**: WHEN an argument names a capability or a rule of one, the lookup MUST list
   each invariant document in the capability's `invariants` with its ID, declared status, path and rule count, once
   per capability, and MUST NOT print the text of its rules. An ID that does not resolve is listed as unresolved.
5. **Entrypoints of an invariant rule**: WHEN an argument names a rule of an invariant document, the lookup MUST list
   the files of the rule's own `Entrypoints:` line only, because an invariant document declares no `entrypoints`.
6. **Planned document with rules**: Replaces **Planned capability**. WHILE the frontmatter `status` of a capability or
   invariant document is `planned`, `devkit docs evidence` and `devkit docs show` MUST give each of its rules,
   whatever its marker and counted tests, the status a `planned` marker gives
   (`CAP-DOCS-contract-evidence#computed-status`), and MUST report its `marker` as written; its test counts stay
   beside the status (`CAP-DOCS-document-model` section 3.1).

The `capabilities` list of an evidence source keeps accepting capability IDs only. A source with that list cannot link a
rule of an invariant document; pytest and a source without the list can.

A followed document prints as `[INVARIANT_SHOW: <CAP ID> document=<INV ID> status= rules= path=]`, and in JSON as an item of
`invariants`. The summary, scope and code tables name both kinds with rules.

### `CAP-GOV-spec-rules`

1. **Shared slug in a document**: Replaces **Shared slug**. IF two or more rules of one capability or invariant
   document (`CAP-DOCS-document-model` section 3.6) yield the same slug, THEN the rule MUST report a non-fixable error
   at each of those rules' lines: `rule ID <document ID>#<slug> is shared with the rule at line <n>`.
2. **Rule-bearing documents**: Replaces **Scope**. The rule checks targeted current capability and invariant documents
   (history only when explicitly targeted); other kinds have no rules. The same slug in two documents is not reported.
3. **Invariant path**: An invariant document MUST live at `<docs-root>/direction/invariants/<area>/INV-<slug>.md` with `area:
   <area>`, and the first segment of its slug MUST contain a letter. A file under `<INV ID>/` beside an existing
   invariant document of that ID is its support; a support directory without that document is an orphan. IF a file
   under `direction/invariants/` fits neither, THEN `RULE-id-convention` MUST report it.
4. **Planned notices of every rule**: Replaces **Planned rule notices**. devkit-development registers the
   `devkit.hygiene` extension `spec-planned-rules`, which a whole-workspace `devkit rules check -p hygiene` runs;
   WHERE the project has the synchronized development bundle, it MUST load the document index once, read no work
   document's status and return these `NOTICE` advisories (`ADR-bare-planned-markers`):
   - `SPEC_PLANNED_MALFORMED`: one per rule whose `planned` marker is malformed (an argument, a legacy work ID
     included), its message naming `<document ID>#<slug>`, its `[TARGET]` the path and line and its `[FIX]` reading,
     as fixed text: write a bare `[planned]`, except when the argument resolves through the canonical mapping (a
     missing `PROP-<slug>` whose `SPEC-<slug>` exists counting as that spec) to an open proposal or spec, whose
     `spec-sync` or close then settles the rule (`devkit docs resolve` the ID, or its `SPEC-<slug>` once the proposal
     is handed off).
   - `SPEC_PARTIAL_MALFORMED`: one per rule whose `partial` marker has an argument or another malformed form, named
     and targeted the same way.
   - `SPEC_PLANNED_DOCUMENT_LIVE`: one per Living Spec document that is neither historical nor of a terminal status,
     has frontmatter `status: planned` (compared trimmed and case-insensitively) and lists `entrypoints` that all
     exist as files or directories, its message naming the document ID, its `[TARGET]` the path and its `[FIX]`
     setting the status to `active` when the behavior is built or removing the entrypoints not built yet.
   - `SPEC_PLANNED_INVENTORY`: one per run when at least one `planned` or `partial` rule or such `status: planned`
     document exists, its message counting planned rules, partial rules and `status: planned` documents and its
     `[TARGET]` the IDs of the documents that hold planned rules, sorted (none when no document does).
5. **Invariant relation**: `RULE-document-reference` MUST accept only `INV` IDs in `invariants` and report an ID that
   does not resolve.
6. **Model freshness**: IF an invariant document that is not retired has a `model/` directory and its run record is
   missing, or the record's digest over all inputs differs from the one computed from the present inputs, THEN
   `RULE-invariant-model` MUST report an error that names each input whose own digest differs and the command that
   runs the model. IF only the digest over all inputs differs, THEN the error says that no single run covered the
   present combination. The rule reads files only and starts no program.
7. **Model manifest**: IF the manifest of a model of a document that is not retired breaks the rule **Manifest** or
   **Listed rules** of CAP-DOCS-invariant-models, THEN `RULE-invariant-model` MUST report an error naming the entry.
8. **Model check targets**: WHEN a run targets a file under `<INV ID>/model/` but not the invariant document,
   `RULE-invariant-model` MUST report at that file. WHEN a snapshot run deletes a file there, the rule MUST check the
   document and report at it. WHEN a run targets `.devkit/config.toml`, it MUST check every document with a model and
   report at the configuration.

Section 3.3a keeps the rule ID `RULE-capability-rule-ids`, because projects name it in their configuration. The catalog
gains `RULE-invariant-model`, phase linter, severity error, no fix, deployed with `docs:core`. The lists of Living Spec
directories and kinds in sections 3.4 and 3.5 gain invariant documents.

### `CAP-DOCS-namespaces`

Items 1 and 7 of section 3.1 have no rule names. They change as follows:

- Item 1 adds the key `models`, a table (CAP-DOCS-invariant-models).
- Item 7 adds: of `models`, every reader checks only that it is a table, so a wrong pin never fails another command.
- Section 3.4 adds `direction/invariants/` to the directories that the rules check in a namespace. The code table and the
  configuration template name the key.

### `CAP-DOCS-docs-bundle`

1. **Invariant writing**: The `docs` bundle MUST ship an `invariant-writing` instruction and an `invariant` template.
   They cover the subject and its states, the numbered rules, when a subject gets a model and which rules it
   represents, the steps for moving a subject, and the comparison with any instruction that states the same rules. An
   open case or disagreement is settled from the human decisions in force first; only what they leave open and
   `CAP-DOCS-documentation-ownership#reasons-to-ask` names goes to the user, and no plausible rule fills a gap. A
   planned replacement that a model represents keeps its own name on delivery, and the citations of the old rule move
   to it.
2. **Read followed invariants**: The `docs` context MUST tell agents to read the invariant documents that a capability
   follows before they change behavior the capability covers.

### CAP-DOCS-invariant-models (new, area `documents`)

Purpose: run the TLA+ model of an invariant document and record that it passed. Out of scope: the comparison of the record
(`CAP-GOV-spec-rules`), the meaning of a model, other checkers.

1. **Manifest**: A model MUST have a manifest `model.toml`. It lists each `.cfg` file of the directory once with its
   module and expected result, and sorts each rule ID of the document into one of two lists: `model`, the rules that
   the model represents, or `uncovered`. A rule with a `[planned]` marker MAY be missing from both.
2. **Listed rules**: Each listed ID MUST be a rule of the document. The slug of each rule in `model` MUST occur in a
   `.tla` file of the directory. An active rule that a planned rule in `model` replaces MUST be in `uncovered`.
3. **Model run**: `devkit docs model check <INV ID>` MUST run every configuration of the manifest with the checker TLC
   and compare each result with the expected one.
4. **Expected result**: The expected result MUST be `holds`, `invariant` with the name of the invariant that must be
   violated, or `temporal`. The configuration of a `temporal` entry MUST list exactly one property. IF TLC reports
   another result, another violated invariant or an evaluation or parse error, THEN the entry MUST count as
   unexpected.
5. **Invalid manifest**: IF the manifest is missing, malformed or breaks **Manifest**, **Listed rules** or **Expected
   result**, THEN the command MUST start no configuration and exit `2` with `MODEL_MANIFEST_INVALID` naming the entry.
6. **Unexpected result**: IF an entry is unexpected or exceeds its time limit, THEN the command MUST exit `1` with
   `MODEL_RESULT_UNEXPECTED`, name the entry with its expected and actual result, and write no run record.
7. **Project checker**: The command MUST use the checker file that `[tool.docs.models]` of `.devkit/config.toml`
   declares by `path`, `version` and `sha256`. The path is workspace-relative or starts with `~/`, so that several
   worktrees can share one file. The command MUST download nothing, and no devkit wheel contains the checker or
   requires Java.
8. **Invalid pin**: IF the content of `[tool.docs.models]` is missing or malformed, THEN the command and
   `RULE-invariant-model` MUST report `MODEL_CHECKER_UNDECLARED`, the rule only when a document that is not retired
   has a model. Every other reader of `[tool.docs]` checks only that `models` is a table.
9. **Unavailable checker**: IF Java cannot start, or the checker file is missing or its SHA-256 differs, THEN the
   command MUST start no configuration, exit `2` with `MODEL_CHECKER_UNAVAILABLE` naming the missing part and its
   setup, and report no entry as passed or skipped.
10. **Inputs**: The inputs of a run MUST be the rules in the manifest's `model` list, the subject section, the `.tla`
    and `.cfg` files, the manifest's `model` list and configuration entries, and the checker's version and SHA-256.
    The `uncovered` list is no input, so a new rule that no model represents needs a manifest entry and no run. The
    digest of a rule or section ignores line breaks, repeated spaces, the rule's marker, a leading `Replaces
    **<name>**.` sentence and the document part of a reference to another document.
11. **Run on a copy**: The command MUST copy the model files to a directory outside the workspace, run each TLC
    process there with its own temporary and state directory, and remove the copy before it exits. It MUST write
    nothing but the run record into the workspace.
12. **Run record**: WHEN every entry of the manifest gives its expected result, the command MUST write the run record
    `record.json` with one digest over all inputs together and one digest for each input.
13. **Changed during the run**: IF an input in the workspace differs at the end from the copy that ran, THEN the
    command MUST write no run record and exit `1` with `MODEL_INPUT_CHANGED` naming the input.
14. **Selected configurations**: WHERE `--only <configuration>` is given, the command MUST run only those entries and
    write no run record.
15. **Meaning of a record**: Readers MUST treat a run record as evidence that the model passed when the rules had this
    text. It proves neither that model and text say the same nor that the code follows the rules.

Interface: `devkit docs model check <INV ID>` with `--only`, `--workers` and the common output options. Text output lists
the unexpected entries and one summary line; `--format json` lists every entry. Codes: `MODEL_RESULT_UNEXPECTED`,
`MODEL_CHECKER_UNAVAILABLE`, `MODEL_CHECKER_UNDECLARED`, `MODEL_MANIFEST_INVALID`, `MODEL_INPUT_CHANGED`.

Files in `<INV ID>/model/`: the `.tla` and `.cfg` files, `model.toml` (written by authors: a `[rules]` table with the two
lists and one `[[run]]` per configuration with `config`, `module`, `expect`, `violates` and an optional
`timeout_seconds`) and `record.json` (written by the command only).

A merge of two branches that both ran the model changes the digest over all inputs on both sides. It conflicts, or the
merged record fails the check, until the model has run on the merged text.

### `CAP-DOCS-document-lookup`

1. **Resolved rules of every kind**: Replaces **Resolved rules**. WHEN an argument is a rule ID `<document ID>#<slug>`
   (`CAP-DOCS-document-model` section 3.6), `resolve` MUST print one `[CAP_RULE: <document ID>#<slug>
   document=<document ID> document_status= path= line= name=]` line in argument order among the `[DOCUMENT: ...]`
   lines, with the canonical rule ID, the document's own `status` as `document_status`, the rule's line and its bold
   name; a document part written as an alias adds `alias=<alias>`. A rule has no `status` of its own here
   (`ADR-rule-references`).
2. **Rule refs of every kind**: Replaces **Rule refs**. WHEN the argument is a rule ID `<document ID>#<slug>`,
   `--direction in` MUST list the documents whose citations name that rule (the document part its ID or a resolving
   alias, the fragment exactly the slug) and `--direction out` the references written inside the rule's extent, with
   the same lines, paging and JSON page shape; the JSON `id` and `[NEXT_CMD: ...]` carry the canonical rule ID.

`devkit docs resolve`, `refs`, `list` and `search` accept the `invariant` kind and rule IDs `<INV ID>#<slug>`. The sentinel
`CAP_RULE` keeps its name for both kinds, so that readers of the output do not break. The area rollup lists the invariant
documents of an area after its capabilities.

### `CAP-DLV-delivery-workflows`

1. **Session without unit and artifacts**: Replaces **A session has no unit and no artifacts**. `sdd-session-*`
   declare no layout and no stage or exit check that requires a Unit, envelope, spec, reconcile document or gate
   record file, at every `activity-effort`. They are not evaluated by `devkit workflow next`; the executor follows
   their stages from `devkit workflow show <id>` and reports the change, effort, review result, verification and
   remaining constraints in the final response or PR body. A session MAY author planned direction: add, edit or delete
   `[planned]` rules of capability and invariant documents, a `Replaces **<current name>**.` replacement included, and
   create or edit documents with frontmatter `status: planned`, when it changes no production code and, in a document
   of another status, nothing but `[planned]` rules. A planned rule that the manifest of a model lists is excluded.
   WHEN the user gives an answer for later cases during a session, the session MAY also add, in a commit of its own,
   an ADR that states it and an Intent record that cites the ADR, or widen one, beside production code or not.
   Removing a `[planned]` marker, an answer that supersedes an ADR or changes a current rule, any other lasting design
   record, a contract change and any other Living Spec change raise the depth to `spec`
   (`ADR-blueprint-held-direction`, `ADR-decision-context`).

### Statements that follow the kind

These places say "capability rule" for a rule that Planning drafts, Development writes or a reader treats as planned. They
say "rule of a capability or invariant document" afterwards, with no other change:
`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint` and section 5 of that document, the
declared supersession in `CAP-DLV-delivery-workflows`, the planned direction rules in
`CAP-DLV-adaptive-development` and `CAP-HARN-agent-guidance`, the rule-level `Entrypoints:` line in
`CAP-TRACE-code-entrypoints`, the contract tags and document links in
`CAP-VIEW-repository-viewer`, step 3 of `UC-plan-and-hand-off-a-proposal` and the planned API in `UC-advance-an-idea`. The bundle texts of
`devkit-docs` and `devkit-development` that carry the same statements change with them. The
`spec-sync` text gains one exception: a replacement that a model represents keeps its own name.

### INV-request-ownership (new, area `delivery`)

`MAT-request-ownership-rules` is the draft of this document. The last wave moves it and its model out of the materials,
compares it again with its sources and with the model, and removes the statements it replaces. The trial removed 14 rules
(`MAT-invariant-documents-trial` section 2):

| Document | Rules that move |
| --- | --- |
| `CAP-DLV-adaptive-development` | `durable-outcome` |
| `CAP-DLV-backlog-and-milestones` | `deferred-request`, `retirement-safety`, `single-pickup`, `stale-requests` |
| `CAP-DLV-delivery-workflows` | `neutral-pickup` |
| `CAP-DLV-proposal-authoring` | `formal-adoption`, `neutral-protection` |
| `CAP-DLV-proposal-handoff` | `adaptive-transfer`, `live-prerequisites`, `outgoing-prerequisites`, `retained-attempts`, `retry-identity`, `return-to-queue` |

These capabilities, `CAP-DLV-proposal-planning`, `CAP-DOCS-document-lookup`, `CAP-DOCS-document-model` and
`CAP-GOV-spec-rules` declare the document in `invariants`.

Eleven rules stay and lose their ownership statements. `docs/decisions/materials/2026-12/20261226-invariant-documents/request-ownership-moves.diff` holds every edit of the
trial, prose and references included. It rests on the version with 54 rules, so Development checks it against all 67
and against the capabilities as they then are.

`CAP-DLV-adaptive-development`:

1. **Workspace header**: Replaces **Lightweight workspace**. WHEN Adaptive takes a queued request, the Host MUST use
   `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md`. Its required header consists of `id`, `title`, `approach:
   adaptive-dev` and `status`. The body may be empty or free-form.

`CAP-DLV-backlog-and-milestones`:

1. **Joined listing**: Replaces **Common lookup**. WHEN listing work, the Host MUST join proposal and spec anchors
   across namespaces with known workflow and branch information, including unassigned requests and active or paused
   work without targets. Report ID, title, status, priority, placement, approach, namespace, source path and revision.
   Show conflicts and unavailable sources.
2. **Ranked next work**: Replaces **Mixed next work**. WHEN recommending work, the Host MUST offer active or paused
   Adaptive tasks through their original evidence and rank eligible neutral requests with drafts. Default priority to
   high and size to M. Place missing creation dates last. Hold a request until its reconsideration condition holds.
3. **Milestone member evidence**: Replaces **Milestone evidence**. WHEN reviewing a milestone, the Host MUST count
   only direct proposal members and check verified outcomes separately for former members. Keep both user
   confirmations for the same close candidate. Reset both on scope change and recheck changed evidence even after a
   mechanical move.
4. **Scheduling proof of a spec**: Replaces **Scheduling proof**. WHEN checking a direct prerequisite at the selected
   local base, the Host MUST require a unique valid completed spec. See `ADR-shared-request-ownership`.

`CAP-DLV-proposal-planning`:

1. **Backlog edits of a draft**: Replaces **Backlog changes only a draft not in Planning**. A neutral request follows
   `INV-request-ownership#unclaimed-before-change`. Backlog edits, splits and deletes formal proposals by hand, so
   before each such change the agent MUST run `devkit spec proposal check <slug>`, which refuses
   (`SPEC_PROPOSAL_IN_PLANNING`) while `plan-<slug>` exists locally or as a fetched remote branch (Planning changes
   the proposal on that branch only), and for a proposal that is no longer `draft`. Fetch first to see a branch made
   elsewhere. The list display of `CAP-DLV-proposal-planning#discovery-is-dynamic` is not the check: Planning may
   start right after a listing. `padr` and `new --with-target-docs` on an existing bundle apply the branch half of the
   guard themselves: while `plan-<slug>` exists they write a PADR or `target-docs.md` only from the checkout of that
   branch (`SPEC_PROPOSAL_IN_PLANNING` elsewhere). Beside its edits Backlog may accept an eligible draft directly
   (`CAP-DLV-proposal-planning#one-writer-of-an-acceptance`), the one status change it makes, and, on the user's
   decision, reclassify it as a `session` task (`INV-request-ownership#session-reclassification`,
   `ADR-delivery-classification`); both commit only on the base checkout. The `size` of a draft never prevents either.
   When a draft shows mixed task kinds or goals that can be verified, shipped and rolled back separately, the Host
   SHOULD propose a split to the user before Planning, a direct acceptance or a session reclassification. `size`
   decides no split and no eligibility (`CAP-DLV-proposal-planning#advisory-execution-estimate`). The exits, applied
   on the user's decision: split (`new --decomposed-from`, keeping the parent's `milestone`) or promote (a new
   milestone holding the children, for three or more children or a long-running theme). Backlog MAY delegate a
   decomposition to the read-only `decomposer` role (`CAP-DLV-delivery-roles` §4.1), only for a merged
   `needs_decompose` return, the user's request or a screen that found separate goals; the Host verifies its return
   and applies the split with these commands, and the parent's open feedback still takes the retirement move (3.1),
   never a child. A Backlog draft, milestone exit item or decomposer child that states a count or a claim about
   existing code or guidance cites its source (`path:line` or the count method) or marks it unverified; a
   decomposition carries the parent's evidence pointer to each child. Planning's first-turn recheck remains the
   verification. For decomposition discovered in Planning, its executor commits `draft` plus `needs_decompose: true`,
   retained materials and answers closing pending questions; before that commit it restores each capability file its
   `target-docs.md` `targets` list to its content at the branch's merge base, so the return lands no planned rule
   (`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`). The Host integrates that return and
   removes local and fetched Planning branch blockers under existing merge, cleanup and network authority, then reruns
   the Backlog check on the base before creating children. Changing status alone is insufficient. The decomposition
   refusal retains `SPEC_PROPOSAL_IN_PLANNING` and directs the caller to this Host-managed return, never to retry on
   the plan branch. The one exception to the Planning-branch refusal is a rejection: the procedure of
   `CAP-DLV-proposal-planning#rejection-discards-the-planning-branch` deletes the draft on the base while
   `plan-<slug>` exists, because it discards that branch.

`CAP-DOCS-document-lookup`:

1. **Lookup of a former request**: Replaces **Former request lookup**. WHEN asked for a retired request, the Host MUST
   follow unique pickup origins and original aliases, translated aliases, formal handoff provenance and reciprocal
   return links. Show each attempt separately and use the original ID in disposition history. This joined view leaves
   exact `resolve`, `refs` and overlay semantics unchanged. Broken or competing links fall under
   `INV-request-ownership#conflicting-evidence`.

`CAP-DOCS-document-model`:

1. **Workspace layouts**: Replaces **Workspace discrimination**. WHEN reading a proposal or spec, readers MUST require
   for lightweight handling a matching slug ID, nonblank title, valid optional metadata and one of these layouts.
   - A proposal at `docs/work/proposals/PROP-<slug>/proposal.md` under a docs root has `approach: unassigned`, `status:
     queued`, an English summary, creation date and nonblank Request and Rationale sections.
   - An anchor at `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md` has `approach: adaptive-dev` and status `active`,
     `paused`, `completed` or `returned`. The date must exist in that month. No body headings are required.
2. **Historical bundles**: Replaces **Historical documents**. The files of a spec bundle
   (`specs/<YYYY-MM>/<bundle>/...`) whose `spec.md` has `status: completed` or valid Adaptive `status: returned` are
   historical when ownership is valid (`INV-request-ownership#visible-conflict`). Browsing and search MUST hide them
   unless `--history` is passed; the rules check them only when they are named as explicit targets. The bundle's
   `feedback/` directory is the exception: observations may remain open after the bundle completes, so its feedback
   MUST NOT become historical through the bundle's status (`SPEC-open-feedback-and-progress`); open feedback stays
   current, and feedback of a terminal status is historical by `CAP-DOCS-document-model#terminal-statuses`. Done and
   dropped milestones are historical as completed spec bundle files are: hidden unless `--history`, resolvable, and
   checked by the rules only as explicit targets. A user-decided merge into a broader theme milestone MAY delete one;
   its ID then resolves as an alias of the theme (`ADR-roadmap-and-milestones-ledger`).
3. **Relation field shapes**: Replaces **Relation fields**. (frontmatter): `usecases`, `capabilities`,
   `related_usecases`, `related_capabilities`, `related_designs`, `related_domains`, `related_operations` hold a list
   of IDs; `spec` and `plan` hold one ID. A UX document declares `usecases` (the use cases whose steps cite it) and
   `capabilities` (the capabilities whose state or operations it presents), and a scalar `element` (`screen`, `modal`
   or `panel`) that is not a reference. Proposal anchors may declare `milestone`, one MS ID; SPEC milestone metadata
   is ignored and yields no membership reference. Milestones may declare `depends_on`, a list of MS IDs; proposal/spec
   anchors may declare a list of exact PROP/SPEC anchor IDs. Omit an empty optional field; an explicit empty list is
   valid. Auxiliary documents cannot declare unit prerequisites. Completed SPEC targets remain resolvable and are
   terminal for unit cycle traversal; the MS and unit graphs stay separate. A field of the wrong shape (a scalar where
   a list is expected, a non-string item) is recorded as an issue and skipped; `RULE-document-reference` reports it.

`CAP-GOV-spec-rules`:

1. **Checks under uncertain ownership**: Replaces **Uncertain ownership**. IF markers conflict or are malformed, THEN
   checks MUST retain the applicable formal checks and follow `INV-request-ownership#visible-conflict` and
   `INV-request-ownership#no-invented-owner`.

**Live and settled text.** `MAT-request-ownership-current-state` compares each of the 67 rules with the commands and with the
text that agents follow:

| Result | Rules | How they land |
| --- | --- | --- |
| Current: a command or a text does it | 44 | Active |
| The instruction lacks it or says something else | 23 | Active together with the change of `shared-backlog` below |

No rule needs a changed command.

The 23 rules replace the live texts that they contradict, in the same change as `shared-backlog`. Only if Development's
recheck finds a further contradiction does the live text move as the active rule, with the settled text as a `[planned]`
rule that replaces it under its own name. No live rule disappears unnoticed. The model represents the settled text,
planned rules included.

**Identifier of a change**. `retry-reuses` needs an identifier that survives rewritten commits.

- The Host creates one fresh ID for each published change of a request and writes it into the commit message as the trailer
  `Request-Change: <id>` (user). A rebuilt change keeps the ID, and a squash keeps the line.
- A claim publishes its `plan-<slug>` branch with a first commit of its own that carries the trailer and names the task. Two
  claims from the same base then differ, and Git rejects the second push. A retry of a claim searches this branch.
- A retry reads the ID from its surviving candidate commit and searches the whole message text of the published history.
- If the candidate is gone or has no trailer, the change cannot be shown to be missing. The retry then never rebuilds. It
  reuses a pickup or return that `pickup.yaml` or `returned_to` proves to be its own, and otherwise reports and stops.

The last three points follow from the trailer and from the confirmed case that a history too short to show a change is
reported. `draft-claim`, `retry-reuses` and `retry-rebuilds` state them as rules.

`shared-backlog` states these steps. `DESIGN-proposal-handoff` states the format, and its example of a lost acknowledgment
follows them. The pickup evidence keeps its present fields. The model assumes that a candidate survives and does not cover
the last case. A test in a throwaway repository showed that this repository's commit hook keeps the trailer.

**The `shared-backlog` instruction** (user). Bundle text may not cite this repository's documents, so
the instruction keeps its own statements. The last wave adds the 23 rules and the trailer. The instruction ships with the docs bundle, so
every project that installs it gets the changed procedure, also without an invariant document. The release notes name
both. `AGENTS.md` of this repository tells an editor of the instruction to compare it with the invariant document. The retry step
in `proposals-catalog.md` of the `spec` skill restates the old match and changes in the same wave.

## 2. Use cases

`UC-find-the-right-documents` gains the step from a capability to the invariant documents it follows.
`UC-keep-the-living-spec-consistent` gains the case of a changed rule whose model has not run.

No screen changes. The viewer lists and links the new kind like the other Living Spec kinds.

## 3. Architecture and decisions

- `ARCH-05-2-components`: `devkit_docs.features.invariant_models` owns the manifest, the digests and the model run and
  depends on `documents`. `governance` depends on it for the comparison. Both edges are declared in
  `.devkit/architecture.toml`.
- `ARCH-04-1-ecosystem-boundaries`: `devkit-docs` owns the kind, the check and the command. The checker stays a project
  file.
- `ADR-invariant-documents` supersedes in part `ADR-capability-rule-ids`, `ADR-rule-references`,
  `ADR-docs-root-archive-placement` and `ADR-living-spec-lifecycle-status`.
- `ADR-request-ownership-cases` records the cases the user settled. It extends `ADR-shared-request-ownership`, which gets
  reference repairs only.

## 4. Development conventions and governance

- `scripts/` gains a fetch script for the pinned checker and `justfile` a recipe for it. It stores the file under
  `~/.cache/devkit/`, so every worktree finds it. `just init` does not fetch it.
- `.github/workflows/ci.yml` gains a job that sets up Java, fetches the checker and runs all models. That workflow runs
  nightly, before a release and on demand, not on a push. For a local change the author's run and the record count, and
  `RULE-invariant-model` checks the record at the commit.
- `AGENTS.md` names INV-request-ownership as the counterpart of the `shared-backlog` instruction.
- `docs/reference/development/setup.md` names Java as needed only by authors of modelled rules.

## 5. Before and after

| | Before | After |
| --- | --- | --- |
| Rules of request ownership | Five capabilities, an instruction and a design | One document; the instruction keeps its restatement |
| A missing decision | Found by a reader | Found by the model, for subjects with a model |
| A changed rule with an old model | No model exists | Error until the model has passed again |
| A subject without an invariant document | Capability | Capability, unchanged |

## 6. Formal responsibility impact

| Responsibility | IDs or reason | Statement owner | Action and evidence |
| --- | --- | --- | --- |
| Domain | `DOMAIN-delivery-relationships` states two allowed changes of request ownership | INV-request-ownership | Replace them by citations when the subject moves; `devkit docs refs` |
| Domain, not affected | `DOMAIN-feedback-lifecycle` and `DOMAIN-override-lifecycle` hold 13 such sentences of other subjects | Unchanged until their subject moves | None for these sentences |
| Domain | Section "Open feedback across pickup" of `DOMAIN-feedback-lifecycle` states a move of ownership | INV-request-ownership | Replace it by a citation; `docs/decisions/materials/2026-12/20261226-invariant-documents/request-ownership-moves.diff` |
| Design | DESIGN-invariant-model-record (new, area `documents`): fields, digest input and ordering of `record.json` | New design | Written with the command; a test compares its example |
| Design | `DESIGN-proposal-handoff` restates ownership rules | INV-request-ownership | Replace the restatements by citations |
| Operations | Not affected: the command's error texts name the setup, and no diagnosis spans several owners | Reference page | None |
