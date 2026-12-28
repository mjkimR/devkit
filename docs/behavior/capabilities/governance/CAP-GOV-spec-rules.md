---
id: CAP-GOV-spec-rules
title: Spec Governance Rules
summary: "Document and SDD lifecycle governance, milestone status/location validation, snapshot targeting and safe fixes, including ADR supersession consistency, steering and glossary alias repairs, lifecycle omissions during adaptive development and retained workflow ownership checks."
area: governance
status: active
usecases:
  - UC-keep-the-living-spec-consistent
  - UC-adopt-in-an-existing-repository
invariants: [INV-request-ownership]
entrypoints:
  - packages/devkit-development/src/devkit_spec/features/governance/
  - packages/devkit-docs/src/devkit_docs/features/governance/
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/rules/
  - packages/devkit-development/src/devkit_spec/features/governance/usecases/hygiene.py
created_at: 2026-10-13
---

# [CAP-GOV-spec-rules] Spec Governance Rules

## 1. Summary

Deterministic rules keep the Living Spec and the feature specs consistent: the `docs` bundle ships the document
rules and the `development` bundle the spec lifecycle rules. `devkit sync` deploys them with each bundle's `core`
preset, and devkit's rule engine runs them beside its own rules:
`devkit rules check` (whole workspace or named targets), `check --staged` (the commit gate), `check --ci --base <ref>`
and `devkit rules fix`. This capability is the catalog and the contract summary of each rule; the full guide of a rule
(examples, remediation steps) is what `devkit rules explain <RULE-id>` prints, deployed beside the rule.

Scope: all
Applies: global/intent/deterministic-checks

Scope: all
Applies: global/intent/milestone-independence

## 2. Scope & Boundary

- **In-Scope**: the rule catalog, behavior every spec rule shares (document index, targeting, history, namespaces,
  configuration failures), each rule's checks and fix, and how the rules are packaged.
- **Out-of-Scope** (Non-Goals):
  - The rule engine (phases, severities, `[rules]` configuration, `explain`, `phases`, output sentinels, exit codes):
    devkit's ([devkit rules reference](https://github.com/mjkimR/devkit/blob/main/docs/reference/development/reference/rules.md)).
  - The document model the rules read: `CAP-DOCS-document-model`.
  - The entrypoint path contract and derivation: `CAP-TRACE-code-entrypoints` (this capability summarizes
    `RULE-code-entrypoints` only).
  - Judging content quality (whether tasks fulfil criteria, whether a summary is accurate). Scope Excluded: the rules
    check structure and links; tests and review judge substance.
  - Moving files. Scope Excluded: no fix ever moves or renames a file.

## 3. Business Rules & Policies

### 3.1 Catalog

Every rule is phase `linter` and is deployed by the `core` preset; every rule is severity `error` except
`RULE-spec-progress`, `RULE-proposal-boundaries` and `RULE-ux-coverage` (`warning`), hints that never block a
commit.

| Rule | Checks | Fix |
| --- | --- | --- |
| `RULE-document-reference` | Milestone IDs stay inside milestones. Milestones alone list member proposals. Relation fields hold full IDs of the right kind; references resolve to exactly one document except missing historical feedback IDs; prose uses the code-span form; current documents use canonical IDs, not aliases; no relative links to ID-bearing documents; no duplicate IDs; well-formed, non-colliding aliases; no proposal sharing its slug with a spec; IDs cited in steering files, glossary Owners and the configured quick references resolve; rule and entry citations resolve within their parent. | Bracket form to code-span form (a rule or entry citation whole); a handed-off `PROP-<slug>` to its canonical spec ID; an alias reference, a steering or quick-reference code-span alias, or a glossary Owner alias to the canonical ID. |
| `RULE-knowledge-reference-change` | Selected loss of a knowledge or material target breaks a current incoming citation. | none |
| `RULE-capability-rule-ids` | Every bold-named rule of a capability or invariant document has a valid ID, written as an explicit `{#<id>}` or derived from its name, and no two rules of one document share one. | none |
| `RULE-invariant-model` | The model of an invariant document has a valid manifest and a run record for the present rules, model files and checker pin. | none |
| `RULE-decision-supersession` | ADR whole and partial replacement status, metadata resolution and reciprocal partial pointers and partial-supersession statements agree; historical ADRs checked, materials excluded, PADRs checked for statements only. | none |
| `RULE-id-convention` | Knowledge paths, IDs and keys. Dated partitions and path-derived IDs; Living Spec stems; `area` matching the directory; archive placement matching the status; the first H1's ID token; duplicate path-derived IDs; no date- or number-based references. | `id`, `reconcile_id`, `area` and the H1 token aligned to the path. |
| `RULE-spec-format` | Knowledge follows its own header and evidence schema. Living Spec documents (architecture included), proposals and milestones have a frontmatter block with string `id`, `title`, `status`; a Living Spec status is `planned`, `active` or `retired`; a proposal's `planning_effort` and `dev_effort` are `low`, `medium` or `high`; a proposal's or spec's `namespace` is `global` or registered. | Adds a missing block or missing fields; rewrites `deprecated` to `retired` and case variants of a Living Spec status to lower case. |
| `RULE-traceability-link` | A use case's `capabilities` and a capability's `usecases` link both ways, unless either end is retired. | Appends the missing reverse ID. |
| `RULE-task-coverage` | Acceptance-criterion IDs of a spec and the task references of its `tasks.md` cover each other. | none |
| `RULE-spec-lifecycle` | A spec's `status`, its task checklist and its `reconcile.md` status agree. | Sets `status: completed` on a stale `spec.md`. |
| `RULE-spec-progress` | A `draft` or `planned` spec with a checked task is marked `in-progress`. | Sets `status: in-progress`. |
| `RULE-reconcile-contract` | A `reconcile.md` is well formed; in a snapshot run its `modified` targets changed in the diff and a newly resolved record covers the design, domain and operations roles. | A safe but non-canonical `targets[].file` to its canonical form, unless another entry's path normalizes to the same path. |
| `RULE-code-entrypoints` | Every `entrypoints` path of a capability, use case or canonical DESIGN document is a valid, existing workspace path; a `planned` document's paths need not exist. | none |
| `RULE-proposal-boundaries` | A current proposal's `target_area` and `boundaries.owns` entries name existing paths. | none |
| `RULE-document-summary` | Searchable documents carry a short English `summary`. | none |
| `RULE-steering-documents` | `docs/reference/background/` and each registered namespace's `docs/packages/<name>/reference/background/` are flat and hold ID-free files with a `title` and a short English `summary`, within the per-directory file-count and body-size caps; optional namespace glossary and UX registers follow the root contract, and legacy package glossaries receive manual migration findings. | none |
| `RULE-ux-links` | A UX document has a valid `element` and Interactions table; its Step cells (pairs, empty or `global: <reason>`), `usecases`, targets, exits and reachability agree with the use case steps that cite it; step citation, terminal and reachability are lifted between documents of different statuses or with a retired end. | none |
| `RULE-ux-coverage` | The steps of a use case a UX document lists cite a UX document, and every interaction names its step, unless classified `off screen: <reason>` or `global: <reason>`; a classification without a reason or contradicting a citation is reported; a use case is held to step coverage only by UX documents of its own status, none retired. | none |

### 3.2 Shared Behavior

