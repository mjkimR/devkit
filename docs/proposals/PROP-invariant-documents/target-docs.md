---
id: PROP-invariant-documents-target
title: Target Living Spec Structure for PROP-invariant-documents
status: draft
proposal: PROP-invariant-documents
created_at: 2026-12-25
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-documentation-ownership.md
  - file: docs/capabilities/documents/CAP-DOCS-invariant-models.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
  - file: docs/invariants/delivery/INV-request-ownership.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/decisions/2026-11/20261116-documentation-ownership-and-linked-design-entries.md
  - file: docs/decisions/2026-12/20261203-capability-rule-ids.md
  - file: docs/decisions/2026-12/20261203-rule-references.md
  - file: docs/decisions/2026-12/20261222-shared-request-ownership.md
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
  - file: docs/development/ci-cd.md
  - file: docs/development/setup.md
  - file: docs/development/reference/adaptive.md
  - file: docs/development/reference/docs.md
  - file: docs/development/reference/spec.md
  - file: docs/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/steering/glossary.md
  - file: docs/usecases/documents/UC-find-the-right-documents.md
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
---

# [Blueprint] PROP-invariant-documents: Target Living Spec Structure

IDs that this proposal creates stand in plain text. `PADR-invariant-documents` decides the document kind and
`PADR-invariant-models` the model checks. The *Living Spec kinds* are the rows marked so in the kind table: the seven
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

- Section 3.2: a row `INV` | `invariant` | `<docs-root>/invariants/<area>/INV-<word-led-slug>.md` after `CAP`. Its kind is
  an area-scoped Living Spec kind with rules, a required summary, a heading token and no `entrypoints`. "seven Living Spec
  kinds" becomes "Living Spec kinds".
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
6. **Invariant documents in a source**: The `capabilities` list of an evidence source MAY hold invariant document IDs.
   Every rule of this section that names a capability of that list applies to them alike.

A followed document prints as `[INVARIANT_SHOW: <CAP ID> document=<INV ID> status= rules= path=]`, and in JSON as an item of
`invariants`. The summary, scope and code tables name both kinds with rules.

### `CAP-GOV-spec-rules`

1. **Shared slug in a document**: Replaces **Shared slug**. IF two or more rules of one capability or invariant
   document (`CAP-DOCS-document-model` section 3.6) yield the same slug, THEN the rule MUST report a non-fixable error
   at each of those rules' lines: `rule ID <document ID>#<slug> is shared with the rule at line <n>`.
2. **Rule-bearing documents**: Replaces **Scope**. The rule checks targeted current capability and invariant documents
   (history only when explicitly targeted); other kinds have no rules. The same slug in two documents is not reported.
3. **Invariant path**: An invariant document MUST live at `<docs-root>/invariants/<area>/INV-<slug>.md` with `area:
   <area>`, and the first segment of its slug MUST contain a letter. A file under `<INV ID>/` beside an existing
   invariant document of that ID is its support; a support directory without that document is an orphan. IF a file
   under `invariants/` fits neither, THEN `RULE-id-convention` MUST report it.
4. **Invariant relation**: `RULE-document-reference` MUST accept only `INV` IDs in `invariants` and report an ID that
   does not resolve.
5. **Model freshness**: IF a current invariant document has a `model/` directory and its run record is missing, or a
   digest in the record differs from the present rule, subject section, model file, manifest or configured checker
   digest, THEN `RULE-invariant-model` MUST report an error that names each differing item and the command that runs
   the model. The rule reads files only and starts no program.
6. **Model manifest**: IF the manifest of a model is missing or malformed, names a file that does not exist, or omits
   a `.cfg` file of the directory, THEN `RULE-invariant-model` MUST report an error naming the entry.

Section 3.3a keeps the rule ID `RULE-capability-rule-ids`, because projects name it in their configuration. The catalog
gains `RULE-invariant-model`, phase linter, severity error, no fix, deployed with `docs:core`. The lists of Living Spec
directories and kinds in sections 3.4 and 3.5 gain invariant documents.

### `CAP-DOCS-docs-bundle`

1. **Invariant writing**: The `docs` bundle MUST ship an `invariant-writing` instruction and an `invariant` template.
   They cover the subject and its states, the numbered rules, how each rule is checked, when a subject gets a model,
   and the steps for moving a subject.
2. **Read followed invariants**: The `docs` context MUST tell agents to read the invariant documents that a capability
   follows before they change behavior the capability covers.

### CAP-DOCS-invariant-models (new, area `documents`)

Purpose: run the TLA+ model of an invariant document and record that it passed. Out of scope: the comparison of the record
(`CAP-GOV-spec-rules`), the meaning of a model, other checkers.

1. **Model run**: `devkit docs model check <INV ID>` MUST run every configuration that the document's manifest lists
   with the checker TLC and compare each result with the expected one.
2. **Expected result**: A manifest entry MUST name its configuration, its module and one expected result: `holds`,
   `invariant` with the name of the invariant that must be violated, or `temporal`. IF TLC reports another result,
   another violated invariant or an evaluation or parse error, THEN the entry MUST count as unexpected.
