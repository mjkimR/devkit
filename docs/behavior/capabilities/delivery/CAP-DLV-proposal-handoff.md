---
id: CAP-DLV-proposal-handoff
aliases:
  - CAP-DLV-proposal-lifecycle
title: Proposal handoff
summary: "Handoff carries an accepted proposal into a spec bundle with its decisions, feedback and references; prune removes the directories it empties; settle-conflicts settles its ID rewrites' merge conflicts. The composed handoff separates Git effects from pending checks; cleanup binds to pinned history."
area: delivery
status: active
created_at: 2026-11-10
usecases:
  - UC-advance-an-idea
  - UC-route-development-intent
  - UC-plan-and-hand-off-a-proposal
entrypoints:
  - packages/devkit-development/src/devkit_spec/features/delivery/cli/proposals.py
  - packages/devkit-development/src/devkit_spec/features/proposals/usecases/handoff.py
  - packages/devkit-development/src/devkit_spec/features/proposals/usecases/conflicts.py
---

# [CAP-DLV-proposal-handoff] Proposal handoff

## 1. Summary

Handoff carries an accepted proposal across layouts into Development, and prune removes the empty proposal
directories a merged handoff leaves. The composed handoff also creates the Development worktree and commits the
handoff under Host-carried authority. `settle-conflicts` settles the base-merge conflicts that only the handoff's ID
rewrites of sibling documents caused.

## 2. Scope & Boundary

- **In-Scope**: handoff writes, body and reference relocation, prune, settling ID-only conflicts of handoff
  reference rewrites during a base merge, the `handoff`, `prune` and `settle-conflicts`
  command/library/output/error interfaces, the composed handoff and its partial-effect recovery.
- **Out-of-Scope**:
  - Proposal and PADR creation and the Backlog `check`: `CAP-DLV-proposal-authoring`.
  - Acceptance, `accept-plan`, review briefings and decision boundaries: `CAP-DLV-proposal-acceptance`.
  - Planning, layout, eligibility and preservation policy: `CAP-DLV-proposal-planning`.
  - The SDD approach precondition (`SPEC_LIFECYCLE_INACTIVE`): `CAP-DLV-delivery-workflows`, Adaptive development
    applicability.
  - Workflow evaluation: `CAP-DLV-workflow-orchestration`; generic spec scaffolding: `CAP-DLV-spec-bundles`.
- **Non-Goals**: **Scope Excluded**: inferring approval, dispatching agents or granting publication authority.

## 3. Business Rules & Policies

1. **Planning policy**: Handoff operations MUST retain the approval, eligibility, preservation and retirement
   policies in `CAP-DLV-proposal-planning` §3; the interfaces below define their execution and recovery.
2. **Verification boundary**: Confirmed Git effects MUST remain distinct from pending landed-head verification,
   as specified in 4.9.
3. **ID-only conflicts**: WHEN a base merge in a task worktree stops on
   conflicts, the `settle-conflicts` subcommand of `devkit spec proposal` MUST settle each unmerged Markdown path of
   the rewrite scan set (4.3) in which one side's change against the merge base is ID-only, and MUST leave every other
   unmerged path as Git left it. A side is ID-only when it exists at the merge base, differs from it, and equals it
   once the same replacement is applied to both texts: in the reference positions the handoff's ID rewrite reads
   (4.3), each `PROP-<slug>` becomes `SPEC-<slug>` when the committed tree of either side (`HEAD` or `MERGE_HEAD`)
   declares `SPEC-<slug>` on a formal spec anchor, and `[ID]` is written `` `ID` ``. The working tree, aliases and `PADR-` IDs take no part.
   A deleted side, a stage that cannot be read as a document and a conflict other than a content or modify/delete
   conflict are never ID-only, and a side is never compared with the other side.
4. **Settled result**: For a settled path the other side of the ID-only
   side MUST win unchanged: its deletion, or its stage as committed; when both sides are ID-only the base side wins.
   Stale IDs in the result are left to `devkit rules fix`. The command MUST stage each settled path and MUST NOT
   commit, abort the merge or change a path Git did not leave unmerged.
5. **Settlement report**: The command MUST report each settled path with
   the side kept and each unsettled path with its reason, exit `0` when no unmerged path remains and `1` when any
   remains, and MUST refuse with exit `2`, changing nothing, when no merge is in progress.

6. **Adaptive transfer**: WHEN Adaptive takes a queued request, the Host MUST publish a resumable workspace with origin and evidence in the same change that retires the proposal.
7. **Return to queue**: WHEN the user returns unfinished work, the Host MUST keep the inactive attempt and link one fresh queued successor for remaining scope.
8. **Live prerequisites**: WHEN transferring or returning work, the Host MUST validate the projected graph across namespaces. Apply the user's incoming edge dispositions in the same change, removing only explicitly waived prerequisites. Stop before retirement if authority is missing.
9. **Retry identity**: WHEN retrying, the Host MUST reuse a published match on original ID, revision, project and task. Report competing or uncertain ownership and stop.
10. **Outgoing prerequisites**: WHEN moving or returning a request, the Host MUST carry namespace and outgoing prerequisites on the successor and compare resolved targets before publication.
11. **Retained attempts**: WHEN rewriting references or settling conflicts, formal handoff MUST exclude returned history independently on each snapshot except live feedback. IDs and aliases still reserve their identities.

## 4. Interfaces & Data Contracts

Direct and composed handoff accept the optional library keyword
`task_context: str | None = None`. The CLI takes the same continuation as `--task-context JSON`.
See `CAP-DLV-delivery-workflows`, Adaptive development applicability, for validation and preflight
refusals (`ARGUMENT_INVALID`, `TASK_APPROACH_UNRESOLVED`, `SPEC_LIFECYCLE_INACTIVE`, exit 2).
Omission keeps project behavior. Task selection grants no approval.

### Adaptive pickup and return