1. **Document index**: every rule reads documents through the run's workspace cache (`CAP-DOCS-document-model`), so
   `--staged` and `--ci` evaluate the snapshot they name (devkit's `ctx.snapshot`) and a fix is seen by the recheck.
   Within a single rules evaluation run, the document index is loaded once on first access and cached in memory across
   rules via `ctx.cache.get_or_compute`.
2. **Targeting**: as with every devkit rule, a violation is reported only in the files the run targets: a commit
   checks the files it changes, `devkit rules check` without targets the whole workspace. A rule whose relation spans
   several files (task coverage, lifecycle, traceability, entrypoints, role-artifact identity) states below where it reports when only one
   side is targeted.
3. **History**: files of completed spec bundles and valid returned Adaptive attempts, their `feedback/` aside, are work history: checked only when named as explicit targets, never
   rewritten by a fix. `RULE-spec-lifecycle` checks formal SDD completion in every run.
   `RULE-document-reference` checks milestone membership and external milestone IDs even in history.
4. **Materials**: `docs/reference/materials/` (and any `/materials/` directory, including `docs/packages/<name>/reference/materials/`)
   is free-form and exempt from authoring rules, except identity declarations and the explicitly declared
   related_designs/related_domains/related_operations typed metadata contract. The milestone reference
   restriction in section 3.3 also applies to material prose.
   Check the reserved knowledge topic `materials` at the path boundary only.
   Apply ordinary knowledge checks under a registered package named `materials`.
5. **Namespaces**: `docs/packages/<name>/` follows the conventions of `docs/` (`CAP-DOCS-namespaces`); IDs and
   references stay repository-wide.
6. **Malformed `[tool.docs]`**: a malformed `[tool.docs]` table is not a violation. It MUST fail the run
   (`DOCS_CONFIG_INVALID` naming the table, attributed to the rule, exit `2`), as devkit fails on its own malformed configuration, because
   the rules cannot tell which documents follow which conventions.
7. **Fixes**: fixes are deterministic, idempotent, honor `devkit rules fix --dry-run`, write only targeted current
   files, and change only the bytes they own.
8. **Kind facts**: the rules read each kind's Living Spec membership and directory, layout (`flat`, `area` or
   `area-bundle` with its anchor file name) and the area scoping derived from it, summary
   requirement, entrypoint-bearing flag, whether the kind has rules, `RULE-spec-format` scope, fix-time default status, heading-token prefix and
   relation-field prefixes from the kind definition table (`CAP-DOCS-document-model` section 3.2) when they run; rule
   codes, messages and remediations do not depend on where a fact is kept. A Living Spec kind without a path grammar
   in `RULE-id-convention`, an area-scoped kind whose grammar sets no area, or an identifier target without a path
   remediation MUST fail the run as a rule execution error (`RULES_EXECUTION_FAILED`, raised from `KindTableError`;
   `RULES_RUN_FAILED` from callers that wrap the run) instead of being checked under another kind's rule.
9. **Tuning**: a project tunes phases, severities, exclusions and settings in `[rules]` of `.devkit/config.toml`
   (devkit's), for example `[rules.phase_overrides]` to move `RULE-document-summary` to `hygiene` while summaries are
   written, and `[rules.settings.RULE-document-summary] max_length`.

10. **Workspace checks**: WHERE `CAP-DOCS-document-model#workspace-discrimination` confirms Adaptive ownership, checks and fixes MUST preserve shared identity, namespace, references and supplied-field validation. Skip formal heading, format, plan, coverage, progress, reconciliation, workflow and lifecycle requirements. A neutral proposal requires no formal boundaries or effort.
11. **Uncertain ownership**: IF markers conflict or are malformed, THEN checks MUST retain the applicable formal checks and follow `INV-request-ownership#visible-conflict` and `INV-request-ownership#no-invented-owner`.

Apply these exceptions throughout the catalog below. For example, `devkit rules check` accepts a valid
four-field Adaptive anchor with an empty body. `devkit rules fix` leaves its state and absent heading alone.
Keep returned attempts out of live rewrites (`INV-request-ownership#unchanged-history`) and check retained references separately from publication evidence.

### 3.3 `RULE-document-reference`

Documents reference each other by exact, resolvable full IDs. Ordinary reference checks apply to current
documents outside materials.

1. **Milestone isolation**: IF targeted Markdown under `docs/` or `specs/` or a configured quick reference
   contains a concrete milestone ID outside a milestone document, THEN `RULE-document-reference` MUST report
   its location even when the ID resolves (`ADR-milestone-owned-membership`).
   The check covers metadata and body text, including plain prose, code spans, fenced examples, links,
   history, materials and files without document IDs. The syntax placeholder `MS-<slug>` names no milestone.
   Under `specs/`, `targets[].file` in `reconcile.md` and `target-docs.md` records change paths rather than
   document references. The working notes in `.devkit/adaptive-dev.md` may name a milestone without assigning
   membership. Repair violations by hand. Explain the work independently and record membership in the milestone.
A UX document's `usecases` take `UC` and its `capabilities` take `CAP` IDs, as on any document; the UX IDs a use case
step or an Interactions Target cites in backticks are ordinary prose references.

The root glossary `docs/reference/background/glossary.md` and each registered namespace's
`docs/packages/<name>/reference/background/glossary.md` are additional, ID-free inputs: in five-column tables headed
`Term | Definition | Owner | Avoid | Code identifiers` with a Markdown separator row, backticked or bracketed full
IDs in the Owner column MUST resolve to exactly one indexed document. Missing and ambiguous owners produce errors
at their source line. WHEN an Owner names a uniquely resolved alias, the rule MUST report it as fixable and
`devkit rules fix` MUST replace only the alias ID, preserving backtick or bracket delimiters, whitespace and table
layout. Empty cells and non-reference text are allowed. The header fixes the Owner column;
rows may omit trailing cells or have surplus cells without moving that column. There are no mandatory owners.
Other columns, surrounding prose, legacy tables, glossaries outside registered canonical steering directories and
other ID-free files are outside the Owner check. Prose masking, file targeting, exclusions and snapshot cache rules
apply.

The steering files (the Markdown files directly in `docs/reference/background/` or in a registered namespace's
`docs/packages/<name>/reference/background/` other than `README.md`, the root and namespace glossaries included; `CAP-DOCS-namespaces` 3.4) are
a second ID-free input: every backticked full ID in their visible text MUST resolve to exactly one indexed
document, and one naming an alias is reported as fixable with `` <alias> is an alias of <ID>; name `<ID>` ``.
WHEN a steering code-span alias resolves uniquely, `devkit rules fix` MUST replace only its ID with the canonical ID.
An ID the Owner check already examined in the same file and line is not reported again.
The fix MUST keep the masking, targeting and exclusion boundaries; missing or ambiguous references stay
unchanged. A second fix MUST change no file.

The quick references are a third ID-free input: the Markdown files the rule setting `quick_references` matches
(workspace path patterns in the `**` grammar of `[rules] exclude`; default `docs/reference/development/**/*.md`,
`guides/**/*.md`, `packages/*/README.md` and `tools/*/README.md`; `[]` turns the check off; an invalid pattern is
`RULES_SETTINGS_INVALID`), read per file so path overrides apply. Every backticked full ID in their visible text MUST
resolve to exactly one indexed document, reported with the messages of indexed documents; one naming another
document's alias is reported as `` <alias> is an alias of <ID>; reference `<ID>` `` and is fixable: `devkit rules
fix` rewrites the code span to the canonical ID and nothing else in the file. A matching file that is an indexed
document is checked once, as a document; a steering file keeps the steering check. Only targeted files are reported
or rewritten (`[rules] exclude` applies); the rule keeps `inputs` unset, so a run targeting a quick reference
evaluates it. Apart from milestone isolation, the check skips plain-text IDs and feedback `target` fields. None of the three ID-free inputs (glossary
Owners, steering files, quick references) is indexed or adds graph edges.

- MUST report: a relation field of the wrong shape, a value that is not a full ID, or an ID of the wrong kind
  (`usecases`, `related_usecases` take `UC`; `capabilities`, `related_capabilities` take `CAP`; `invariants` takes `INV`; `spec` takes `SPEC`;
  `plan` takes `PLAN`; milestone `proposals` takes exact PROP anchors and milestone `depends_on` takes `MS`; unit `depends_on` takes exact PROP/SPEC anchors).
- MUST report a reference to an ID no document declares or several documents declare, except a missing `FB-*` ID in historical documents. Ambiguous historical feedback IDs remain errors. A reported ID is fixed by hand (the rule never guesses which document was meant).
- MUST report a bracket reference in prose (fixable: converted to the code-span form).
- MUST report a `PROP-<slug>` reference that does not resolve when exactly one formal `SPEC-<slug>` exists, declared or as
  an alias, typically added on another branch after the handoff (fixable: rewritten to the canonical ID of that spec,
  so one fix pass converges). The fix leaves milestone `proposals` lists and a spec's `proposal` provenance field unchanged and skips completed specs and returned Adaptive history
  and materials. In historical files such a reference, in prose or in a unit `depends_on`, was valid when written and
  resolves silently through that unique formal spec or its alias. Without a formal match, report the unresolved ID.
  Pickup provenance resolves no old ID (`INV-request-ownership#origin-is-history`), so an Adaptive transfer has to
  repair or settle each live reference to it.
- References resolve through the canonical mapping of `CAP-DOCS-document-model` (section 3.5). MUST report a
  reference written with another document's alias in a current document (fixable: rewritten to the canonical ID in
  frontmatter and prose); relation-field prefix typing applies to the ID as written. Decision records (ADRs and PADRs) are
  current documents here (`ADR-decision-ledger`). In historical files an alias reference resolves
  silently and `devkit rules fix` never rewrites it. A
  document mentioning its own alias is not reported. A reference to a colliding alias is reported as ambiguous and
  left unchanged.