3. **Invalid manifest**: IF the manifest is missing or malformed, names a file that does not exist or omits a `.cfg`
   file of the directory, THEN the command MUST start no configuration and exit `2` with `MODEL_MANIFEST_INVALID`
   naming the entry.
4. **Unexpected result**: IF an entry is unexpected or exceeds its time limit, THEN the command MUST exit `1` with
   `MODEL_RESULT_UNEXPECTED`, name the entry with its expected and actual result, and write no run record.
5. **Project checker**: The command MUST use the checker file at the path that `[tool.docs.models]` of
   `.devkit/config.toml` declares with its version and SHA-256. It MUST download nothing, and no devkit wheel contains
   the checker or requires Java.
6. **Unavailable checker**: IF Java cannot start, or the checker file is missing or its SHA-256 differs, THEN the
   command MUST start no configuration, exit `2` with `MODEL_CHECKER_UNAVAILABLE` naming the missing part and its
   setup, and report no entry as passed or skipped.
7. **Run record**: WHEN every entry gives its expected result, the command MUST write the run record with a digest of
   each rule, of the subject section, of each model file and of the manifest, and with the checker version and
   SHA-256. The digest of a rule or section ignores line breaks and repeated spaces.
8. **Changed during the run**: IF a digested input differs between the start and the end of the run, THEN the command
   MUST write no run record and report the changed input.
9. **Selected configurations**: WHERE `--only <configuration>` is given, the command MUST run only those entries and
   write no run record.
10. **Meaning of a record**: A run record MUST be read as evidence that the model passed when the rules had this text.
    It proves neither that model and text say the same nor that the code follows the rules.
11. **Isolated runs**: The command MUST give each TLC process its own temporary and state directory outside the
    workspace and remove them before it exits.

Interface: `devkit docs model check <INV ID>` with `--only`, `--workers` and the common output options. Text output lists
the unexpected entries and one summary line; `--format json` lists every entry. Codes: `MODEL_RESULT_UNEXPECTED`,
`MODEL_CHECKER_UNAVAILABLE`, `MODEL_MANIFEST_INVALID`, `MODEL_INPUT_CHANGED`.

Files in `<INV ID>/model/`: the `.tla` and `.cfg` files, `model.toml` (written by authors: one `[[run]]` per configuration
with `config`, `module`, `expect`, `violates` and an optional `timeout_seconds`) and `record.json` (written by the command
only).

### `CAP-DOCS-document-lookup`

`devkit docs resolve`, `refs`, `list` and `search` accept the `invariant` kind and rule IDs `<INV ID>#<slug>`. The sentinel
`CAP_RULE` keeps its name for both kinds, so that readers of the output do not break. The area rollup lists the invariant
documents of an area after its capabilities.

### Statements that follow the kind

These places say "capability rule" for a rule that Planning drafts, Development writes or a reader treats as planned. They
say "rule of a capability or invariant document" afterwards, with no other change:
`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint` and section 5 of that document, the Doc-first
lane and the declared supersession in `CAP-DLV-delivery-workflows`, the planned direction rules in
`CAP-DLV-adaptive-development` and `CAP-HARN-agent-guidance`, the rule-level `Entrypoints:` line in
`CAP-TRACE-code-entrypoints`, and the contract tags and document links in `CAP-VIEW-repository-viewer`. The bundle texts of
`devkit-docs` and `devkit-development` that carry the same statements change with them.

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

These capabilities, `CAP-DLV-proposal-planning`, `CAP-DOCS-document-lookup` and `CAP-DOCS-document-model` declare the
document in `invariants`. The `shared-backlog` instruction keeps its own statements, because bundle text may not cite this
repository's documents; a review compares them with the rules.

Rules that the user settled during the trial and the commands do not follow yet carry `[planned]`. Development finds them
by running the commands against the rules and lists them in its spec.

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
- `PADR-invariant-documents` supersedes in part `ADR-capability-rule-ids`, `ADR-rule-references` and
  `ADR-documentation-ownership-and-linked-design-entries`. `ADR-shared-request-ownership` gets reference repairs only.

## 4. Development conventions and governance

- `scripts/` gains a fetch script for the pinned checker and `justfile` a recipe for it. The file stays untracked.
- CI runs the model command when an invariant document, a model or the checker pin changed, with Java set up in that job
  only.
- `docs/development/setup.md` names Java as needed only by authors of modelled rules.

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
| Domain, not affected | `DOMAIN-feedback-lifecycle` and `DOMAIN-override-lifecycle` hold 13 such sentences of other subjects | Unchanged until their subject moves | None in this proposal |
| Design | DESIGN-invariant-model-record (new, area `documents`): fields, digest input and ordering of `record.json` | New design | Written with the command; a test compares its example |
| Design | `DESIGN-proposal-handoff` restates ownership rules | INV-request-ownership | Replace the restatements by citations |
| Operations | Not affected: the command's error texts name the setup, and no diagnosis spans several owners | Reference page | None |