Use the shared backlog publication procedure under `CAP-DLV-backlog-and-milestones`.
Translate IDs and aliases from proposal to spec, preserve title and keep historical placement in `pickup.yaml`.
On return record `returned_to` in evidence or standalone notes and `returned_from` on the new request.
Carry priority, valid placement, choices and remaining scope. Compare open feedback IDs, inventory and destinations,
then check incoming and outgoing relative links, fragments and material contents in the candidate.
After a stale tip or lost acknowledgment read the shared ref. If the original owner remains, rebuild from
that tip using the same task. Preserve both candidates on uncertainty. See `DESIGN-proposal-handoff`.

### 4.1 Handoff Steps

For an adopted SDD draft, carry `materials/pickup.yaml` with the other materials. Preserve returned attempts during the move.

For how milestone membership, Unit prerequisites and provenance differ across proposal/spec handoff, read
`DOMAIN-delivery-relationships`. The contracts below retain handoff authority; `DESIGN-proposal-handoff` explains the
order in which the source applies them.

Before its first write, handoff MUST validate the projected live unit dependency graph: replace the source
PROP anchor with the new SPEC, carry outgoing edges and rewrite live incoming depends_on targets, written with the
proposal's ID or one of its aliases, in memory; every other document keeps its aliases in the projection.
Exclude the source PROP from the projection; a pre-existing same-slug SPEC is still a collision. Malformed lists,
missing/ambiguous/wrong-kind or auxiliary anchors and live cycles refuse with SPEC_PROPOSAL_INVALID and a repair
directive, without writes. Completed SPEC targets are terminal; retained completed history is not rewritten.
Reference relocation is not fulfillment or persistent lineage.

With `<YYYY-MM>` and `<YYYYMMDD>` today's date:

1. **Spec bundle** `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` with the skeletons of `CAP-DLV-spec-bundles`: `spec.md`
   (`SPEC-<slug>`, the proposal's `summary`, `status: planned`, `created`, the proposal's `namespace` and
   nonempty `depends_on`, `decomposed_from` and `supersedes`, and the proposal's `aliases` with `PROP-` replaced by
   `SPEC-` (`CAP-DOCS-document-model` section 3.5); milestone membership is not carried; the two origin fields are provenance and do not require the source to survive. The problem statement starts with `Handed off from proposal PROP-<slug> on <date>.` and the
   preserved materials and blueprint references, then the carried body), `plan.md` and `tasks.md`
   (`CAP-DLV-spec-bundles` §4.3; the owned boundary is `boundaries.owns`, else `target_area`). The carried planned
   boundaries omit the proposal's own path, which the handoff removes: its bundle directory, with or without a
   trailing `/`, or its single file, matched exactly so a sibling proposal sharing the prefix stays.
2. **Workflow binding** of `spec.md` to `sdd-spec-<task_kind>`. With task context or for `task_kind: bugfix` the workflow MUST resolve
   and validate, or the handoff fails before writing (`SPEC_PROPOSAL_WORKFLOW_INVALID`, the devkit code in its
   details). Without task context for `feature` (or no field), `sdd-spec-feature` is bound when the project has it; otherwise `spec.md`
   stays unbound with a `SPEC_PROPOSAL_UNBOUND` notice. An `sdd-spec-bugfix` spec gets `spec.md` only; the target
   area and boundaries go into a `### Target Area & Boundaries` section of its carried notes.
3. **Blueprint**: `target-docs.md` is copied into the spec bundle as written; `CAP-DLV-proposal-handoff#rewriting` then
   rewrites its `proposal` provenance and its links like those of any other file.