- MUST report a relative Markdown link to a document that has an ID. External URLs, images, code files, documents
  without IDs and links with a fragment or query keep Markdown links.
- MUST report an ID declared by several documents (on each), and a `PROP-<slug>` beside a `SPEC-<slug>`, declared or
  as an alias (handoff deletes the proposal, so the pair is an unfinished handoff or a reused slug).
- MUST report, as identity checks over every targeted document (materials and completed specs included), each
  malformed `aliases` item and each alias another document declares as its ID or several documents declare (on every
  document involved). The `depends_on` cycle checks follow alias edges to their documents.
- Text inside a rule's marker bracket is no reference (`CAP-DOCS-document-model#marker-lookalikes`), so
  neither the check nor its fix reads or rewrites an ID a legacy `[planned: <ID>]` names; the planned-rule hygiene
  reports the malformed marker (`CAP-GOV-spec-rules#planned-rule-notices`).
- Reference extraction follows `CAP-DOCS-document-model`: code, comments, escapes, link labels and
  `~~strikethrough~~` are not prose, so a historical mention of a removed document MAY stay in strikethrough.
- **Rule citation fragments**: IF a rule citation (`CAP-DOCS-document-model` section 3.3) in a current document, a
  steering file or a quick reference resolves to a capability or invariant document but its fragment is not a valid slug or
  names no rule of that document, THEN the rule MUST report it, at the citation: `rule citation <document ID>#<fragment> has no valid
  slug ([a-z0-9] words joined by '-')` or `<document ID> declares no rule <slug>`. Its document part is checked like any
  reference. A rule citation in historical files and materials is not checked for its fragment: a renamed rule's old
  ID stops resolving there without a report (`ADR-capability-rule-ids`). The bracket fix converts the whole
  citation, fragment included, and the alias fix rewrites only its document part.

1. **Invariant relation**: `RULE-document-reference` MUST accept only `INV` IDs in `invariants` and report an ID that
   does not resolve.

### 3.3a `RULE-capability-rule-ids`

1. **Shared slug**: IF two or more rules of one capability or invariant document (`CAP-DOCS-document-model` section
   3.6) yield the same slug, THEN the rule MUST report a non-fixable error at each of those rules' lines:
   `rule ID <document ID>#<slug> is shared with the rule at line <n>`.
2. **Empty slug**: IF a rule without an explicit ID (`CAP-DOCS-document-model#explicit-rule-id`) has a bold name
   that yields no slug, THEN the rule MUST report a non-fixable error at its line, `rule name '<name>' yields no ASCII
   slug for a rule ID`, whose remediation names the edit `**<name>** {#<id>}` right after the bold name, the ID grammar
   (lower-case ASCII letters and digits joined by single `-`, unique in the document) and the citation
   `<document ID>#<id>` it gives.
3. **Scope**: The rule checks targeted current capability and invariant documents (history only when explicitly
   targeted); other kinds have no rules. The same slug in two documents is not reported.
4. **Malformed explicit ID**: IF a rule's explicit ID is not a valid slug, THEN the rule MUST report a non-fixable
   error at its line, `explicit rule ID '{#<declared>}' is not a valid slug ([a-z0-9] words joined by '-')`, whose
   remediation suggests `{#<suggestion>}`: the slug derived from the declared text, else from the name, else `<id>`.
5. **Explicit ID accepted**: a rule whose valid explicit ID no other rule of the document shares MUST NOT be reported,
   whatever its name yields; the shared-slug check compares explicit and derived slugs alike, and its remediation
   names renaming one rule or giving one an explicit `{#<id>}`.

The rule is deployed with `docs:core`, phase linter and severity error, with no settings; it names
`docs:capability-writing` in `related`. Tests: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/tests/`.

### 3.4 `RULE-id-convention`

A document's ID is a slug derived from its path; dates order dated partitions and are never part of an ID, and
sequence numbers are forbidden (they collide across parallel branches).

- **Dated partitions**: ADR `docs/direction/decisions/<YYYY-MM>/<YYYYMMDD>-<slug>.md` with `ADR-<slug>`; spec bundle
  `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/{spec,plan,tasks,reconcile}.md` with `SPEC-`, `PLAN-`, `TASKS-<slug>` and
  `reconcile_id: REC-<slug>`; feedback `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/feedback/<name>.md` (no date prefix) or
  `specs/<YYYY-MM>/feedback/<YYYYMMDD>-<name>.md`, or proposal-local
  `docs/work/proposals/PROP-<slug>/feedback/<name>.md` (no date prefix), with `FB-<name>`. Slugs are kebab-case, their first segment MUST
  contain a letter (a year or number there would read as a retired number-based ID), and the month partition MUST
  match the date prefix.
- **Living Spec stems** (the ID is the file stem): `docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md` (`<AREA>`
  upper-case letters and digits, `area: <area>`); `docs/behavior/usecases/<area>/UC-<slug>.md` (`area: <area>`; only
  `README.md` directly under `docs/behavior/usecases/`); `docs/behavior/ux/<area>/UX-<slug>.md` (`area: <area>`); `docs/system/architecture/ARCH-<slug>.md` or `ARCH-<NN>[-<n>]-<slug>.md` with
  `<NN>` an arc42 chapter (`01`-`11` except `09`, decisions, and `12`, the glossary) and `<n>` a sub-document `1`-`9`
  (`05-1` containers, `05-2` components); `docs/direction/invariants/<area>/INV-<slug>.md` (`area: <area>`). The first slug segment MUST contain a letter. Namespace docs roots use the
  same layout.
- MUST report: a path off the convention (nothing else is reported for that file until it moves; `README.md` files
  are not checked); no frontmatter; an `id`/`reconcile_id` or `area` other than the path requires (fixable); a first
  `# ` heading opened by a bracket or code-span ID token that is not the ID (fixable; in a spec bundle file the token
  MAY follow a leading `<label>: `, and a plan, tasks or reconcile heading MAY name `SPEC-<slug>`; an ID later in the
  heading is a reference, not the document's own, and never rewritten); in any file but a spec bundle file
  (`spec.md`, `plan.md`, `tasks.md`, `reconcile.md`; feedback, in a bundle or not, is checked), a first `# ` heading
  that does not open with an ID token but names an ID of the document's own kind (`# Capability [CAP-X-old] Title`;
  reported, not fixable: the heading should read `# [<ID>] <title>`); an ID another file's path also derives (slugs are unique per document type across partitions and
  areas, feedback slugs within their bundle; detected across the whole workspace); a date- or number-based reference
  (such as ``ADR-0006``, ``UC-010``, ``CAP-HARN-007``, ``SPEC-20261006`` or an `ARCH-<NN>` without slug) in the
  frontmatter or prose of any Markdown file under `docs/` (materials and the remark stores of
  `CAP-DOCS-volatile-remarks` excepted) or `specs/`. The rule ignores files and directories whose name starts with `.`,
  as the index does (`CAP-DOCS-document-model#index-exclusions`). Code blocks, indented
  code, inline code, HTML comments and escapes are not checked; Markdown link labels and targets are.
- Fields are read from their top-level frontmatter lines as written.

1. **Archive scope**: `RULE-id-convention` MUST check the files under each Living Spec kind directory of each
   supported docs root's archive against the layout of their logical path (`CAP-DOCS-document-model#logical-path`),
   with the findings and fixes it gives the same file in place. Milestones under the archive's `work/roadmap/` follow the
   Milestone validation contract on their physical path.
