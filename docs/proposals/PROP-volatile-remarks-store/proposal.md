---
id: PROP-volatile-remarks-store
title: Decoupled Volatile Remarks with Drift Signals
summary: "Stores volatile remarks as id-less per-item files outside the document index with digest-based drift and other non-blocking signals, adds devkit docs remarks add/list/renew (scrub and apply deferred until a scrub over many remarks is reported), and adds the opt-in remark layer of devkit docs area."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/documents/
priority: medium                      # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
depends_on: [SPEC-area-status-rollup-and-adr-traces]
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/documents/
    - capabilities/governance/
    - architecture/ARCH-05-2-components.md
    - decisions/2026-12/20261209-area-rollup.md   # the partial-supersession pointer line only
    - steering/glossary.md
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/
    - packages/devkit-docs/README.md
    - packages/devkit-docs/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/sweep.md   # one routing line only
    - .devkit/architecture.toml
  excludes:
    - packages/devkit-viewer/         # no viewer rendering of remarks (ADR-viewer-reduction)
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-area-status-and-volatile-remarks
workflow: sdd-proposal
---

# [PROP-volatile-remarks-store] Decoupled Volatile Remarks with Drift Signals

This proposal carries Stage 3 (decoupled atomic volatile remarks) of the three-stage design proposal of 2026-12-09.
The user decided in Backlog to split Stage 3 into its own proposal; Stages 1 and 2 landed as
`SPEC-area-status-rollup-and-adr-traces`, whose `devkit docs area` command hosts the remark layer. The Living Spec
changes are drafted in `target-docs.md`, the lasting decision in `PADR-volatile-remark-store`, and the evidence in
`MAT-volatile-remarks-store-evidence` and `MAT-volatile-remarks-store-moonshot` in `materials/`.

## 1. Background & Hypothesis

### 1.1 The distributed vs. centralized volatile-notes dilemma

Teams and agents routinely discover transient, situational facts that do not fit any durable SDD document:
unverified host/environment blind spots ("not tested on Windows or host X"), temporary operational caveats, diagnostic
hints and short-lived cross-cutting warnings. Both naive storage models fail under devkit's workflow invariants:

- **Pure distributed storage** leaves an un-routable SDD residual and creates high human scrub friction:
  - `ADR-dismiss-untriggered-feedback` (`docs/decisions/2026-12/20261204-dismiss-untriggered-feedback.md:43-46`)
    dismisses deferred or unreproduced `FB` items so open feedback stays strictly actionable.
  - `ADR-rule-markers` (`docs/decisions/2026-12/20261204-rule-markers.md:85-87`) restricts `[partial]` to lasting
    limitations stated inside a capability rule, not transient verification blind spots.
  - `devkit-adaptive` keeps mutable current context, run/check evidence and uncertainty in `.devkit/adaptive-dev.md`
    (`docs/capabilities/delivery/CAP-DLV-adaptive-development.md:121,242,336`; `docs/steering/glossary.md:60`), a home
    the SDD approach does not use.
  - Caveat-like facts already land in feedback, materials and `reconcile.md` text: four examples, one dismissed as
    unreproduced (`MAT-volatile-remarks-store-evidence` section 2). The evidence is observable but small.
  - Distributing caveats inside individual `CAP` or `OPS` files pollutes durable contract diffs and forces a human
    doing a periodic status scrub to open and edit many files across an area.
- **Pure centralized storage** (one committed `docs/status/<area>.md` file per area) fails under parallel SDD
  delivery:
  - `.devkit/config.toml:52` sets `[tool.spec] worktree = "required"`, and `CAP-DLV-project-policy` rule 6 (lines
    78-80) runs each `orchestrated` worker in its own worktree (the mode `PROP-host-only-delivery-model` renamed from
    `local-orchestrated`). Hot areas such as `docs/capabilities/delivery/`
    hold 28 capabilities. Parallel `dev-*` branches editing one shared area status file cause recurring merge
    conflicts and `devkit spec scope collect` (`CAP-COLL-work-scope-registry`) overlap.
  - A hand-maintained area summary duplicates durable status facts that `devkit docs area` now computes.