4. **PADR promotion**: each `decisions/PADR-<slug>.md` becomes `docs/decisions/records/<YYYY-MM>/<YYYYMMDD>-<slug>.md`. Every
   `PADR-<slug>` in it becomes `ADR-<slug>`, and a frontmatter `status: draft` (or `proposed`) becomes
   `status: accepted`. Promotion MUST change the status only in the frontmatter and MUST write no body status line;
   it MUST delete the block an earlier scaffold wrote: in the first list after the H1, the first visible
   `- **Status**: Draft` (or `Proposed`) line, a `- **Date**:` line directly after it and, when the list is left
   empty, a `---` that is its next non-blank line, with the blank lines around them collapsed to one. Fenced, indented
   and commented lines stay. The
   rest of the frontmatter, `summary` included, is kept, except that each item of the PADR's `aliases` has `PADR-`
   replaced by `ADR-`, so the own-prefix rule holds after the rename. Only the IDs of the PADRs this handoff promotes
   change, and never inside a file name (`PADR-<slug>.md` in a link is left to
   `CAP-DLV-proposal-handoff#rewriting`). Other files under
   `decisions/` are not promoted. A `supersedes` reaches the ADR unchanged, and the scaffold's commented
   `# supersedes:` line, left unchanged, is dropped. For each `supersedes` entry that resolves to one ADR whose
   status is not `superseded`, the handoff MUST write one body line "Superseded in part by `ADR-<new>`: <clause>"
   below that ADR's first H1 heading (after the frontmatter when it has none), as a paragraph of its own, in
   promotion order when several PADRs name the same ADR, and MUST NOT write it when a visible line of that ADR
   already names the promoted ADR by its ID or an alias; `<clause>` is the promoted ADR's partial-supersession
   statement source text for that target, copied verbatim. A missing statement MUST fail with `SPEC_PROPOSAL_INVALID`
   before the first write; its error names the PADR and target and its fix names the statement to add.
   A composed handoff preserves its created worktree and proposal on this handoff-step failure. The pointer is the
   line `RULE-decision-supersession` requires, so the handoff commit passes the gate; each line is reported as
   `[SUPERSEDED_IN_PART: <adr> path= line= by=]` (JSON `pointers`). The handoff writes no `status: superseded` or
   `superseded_by` (a whole supersession is the author's edit), and an entry that resolves to nothing, to several
   documents or to a non-ADR is left to `RULE-document-reference`
   (`SPEC-proposal-scaffold-and-handoff-pointers`).
5. **Feedback and materials**: open `feedback/*.md` files move into the new spec's feedback directory;
   settled feedback follows the generic extras route. `materials/` moves to `docs/decisions/materials/<YYYY-MM>/<YYYYMMDD>-<slug>/` when it holds a file other
   than operating-system junk (`.DS_Store`, `Thumbs.db`, `desktop.ini`) or a symbolic link. Every other bundle file the
   steps above do not carry (settled feedback, a `notes.md` beside `proposal.md`, an image, a non-PADR file under `decisions/`, a
   hidden file other than junk) moves into the same directory, except the unit's workflow records (`CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`), at its path relative to the bundle, which is created
   for them when `materials/` is not moved. Junk is never carried and is deleted with the proposal. Symbolic links
   are moved as links, never followed: a carried file whose path in `materials/` is taken, or lies below a file or
   symbolic link there or below a `materials/` that is itself a symbolic link, and a destination (the spec bundle,
   an ADR, the materials directory, a carried file) whose directory resolves outside the workspace are refused
   before writing (`SPEC_PROPOSAL_TARGET_EXISTS`).

   **Merging into an existing materials directory** (`ADR-proposal-handoff`): when the
   dated directory already exists, the handoff merges into it per leaf:

   - The directory and every existing directory on the way to a planned path MUST be a real directory by `lstat`; a
     symbolic link or a file there is a conflict.
   - A real directory present on both sides is descended into; an absent path is moved, a directory as a whole when
     it holds material (one holding only junk or nothing stays with the proposal); the destination's other files are
     left alone. Non-symlink junk of the proposal is dropped; junk of the destination is ignored.
   - A path that is a regular file on both sides by `lstat` with identical bytes is a duplicate: the destination file
     stays as it is and the proposal copy is deleted with the proposal.
   - Differing bytes (`different-content`), a file against a directory (`file-directory`), a symbolic link on either
     side, equal link text included (`symbolic-link`), and any other non-regular file (`non-regular`) are conflicts.
     The handoff refuses every conflict before its first write with `SPEC_PROPOSAL_TARGET_EXISTS` in mode
     `INTERACTION` (no guardrail, actor `USER`): the conflict is a data collision the user resolves, so the agent asks
     the user and `[FIX]` is the reconciliation for once they agree. `[TARGET]` lists the destination paths, `[DETAIL]` one `<source> -> <destination>: <kind>` line per conflict, and the fix names
     the first conflict's source path, destination path and kind and the way to reconcile that path, never removal
     of the directory. When the dated path itself is not a real directory, the fix says to rename it aside with its
     content kept, or to replace it with a real directory holding that content. A same-path pair of regular files
     that cannot be read for the comparison is `SPEC_PROPOSAL_INVALID`, both paths in `[TARGET]`.
   - Every move writes only a path that was absent in preflight. The handoff gives no concurrent-change guarantee: a
     file written at a planned path between preflight and its move may be replaced, the same window the ADR writes
     have.
6. **Rewriting** of what pointed into the proposal, then of the stale references in the carried and promoted
   documents (4.3), so the handoff commit passes `RULE-document-reference`.
7. **Removal** of the proposal, with its workflow records.
8. **Gates**: the proposal's `plan-accept` record carried to the spec
   (`CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`).

A failure in `CAP-DLV-proposal-handoff#spec-bundle`, `CAP-DLV-proposal-handoff#workflow-binding`,
`CAP-DLV-proposal-handoff#blueprint`, `CAP-DLV-proposal-handoff#padr-promotion` or
`CAP-DLV-proposal-handoff#feedback-and-materials` rolls back as `CAP-DLV-proposal-planning#roll-back-a-failed-write`
states: a directory created inside the moved `materials/` is removed when empty, every pre-existing path of a merged
materials directory stays byte-identical, and `SPEC_PROPOSAL_HANDOFF_FAILED` lists what could not be undone in its
details.

The new spec's workflow is then evaluated from its first stage, after the gates `CAP-DLV-proposal-handoff#gates` recorded. Inside a linked worktree, at either `[tool.spec] worktree` level, the CLI also
registers the new bundle in the work-scope registry, best effort (`CAP-COLL-work-scope-registry` §4.6).

### 4.2 Carrying the Proposal Body

The body of a bundle's `proposal.md` after the frontmatter and the first H1 is split into H2 sections (fenced code is
never a heading), each classified by its heading, case-insensitively:

| Heading contains | Lands in | How |
| --- | --- | --- |
| (text before the first H2, the purpose paragraph included), `background`, `hypothesis`, `problem`, `motivation`, `origin` | 1. Problem Statement & Motivation | heading kept as H3, inner headings demoted one level |
| a non-goal keyword together with `acceptance`, `validation` or `verification` | 5. Carried Proposal Contract | heading kept as H3, inner headings demoted; positive scenarios kept apart from exclusions, to be rewritten as criteria and non-goals |
| `non-goal`, `non goal`, `scope excluded`, `out of scope` | 3. Non-Goals | body only; a placeholder item when none |
| `acceptance` | 4. Acceptance Criteria & Behavioral Contracts | body only, with acceptance criterion IDs |
| anything else | 5. Carried Proposal Notes (6. when a carried contract precedes it) | heading kept as H3, inner headings demoted; not contracts |