2. **Placement by status**: IF a document's location violates `CAP-DOCS-document-model#archive-placement` or
   `CAP-DOCS-document-model#current-placement`, THEN `RULE-id-convention` MUST report a non-fixable error naming the
   expected physical path, in addition to the file's other findings. IF it violates
   `CAP-DOCS-document-model#archive-directories`, THEN the rule MUST report a non-fixable path issue naming the
   archive and its archivable directories.
3. **Milestone placement errors**: IF a done or dropped milestone violates
   `CAP-DOCS-document-model#milestone-archive-placement`, including a milestone nested under
   `<docs-root>/work/roadmap/_archive/`, or two milestone files declare one ID, THEN `RULE-id-convention` MUST report a
   non-fixable error whenever the file is among the run's targets (every file in a whole-workspace run), although the
   milestone is historical: an exception to the explicit-targeting clause of
   `CAP-DOCS-document-model#historical-documents`, as `RULE-spec-lifecycle` is. A placement remediation names
   `<docs-root>/_archive/work/roadmap/MS-<slug>.md`.
4. **Invariant path**: An invariant document MUST live at `<docs-root>/direction/invariants/<area>/INV-<slug>.md` with
   `area: <area>`, and the first segment of its slug MUST contain a letter. A file under `<INV ID>/` beside an
   existing invariant document of that ID is its support; a support directory without that document is an orphan. IF a
   file under `direction/invariants/` fits neither, THEN `RULE-id-convention` MUST report it.

#### Knowledge checks at both docs roots

1. **Knowledge placement**: IF a knowledge path or name violates `CAP-DOCS-document-model#knowledge-addresses`
   or `CAP-DOCS-document-model#knowledge-names`, THEN `RULE-id-convention` MUST report the location
   and expected form without inventing an identity.
2. **Knowledge structure**: IF a targeted file lacks valid metadata, matching H1, required entry lines
   or well-formed evidence per page or entry, THEN `RULE-spec-format` MUST report the field or section
   without fixing it. Reject each malformed evidence row even alongside a valid one.
3. **Knowledge summary**: `RULE-document-summary` MUST check knowledge for a required summary, Latin letters
   and the configured length limit.
4. **Knowledge script**: IF any other knowledge frontmatter string contains non-Latin letters, THEN
   `RULE-spec-format` MUST identify its field and direct authors to put translations in the body.
5. **Knowledge anchors**: IF a glossary heading has a missing, invalid or repeated key, THEN
   `RULE-id-convention` MUST identify the offending lines including each duplicate declaration.
6. **Knowledge targets**: IF a current citation, related ID or material source is missing, ambiguous or of the
   wrong kind, THEN `RULE-document-reference` MUST identify the source location and unresolved target.
7. **Selected identity loss**: WHEN an exact selected change removes a knowledge ID, alias or entry or
   a material identity used as knowledge evidence and breaks a current reference,
   `RULE-knowledge-reference-change` MUST report the lost declaration with the citing location.

The change-scoped linter uses `CAP-GOV-evaluation-lifecycle#exact-source-pair` and the run index.
Attach the intersecting before-side declaration span including the old path and line on deletion
(`CAP-GOV-rule-authoring#exact-construct-evidence`). Skip unavailable evidence. Check untouched indexed
sources, background and configured quick references with the same resolution and exclusions.
Include lost address declarations hidden by a changed field name, delimiter, fence or comment.
Moves preserving resolution pass. Ordinary checks report selected present sources, including all current
sources on a full check. Leave historical citations and original evidence intact.

Do not fetch URLs. Review English, duplicate meaning, applicability, passage accuracy and claim coverage manually.

### 3.5 `RULE-spec-format`

Knowledge at both roots follows `CAP-GOV-spec-rules#knowledge-structure` and `CAP-GOV-spec-rules#knowledge-script` in place of the status and fix policy below.

Every capability, use case, UX, architecture, design, domain, operations and invariant document, proposal and milestone starts
with a YAML frontmatter block that sets `id`, `title` and `status` as non-blank strings.

- **Scope**: Markdown files under `docs/behavior/capabilities/`, `docs/behavior/usecases/`, `docs/behavior/ux/`, `docs/system/architecture/`,
  `docs/system/designs/`, `docs/system/domain/`, `docs/reference/operations/`, `docs/direction/invariants/`, `docs/work/proposals/`, `docs/work/roadmap/`, the same Living Spec
  and roadmap directories of each namespace docs root, and those directories under the archive of every docs root
  (`CAP-GOV-spec-rules#archive-in-scope`), except `README.md`, templates, files and directories starting with `.` and
  `materials/`. Unlike the index, a file is checked even when it declares no ID.
- MUST report: no block (`---` on the first line, closed by `---`); a malformed block (unclosed, invalid YAML,
  duplicate keys, not a mapping; fixed by hand); a missing, blank or non-string `id`, `title` or `status`; a
  `planning_effort` or `dev_effort` in a proposal anchor (`docs/work/proposals/PROP-<slug>/proposal.md` or
  `docs/work/proposals/PROP-<slug>.md`) that is present and not a string naming `low`, `medium` or `high` (not fixable;
  omission is allowed for legacy proposals); a `namespace` in such a proposal anchor or a spec bundle's
  `specs/<YYYY-MM>/<bundle>/spec.md` that is not a string naming `global` or a registered namespace (not fixable). The `namespace` field is checked in
  current proposals and specs, and in every one of them when the run targets `.devkit/config.toml`.
- **Fix**: fills what is missing and leaves present values alone: `id` the ID the path derives, `title` the first
  `# ` heading (a leading ID token dropped), else the bundle directory name for a design bundle's `design.md` anchor
  and the file stem otherwise, the kind's default status (`planned` for Living Spec kinds and milestones, `open` for proposal feedback, `draft` otherwise), and `created_at` today when none of
  `created_at`, `created`, `date` is set. The path derives the file stem for a capability, use case, single-file
  proposal or PADR, the bundle directory name for a design bundle's `design.md` anchor, `PROP-<slug>` for a bundle's `proposal.md` and `PROP-<slug>-target` for its `target-docs.md`, and
  `FB-<name>` for its direct `feedback/<name>.md`; any other file under `docs/work/proposals/` derives none, and its missing `id` is reported without a fix.

1. **Living Spec status values**: IF the `status` of a capability, use
   case, UX, architecture, design, domain, operations or invariant document is a non-blank string other than `planned`,
   `active` or `retired` in lower case, THEN `RULE-spec-format` MUST report it with a remediation naming the three
   values, and for `draft` or `proposed` (trimmed, any case) naming `planned` for unbuilt and `active` for built
   behavior (`CAP-DOCS-document-model` section 3.1).
2. **Legacy status fix**: WHEN `devkit rules fix` targets a Living Spec document whose `status`, trimmed and compared
   case-insensitively, is `deprecated`, `planned`, `active` or `retired` but not exactly one of the last three, the
   fix MUST rewrite only the value of its top-level `status:` line, to `retired` for `deprecated` and to the
   lower-case value otherwise; a value written as a block scalar, which that line cannot rewrite, is reported as not
   fixable, and every other reported value, `draft` and `proposed` included, stays a report fixed by hand.
3. **Living Spec missing status**: WHEN the fix fills a missing
   `status` of a Living Spec document, it MUST write the kind's default status, `planned`.
4. **Architecture in scope**: `RULE-spec-format` MUST check the
   Markdown files under `docs/system/architecture/` and under the `system/architecture/` directory of every namespace docs root,
   with the scope exclusions of the other directories, for the frontmatter block, `id`, `title` and `status` checks of
   this section and `CAP-GOV-spec-rules#living-spec-status-values`, `CAP-GOV-spec-rules#legacy-status-fix` and
   `CAP-GOV-spec-rules#living-spec-missing-status`; the formal role checks do not apply to them
   (`CAP-DOCS-namespaces` 3.4).
5. **Archive in scope**: `RULE-spec-format` MUST check the Markdown files under every archivable directory of each
   supported docs root's archive, with the scope exclusions and checks of their logical directory
   (`CAP-DOCS-document-model#logical-path`).

### 3.6 `RULE-traceability-link`

Use cases and capabilities form an M:N relation recorded on both sides by exact ID: a use case's `capabilities`, a
capability's `usecases` (under `docs/` and every namespace docs root; links MAY cross packages).