### 1.2 Core Hypothesis

Area status visibility and transient operational memory are separate concerns with different update frequencies and
conflict profiles. `devkit docs area` derives area status; this proposal adds the transient memory as one small id-less
file per remark outside the document index, anchored to files by content digest, listed and renewed one area at a time
and edited or resolved by authored changes of its file.

## 2. Technical Spike Questions (settled in Planning)

- **Q1 (storage, schema, index boundary)**: `<docs-root>/remarks/<area>/<remark-id>.md`, id-less, excluded from the
  index; every ID a remark names is checked by the remarks feature (Planning decisions 1, 2 and 8).
- **Q2 (write surface)**: a `devkit_docs.features.remarks` feature under `devkit docs remarks` (Planning decision 4,
  `PADR-volatile-remark-store`).
- **Q3 (razor line)**: the **Remark admission** draft for CAP-DOCS-volatile-remarks (new), a glossary term and one
  feedback-sweep routing line (Planning decision 9).
- **Q4 (scrub grammar and resolve)**: no scrub grammar now (q1, option (c)): an authored deletion resolves a remark;
  a later scrub's `resolve` deletes the file with its reason (q2, option (a); Planning decisions 5 and 6).
- **Q5 (drift cost)**: content digests, no Git, no time budget (Planning decision 3).

## 3. Proposed Design & Impact

### 3.1 Remark store

Each remark is one Markdown file at `<docs-root>/remarks/<area>/<remark-id>.md` (`docs/remarks/...` or a namespace's
`docs/packages/<name>/remarks/...`). The directory states the area; the file stem is the remark ID
`<YYYYMMDDTHHMMSSZ>-<8 hex>-<slug>`. The frontmatter declares no `id`:

```yaml
---
kind: unverified                      # caveat | unverified | diagnostic | boundary
targets:
  - CAP-DOCS-contract-evidence#validation-at-collection
anchors:
  - path: packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py
    digest: sha256:9f2c...            # bytes of the file when the remark was written or renewed
valid_while: "pytest-xdist worker warning deduplication is not implemented"   # optional
tracked_by: null                      # optional document ID
renewals: 0
created_at: 2026-12-09
---
Under pytest-xdist, each worker emits its own `ContractMarkerWarning` copy; behaviour on Windows runners has not been
verified yet.
```

Parallel worktrees add remarks as disjoint new files, so merges are additions. A remark is not a test-run result or a
per-rule verification SHA (`MS-living-spec-status-simplification` non-goals, lines 69-70): it stores file digests on an
ephemeral note outside Living Spec documents.

### 3.2 Signals

Computed from the index and the anchor files only, never blocking and never changing a remark:

| Signal | When |
| --- | --- |
| `drifted` | an anchor file's digest differs from the recorded one, or the file is missing |
| `target-settled` | a target document, or a target rule's document, is historical or superseded |
| `issue-closed` | the `tracked_by` document is historical |
| `unresolved` | a target, `tracked_by` or backticked body ID resolves to no document or rule (a handed-off `PROP-<slug>` resolves to its `SPEC-<slug>`) |
| `area-unknown` | no indexed document carries the remark directory's area (an area move left the remark behind) |
| `promotion-candidate` | the remark was renewed 3 or more times (provisional threshold) |

`list` and `area --with-remarks` show them per remark; the `docs-remarks` hygiene extension reports them as
`REMARK_SIGNAL` notices (`NOTICE`, never changing the exit code) in `devkit rules check --phase hygiene`. A remark
file that does not parse, lacks a field, declares `id` or holds conflict markers is skipped by every reader with a
`REMARK_INVALID` warning.

### 3.3 Commands

