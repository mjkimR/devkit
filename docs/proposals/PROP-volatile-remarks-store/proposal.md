---
id: PROP-volatile-remarks-store
title: Decoupled Volatile Remarks with Drift Signals and Scrub/Apply Editing
summary: "Stores volatile remarks as id-less per-item files outside the document index with digest-based drift and other non-blocking signals, adds devkit docs remarks add/list/scrub/apply, and adds the opt-in remark layer of devkit docs area."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/documents/
priority: medium                      # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
depends_on: [SPEC-area-status-rollup-and-adr-traces]
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/documents/
    - capabilities/governance/
    - architecture/ARCH-05-2-components.md
    - steering/glossary.md
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/
    - packages/devkit-docs/README.md
    - packages/devkit-docs/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/sweep.md   # one routing line only
    - .devkit/architecture.toml
  excludes:
    - packages/devkit-viewer/         # no viewer rendering of remarks (ADR-viewer-reduction)
    - docs/decisions/                 # no edits to existing ADRs; the PADR becomes a new ADR at handoff
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-area-status-and-volatile-remarks
workflow: sdd-proposal
---

# [PROP-volatile-remarks-store] Decoupled Volatile Remarks with Drift Signals and Scrub/Apply Editing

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
    78-80) runs each `local-orchestrated` worker in its own worktree. Hot areas such as `docs/capabilities/delivery/`
    hold 28 capabilities. Parallel `dev-*` branches editing one shared area status file cause recurring merge
    conflicts and `devkit spec scope collect` (`CAP-COLL-work-scope-registry`) overlap.
  - A hand-maintained area summary duplicates durable status facts that `devkit docs area` now computes.

### 1.2 Core Hypothesis

Area status visibility and transient operational memory are separate concerns with different update frequencies and
conflict profiles. `devkit docs area` derives area status; this proposal adds the transient memory as one small id-less
file per remark outside the document index, anchored to files by content digest, reviewable one area at a time through
an exported sheet and updatable by agents through structured operations.

## 2. Technical Spike Questions (settled in Planning)

- **Q1 (storage, schema, index boundary)**: `<docs-root>/remarks/<area>/<remark-id>.md`, id-less, excluded from the
  index; body IDs checked as quick references (Planning decisions 1, 2 and 8).
- **Q2 (write surface)**: a `devkit_docs.features.remarks` feature under `devkit docs remarks` (Planning decision 4,
  `PADR-volatile-remark-store`).
- **Q3 (razor line)**: the **Remark admission** draft for CAP-DOCS-volatile-remarks (new), a glossary term and one
  feedback-sweep routing line (Planning decision 9).
- **Q4 (scrub grammar and resolve)**: an exported review sheet applied by `apply` (open question q1); `resolve`
  semantics (open question q2).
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
| `unresolved` | a target or `tracked_by` ID no longer resolves |
| `promotion-candidate` | `renewals` is 3 or more |

`list`, `scrub` and `area --with-remarks` show them per remark; the `docs-remarks` hygiene extension reports them as
`REMARK_SIGNAL` notices in `devkit rules check --phase hygiene`.

### 3.3 Commands

```text
devkit docs remarks add AREA --kind KIND --target ID... [--anchor PATH]... [--tracked-by ID] [--valid-while TEXT] --body TEXT [--slug SLUG]
devkit docs remarks list [AREA] [--kind KIND] [--signal SIGNAL] [--namespace NAME | --all-namespaces] [--format text|json]
devkit docs remarks scrub AREA [--signal SIGNAL] [--output PATH]
devkit docs remarks apply --file PATH [--dry-run] [--format text|json]
devkit docs area AREA [--with-remarks]
```

- `scrub` writes one review sheet for the area (default `.devkit/transient/docs/remarks/<area>.md`) with each remark's
  fields, signals, file digest, an action line (`keep`, `renew`, `resolve: <reason>`, `update`) and its body. The
  human edits it in any editor and runs `apply --file <sheet>`.
- `apply` takes the sheet or a JSON list of operations (`add`, `update`, `renew`, `resolve`), validates everything
  before writing, refuses a stale sheet entry with `REMARK_SHEET_STALE`, and prints one sentinel per remark.
- `area --with-remarks` adds `remarks=` and `drifted=` to `AREA_SUMMARY`, `[AREA_REMARK: ...]` lines after the
  `AREA_OPS` lines, and `remarks` JSON keys (`null` without the flag); without it no remark file is read.

### 3.4 Explicit Non-Goals

- **No automatic resolution**: signals never modify, move or delete a remark; only an explicit `resolve` does.
- **No Living Spec writes**: `devkit docs remarks` writes remark files only.
- **No Git reads** in any remark command or the remark layer.
- **No viewer rendering**: `packages/devkit-viewer/` stays excluded; `ADR-viewer-reduction`
  (`docs/decisions/2026-12/20261208-viewer-reduction.md:86-87`) reopens a view only on an owner-reported recurring
  reading task.