- MUST report a one-sided link on the document missing the reverse link; when the run does not target that document,
  on the document that declares the link instead.
- **Fix**: appends the source ID to the target's list, creating the field when absent and keeping a flow or block
  list in its style. It fixes a link only when both IDs are declared by exactly one document and the field is absent
  or a list, and only in targeted documents (`devkit rules fix <target document>` when the run targets only the
  source).
- A link written with an alias of the other document counts as a link to it in both directions, so the fix never adds
  the canonical ID beside an alias; `RULE-document-reference` rewrites the alias.
- Missing targets, duplicate IDs, wrong kinds and malformed fields are `RULE-document-reference`'s.

1. **Retired links**: IF either document of a link has `status:
   retired`, THEN `RULE-traceability-link` MUST NOT report the link as one-sided, and its fix MUST NOT add the
   reverse link.

### 3.7 `RULE-task-coverage`

Each `specs/**/tasks.md` is checked against the `spec.md` beside it; a spec without `tasks.md`, and a completed spec
unless explicitly targeted, is not checked.

- **Criteria**: every H3 under the H2 whose title contains `Acceptance Criteria` MUST carry exactly one `[AC-NN]`
  (`AC-` and two or more digits, compared as written); IDs MUST be unique and the spec MUST define at least one.
- **Coverage**: a checklist task (`- [ ]`, `- [x]`, also `*` or `+`, nested tasks included) covers an ID written in
  its text as `[AC-NN]` or listed on a direct child line `- _Requirements: AC-01, AC-02_`. Tables, prose, blockquotes,
  frontmatter, fenced or indented code, HTML comments and a `_Requirements:_` line that is not a direct child of a task
  cover nothing. A task is exactly a checklist item the shared Markdown scanner reports, the same item `count_tasks`
  counts.
- MUST report: a criterion heading without exactly one valid ID, a duplicate ID or no criteria; acceptance criteria
  without a task; tasks referencing undefined criteria; an invalid requirement ID; a missing or unreadable `spec.md`
  or unparsable spec frontmatter.
- **Targeting**: the pair is checked when either file is targeted, and each violation is reported on the file it
  belongs to; files matched by `[rules] exclude` are never reported. Not fixable.

### 3.8 `RULE-spec-lifecycle`

In a spec bundle the `status` of `spec.md`, the checklist of `tasks.md` and the `status` of `reconcile.md` MUST agree
(statuses compared trimmed and case-insensitively), because workflow stages are derived from them.

- MUST report: `spec.md` `completed` without `reconcile.md`; `spec.md` `completed` with a `reconcile.md` other than
  `resolved`; `spec.md` not `completed` while every task is checked (at least one, none open, counted as devkit's
  `tasks-checked` check counts them) and `reconcile.md` is `resolved` (stale status; a bundle without tasks is never
  stale).
- Every formal `spec.md` under `specs/` is checked, completed ones included. A targeted run checks a bundle when it targets
  its `spec.md`, `tasks.md` or `reconcile.md`; the violation is on `spec.md` (line 1) when that is targeted, else on
  the targeted `reconcile.md` or `tasks.md`.
- **Fix**: sets `status: completed` by rewriting only the value of the top-level `status:` line of a targeted
  `spec.md`, keeping a trailing comment (`# draft | planned | ...`; a `#` counts as one only after whitespace and
  outside a quoted value, so `status: "draft #2"` becomes `status: completed`); a `spec.md` without a `status:` line is fixed by
  hand.

1. **Retained ownership transfer**: WHEN an Adaptive-default snapshot removes a targeted retained SDD
   anchor or binding, `RULE-spec-lifecycle` MUST report loss of ownership unless that anchor has a validated
   handoff or a matching verified SDD retirement.

### 3.9 `RULE-spec-progress`

A spec's `status` says where its work is; nothing else moves it to `in-progress`. devkit gives each rule one severity,
so this hint is a rule of its own (`SPEC-open-feedback-and-progress`).

- SHOULD report (severity `warning`): `spec.md` `draft` or `planned` (trimmed, case-insensitive) while at least one
  task of `tasks.md` is checked. A bundle in `RULE-spec-lifecycle`'s stale state (every task checked, `reconcile.md`
  `resolved`) is left to that rule, so the two fixes never disagree.
- Targeting and placement are `RULE-spec-lifecycle`'s, with `tasks.md` as the only other file.
- **Fix**: sets `status: in-progress` by rewriting only the value of the top-level `status:` line of a targeted
  `spec.md`, keeping a trailing comment.

### 3.10 `RULE-reconcile-contract`

`reconcile.md` records how a change was reconciled into the Living Spec (written by the `spec-sync` skill).

- MUST report: no or malformed frontmatter, or no `reconcile_id`; `status` other than `pending` or `resolved`;
  `targets` missing or not a list (`targets: []` when nothing is affected); a target that is not a mapping, a `file`
  that is not a unique workspace-relative path in canonical form (`docs/a.md`, not `./docs/a.md`), a `resolution`
  other than `modified` or `waived`, or a waiver whose `rationale` has fewer than 20 non-whitespace characters.
- **Canonical-form fix**: a `targets[].file` that is a safe relative path but not in canonical form is fixable:
  `devkit rules fix` rewrites it to `normalize_relpath(file)` (`libs/devkit-core/src/devkit_core/core/paths.py`).
  IF another entry's path normalizes to the same path, THEN the entry is reported and not rewritten.
- **Diff evidence**: in a snapshot run (`--staged`, `--ci`), a `resolved` record the diff changes MUST have every
  `modified` target changed or deleted by that diff. `--ci` judges the whole branch against its merge base. A record
  whose frontmatter is unchanged from the base is not rechecked. A plain `devkit rules check` checks the form only.
- **Formal-document coverage** (`ADR-formal-document-review`): each of the design, domain and operations
  roles is covered by a nonempty `related_designs`, `related_domains` or `related_operations` list, or by
  `formal_docs.<role>: "none: <reason>"`, never both. In every run a present `formal_docs` MUST be reported when it
  is not a mapping, has a key other than the three roles, has a value not starting `none: `, has a reason of fewer
  than 20 non-whitespace characters, or gives a reason for a role that also lists IDs. In a snapshot run, a
  `resolved` record that the diff changes and that no parent of the commit has `resolved` MUST cover every role; the
  parents are the snapshot base and, under `--staged`, each commit named by `MERGE_HEAD`, `CHERRY_PICK_HEAD` or
  `REVERT_HEAD`. A `pending` record, a record resolved at the base and every record in a plain run need no coverage,
  so existing records stay valid.
- Every targeted record of a current bundle; a completed bundle's record only when explicitly targeted. Every
  other finding is not fixable.

### 3.11 `RULE-code-entrypoints`

Every `entrypoints` item of a capability, use case or canonical DESIGN document (`docs/` and namespace docs roots) MUST be a string, a literal
workspace-relative path, and an existing file or directory inside the workspace. In a snapshot run it also reports
every current document that declares a path the diff deletes. Not fixable. The full contract is
`CAP-TRACE-code-entrypoints`; a `planned` document's paths need not exist
(`CAP-TRACE-code-entrypoints#planned-entrypoints`).

### 3.12 `RULE-proposal-boundaries`

A proposal's boundary is copied into its spec at handoff, so it names real paths by `plan-accept`
(`ADR-proposal-acceptance`).

- SHOULD report (severity `warning`), on the entry's line: for a proposal anchor (`docs/work/proposals/PROP-<slug>/proposal.md`
  or `docs/work/proposals/PROP-<slug>.md`) whose `status` is `draft`, `reviewing` or `accepted`, a `target_area` or
  `boundaries.owns` entry containing `<...>` (the template placeholder, its own message), one that is not a literal
  repository-relative path, and one that resolves to no existing path. A non-string `target_area`, a non-mapping
  `boundaries`, a non-list `owns` and a non-string item are malformed. `boundaries.excludes` is not checked.
- Resolution, in order: relative to the repository root; relative to the proposal's namespace docs root (when
  `namespace` names a registered namespace), then to `docs/`; as a capability area under the namespace's, then the
  global `behavior/capabilities/`. A trailing `/` requires a directory. A snapshot run resolves in the snapshot's tree.