```text
devkit docs remarks add AREA --kind KIND --target ID... --slug SLUG --body TEXT [--anchor PATH]... [--tracked-by ID] [--valid-while TEXT] [--namespace NAME]
devkit docs remarks list [AREA] [--kind KIND] [--signal SIGNAL] [--namespace NAME | --all-namespaces] [--format text|json]
devkit docs remarks renew REMARK-ID... [--dry-run] [--format text|json]
devkit docs area AREA [--with-remarks]
```

- `add` writes under `--namespace`, else the one namespace holding every document that carries the area (historical
  included), else `docs/`, and refuses a slug its area already holds in any docs root (`REMARK_INPUT_INVALID`).
- `renew` resolves the named remark IDs across every docs root, refreshes their anchor digests and counts the
  re-verification; a remark is edited, moved or resolved by an authored change of its file.
- `area --with-remarks` adds `remarks=` and `drifted=` to `AREA_SUMMARY`, `[AREA_REMARK: ...]` lines after the
  `AREA_OPS` lines, and `remarks` JSON keys (`null` without the flag); without it no remark file is read.

### 3.4 Explicit Non-Goals

- **No automatic resolution**: signals never modify, move or delete a remark; only an authored deletion does.
- **No Living Spec writes**: `devkit docs remarks` writes remark files only.
- **No Git reads** in any remark command or the remark layer.
- **No viewer rendering**: `packages/devkit-viewer/` stays excluded; `ADR-viewer-reduction`
  (`docs/decisions/2026-12/20261208-viewer-reduction.md:86-87`) reopens a view only on an owner-reported recurring
  reading task.
- **No reverse dependency from `devkit-docs` on `devkit-spec`**: every signal reads generic index state.
- **No scrub or apply now** (q1, option (c)): no review sheet, no interactive editor launch and no batch operations
  until a scrub over many remarks is reported (Planning decision 5).
- **No `rules fix` of remarks**: remark files are not quick references, so no rule rewrites them or checks their IDs;
  `RULE-id-convention` still checks their prose as it checks every Markdown file under `docs/`.

### 3.5 Architecture & Package Impact

- `.devkit/architecture.toml` (`devkit_docs`, lines 92-102): new feature `remarks` depending on
  `devkit_dist.features.project` and `devkit_docs.features.documents`; `evidence` gains the edge to `remarks`, which
  supersedes in part the no-new-edge clause of `ADR-area-rollup` (`PADR-volatile-remark-store`).
- `packages/devkit-docs/pyproject.toml` (entry points 19-43): the `devkit.hygiene` entry `docs-remarks`.
- Living Spec: new CAP-DOCS-volatile-remarks (new); `CAP-DOCS-document-lookup` (area remark layer),
  `CAP-DOCS-document-model` (index exclusion), `CAP-DOCS-namespaces`, `CAP-GOV-evaluation-lifecycle`,
  `ARCH-05-2-components`, the `ADR-area-rollup` pointer line and the glossary, as `target-docs.md` drafts.

### 3.6 Planning decisions

1. **Store path and identity**: `<docs-root>/remarks/<area>/<remark-id>.md`, the directory being the only area
   statement; IDs reuse the repository's timestamp-plus-`token_hex(4)` pattern instead of a ULID dependency
   (`MAT-volatile-remarks-store-evidence` section 3.2).
2. **Index exclusion by path shape**: files under `docs/remarks/` and `docs/packages/*/remarks/` are not indexed, so a
   malformed remark never raises `DOCS_DOCUMENT_INVALID` on every command and the index reads no namespace
   configuration; remark validation has one owner, the remarks feature, which reports a file there declaring `id` as
   `REMARK_INVALID` so a consumer's de-indexed document is visible (challenger-01 #6, #13).