- **No reverse dependency from `devkit-docs` on `devkit-spec`**: every signal reads generic index state.
- **No interactive editor launch** (pending q1).

### 3.5 Architecture & Package Impact

- `.devkit/architecture.toml` (`devkit_docs`, lines 92-102): new feature `remarks` depending on
  `devkit_dist.features.project` and `devkit_docs.features.documents`; `evidence` gains the edge to `remarks`.
- `packages/devkit-docs/pyproject.toml` (entry points 19-43): the `devkit.hygiene` entry `docs-remarks`.
- Living Spec: new CAP-DOCS-volatile-remarks (new); `CAP-DOCS-document-lookup` (area remark layer),
  `CAP-DOCS-document-model` (index exclusion), `CAP-DOCS-namespaces`, `CAP-GOV-spec-rules` (quick-reference default),
  `CAP-GOV-evaluation-lifecycle`, `ARCH-05-2-components` and the glossary, as `target-docs.md` drafts.

### 3.6 Planning decisions

1. **Store path and identity**: `<docs-root>/remarks/<area>/<remark-id>.md`, the directory being the only area
   statement; IDs reuse the repository's timestamp-plus-`token_hex(4)` pattern instead of a ULID dependency
   (`MAT-volatile-remarks-store-evidence` section 3.2).
2. **Index exclusion**: files under a docs root's `remarks/` are not indexed, so a malformed remark never raises
   `DOCS_DOCUMENT_INVALID` on every command; remark validation has one owner, the remarks feature.
3. **Digest drift** (moonshot design A's content-addressed anchors, adopted): anchors record `sha256` of file bytes.
   No Git, no time budget, works in shallow clones, and drops the draft's `verified_at` SHA. An uncommitted anchor
   edit counts as drift.
4. **Write surface**: `devkit docs remarks` in a new `devkit_docs.features.remarks` feature. The Living Spec registry
   stays read-only, so `ADR-archive-moves-by-author` keeps its decision and no supersession is declared
   (`PADR-volatile-remark-store`).
5. **One input compiler**: the draft's `batch` command became `apply --file`, which reads the review sheet or JSON
   operations; `--file PATH` follows the `devkit workflow envelope commit --file` precedent.
6. **Stale-sheet refusal** (moonshot, adopted): each sheet entry records the remark file's digest; `apply` refuses the
   whole input when any entry is stale.
7. **No promote directive**: a lasting caveat is written into its durable home by the author, and the remark is then
   resolved with a reason citing that ID; `promotion-candidate` flags the case. Promotion threshold fixed at 3, no
   configuration key.
8. **Body IDs as quick references**: `docs/remarks/**/*.md` and `docs/packages/*/remarks/**/*.md` join the
   `quick_references` default of `RULE-document-reference`, giving backtick-ID validation and alias autofix; frontmatter
   IDs are validated by `add` and `apply` and reported later as `unresolved`.
9. **Razor line**: the **Remark admission** draft for CAP-DOCS-volatile-remarks (new), the glossary term "Volatile
   remark", and one routing line in the spec bundle's feedback sweep.
10. **Generic signals**: `target-settled` and `issue-closed` use the index's historical and superseded states
    (`CAP-DOCS-document-model#historical-documents`, `CAP-DOCS-document-model#terminal-statuses`), so no devkit-spec
    hygiene provider is needed; `packages/devkit-spec/pyproject.toml` left the owned paths.
11. **Boundaries**: the blanket `docs/capabilities/` exclude was dropped (it contradicted the owned areas); the
    devkit-docs tests and README, `ARCH-05-2-components` and the sweep file were added.
12. **Interaction with concurrent Planning**: `PROP-area-blockers-overlay` also appends a summary key, lines and a JSON
    key to `devkit docs area`; whichever lands second appends after the first. `PROP-viewer-area-status-view` can
    request `--with-remarks` later because the layer starts no Git (`MAT-volatile-remarks-store-evidence` section 4).
13. **Wave order**: store, `add` and `list` first; signals, `area --with-remarks` and the hygiene extension second;
    `scrub` and `apply` third.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept volatile-remarks-store --by user`,
  handed off to a spec bundle on `dev-volatile-remarks-store`. The proposal is deleted on handoff and its PADR becomes
  an accepted ADR in `docs/decisions/`.
- **On Rejection**: no worker runs and `status: rejected` is never written on the base. One base commit deletes this
  proposal while keeping any lasting rejection ADR, research materials and prerequisite dispositions, recording the
  user's decision and reason as a decision sentence in the commit message; any `plan-volatile-remarks-store` branch is
  discarded unmerged via `devkit worktree finish plan-volatile-remarks-store --discard`.