- A path the Development will create is declared by its nearest existing parent directory. The repository root is
  never an entry: a new top-level directory stays out of `target_area` and `boundaries.owns` and is named in the
  proposal text, a directory filled only by moves being covered by the owned directory its content moves from;
  Development writes the new path in its `_Boundary:` entries. A missing top-level entry still warns, and the
  remediation names this form.
- Reported for targeted anchors and in a whole-workspace run, whatever their history; no deleted-path rescan. Not
  fixable.

### 3.13 `RULE-document-summary`

`summary` is the main signal of `devkit docs search` (`CAP-DOCS-document-search`).

- MUST report: a capability, invariant, use case, UX, architecture, design, domain or operations document, a decision, a milestone, knowledge, `proposal.md` or formal `spec.md` without `summary`
  (a file still carrying the skeleton marker `<!-- devkit:skeleton -->` is exempt until written); a `summary` that is
  not a non-empty string; a letter outside the Latin script in any `summary` (digits, punctuation and symbols are
  allowed); a `summary` longer than `max_length` characters.
- Setting: `max_length` (default `300`, a positive integer). Materials are exempt. Not fixable: a summary is written,
  never generated.

### 3.14 `RULE-steering-documents`

Steering documents are listed in every agent context (`ADR-steering-documents`), so each directory stays
small and each entry readable. The rule checks the root `docs/reference/background/` and the `docs/packages/<name>/reference/background/` of
every registered namespace (`ADR-namespace-steering-directories`, `CAP-DOCS-namespaces` 3.4), one directory at a
time: each directory is checked, and its over-cap files reported, only when the run targets a file in it, and every
message names the directory it concerns. A `reference/background/` directory of an unregistered `docs/packages/<name>/` is not
checked.

- MUST report: a file in a subdirectory of a steering directory; a file that is neither `*.md` nor `glossary.yaml`;
  a file that is not UTF-8; frontmatter that does not parse or that closes after the first 4096 bytes (what
  `devkit get-context` reads); an `id` key; a missing or empty `title`; a missing or empty `summary`, a letter
  outside the Latin script in it, or one longer than `max_summary_length` characters; a body (the text after the
  frontmatter) larger than `max_body_bytes` UTF-8 bytes; each Markdown file beyond `max_files` in sorted order,
  whenever any file of that directory is targeted, so a commit adding a file is refused even when the new file sorts
  first.
- WHEN a registered namespace keeps optional `reference/background/glossary.md` or `reference/background/ux-objects.md`, the rule MUST
  apply the same Markdown contract and count cap as root; `glossary.yaml` MUST be accepted in both directories and
  excluded from the Markdown count (`ADR-namespace-steering-registers`). Search validates selected YAML contents.
- WHEN a targeted legacy `docs/packages/<name>/glossary.md` exists for a registered namespace, the rule MUST
  report its canonical `reference/background/glossary.md` destination and a manual move/merge remedy without modifying files.
  This legacy-path check applies even when no steering file is targeted.
- `README.md` is neither checked nor counted.
- Settings: `max_files` (default `10`), `max_body_bytes` (default `24576`) and `max_summary_length` (default `300`),
  each a positive integer. Not fixable.

### 3.15 `RULE-ux-links`

Scope: all
Applies: global/intent/ux-rule-exceptions

A UX document and the use cases it serves do not contradict each other (`ADR-ux-screens`). Checks
every current UX document outside materials against every current use case. A use case's steps are the `N.` items
at column 0 under its `Main Success Scenario` H2 (a nested numbered list continues its step) and the `- **<key>.**` bullets under its `Extensions` H2 (`2a`, `*a`, also
written `\*a`); a line indented by a space continues the item, and any other line ends it, so intro paragraphs,
free prose and `Covers` lines belong to no step. A step cites a screen through a body reference whose canonical
target is a UX document (aliases and the bracket form count). An extension resumes at the step its
`resumes at [step] <key>` names (`resumes at the same step`: the step it branches from), and ends the use case
otherwise.

- MUST report on the UX document: a missing `element` or one other than `screen`, `modal` or `panel`; no `Interactions`
  H2, or one whose first table header is not `Trigger | Step | From | To | Target | Capability | Feedback`; a Step cell
  that is neither empty (`-` counts), `` `UC-<slug>` <key> `` pairs separated by commas nor a `global: <reason>`
  classification (any case; the rest of the cell is opaque text, so a cell starting with pairs and carrying `global:`
  later is invalid and its pairs are still checked); a Target cell that is neither empty, a UX document's ID, `close`,
  `back` nor `end`; a `modal` without a `close` or `back` row.
- MUST report, on the UX document or, when only the use case is targeted, on the use case at the step's line: a Step
  pair naming a use case `usecases` does not list, a key the use case has no step for, or a step that does not cite
  the document; a `usecases` entry no Step cell names; a use case step citing the document while its `usecases` does
  not list the use case.
- MUST report per listed use case whose steps cite the document (panels exempt): a `screen` with no row targeting
  another UX document, `close`, `back` or `end` that no terminal step cites (the last main step, an extension that
  ends the use case, or a step whose next step cites no screen); a `screen` or `modal` not reachable from the use
  case's entries (the screens cited by the first step, by a step whose preceding step cites none and by every
  extension) over its edges (the targets of the screens it cites and of the panels their `Content` H2 cites).
- Unresolved IDs are `RULE-document-reference`'s and are skipped. Extension-to-state coverage is not checked. Not
  fixable.

1. **Agreement by status**: IF a UX document and a use case its
   `usecases` lists differ in status, or either is `retired`, THEN `RULE-ux-links` MUST NOT report that a use case
   step its Step cells name does not cite the UX document, nor the terminal and reachability reports of that use case
   over that UX document; every other report applies whatever the statuses, so a Step pair naming a step the use
   case lacks and an active use case step citing a UX document that does not list it stay reported.

### 3.16 `RULE-ux-coverage`

The gaps `RULE-ux-links` does not refuse: not every step happens on a screen, and a screen may carry global controls.
devkit gives each rule one severity, so the hint is a rule of its own, as `RULE-spec-progress` is. An intended gap
is classified with a reason, per item, so that it stops warning while every other gap keeps warning
(`ADR-explicit-ux-coverage-exception-notation`); no heuristic on wording decides a classification.

- SHOULD report (severity `warning`): for every use case a current UX document lists, each main-scenario step and
  extension that cites no UX ID and carries no `off screen:` phrase (`<UC> step <key> cites no UX document`); each
  step whose phrase has no reason (`... is classified off screen without a reason`); each step that carries the
  phrase and cites a UX ID (`... is classified off screen but cites <UX>`); each Interactions row whose Step cell is
  empty (`interaction has no Step`); each row whose Step cell is `global:` with no reason (`interaction is classified
  global without a reason`). A use case no UX document lists is never reported. Not fixable.
- MUST NOT report a step with `off screen: <reason>` (`off-screen:`, any case; the reason is the rest of the line
  without its closing `)` and sentence period, non-empty) that cites no UX ID, nor a row whose Step cell, stripped,
  starts with `global:` (any case) followed by a non-empty reason. The reason is checked for presence only.
- SHOULD place a step report on the use case at the step's line when the run targets it, else on the first listing
  UX document the run targets (path order, at its `usecases` entry, the use case path appended), because the fix is
  written in the use case (`ADR-ux-coverage-step-targeting`); `RULE-ux-links` keeps its UX-document-first placement
  for the same two documents. A row report is placed on its UX document.

1. **Coverage by status**: IF every UX document listing a use case
   differs from it in status or is `retired`, or the use case is `retired`, THEN `RULE-ux-coverage` MUST NOT report
   that use case's steps; Interactions row reports apply to every UX document whatever its status.

### 3.17 `RULE-decision-supersession`

1. **Whole replacement**: IF an ADR has `superseded_by` without `status: superseded`, or is superseded without one
   resolving ADR in `superseded_by`, THEN the rule MUST report a non-fixable error at that field.
2. **Reciprocity**: WHEN an ADR names a whole successor or a visible partial replacement pointer, the rule MUST
   require that successor's scalar or list `supersedes` to name the earlier ADR.