Bodies are verbatim apart from heading levels; leading and trailing blank lines and trailing horizontal rules are
trimmed. Acceptance criteria get IDs so the spec satisfies `RULE-task-coverage`: an H3 with exactly one `[AC-NN]`
keeps it; another H3 becomes `### Scenario <n> [AC-NN]: <text>`; a body without H3 gets a
`### Scenario <n> [AC-NN]: Carried from proposal` heading before each top-level list item (or one before everything
when it has no list); an empty section gives one placeholder `### [AC-01] <scenario>` with Given/When/Then lines. A
new ID is `AC-<position>` (its scenario's place among the H3s), or the next higher number when an H3 with one tag
already uses it, so the IDs of a carried section are unique.

### 4.3 Rewriting Links and References

Determine returned history on each input tree. Leave those files unchanged except live feedback. Keep their identities in collision checks.

Before writing, handoff checks the project and each package in its rewrite scan for old files
(`CAP-DOCS-docs-bundle#conflicting-writes`). Every Markdown file under `docs/` and `specs/` is scanned, except the proposal itself, directories starting with `.`,
symbolic links, the remark stores `docs/remarks/` and `docs/packages/<name>/remarks/`, whose files change only by an
authored edit or `devkit docs remarks` (`CAP-DOCS-volatile-remarks#authored-resolution`), and the files of completed
spec bundles and valid returned Adaptive attempts, which record the proposal as it was; their `feedback/` is scanned,
since feedback stays current.

- **Relative Markdown links** (inline links and images outside code) that resolve into the proposal are pointed at
  the new locations, and each changed file is replaced atomically: `proposal.md` (or the single file) to `spec.md`, `target-docs.md` to its
  copy, each PADR to its ADR, anything under a moved `materials/` to the same path under the moved directory
  (whether or not the file exists; a link into a `materials/` that was not moved is `unmapped`), each carried file to
  its new path, and the bundle directory to the spec bundle. URLs, root-relative and fragment-only links are left
  alone; a `#fragment`, a `?query` and a trailing `/` are kept. Files written for the bundle's location (the carried `spec.md`, the
  copied blueprint, the promoted ADRs, the moved materials and carried files) have their links resolved from where
  they were written, so a link outside
  the bundle keeps its target and one that still resolves to the same file keeps its spelling. In a merged
  materials directory this holds per moved file and per subtree moved whole; a pre-existing file resolves its links
  from where it is, so only its links into the proposal change. A link to a dropped duplicate points at the kept
  destination file.
- **Residual links**. Before removal, handoff checks reference definitions (including lists, blockquotes and
  multiline labels) and Markdown links in fenced examples in the
  same files without editing them. It resolves local destinations from each file's original location and compares
  them with the intended relocated target. A destination into the proposal that still reaches its mapped target
  needs no review. Unrelated links in sibling proposals stay outside the report.
- **Document ID references** (frontmatter reference fields, `` `ID` `` and `[ID]` in prose, and the `proposal`
  provenance field) are rewritten from the IDs of the documents actually written: `PROP-<slug>` to `SPEC-<slug>`,
  each `PADR-<slug>` to its `ADR-<slug>`, and `PROP-<slug>-target` to itself (a `[ID]` becomes `` `ID` ``). A
  reference written with an alias of the proposal or a promoted PADR is rewritten exactly like one written with its
  old ID, to the new canonical ID, across the same scan set (ADRs, the ADRs promoted in this handoff and feedback
  included, completed and returned history excluded), because the translation removes the alias's only declaration. This is the
  handoff's own rename. Bare text, inline code other than a lone ID and fenced code do not change.