3. **Digest drift** (moonshot design A's content-addressed anchors, adopted): anchors record `sha256` of file content,
   CRLF normalized to LF for UTF-8 text so line-ending conversion is no drift (challenger-01 #4). No Git, no time
   budget, works in shallow clones, and drops the draft's `verified_at` SHA. An uncommitted anchor edit counts as
   drift. Anchors resolve symbolic links and must stay inside the workspace, outside `.git/` and `.devkit/transient/`,
   and not be `.env*` files; other dot-directories such as `.github/` stay anchorable (challenger-01 #12,
   challenger-02 #10).
4. **Write surface**: `devkit docs remarks` in a new `devkit_docs.features.remarks` feature. The Living Spec registry
   stays read-only, so `ADR-archive-moves-by-author` keeps its decision. The `evidence` to `remarks` edge supersedes in
   part the no-new-edge clause of `ADR-area-rollup`, which gains a pointer line (`PADR-volatile-remark-store`,
   challenger-01 #1).
5. **Scrub and apply deferred** (q1, option (c); challenger-01 #10): no review sheet, `scrub`, `apply` or JSON
   operations ship now; a remark is edited, moved or resolved by an authored change of its file. A later proposal adds
   them only once a scrub over many remarks is reported, starting from the deferred design in decision 6.
6. **Deferred design, recorded only**: a later scrub would export one review sheet per area and an `apply --file` would
   compile the edited sheet or JSON operations, refuse stale entries by file digest under one workspace lock and report
   a partial failure (moonshot divergence 9; challenger-01 #5, challenger-02 #4, #11, challenger-04 #1); its `resolve`
   deletes the remark file and prints the reason in `REMARK_RESOLVED` for the commit message, Git history keeping the
   text (q2, option (a)). Nothing of it is drafted in `target-docs.md`.
7. **No promote directive**: a lasting caveat is written into its durable home by the author, and the remark is then
   resolved by an authored deletion whose commit message cites that ID; `promotion-candidate` flags the case.
   `renewals` counts re-verifications; the threshold 3 is provisional and has no configuration key (challenger-01 #11).
8. **IDs checked by the remarks feature only**: target and `tracked_by` IDs are validated at write; backticked body
   IDs are never validated at write (challenger-02 #5); all three are reported later as the non-blocking `unresolved`
   signal; remark files do not join the
   `quick_references` of `RULE-document-reference`, so no stale remark fails CI and `rules fix` never writes a remark
   (challenger-01 #2). A handed-off `PROP-<slug>` resolves to its only `SPEC-<slug>` as `RULE-document-reference`
   maps it, and `renew` writes the `SPEC-<slug>` form in `targets` and `tracked_by` only, the body staying authored
   (challenger-01 #3, challenger-05 #1). That mapping moves from the
   private `_handed_off` of the governance use case into a public module of `devkit_docs.features.documents`, which both
   features call, so no edge is added (challenger-02 #3). `CAP-GOV-spec-rules` is no longer a target.
9. **Razor line**: the **Remark admission** draft for CAP-DOCS-volatile-remarks (new), the glossary term "Volatile
   remark", and one routing line in the spec bundle's feedback sweep.
10. **Generic signals**: `target-settled` and `issue-closed` use the index's historical and superseded states
    (`CAP-DOCS-document-model#historical-documents`, `CAP-DOCS-document-model#terminal-statuses`), so no devkit-spec
    hygiene provider is needed; `packages/devkit-spec/pyproject.toml` left the owned paths.
11. **Boundaries**: the blanket `docs/capabilities/` exclude was dropped (it contradicted the owned areas), and the
    blanket `docs/decisions/` exclude was replaced by owning the `ADR-area-rollup` file for its pointer line; the
    devkit-docs tests and README, `ARCH-05-2-components` and the sweep file were added.
12. **Interaction with accepted siblings**: `PROP-area-blockers-overlay` (accepted, code on `dev-area-blockers-overlay`)
    appends `blockers=`, `AREA_BLOCKER` lines, a section 3.8 rule and `summary.blockers` and top-level `blockers` JSON
    keys before `notices`; whichever lands second appends after the first, so the **Area remarks** draft is unnumbered
    and `remarks=`, `drifted=` and `AREA_REMARK` lines follow whatever landed before.
    `PROP-viewer-area-status-view` (accepted, no code yet) moves area JSON assembly into `AreaRollup.to_dict`; the
    remark keys are added there once it lands, and its viewer requests no opt-in layer and ignores unknown keys. Its
    endpoint could request `--with-remarks` later because the layer starts no Git (`MAT-volatile-remarks-store-evidence`
    section 4). Neither edits `ADR-area-rollup`, so its pointer line stays this proposal's only edit there.
13. **Wave order**: store, `add`, `renew`, the signals and `list` first; `area --with-remarks` and the hygiene
    extension second (two waves, size M; q1, option (c); challenger-05 #2).
14. **Docs root and area moves** (challenger-01 #6, #7; challenger-02 #6, #7; challenger-03 #2, #4): `add` writes
    under `--namespace`, else the one namespace holding every document that carries the area, historical included,
    else `docs/`; commands taking an `AREA` read the remarks of all selected namespaces, and commands naming remark IDs
    and the hygiene extension read every docs root; slugs are unique per area across docs roots. A remark whose
    directory area no indexed document carries reports `area-unknown` with a `[FIX]` naming the move of its file into
    the new area's directory; `DOCS_AREA_UNKNOWN` applies only to `add`, and `list` and `renew` keep working on such
    remarks.
15. **Invalid remark files** (challenger-01 #8): every reader skips an invalid remark with a `REMARK_INVALID` warning
    and the exit code of any other warning; `renew` naming it is refused with `REMARK_INPUT_INVALID`.
16. **Signal level** (challenger-01 #9): `REMARK_SIGNAL` is a `NOTICE`, like `DOCS_ADR_TRACE_PLANNED_STALE`.
17. **Supersession of the no-edge clause** (challenger-02 #1, #2): the PADR answers `ADR-area-rollup`'s no-new-edge
    driver (one owner of the remark format), and `target-docs.md` gives the `ADR-area-rollup` pointer line as the PADR's
    statement verbatim.
18. **Renamed exclusions rule** (challenger-02 #9): **Index exclusions** replaces **Exclusions**; the two contract
    markers citing `CAP-DOCS-document-model#exclusions` in the devkit-docs index tests move to the new ID.
19. **q1 and q2 folded** (challenger-02 #8, challenger-03 #1): the user chose q1 option (c), so `target-docs.md` keeps
    the option (c) drafts as the capability and no longer lists the option (a) changes; the user's q2 choice (option
    (a), deletion) is recorded in decision 6 for the later scrub and changes no draft now.
20. **Required slug** (challenger-03 #3): `add` requires `--slug`; a slug already held by a remark of the area is
    `REMARK_INPUT_INVALID`.

### 3.7 Settled questions

- **q1, human scrub path**: option (c), by the user: ship `add`, `list`, `renew` and the signals; remarks are edited or
  resolved by authored edits and deletions of their files; scrub and apply wait until a scrub over many remarks is
  reported (Planning decisions 5 and 13).
- **q2, resolve semantics**: option (a), by the user, for the later scrub: deletion with the reason in
  `REMARK_RESOLVED`, Git history keeping the text (Planning decision 6); moot for this proposal.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept-plan volatile-remarks-store --by user --mode accept_only`
  (or `--mode accept_and_handoff --effort high`, matching `dev_effort`),
  handed off to a spec bundle on `dev-volatile-remarks-store`. The proposal is deleted on handoff and its PADR becomes
  an accepted ADR in `docs/decisions/`.
- **On Rejection**: no worker runs and `status: rejected` is never written on the base. One base commit deletes this
  proposal while keeping any lasting rejection ADR, research materials and prerequisite dispositions, recording the
  user's decision and reason as a decision sentence in the commit message; any `plan-volatile-remarks-store` branch is
  discarded unmerged via `devkit worktree finish plan-volatile-remarks-store --discard`.