3. **Replacement targets**: WHEN an ADR declares `supersedes`, the rule MUST require each value to resolve uniquely
   to an ADR whose status is superseded or whose visible partial pointer names the superseder.
4. **Canonical identity**: The rule MUST compare these relationships through unique canonical alias resolution.
5. **Evaluation boundaries**: The rule MUST check targeted ADRs including superseded records, exclude root and
   nested materials, check PADRs for statements only, and read through the snapshot cache. It MUST NOT rewrite files or add graph edges.
6. **Partial history**: The rule MUST allow a wholly superseded ADR to retain earlier reciprocal partial pointers.
   Otherwise a partial-pointer owner MUST stay accepted. Pointer scanning masks code fences, indented code,
   comments, escapes and struck-out text, using the shared visible-prose scanner.
7. **Statement presence**: WHEN an ADR or PADR lists a resolving non-superseded ADR in `supersedes`, the rule MUST
   report a missing statement at that field. Aliases resolve canonically.
8. **Statement shape**: the rule MUST report stray, duplicated or empty statements at their statement line as
   non-fixable errors. Visible source is read through the common reader of `CAP-DOCS-document-model`.
9. **Pointer text**: WHEN a non-superseded earlier ADR has pointers naming its superseder but none repeats the
   statement's source text after collapsing whitespace, the rule MUST report one non-fixable error per pair at the
   earlier ADR's first such pointer if targeted, else at the statement. Earlier-only targeting follows its named
   superseder. Missing pointers retain the existing metadata finding without a pointer-text error. PADRs and
   superseded targets are exempt from pointer-text checks.

The rule is deployed with `docs:core`, phase linter and severity error. It has no rule-specific settings.
Review determines whether the replacement actually covers all or part of an ADR; the rule checks recorded
relationships. Tests: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/decision_supersession/tests/`.

### 3.17a `RULE-invariant-model`

The rule compares the record that `devkit docs model check` writes with the files (`CAP-DOCS-invariant-models`,
`DESIGN-invariant-model-record`). A project without a `model/` directory gets no finding.

1. **Model freshness**: IF an invariant document that is not retired has a `model/` directory and its run record is
   missing, or the record's digest over all inputs differs from the one computed from the present inputs, THEN
   `RULE-invariant-model` MUST report an error that names each input whose own digest differs and the command that
   runs the model. IF only the digest over all inputs differs, THEN the error says that no single run covered the
   present combination. The rule reads files only and starts no program.
2. **Model manifest**: IF the manifest of a model of a document that is not retired is invalid by
   `CAP-DOCS-invariant-models#invalid-manifest`, THEN `RULE-invariant-model` MUST
   report an error naming the entry.
3. **Model check targets**: WHEN a run targets a file under `<INV ID>/model/` but not the invariant document,
   `RULE-invariant-model` MUST report at that file. WHEN a snapshot run deletes a file there, the rule MUST check the
   document and report at it. WHEN a run targets `.devkit/config.toml`, it MUST check every document with a model and
   report at the configuration.

### 3.18 Planned rule hygiene

Planned and partial markers on rules of capability and invariant documents (`CAP-DOCS-document-model` section 3.6) and Living Spec documents
with `status: planned` surface problems only as notices; nothing about planned direction blocks a commit, CI or
integration (`ADR-rule-markers`, `ADR-bare-planned-markers`).

1. **Planned rule notices**: devkit-development registers the `devkit.hygiene` extension `spec-planned-rules`, which a
   whole-workspace `devkit rules check -p hygiene` runs; WHERE the project has the synchronized development bundle, it
   MUST load the document index once, read no work document's status and return these `NOTICE` advisories
   (`ADR-bare-planned-markers`):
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
2. **Never blocking**: the extension MUST NOT change files or fail the run; the `linter` phase, explicit targets, the
   commit gate and CI never run it, and a project without the synchronized development bundle gets none of these notices.

## 4. Interfaces & Data Contracts

### 4.1 Commands (devkit's)

| Command | Effect on the spec rules |
| --- | --- |
| `devkit rules check [FILES]...` | Runs every rule; without targets the whole workspace. `--phase linter` or `--phase hygiene` selects a phase. |
| `devkit rules check --staged` | The commit gate: evaluates the staged Git tree (snapshot run). |
| `devkit rules check --ci --base <ref>` | Evaluates `HEAD` against its merge base with `<ref>` (snapshot run; default `origin/main`). |
| `devkit rules fix [FILES]... [--dry-run]` | Applies the fixes above. |
| `devkit rules explain <RULE-id>` | Prints the rule's phase, severity, effective settings and its guide. |

Violations use devkit's `[VIOLATION: <RULE-id> severity= file= line= status= message= remediation= guide=]` sentinel, where `status` is
`open`, `fixable`, `fixed` (after a fix) or `consider` (a notice-severity finding) and `guide` is the deployed guide path.

### 4.2 Configuration

```toml
[rules.phase_overrides]
RULE-document-summary = "hygiene"   # while a repository's documents get summaries

[rules.settings.RULE-document-summary]
max_length = 300
```

### 4.3 Packaging

Each rule is a class in a package (`ADR-document-system`). The document rules (`RULE-capability-rule-ids`,
`RULE-code-entrypoints`, `RULE-document-reference`, `RULE-knowledge-reference-change`, `RULE-decision-supersession`, `RULE-document-summary`, `RULE-id-convention`, `RULE-invariant-model`, `RULE-spec-format`,
`RULE-steering-documents`, `RULE-traceability-link`, `RULE-ux-coverage`, `RULE-ux-links`) live in
`devkit_docs.features.governance.usecases.<name>`, beside the document model they check (`ADR-document-system`);
the lifecycle rules (`RULE-spec-lifecycle`, `RULE-spec-progress`, `RULE-task-coverage`, `RULE-reconcile-contract`,
`RULE-proposal-boundaries`), the rejected-proposal hygiene and the planned-rule hygiene live in
`devkit_spec.features.governance.usecases.<name>`.
The `docs` bundle ships document rules and `development` ships lifecycle rules. Each owner deploys
`rules/<name>/rule.py` and `rules/<name>/guide.md` to `.devkit/managed/<owner>/rules/<name>/`.
Devkit instantiates only classes defined in the rule file. A thin subclass keeps that file stable
while the package implementation changes.

For rules based on bundle instructions, `related` names the instruction and `devkit rules explain`
prints its deployed path.

- `docs:living-spec-writing` for reference, traceability, identifier and lifecycle rules
- `docs:decision-writing` for `RULE-decision-supersession`
- `docs:capability-writing` for `RULE-capability-rule-ids`
- `docs:invariant-writing` for `RULE-invariant-model`
- `docs:contract-authoring` for `RULE-task-coverage`
- `docs:ux-writing` and `docs:usecase-writing` for `RULE-ux-links` and `RULE-ux-coverage`

`RULE-document-summary` and `RULE-steering-documents` rely on their own guides and name no instruction.
`devkit_docs.features.governance` provides `document_index(ctx)`, `namespaces(ctx)` and shared targeting helpers.

Each rule ships `rules/<name>/tests/test_rule.py`. Tests use
`devkit_agt.features.rules.services.testing.load_rule(__file__)` to load the `rule.py` subclass
and exercise its package implementation with `check(RULE, tmp_path, files, ...)`.
They use nothing from the repository's `tests/`.

`devkit rules test RULE-<id>` runs deployed tests in isolated pytest without project configuration or
`conftest.py`. Omit IDs to test all rules. Repository `pytest` collects the same tests from both
packages' `bundles/<owner>/bundle/rules/`.

### 4.4 Error Codes