- **Stale references in the carried documents** (`kind=id`): after the passes above, the handoff MUST rewrite, in
  the Markdown files of the new spec bundle (moved feedback included) and the promoted ADRs, every reference
  `RULE-document-reference` fixes as an alias: a `PROP-<slug>` no document declares, to the one document
  `SPEC-<slug>` resolves to (a sibling proposal handed off after this proposal's Planning merged), and another
  document's resolving alias, to that document's ID. Reference fields and prose references change; the provenance
  fields (`proposal`, `decomposed_from`, `supersedes`), a declared ID, an ambiguous or unknown name, a document's own
  alias and a unit anchor's `depends_on` whose replacement is no valid anchor do not. Files outside the carried set, the preserved materials
  included, are left to `devkit rules fix` (`FB-handoff-leaves-stale-sibling-proposal-aliases`).
- **Code-span paths** (`kind=path`) in the bodies of the documents the handoff wrote or moved out of a bundle
  proposal (the carried `spec.md` and blueprint, the promoted ADRs, moved feedback and other carried files): an inline
  code span holding a path relative to the bundle (`` `decisions/PADR-x.md` ``,
  `` `materials/notes.md` ``) that names a relocated file becomes the new document's ID in backticks
  (`` `ADR-x` ``), or else its new repository-relative path. Directory-only spans, including `` `materials/` ``
  and paths resolving to relocated directories without a trailing slash, remain unchanged so generic prose keeps
  its meaning. Frontmatter, fenced code and spans naming nothing relocated do not change.
- **Dropped workflow record citations**: relative Markdown links in scanned documents
  and bundle-relative code spans in carried prose that name an exact dropped record become explicit historical
  Git citations. The full handoff HEAD commit and repository-relative path identify the record, only when its
  bytes at HEAD equal the file about to be deleted. A Markdown link becomes its label followed by the historical
  citation; an existing query or fragment is retained separately as a selector. Rewrites retain `kind=link` or
  `kind=path`. Without Git history, with an untracked record, or when the record differs from HEAD, the citation
  remains unchanged and is reported as `unmapped`; no handoff archives the record, and the plain handoff creates no
  commit (the composed handoff commits afterwards, 4.9).

| Unresolved reason | Meaning |
| --- | --- |
| `unmapped` | A link into the proposal with no new location (the `decisions/` directory, a path that does not exist). |
| `review` | A reference definition or fenced example points into the removed proposal without reaching its mapped destination. Review the reported line and preserve intentional examples. |
| `ambiguous` | Another document declares the same ID or alias, so it is not rewritten. |
| `unreadable`, `unwritable` | The file could not be read, parsed or written (line `0`); the link rewrites of a file that could not be written are not reported as rewritten. |

The `spec-next` skill's post-handoff check follows up the reported lines.

The rewrite also covers a sibling draft that is in its own Planning on `plan-<other>`: its `depends_on` and ID
references to the handed-off proposal are rewritten, because a skipped `depends_on` dangles once `dev-<slug>` lands
and every later handoff that projects the graph refuses. WHEN the sibling's Planning merges into the base first and
merging the base into `dev-<slug>` conflicts on files the handoff rewrote, the Host runs
`devkit spec proposal settle-conflicts` (`CAP-DLV-proposal-handoff#id-only-conflicts`,
`CAP-DLV-proposal-handoff#settled-result` and `CAP-DLV-proposal-handoff#settlement-report`, 4.10) and settles by hand
only what it reports as unsettled; the recovery's `devkit rules fix` then rewrites each citation
`RULE-document-reference` reports as
`PROP-<slug> was handed off` to `SPEC-<slug>` (`FB-handoff-rewrite-edits-sibling-draft`,
`FB-handoff-rewrite-conflicts-recur-in-milestone`).

### 4.4 Prune

A handoff deletes the proposal in the worktree it runs in; merging that branch removes the tracked files from the
base checkout but leaves their directories. `devkit spec proposal prune [<slug>]` removes `docs/work/proposals/PROP-<slug>/` (every `PROP-*` directory without a slug) when it
holds no file at any depth (a symbolic link counts as a file; devkit's `remove_empty_tree`). A directory holding any
file is kept, and one that cannot be listed fails the prune before anything is removed. devkit-development's
`devkit.post_finish` extension (`devkit_spec.features.delivery.usecases.cleanup.after_finish`) prunes the finished
slug after a successful `devkit worktree finish` (`ADR-worktrees-and-scope`).

First check ownership for the finished slug on the pinned source for guarded cleanup, or in the checkout
for ordinary post-finish cleanup. A neutral, Adaptive or conflicting anchor suppresses both proposal pruning
and scope cleanup, even when devkit-development is installed and its SDD cleanup provider is available.
Only eligible work reaches the history test.

WHEN preparing guarded integration (`SPEC-hook-driven-integration-cleanup`), the extension MUST include the exact
`CleanupTarget(kind="proposal-prune", identity="docs/work/proposals/PROP-<slug>", revision=<source_sha>)` only when a valid
finished slug's proposal path appears in the full committed history reachable from the request's pinned source or
target revision. Spec-only activity without that history has no proposal-prune target; an uncommitted directory
alone does not establish applicability. A historical proposal with the same slug remains applicable after the ownership check.

WHEN validating or executing cleanup, the extension MUST require that same proposal target tuple, including its
absence, derived from the pinned revisions. Landing, directory removal and repeated execution do not change the
approved identity. Missing, additional, duplicate or changed proposal targets retain `INTEGRATION_REQUEST_STALE`.
A history read failure propagates through the integration provider failure boundary rather than silently omitting
cleanup. Tests:
`packages/devkit-development/tests/integration/features/delivery/test_cleanup.py` and
`packages/devkit-development/tests/e2e/features/delivery/test_integration.py` (`SPEC-conditional-proposal-prune`).

Cleanup emits `SPEC_POST_FINISH_CLEANUP` notices for changes. The prune command remains for other checkouts; a failed
extension is retried after inspecting current Git state and rerunning the appropriate CLI operation.

### 4.5 Commands and Options

Both forms of `handoff`, with or without `--effort`, accept one optional `--task-context JSON`
continuation. Pruning and conflict settlement retain their existing interfaces.

Every command takes `-w/--workspace-root`, `--format text|json`, `-q`, `-v` and `--strict` (`CAP-HARN-command-mount`).

```bash
uv run devkit spec proposal handoff fast-engine                      # status: accepted (plan-accept recorded)
uv run devkit spec proposal prune [<slug>]                           # base checkout; finish's extension does it per slug
uv run devkit spec proposal settle-conflicts                         # task worktree, base merge stopped on conflicts
```

The composed `devkit spec proposal handoff <slug> --effort low|medium|high` is described in 4.9.

### 4.6 Output

```text
[HANDOFF: PROP-fast-engine spec=SPEC-fast-engine dir=specs/2026-10/20261013-fast-engine workflow=sdd-spec-feature dev_effort=medium]
[TARGET_DOCS: specs/2026-10/20261013-fast-engine/target-docs.md]
[MATERIALS: docs/decisions/materials/2026-10/20261013-fast-engine]
[PROMOTED_ADR: ADR-use-ast-parser path=docs/decisions/records/2026-10/20261013-use-ast-parser.md padr=PADR-use-ast-parser]
[SUPERSEDED_IN_PART: ADR-regex-rules path=docs/decisions/records/2026-09/20260901-regex-rules.md line=9 by=ADR-use-ast-parser]
[DROPPED_RECORD: docs/work/proposals/PROP-fast-engine/decisions/01-gate-plan-intent.yaml]
[DROPPED_RECORD: docs/work/proposals/PROP-fast-engine/decisions/02-gate-plan-accept.yaml]
[CARRIED_GATE: gate:plan-accept decision=specs/2026-10/20261013-fast-engine/decisions/01-gate-plan-accept.yaml]
[REWRITTEN: docs/behavior/usecases/core/UC-x.md:5 kind=id from=PROP-fast-engine to=SPEC-fast-engine]
[REWRITTEN: docs/behavior/usecases/core/UC-x.md:9 kind=link from=../../proposals/PROP-fast-engine/proposal.md to=../../../specs/2026-10/20261013-fast-engine/spec.md]
[UNRESOLVED_LINK: docs/behavior/usecases/core/UC-x.md:9 kind=link target=../../proposals/PROP-fast-engine/decisions/ reason=unmapped]
[SCOPE: SPEC-fast-engine namespace=3f2a... revision=1 scopes=6 unresolved=2 shared_path=/repo/.git/devkit-spec-scope token=...]
[NEXT_CMD: uv run devkit workflow next --unit specs/2026-10/20261013-fast-engine]
[PRUNED: docs/work/proposals/PROP-fast-engine]
[OK: nothing to prune]
[SETTLED: docs/work/proposals/PROP-other/proposal.md kept=base result=deleted]
[UNSETTLED: docs/behavior/capabilities/core/CAP-X-y.md reason=content]
[CONFLICTS: settled=1 unsettled=1]
```

- `handoff`: `[HANDOFF: ...]` (`workflow=-`: unbound; `dev_effort=<effort>` when the proposal declared `dev_effort`), `[TARGET_DOCS: ...]` and `[MATERIALS: ...]` when the bundle had
  them (`[MATERIALS: <dir> merged=yes]` when merged into an existing directory), one
  `[DROPPED_DUPLICATE: <path>]` per kept destination file whose identical proposal copy was dropped, one
  `[PROMOTED_ADR: ...]` per PADR, one `[SUPERSEDED_IN_PART: <adr> path=<path> line=<n> by=<promoted ADR>]` per
  "Superseded in part by" line written into an ADR (`CAP-DLV-proposal-handoff#padr-promotion`), one `[DROPPED_RECORD: <path>]` per workflow record of the proposal
  unit, one `[CARRIED_GATE: <request> decision=<path>]` per approval carried by name
  (`CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`), one
  `[REWRITTEN: <path>:<line> kind=link|id|path from= to=]` per rewrite, one
  `[UNRESOLVED_LINK: <path>:<line> kind= target= reason=]` per link or reference left as it was, `[SCOPE: ...]` when
  it registered the bundle, and `[NEXT_CMD: ...]` when `spec.md` is bound. JSON: `proposal`, `spec`, `dir`,
  `workflow`, `dev_effort` (`null` when absent), `target_docs`, `materials`, `materials_merged` (boolean),
  `dropped_duplicates` (workspace-relative destination paths), `decisions` (`id`, `path`, `padr`), `pointers` (`adr`,
  `path`, `line`, `by`; `CAP-DLV-proposal-handoff#padr-promotion`), `dropped_records` (paths),
  `carried_gates` (`request`, `decision`), `rewritten_files`, `rewritten`
  (`path`, `line`, `kind`, `from`, `to`), `unresolved` (`path`, `line`, `kind`, `target`, `reason`), `next_command`,
  `notices`, `scope` (`record`, `token`, `namespace`, `shared_path`, or `null`).
- `prune`: `[PRUNED: <dir>]` per directory removed, else `[OK: nothing to prune]`. JSON: `{"pruned": [...]}`.
- `settle-conflicts`: one `[SETTLED: <path> kept=base|task result=content|deleted]` per settled path, then one
  `[UNSETTLED: <path> reason=content|no-base|unreadable|conflict-type|not-markdown|outside-scan]` per path left
  unmerged, each in path order, then `[CONFLICTS: settled=<n> unsettled=<n>]` and, when no unmerged path remains,
  `[NEXT_CMD: uv run devkit rules fix]`. JSON: `{"settled": [{"path", "kept", "result"}], "unsettled": [{"path",
  "reason"}], "next_command", "notices"}` (`next_command` `null` while paths remain).

### 4.7 Library

```python
from devkit_spec.features.proposals import (
    PruneProposalsUseCase,
    SettleConflictsUseCase,
    handoff_proposal,
)

result = handoff_proposal(root, "fast-engine")  # HandoffResult
result.dir, result.workflow, result.dev_effort, result.decisions, result.rewritten, result.unresolved, result.notices
PruneProposalsUseCase().execute(root, "fast-engine")  # list of removed dirs
settled = SettleConflictsUseCase().execute(root)  # SettleResult: settled, unsettled, remaining, notices
```

`carry_proposal_body` and `ensure_ac_ids` implement 4.2, `RelocationPlan`, `Rewritten` and `Unresolved` 4.3.

### 4.8 Codes

`0` success; `1` a composed handoff that stopped after some effects; `2` refused or failed (nothing was handed
off). `settle-conflicts` exits `1` when unmerged paths remain (a negative result, not a warning) and `2` when it
refuses.
Warnings and `--strict` follow `ARCH-08-1-agent-output`. Every command an advisory or
`[NEXT_CMD: ...]` names is written as the agent runs it, `uv run devkit ...`.

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `SPEC_PROPOSAL_SLUG_INVALID` | `ERROR` (`INPUT_ERROR`) | `ProposalSlugError` | The slug keeps no letter or digit after normalization, or at handoff a legacy proposal's or PADR's slug has no letter in its first segment (`[FIX]`: rename it). |
| `SPEC_PROPOSAL_NOT_FOUND` | `ERROR` (`INPUT_ERROR`) | `ProposalNotFoundError` | No bundle or single-file proposal has the slug. |
| `SPEC_HANDOFF_NOT_READY` | `ERROR` (`INTERACTION`) | `HandoffNotReadyError` | The composed `proposal handoff --effort` finds no committed `proposal.md`, a proposal that is not accepted or needs decomposition, or no completed `sdd-proposal` Planning with its own `plan-accept`; `[DETAIL]` names the condition, `[TARGET]` the proposal. |
| `SPEC_HANDOFF_BASE_DIRTY` | `ERROR` (`INTERACTION`) | `HandoffBaseDirtyError` | The composed handoff: the retained base checkout has uncommitted changes, listed in `[TARGET]`. |
| `SPEC_HANDOFF_WORKTREE_CONFLICT` | `ERROR` (`INTERACTION`) | `HandoffWorktreeConflictError` | The composed handoff: a `dev-<slug>` worktree (`[TARGET]`) exists that devkit did not create for this accepted base, or holds changes or another commit; `[DETAIL]` says which. It is never reused or removed. |
| `SPEC_HANDOFF_STALE` | `ERROR` (`INTERACTION`) | `HandoffStaleError` | The composed `proposal handoff --effort` CLI found the base, accepted plan or policy changed since its check, before any effect (exit `2`); or it created the Development worktree, which no longer holds the reviewed base commit or whose files setup changed, or whose handoff commit landed but is not one clean direct child of the reviewed base: the result is `status=needs_recovery` with this error listed, the worktree is kept for inspection and the command exits `1`. For a landed but unclean commit `[FIX]` repairs `dev-<slug>` in place and never reruns. |
| `SPEC_HANDOFF_COMMIT_REFUSED` | `ERROR` (`INPUT_ERROR`) | `HandoffCommitRefusedError` | The composed handoff: `git commit` refused the handoff transaction in `dev-<slug>`; nothing landed, the writes stay staged there, `[DETAIL]` carries the commit output and `[TARGET]` every dirty path. The result is `status=needs_recovery` with `[HANDOFF_STOPPED: ...]` (or `[ACCEPTED_STOPPED: ...]`), `commit=-` and `[NEXT_ACTION: ...]`, exit `1`; `[FIX]` commits in that worktree after the cause is fixed, never a rerun. |
| `SPEC_HANDOFF_REPLY_INVALID` | `ERROR` (`INPUT_ERROR`) | `HandoffReplyError` | The composed `proposal handoff` CLI needs `--effort low`, `--effort medium` or `--effort high` (an automatic handoff the proposal's `dev_effort`); the caller corrects the effort and reruns. |
| `SPEC_PROPOSAL_INVALID` | `ERROR` (`INPUT_ERROR`) | `ProposalInvalidError` | `[TARGET]` names the file. A needed handoff pointer has no partial-supersession statement; or the proposal, its blueprint or a PADR cannot be read or its frontmatter does not parse; the composed handoff finds a `task_kind`, effort, `title` or `summary` it cannot use; or, at handoff, `namespace` is not a string naming `global` or a registered namespace, `summary` is not a string, `task_kind` is not `feature` or `bugfix`, or `planning_effort`/`dev_effort` is present and not `low`, `medium` or `high`; or a same-path pair of regular files of a materials merge cannot be read for the byte comparison. |
| `SPEC_PROPOSAL_NOT_APPROVED` | `ERROR` (`INTERACTION`) | `ProposalNotApprovedError` | `handoff`: status is not `accepted`, `plan-accept` was not given; `[FIX]` records it with `devkit spec proposal accept-plan` after Planning, or `accept --direct` for an eligible draft, after the user's acceptance. |
| `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED` | `ERROR` (`INTERACTION`) | `ProposalAcceptanceUnrecordedError` | `handoff`: a bundle bound to `sdd-proposal` says `accepted` without an effective accepted `gate:plan-accept` (`CAP-DLV-proposal-planning#approval-is-explicit-and-recorded`); nothing written. `[FIX]` names the slug's exact repair command. |
| `SPEC_PROPOSAL_NEEDS_DECOMPOSE` | `ERROR` (`INTERACTION`) | `ProposalNeedsDecomposeError` | The proposal carries `needs_decompose: true`; Backlog splits it into new drafts. |
| `SPEC_PROPOSAL_WRONG_WORKTREE` | `ERROR` (`INPUT_ERROR`) | `ProposalWrongWorktreeError` | `handoff` in a checkout, linked or base, on another branch than `dev-<slug>`, at either `[tool.spec] worktree` level (`CAP-DLV-proposal-planning#hand-off-on-the-slugs-development-branch`); `[TARGET]` is the branch to run on and `[FIX]` starts `dev-<slug>`, or continues an existing one with its committed unit directory. The composed `handoff --effort` off the retained base checkout, with the exact command in `[FIX]`. |
| `SPEC_PROPOSAL_WORKFLOW_INVALID` | `ERROR` (`MAINTENANCE`) | `ProposalWorkflowError` | With task context or for a bugfix, the Development workflow does not resolve or validate; `[DETAIL]` carries devkit's code. |
| `SPEC_PROPOSAL_TARGET_EXISTS` | `ERROR` (`BLOCKED`; `INTERACTION` for a merge conflict) | `ProposalTargetExistsError` | The spec bundle or an ADR file exists, a proposal path conflicts with the existing materials directory it would merge into (`INTERACTION`: `different-content`, `file-directory`, `symbolic-link`, `non-regular`, or the dated path is not a real directory; the fix names the first conflict's source, destination and kind), two PADRs map to one ADR, another document declares a promoted ADR's ID, the spec ID or a translated alias as its ID or an alias, two graduating IDs or translated aliases coincide, a carried bundle file clashes with a file or symbolic link of `materials/` (or `materials/` is itself a symbolic link), or the directory of the spec bundle, an ADR, the materials directory or a carried file resolves outside the workspace. |
| `SPEC_PROPOSAL_HANDOFF_FAILED` | `ERROR` (`MAINTENANCE`) | `ProposalHandoffError` | A write failed; what was written is removed, the materials and carried files moved back, the proposal kept. When the roll-back was incomplete, `[DETAIL]` lists what could not be moved back or removed (kept, never deleted). |
| `SPEC_PROPOSAL_CLEANUP_FAILED` | `WARNING` | `ProposalCleanupWarning` | The handoff completed but the proposal could not be removed, or the post-finish prune of the slug's empty proposal directories failed (`CAP-COLL-work-scope-registry`). |
| `SPEC_PROPOSAL_LINK_UNRESOLVED` | `WARNING` | `ProposalLinkUnresolvedWarning` | Links or references into the proposal were left as they were; the `[UNRESOLVED_LINK]` lines list them. |
| `SPEC_PROPOSAL_REFS_REWRITTEN` | `NOTICE` | `ProposalReferencesRewrittenNotice` | ID references now name the spec, the ADRs or the current ID of a stale reference (4.3); reread each `[REWRITTEN ... kind=id]` sentence. |
| `SPEC_PROPOSAL_UNBOUND` | `NOTICE` | `ProposalUnboundNotice` | `handoff` without context: `task_kind` is `feature` (or absent) and `sdd-spec-feature` is not available, `spec.md` is unbound. The `[FIX]` is `devkit workflow bind --unit <dir> --workflow <id>`. |
| `SPEC_MERGE_NOT_IN_PROGRESS` | `ERROR` (`INPUT_ERROR`) | `MergeNotInProgressError` | `settle-conflicts`: no merge is in progress in the worktree (`MERGE_HEAD` absent); nothing changed (exit `2`). |
| `SPEC_CONFLICTS_REMAIN` | `NOTICE` | `ConflictsRemainNotice` | `settle-conflicts`: unmerged paths remain, listed by `[UNSETTLED]`; `[ACTION]` resolves and stages them by hand, then runs `devkit rules fix` (exit `1`). |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | `[tool.docs]` is malformed and the namespace registry must be read: a proposal's `namespace` other than `global` at handoff, or a handoff in a linked worktree (`CAP-DOCS-namespaces`). |

### 4.9 Composed handoff

The composed handoff runs under the Host authorization and recovery boundaries of `CAP-DLV-proposal-acceptance`
4.5: it dispatches no worker, creates no pull request and authorizes no final Development integration.

`devkit spec proposal handoff <slug> --effort low|medium|high` validates an already accepted
proposal on the retained base, creates or validates `dev-<slug>`, runs setup and sync, then performs proposal handoff
and scope registration. An automatic handoff uses the proposal's declared `dev_effort`. The command reports the
worktree, spec bundle, selected effort, notices and completed effects. Setup or handoff failures preserve the
proposal and any created worktree for inspection; the command never rolls those effects back automatically.

WHEN the handoff and scope registration succeed, the composed handoff MUST stage the whole delta `git status` reports
in `dev-<slug>` (the worktree was clean at the reviewed base head before the handoff) and commit it once with the
subject `spec: hand off <slug> to Development` under the normal commit gate
(`ADR-proposal-handoff`). It reports `commit`, the HEAD read after `git commit` returns
(a metadata-rewriting post-commit hook changes the SHA), and checks that HEAD's single parent is the reviewed base
head and the worktree is clean; a landed commit that fails either check is `status: needs_recovery` with
`SPEC_HANDOFF_STALE`, the landed `commit` and the parents or dirty paths, no next command and a next action whose
`[FIX]` repairs `dev-<slug>` in place (commit or remove the dirty paths, make HEAD one commit on the reviewed base),
never a rerun, which refuses that worktree. Every stopped outcome after the handoff writes clears the nested
handoff's next command. IF `git commit` refuses (the gate, a missing
identity, signing), THEN nothing landed: the result is `status: needs_recovery` with `commit: null`,
`SPEC_HANDOFF_COMMIT_REFUSED`, no next command and a next action, exit `1`, and the handoff's writes stay staged and
uncommitted in `dev-<slug>`; nothing is rolled back. The Host fixes the cause there and commits; a rerun refuses the
dirty worktree (`SPEC_HANDOFF_WORKTREE_CONFLICT`). The plain `devkit spec proposal handoff <slug>` stays write-only:
it commits nothing, and its writes are committed with the post-handoff link fixes.

The command prints one outcome (`ARCH-08-1-agent-output`):
`[HANDOFF: PROP-<slug> status=handed_off spec= dir= worktree= effort= authority= commit=]` and its next command.
Exit codes, `_STOPPED` output and JSON follow the composed acceptance (`CAP-DLV-proposal-acceptance` 4.5).

This composed handoff reads the `proposal-handoff` policy
(`CAP-DLV-project-policy#decision-boundaries-and-task-intent`); the plain `devkit spec proposal handoff <slug>` in a
`dev-<slug>` checkout is the Host-run step after that decision and reads no policy itself.

### 4.10 Settling ID-only conflicts

Determine returned history on each input tree. Leave those files unchanged except live feedback. Keep their identities in collision checks.

`devkit spec proposal settle-conflicts` takes no slug and runs in the task worktree while a merge of the base into it
is stopped. The task side is `HEAD` (stage 2), the base side `MERGE_HEAD` (stage 3). It reads every path `git ls-files
-u` reports and classifies it in this order:

| Reason | Path left unmerged when |
| --- | --- |
| `unreadable` | Its name is not UTF-8 (reported with backslash escapes). |
| `not-markdown` | It does not end in `.md`. |
| `outside-scan` | It is outside the 4.3 scan set (not under `docs/` or `specs/`, under a directory starting with `.`, or in a bundle whose formal or valid Adaptive `spec.md` is completed or whose valid Adaptive status is `returned` in either committed tree, its `feedback/` aside), or a stage is not a regular file. |
| `no-base` | It has no merge-base stage (add/add). |
| `conflict-type` | Neither side has a stage, stage 1 is not a merge base's blob at the path (a rename, or a criss-cross virtual base), or a side's stage is not its commit's blob at the path. |
| `unreadable` | No side is ID-only and a stage is not UTF-8 or its frontmatter does not parse. |
| `content` | No side is ID-only. |

The declared `SPEC-` IDs of `CAP-DLV-proposal-handoff#id-only-conflicts` are the frontmatter `id`s of formal anchors at
`specs/<YYYY-MM>/<dir>/spec.md` in the committed trees of `HEAD` and `MERGE_HEAD`. A side whose file mode differs from
the merge base's is not ID-only. A kept side's stage is
checked out from its commit (index and working tree) and a kept deletion is staged with `git rm`, both with literal
pathspecs; the merge, `HEAD` and every other path stay as they were. The library is `SettleConflictsUseCase`
(`devkit_spec.features.proposals`); the classifier is `devkit_spec.features.proposals.services.conflicts`. Tests:
`packages/devkit-development/tests/unit/features/proposals/test_conflict_classifier.py` and
`packages/devkit-development/tests/integration/features/proposals/test_settle_conflicts.py`
(`SPEC-handoff-conflict-resolution`).
