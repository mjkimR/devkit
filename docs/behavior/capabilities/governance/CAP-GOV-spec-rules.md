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

The `docs` bundle checks the Living Spec and `development` checks feature spec lifecycles.
`devkit sync` deploys both sets of deterministic checks through each bundle's `core` preset.
Devkit runs them alongside its own rules (§4.1), including
`check --staged` and `check --ci --base <ref>`. Use `devkit rules explain <RULE-id>` for the
deployed guide, examples and remediation.

Scope: all
Applies: global/intent/deterministic-checks

Scope: all
Applies: global/intent/milestone-independence

## 2. Scope & Boundary

- **In-Scope** responsibilities include the catalog, shared behavior, checks, fixes and packaging.
- **Out-of-Scope** (Non-Goals)
  - Devkit owns phases, severities, `[rules]`, `explain`, `phases`, output sentinels and exit codes
    ([devkit rules reference](https://github.com/mjkimR/devkit/blob/main/docs/reference/development/reference/rules.md)).
  - `CAP-DOCS-document-model` owns document semantics.
  - `CAP-TRACE-code-entrypoints` owns path requirements and derivation. §3.11 summarizes `RULE-code-entrypoints`.
  - Tests and review judge task fulfillment and summary accuracy. Rules check structure and links.
  - No fix moves or renames files.

## 3. Business Rules & Policies

### 3.1 Catalog

All `core` rules here run in `linter` at `error` except three nonblocking `warning` rules
(`RULE-spec-progress`, `RULE-proposal-boundaries` and `RULE-ux-coverage`).

| Rule | Checks | Fix |
| --- | --- | --- |
| `RULE-document-reference` | Milestone isolation and membership, typed relations, unique IDs and aliases, proposal/spec slug conflicts, canonical code spans, no relative links to ID-bearing documents, rule and entry citations resolving within their parent, steering files, glossary Owners and quick references. | Convert brackets, resolve handoffs and aliases. |
| `RULE-knowledge-reference-change` | Selected knowledge or material loss breaking current citations. | none |
| `RULE-capability-rule-ids` | Valid, unique explicit or derived rule IDs per capability or invariant document. | none |
| `RULE-invariant-model` | Manifest and current run record covering rules, model files and checker pin. | none |
| `RULE-decision-supersession` | Whole and partial ADR replacement, reciprocal pointers and statements. PADR statements only. | none |
| `RULE-id-convention` | Knowledge paths and keys, partitions, path-derived IDs and duplicates, area, archive placement, first H1, dated or numbered references. | Align `id`, `reconcile_id`, `area` and H1 token. |
| `RULE-spec-format` | Knowledge headers and evidence, Living Spec, proposal and milestone metadata, proposal effort and proposal/spec namespace. | Fill missing blocks or fields, normalize legacy Living Spec statuses. |
| `RULE-traceability-link` | Reciprocal use case and capability links unless retired. | Append reverse ID. |
| `RULE-task-coverage` | Mutual coverage of acceptance criteria and task references. | none |
| `RULE-spec-lifecycle` | Spec status, checklist and reconciliation agreement. | Set stale spec to `completed`. |
| `RULE-spec-progress` | Checked task in `draft` or `planned` spec. | Set `status: in-progress`. |
| `RULE-reconcile-contract` | Record shape, diff evidence and formal role coverage. | Normalize safe, distinct `targets[].file` paths. |
| `RULE-code-entrypoints` | Valid workspace paths, existence unless `planned`. | none |
| `RULE-proposal-boundaries` | Existing proposal `target_area` and `boundaries.owns` paths. | none |
| `RULE-document-summary` | Short English `summary` on searchable documents. | none |
| `RULE-steering-documents` | Flat, ID-free background files, titles, English summaries, size and count caps, package registers and legacy glossaries. | none |
| `RULE-ux-links` | UX elements, Interactions, step agreement, exits and reachability with status exceptions. | none |
| `RULE-ux-coverage` | Step citations and interaction steps, reasoned `off screen: <reason>` and `global: <reason>` exceptions, status limits. | none |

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

Three ID-free inputs add no indexed documents or graph edges. Apply prose masking, snapshot caching,
targeting and `[rules] exclude` to checks and fixes. Report missing or ambiguous IDs at source without
rewriting them. `devkit rules fix` replaces only uniquely resolved aliases with canonical IDs. A second
pass changes nothing.

- **Glossary Owners** in `docs/reference/background/glossary.md` and registered
  `docs/packages/<name>/reference/background/glossary.md` use five-column tables headed
  `Term | Definition | Owner | Avoid | Code identifiers` with a Markdown separator row.
  Each backticked or bracketed full ID in Owner MUST resolve to exactly one indexed document.
  Report aliases as fixable. Preserve delimiters, whitespace and layout.
  Owners are optional. Allow empty cells, non-reference text and surplus or omitted trailing cells.
  The header fixes the column. Exclude other columns, surrounding prose, legacy tables and other files.
- **Steering files** include Markdown directly in `docs/reference/background/` and registered
  `docs/packages/<name>/reference/background/` including glossaries, excluding `README.md`
  (`CAP-DOCS-namespaces` §3.4). Every visible backticked full ID MUST resolve to exactly one indexed document.
  Report aliases as fixable with `` <alias> is an alias of <ID>; name `<ID>` ``.
  Skip IDs already examined as Owners on that file and line.
- **Quick references** match `quick_references` per file, honoring path overrides. Use workspace patterns
  with the `[rules] exclude` grammar (`**`). Defaults are `docs/reference/development/**/*.md`,
  `guides/**/*.md`, `packages/*/README.md` and `tools/*/README.md`, plus the six optional `LOCAL.md` paths in
  `CAP-DOCS-docs-bundle`. Disable with `[]`. Invalid patterns
  give `RULES_SETTINGS_INVALID`. Leave `inputs` unset so targeting these Markdown files evaluates them.
  Indexed documents and steering files keep only their own checks. Otherwise every visible backticked
  full ID MUST resolve to exactly one indexed document. Use indexed-document messages, including fixable
  `` <alias> is an alias of <ID>; reference `<ID>` `` for another document's alias.
  A fix rewrites only that code span.
  Skip plain-text IDs and feedback `target` fields except for milestone isolation.

- MUST report: a relation field of the wrong shape, a value that is not a full ID, or an ID of the wrong kind
  (`usecases`, `related_usecases` take `UC`; `capabilities`, `related_capabilities` take `CAP`; `invariants` takes `INV`; `spec` takes `SPEC`;
  `plan` takes `PLAN`; milestone `proposals` takes exact PROP anchors and milestone `depends_on` takes `MS`; unit `depends_on` takes exact PROP/SPEC anchors).
- MUST report missing or ambiguous IDs for manual repair. Only missing `FB-*` IDs in history are exempt.
- MUST report bracket references in prose and convert them to code spans on fix.
- IF `PROP-<slug>` fails to resolve but exactly one formal `SPEC-<slug>` exists by declaration or alias
  (e.g. after a handoff on another branch), THEN the rule MUST report and offer a one-pass rewrite
  to the canonical spec ID. Leave milestone `proposals` and spec `proposal` provenance unchanged.
  Skip materials, completed specs and returned Adaptive history on fix. Historical prose and unit
  `depends_on` resolve silently through that unique spec or alias. Without a match report the unresolved ID.
  Pickup provenance resolves no old ID (`INV-request-ownership#origin-is-history`).
  Adaptive transfers must repair or settle each live reference.
- Resolve aliases canonically (`CAP-DOCS-document-model` §3.5). Type relation prefixes as written.
  In current documents, including ADRs and PADRs (`ADR-decision-ledger`), the rule MUST report
  references to other documents' aliases. Fix them in frontmatter and prose by substituting canonical IDs.
  A document may mention its own alias.
  Historical aliases resolve silently without fixes. Report colliding aliases as ambiguous and leave them intact.
- MUST report a relative Markdown link to a document that has an ID. External URLs, images, code files, documents
  without IDs and links with a fragment or query keep Markdown links.
- MUST report duplicate declarations on each document and `PROP-<slug>` beside `SPEC-<slug>` (including
  aliases). Handoff deletes the proposal, so a pair indicates incomplete handoff or slug reuse.
- On every targeted document, including materials and completed specs, identity checks MUST report
  malformed `aliases` items and collisions with other documents' IDs or aliases on all documents
  involved. `depends_on` cycle checks follow aliases.
- Checks and fixes ignore IDs in marker brackets like `[planned: <ID>]`
  (`CAP-DOCS-document-model#marker-lookalikes`). Hygiene reports the malformed marker
  (`CAP-GOV-spec-rules#planned-rule-notices`).
- `CAP-DOCS-document-model` excludes code, comments, escapes, link labels and `~~strikethrough~~`
  from prose. Removed document mentions MAY remain struck through.
- **Rule citation fragments** (`CAP-DOCS-document-model` §3.3) in current documents, steering files
  and quick references MUST resolve within the cited capability or invariant document.
  Report an invalid slug or missing rule at the citation with the corresponding message
  `rule citation <document ID>#<fragment> has no valid slug ([a-z0-9] words joined by '-')`
  or `<document ID> declares no rule <slug>`. Check the document part normally.
  Skip fragments in history and materials even after rule renames (`ADR-capability-rule-ids`).
  Bracket fixes convert the whole citation. Alias fixes rewrite only the document part.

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

Skip `README.md` and dot-prefixed files and directories (`CAP-DOCS-document-model#index-exclusions`).
Read top-level frontmatter lines as written. The rule MUST report these errors.

- Invalid path. Suppress other findings for that file until moved.
- Missing frontmatter or path mismatch in `id`, `reconcile_id` or `area`. Fix mismatches.
- Wrong bracket or code-span ID opening the first `# ` heading (fixable). In `spec.md`, `plan.md`,
  `tasks.md` and `reconcile.md`, allow a leading `<label>: ` and in the latter three allow `SPEC-<slug>`.
  Later IDs are references and never rewritten. Outside these four files, including all feedback,
  also report an own-kind ID without an opening ID token. Manually change `# Capability [CAP-X-old] Title`
  to `# [<ID>] <title>`.
- Duplicate path-derived ID anywhere in the workspace. Slugs are unique per type across partitions
  and areas, feedback slugs within their bundle.
- Dated or numbered references (``ADR-0006``, ``UC-010``, ``CAP-HARN-007``, ``SPEC-20261006`` or slugless
  `ARCH-<NN>`) in Markdown frontmatter or prose under `docs/` (except materials and
  remark stores of `CAP-DOCS-volatile-remarks`) or `specs/`. Include Markdown link labels and targets.
  Skip code blocks, indented and inline code, HTML comments and escapes.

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

Require YAML frontmatter with non-blank string `id`, `title` and `status` even on files without indexed IDs.

- **Scope** covers Markdown under `docs/behavior/capabilities/`, `docs/behavior/usecases/`, `docs/behavior/ux/`,
  `docs/system/architecture/`, `docs/system/designs/`, `docs/system/domain/`, `docs/reference/operations/`,
  `docs/direction/invariants/`, `docs/work/proposals/` and `docs/work/roadmap/`. Include namespace Living Spec
  and roadmap directories and every docs root's archive equivalents (`CAP-GOV-spec-rules#archive-in-scope`).
  Exclude `README.md`, templates, dot-prefixed files and directories and `materials/`.
- MUST report missing or invalid required fields and missing or malformed blocks.
  Require `---` on line one and a closing `---`. Repair unclosed blocks, invalid YAML, duplicate keys
  and non-mappings by hand.
- On proposal anchors (`docs/work/proposals/PROP-<slug>/proposal.md` or `docs/work/proposals/PROP-<slug>.md`)
  the rule MUST report supplied `planning_effort` or `dev_effort` outside the strings `low`, `medium` and `high`.
  Allow legacy omissions. On current anchors and `specs/<YYYY-MM>/<bundle>/spec.md` report supplied
  `namespace` values other than `global` or a registered namespace string. Targeting `.devkit/config.toml`
  checks every such namespace. Correct effort and namespace by hand.
- **Fix** adds missing blocks and fills absent values only. For `title` use the first `# ` heading
  after stripping any leading ID token,
  else the design bundle directory name for `design.md` and file stem otherwise. Default `status` to
  `planned` for Living Spec kinds and milestones, `open` for proposal feedback and `draft` otherwise.
  Add today's `created_at` only if `created_at`, `created` and `date` are all absent.
- Derive `id` from the stem for capabilities, use cases, single-file proposals and PADRs or the design
  directory for `design.md`. In proposal bundles use `PROP-<slug>` for `proposal.md`, `PROP-<slug>-target`
  for `target-docs.md` and `FB-<name>` for direct `feedback/<name>.md`. Report missing `id` elsewhere
  under `docs/work/proposals/` without a fix.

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

Use cases and capabilities link many-to-many by exact ID in `capabilities` and `usecases` respectively.
Links MAY cross packages under `docs/` and all namespace roots.

- MUST report one-sided links on the document missing the reverse link if targeted, otherwise on the source.
- **Fix** appends the source ID only for two uniquely declared IDs and a targeted destination with a
  missing field (create it) or list (preserve flow or block style). When only the source is targeted,
  run `devkit rules fix <target document>`.
- Aliases count both ways. Never append a canonical ID beside one. `RULE-document-reference` rewrites aliases
  and handles missing targets, duplicate IDs, wrong kinds and malformed fields.

1. **Retired links**: IF either document of a link has `status:
   retired`, THEN `RULE-traceability-link` MUST NOT report the link as one-sided, and its fix MUST NOT add the
   reverse link.

### 3.7 `RULE-task-coverage`

Check `specs/**/tasks.md` with its sibling `spec.md`. Skip specs without `tasks.md`.
Check completed specs only when explicitly targeted.

- Every H3 under an H2 containing `Acceptance Criteria` MUST have exactly one `[AC-NN]`
  (`AC-` and at least two digits, compared as written). Require unique IDs and at least one criterion.
- Tasks are checklist items the shared Markdown scanner gives `count_tasks` (`- [ ]`, `- [x]`, also `*`,
  `+` and nested items). Count `[AC-NN]` in task text or a direct child `- _Requirements: AC-01, AC-02_`.
  Ignore tables, prose, blockquotes, frontmatter, fenced or indented code, HTML comments and other
  `_Requirements:_` lines.
- MUST report heading and uniqueness errors, absent or uncovered criteria, undefined or malformed
  requirement IDs, missing or unreadable `spec.md` and unparsable spec frontmatter.
- Targeting either file checks both. Report on the offending file unless `[rules] exclude` matches it.
  No fix.

### 3.8 `RULE-spec-lifecycle`

The `spec.md` and `reconcile.md` statuses (trimmed, any case) and `tasks.md` checklist MUST agree
because they determine workflow stages.

- MUST report `completed` without a `resolved` reconciliation (including missing `reconcile.md`).
  Report any other spec status as stale if reconciliation is `resolved` and all tasks are checked
  (at least one, none open, per `tasks-checked`).
- Check every formal `spec.md` under `specs/` including completed specs. Targeting any of the three
  files checks the bundle. Report on `spec.md` line 1 if targeted, else on targeted `reconcile.md` or `tasks.md`.
- **Fix** sets stale targeted `spec.md` to `status: completed`. Replace only the top-level `status:` value,
  preserving comments (`# draft | planned | ...`). Only `#` after whitespace outside quotes starts a
  comment, so `status: "draft #2"` becomes `status: completed`. Add missing `status:` lines manually.

1. **Retained ownership transfer**: WHEN an Adaptive-default snapshot removes a targeted retained SDD
   anchor or binding, `RULE-spec-lifecycle` MUST report loss of ownership unless that anchor has a validated
   handoff or a matching verified SDD retirement.

### 3.9 `RULE-spec-progress`

Only this hint moves specs to `in-progress`. One severity per rule requires a separate rule
(`SPEC-open-feedback-and-progress`).

- SHOULD warn on `draft` or `planned` in `spec.md` (trimmed, any case) with any checked `tasks.md` task.
  Leave stale bundles (all tasks checked, `reconcile.md` `resolved`) to `RULE-spec-lifecycle` to avoid conflicting fixes.
- Follow `RULE-spec-lifecycle` targeting and placement with only `tasks.md` as companion.
- **Fix** replaces only the targeted `spec.md` top-level `status:` value with `in-progress`, keeping trailing comments.

### 3.10 `RULE-reconcile-contract`

`reconcile.md` records how a change was reconciled into the Living Spec (written by the `spec-sync` skill).

- MUST report missing or malformed frontmatter, missing `reconcile_id`, `status` outside `pending` and
  `resolved`, missing or non-list `targets` (use `targets: []` for none), and non-mapping targets.
  Each target requires a unique canonical workspace-relative `file` (`docs/a.md`), `resolution` of
  `modified` or `waived` and, for waivers, a `rationale` of at least 20 non-whitespace characters.
- `devkit rules fix` normalizes safe non-canonical relative `targets[].file` paths
  (e.g. `./docs/a.md`) with `normalize_relpath(file)` (`libs/devkit-core/src/devkit_core/core/paths.py`).
  Report collisions after normalization without rewriting. No other fix.
- **Diff evidence** applies only in snapshots (`--staged`, `--ci`). For `resolved` records with changed
  frontmatter, the diff MUST change or delete every `modified` target. `--ci` compares the whole branch
  with its merge base. Plain `devkit rules check` checks form only.
- **Formal-document coverage** (`ADR-formal-document-review`). Cover design, domain and operations
  through their respective nonempty `related_designs`, `related_domains` or `related_operations` lists or
  `formal_docs.<role>: "none: <reason>"`. Every run MUST report non-mapping `formal_docs`, other keys,
  values lacking the `none: ` prefix, reasons under 20 non-whitespace characters and reasons alongside IDs
  for the same role. A changed `resolved` snapshot record MUST cover all roles if no parent had it
  `resolved` (snapshot base plus each `MERGE_HEAD`, `CHERRY_PICK_HEAD` or `REVERT_HEAD` commit for `--staged`).
  Exempt `pending` records, records resolved at the base and plain runs from coverage.
- Check targeted current records and explicitly targeted completed records.

### 3.11 `RULE-code-entrypoints`

Every `entrypoints` item of a capability, use case or canonical DESIGN document (`docs/` and namespace docs roots) MUST be a string, a literal
workspace-relative path, and an existing file or directory inside the workspace. In a snapshot run it also reports
every current document that declares a path the diff deletes. Not fixable. The full contract is
`CAP-TRACE-code-entrypoints`; a `planned` document's paths need not exist
(`CAP-TRACE-code-entrypoints#planned-entrypoints`).

### 3.12 `RULE-proposal-boundaries`

Proposal boundaries pass to the spec at handoff and need real paths by `plan-accept`
(`ADR-proposal-acceptance`).

- For `draft`, `reviewing` or `accepted` anchors (`docs/work/proposals/PROP-<slug>/proposal.md` or
  `docs/work/proposals/PROP-<slug>.md`), the rule SHOULD report a `warning` at each `target_area` or `boundaries.owns`
  entry line containing `<...>` (distinct placeholder message), lacking a literal repository-relative path
  or failing to resolve. Malformed values include non-string `target_area`, non-mapping `boundaries`,
  non-list `owns` and non-string items.
  Ignore `boundaries.excludes`.
- Resolve against the repository root, then registered `namespace` docs root if applicable, then `docs/`,
  then as a capability area under namespace and global `behavior/capabilities/` in that order.
  A trailing `/` requires a directory. Snapshots use their own tree.
- For future paths name the nearest existing parent directory, never the repository root.
  Name new top-level directories in prose only. For moves alone, own the source directory.
  Development records the new path in `_Boundary:`. Missing top-level entries still warn with this remedy.
- Check targeted anchors and all anchors in whole-workspace runs regardless of history.
  No deleted-path rescan or fix.

### 3.13 `RULE-document-summary`

`summary` is the main signal of `devkit docs search` (`CAP-DOCS-document-search`).

- MUST report: a capability, invariant, use case, UX, architecture, design, domain or operations document, a decision, a milestone, knowledge, `proposal.md` or formal `spec.md` without `summary`
  (a file still carrying the skeleton marker `<!-- devkit:skeleton -->` is exempt until written); a `summary` that is
  not a non-empty string; a letter outside the Latin script in any `summary` (digits, punctuation and symbols are
  allowed); a `summary` longer than `max_length` characters.
- Setting: `max_length` (default `300`, a positive integer). Materials are exempt. Not fixable: a summary is written,
  never generated.

### 3.14 `RULE-steering-documents`

Every agent context lists steering documents (`ADR-steering-documents`). Check size and readability separately
in `docs/reference/background/` and each registered `docs/packages/<name>/reference/background/`
(`ADR-namespace-steering-directories`, `CAP-DOCS-namespaces` §3.4). Skip `reference/background/` under unregistered `docs/packages/<name>/`.
Targeting any file in a directory triggers its checks. Name the directory in every message.

- MUST report nested files, files other than `*.md` and `glossary.yaml`, non-UTF-8 files and frontmatter
  that fails to parse or closes beyond the 4096 bytes `devkit get-context` reads. Report `id` keys,
  empty or missing `title` or `summary`, non-Latin letters in summaries and summaries exceeding
  `max_summary_length` characters. Report bodies after frontmatter over `max_body_bytes` UTF-8 bytes.
  Report each sorted Markdown file beyond `max_files` even when the added file sorts first, blocking the commit.
- The rule MUST apply root Markdown checks and count caps to optional namespace `reference/background/glossary.md`
  and `reference/background/ux-objects.md`. The rule MUST allow `glossary.yaml` at both roots outside the count
  (`ADR-namespace-steering-registers`). Search validates selected YAML contents.
- Even without steering targets, the rule MUST report targeted legacy `docs/packages/<name>/glossary.md` in registered
  namespaces with manual move/merge instructions to `reference/background/glossary.md`.
- Skip `README.md` entirely. Positive integer settings default to `max_files` `10`, `max_body_bytes` `24576` and
  `max_summary_length` `300`. No fix.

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