| Code | Level | Condition |
| --- | --- | --- |
| `RULES_EXECUTION_FAILED` | `ERROR` (devkit's) | A rule raised an exception that is not an advisory; exit `2`. An advisory a rule raises keeps its own code: a malformed `[tool.docs]` table is `DOCS_CONFIG_INVALID` with the rule's ID. |

### Milestone hygiene advisories

The `spec-rejected-proposals` hygiene extension also checks repository milestone membership on the base. It joins the `proposals` lists of closed milestones to direct proposal anchors and excludes rejected proposals. It never claims to inspect unmerged branches.

| Code | Level | Condition and resolution |
| --- | --- | --- |
| `SPEC_MILESTONE_DONE_UNSETTLED` | WARNING | A done milestone still has unsettled members; review and reassign/clear those members, reject a proposal or finish the work before closing the milestone. |
| `SPEC_MILESTONE_DROPPED_UNSETTLED` | WARNING | A dropped milestone still has unsettled members; review and reassign/clear or reject those members. |

Warnings carry the milestone and member paths, deterministic remediation and the usual success exit code unless strict mode is requested. No out-of-order activation or close-candidate warning is emitted (`ADR-roadmap-and-milestones-ledger`).

### Milestone validation contract

A milestone lives at `<docs-root>/work/roadmap/MS-<slug>.md` while planned or active and at `<docs-root>/_archive/work/roadmap/MS-<slug>.md` while done or dropped (`CAP-DOCS-document-model#milestone-archive-placement`, `CAP-DOCS-document-model#current-placement`), with word-led kebab-case slugs and matching ID/H1. `RULE-id-convention` validates the placement of a namespace milestone by mapping its physical path through `living_path` with the registered namespaces and without the logical path (`logical=False`) onto the global layout (`CAP-DOCS-namespaces` 4.5) and reports a misplaced one by `CAP-GOV-spec-rules#milestone-placement-errors`; other nesting, a file under the roadmap directory of an unregistered `docs/packages/<name>/`, and a milestone outside every docs root are invalid. Placement checks never move files or change lifecycle status; invalid archived live documents remain indexed and reportable. Duplicate milestone identities across locations remain errors. Format requires id, title, status and created_at; summary follows the English summary rule. Status is planned/active/done/dropped. Safe fixes fill missing metadata with planned status and created_at; existing invalid statuses need correction by hand.

The optional `proposals` list belongs only on milestones. Each member must name one exact proposal anchor.
An omitted or empty list has no members. The rule rejects a repeated entry, a proposal listed in two milestones,
an alias, an auxiliary target, a missing proposal, a same-slug spec substitution or the former `milestone` field.
Check ownership across every namespace and archived milestone and report on targeted documents. No fix rewrites
membership. `depends_on` takes a list of milestone IDs on milestones and a PROP/SPEC-anchor-ID list on proposal/spec anchors. Wrong field locations/shapes/kinds, auxiliary targets, unresolved or duplicate targets and cycles (including self-cycles) are errors. A targeted run checks each typed graph through the complete index and reports participating targeted anchors even when other cycle members are untargeted. Completed SPEC anchors resolve as terminal targets and do not contribute outgoing cycle edges. Exact same-slug formal handoff fixes also rewrite live incoming depends_on references; they do not infer completion or successors. Decomposed_from/supersedes on anchors are scalar PROP provenance; deleted sources are valid. Done/dropped milestone history follows explicit targeting, except for membership checks and `CAP-GOV-spec-rules#milestone-placement-errors`. Rule fixes leave that history intact.


## Lifecycle applicability during adaptive development

The docs rules judge the same under both approaches. In adaptive development, the spec lifecycle
rules (`task-coverage`, `spec-lifecycle`, `spec-progress`, `reconcile-contract`, `proposal-boundaries`) apply to explicitly
SDD workflow-bound ownership, including prior snapshot anchors for changed/deleted bindings and companions.
Unbound current adaptive-development documents acquire no SDD lifecycle obligation. A rule with no applicable retained Unit
reports `SDD_LIFECYCLE_INACTIVE` omission evidence rather than a successful check.

For SDD retirement, check each removed formal anchor independently. Stripping a binding in place or removing another Unit gains no
exception. Handoff replaces an accepted proposal with exactly one newly added SDD spec of the same slug,
namespace and task kind carrying the effective `plan-accept` decision
(`CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`). Both approval
records must have positive sequence numbers and valid approval fields.

For other exits, the Host verifies authority, eligibility, dependency disposition and open feedback,
including branch-only facts, under `CAP-DLV-proposal-planning` before deleting the full proposal directory.
The decision commit retains its reason and one `Devkit-Retirement` trailer per retiring proposal.
Use the same value in command-scoped `devkit.retirement` for the staged comparison against the parent.
Persistent settings have no effect. CI checks the actual deletion commit and its parent through the pinned
HEAD tree, even when the range starts before acceptance. Preserve trailers through squash.
Missing, ambiguous, stale or inconsistent evidence cannot authorize removal.

A draft permits `delete`, `reject`, `session` or `decompose`. A session requires a draft without
PADRs, `needs_decompose` or `supersedes`. Legacy rejected anchors permit `reject` during
`SPEC_PROPOSAL_REJECTED_PENDING` cleanup. Accepted anchors permit `supersede` or `abandon`.

Count only evidence added in the deletion commit. Children and successors must be draft
`sdd-proposal` bundles naming the exact retiring proposal.

- `decompose` requires at least two children with `decomposed_from` and no superseding draft.
- `supersede` requires exactly one successor with `supersedes` and no decomposition children.
- `abandon` requires exactly one accepted rejection ADR under `docs/direction/decisions/` containing the
  struck-through proposal ID, for example `~~PROP-api7~~`.
- No other action permits children or superseding drafts, including `abandon`.

Check live incoming references and open feedback moves by ID, date and status in that change.
Free-form research notes retain the materials exemption. For rejection,
append each Host-verified overlapping feedback ID and authoritative Planning status as `FB-<slug>=<status>`
to both declarations. These declarations confer neither task identity nor approval.

Root-level Units own their companions; valid quoted YAML binding
keys have the same meaning as plain keys. Current rules use run-scoped cached ownership; committed snapshots read
prior ownership through the generic rule repository, without requiring installed workflow definitions.
`packages/devkit-development/tests/integration/features/policy/test_adaptive_dev.py` and
`packages/devkit-agt/tests/integration/features/rules/test_ownership.py` cover applicability and normal binding spellings.

### Formal role validation

RULE-id-convention checks the DESIGN/DOMAIN/OPS/INV path/id/`area`/H1 grammar in global and registered roots, read
from each kind's layout (`ADR-area-scoped-design-bundles`): a design bundle
`system/designs/<area>/DESIGN-<slug>/design.md` whose directory name is the ID, a domain file
`system/domain/<area>/DOMAIN-<slug>.md` whose stem is the ID, both with `area` equal to the area directory, and a flat
operations file `reference/operations/OPS-<slug>.md` that carries no `area`. It reports a flat design or domain path, an `area`
mismatch, a bundle whose directory and `id` differ, and role IDs declared outside
their canonical root. It validates parent-owned support: inside a design bundle every file but `design.md`, at any
depth, is support, and identified Markdown there, including a nested `DESIGN-*/design.md`, is a stray with a
promote-to-peer-bundle remediation; a bundle without `design.md` is an orphan. Domain and operations support keeps
the `<ID>/artifacts/` exception: same-root/same-kind canonical parent, ID-free supporting Markdown naming the parent,
no stray nested independent Markdown. `README.md` stays exempt in area directories and bundles; under `<ID>/artifacts/`
it is supporting Markdown. For an invariant document every file under `<INV ID>/` is such support
(`CAP-GOV-spec-rules#invariant-path`). Binary support needs an owner but no fake ID, and a non-Markdown file under a role
directory that fits no document or support path of its kind (dotfiles such as `.gitkeep` excepted), such as one left at a flat `system/domain/<ID>/artifacts/`
path, is reported with a move to its area path. In a snapshot, deleting a canonical parent checks its unchanged dependent support
too, while honoring explicit artifact exclusions. A fix repairs a stale `area` from the directory; these checks
never move files.

RULE-spec-format requires nonempty string metadata, the Living Spec status of
`CAP-GOV-spec-rules#living-spec-status-values`, double-quoted summary and
rejects reserved/inapplicable role fields, including `area` on an operations document; parent-owned support, valid
or not, is outside its scope and fix, so it never receives an ID. DOMAIN, OPS and INV entrypoints are rejected; DESIGN paths receive the
liveness and snapshot deletion checks of other entrypoints. RULE-document-reference checks the three typed related_* role lists,
including canonical-target duplicates and alias rewriting. RULE-document-summary applies its English and
length checks. Retired role nodes remain checked; semantic ownership and ordinary artifact/source links are reviewed.
