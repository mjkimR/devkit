---
id: PROP-viewer-area-status-view
title: Viewer Area Status View
summary: Adds a devkit-viewer view that renders a capability area's computed status from devkit docs area --format json, for the owner's recurring area-status reading task.
status: reviewing                      # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/viewer/
priority: medium                      # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
depends_on: [SPEC-area-status-rollup-and-adr-traces]
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/viewer/
    - usecases/viewer/
    - ux/viewer/
    - packages/devkit-viewer/
    - packages/devkit-docs/src/devkit_docs/features/evidence/   # one shared serializer of the area object and the area list; no CLI behavior change
  excludes:
    - capabilities/documents/         # the rollup rules and JSON keys stay SPEC-area-status-rollup-and-adr-traces' contract
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-viewer-area-status-view] Viewer Area Status View

The owner wants a capability area's status shown in the repository viewer. The user decided during the Planning of
`SPEC-area-status-rollup-and-adr-traces` to keep the viewer out of that proposal and to carry the view here. That spec
has landed: `devkit docs area <AREA> --format json` exists on this branch.

## 1. Background & Hypothesis

### 1.1 Reconsideration trigger met

`ADR-viewer-reduction` removed several viewer views and set one follow-up condition: reconsider a removed view only
when the owner reports a recurring reading task that Files, `devkit docs` and the kept views do not serve. The area
view is a new view, not a removed one; the user decided to treat that condition as met for it, because the owner
reports reading an area's live status (its capabilities and rule status, related documents, decisions and operations
guides) as a recurring task. The kept views list documents by kind or lifecycle, not by area, and no view shows the
frontmatter `area` at all; `devkit docs area` serves agents in a terminal, not a reader in the viewer.

### 1.2 Hypothesis

A viewer view can render the object `devkit docs area <AREA> --format json` prints without computing any status itself,
so the viewer and the CLI never disagree and the viewer gains no Git read.

### 1.3 Head-pinned facts (worktree HEAD; evidence in `materials/20261209-viewer-area-status-view-evidence.md`)

- The rollup is `AreaRollupUseCase` in the `devkit_docs` `evidence` feature; the default layer reads the document
  index only (0.16 s in process, no Git). `--with-evidence` runs pytest collection (11.4 s); `--active-work` reads
  branch tips through devkit-spec. The JSON object is assembled in the CLI module, not by the model.
- A CLI process (`devkit docs area`) runs `git rev-parse --show-toplevel` at start, observed through a wrapped `git`.
- devkit-viewer imports only devkit-core, devkit-dist and devkit-advisory; the browser parses documents.
  `ADR-internal-repository-viewer` decided "the viewer needs no `devkit-docs` or `devkit-spec` code and repositories
  pinning different versions stay readable"; `CAP-VIEW-repository-viewer` §4 and `ARCH-05-1-containers` §2.6 state
  the same, and `packages/devkit-viewer/tests/integration/test_imports.py` enforces it.
- `CAP-VIEW-repository-viewer` §2: no content request starts Git; §3: GET only, nothing written.
- No areas-list command exists; 17 distinct non-empty frontmatter areas exist on this branch.

## 2. Technical Spike Questions (answered)

- **Q1 (data path)**: three options, each blocked by one current rule, so the choice goes to the user (worker
  question q1): in process through devkit-docs (blocked by `ADR-internal-repository-viewer`), a subprocess of the
  CLI (blocked by the no-Git rule, see 1.3) or a browser recomputation (blocked by no rule, but a second
  implementation of the rollup that can drift from the CLI, against the hypothesis). Drift is pinned by one shared
  serializer of the area object used by the CLI and the endpoint, plus a parity test.
- **Q2 (opt-in layers)**: none. The endpoint requests only the default layer; evidence (pytest collection) and active
  work (branch tips) stay CLI-only.
- **Q3 (screens)**: drafted as two contrasting candidates in `target-docs.md` §5; the choice is worker question q2.

## 3. Proposed Design & Impact

Settled unless marked with its pending question.

### 3.1 Server

- Two GET endpoints in the `browse` feature:
  - `/api/repos/<id>/areas?scope=` answers `{"areas": [...]}`, the distinct frontmatter areas of the scope's current
    documents, lower-cased as the rollup matches them, sorted.
  - `/api/repos/<id>/area?name=<AREA>&scope=` answers exactly the object `devkit docs area <AREA> --format json`
    prints for the same scope, computed on each request.
  - `scope` takes the values of the existing Proposals and Specs scope selector: `all` (every namespace), `global`, or
    a namespace name (that namespace plus global). The viewer passes the namespace explicitly, never through its
    process working directory.
- Errors: an unknown area is `404` with code `DOCS_AREA_UNKNOWN` and the rollup's message; an index the viewer cannot
  read is `500 VIEWER_AREA_UNAVAILABLE` with the cause; other views are unaffected.
- The endpoint requests neither evidence nor active work, and starts no Git or other process.
- Pending q1 (recommended a): the server calls `AreaRollupUseCase` in process. devkit-viewer gains a direct
  `devkit-docs` dependency, an `.devkit/architecture.toml` feature edge `browse -> devkit_docs.features.evidence` and
  the matching allowed import prefix; one PADR records the data path and supersedes in part the
  `ADR-internal-repository-viewer` clause "the viewer needs no `devkit-docs` ... code". Other views keep parsing in the
  browser.
- Shared serializer: the dict assembly now in `devkit_docs/features/evidence/cli/area.py` moves to one `to_dict` on
  `AreaRollup`; the CLI prints it unchanged and the endpoint answers it. A parity test compares the CLI JSON with the
  endpoint answer on a fixture repository.

### 3.2 Page

- Pending q2 (recommended a): a new **Areas** tab with the area list as secondary navigation and the selected area's
  rollup as the primary region.
- The view renders the summary, capability rows, other documents, related decisions with their trace counts,
  operations guides and notices. It computes no count. Rows show the full ID, kind or status and counts; the area
  JSON carries no titles, and the view adds none.
- Fields of opt-in layers (`linked`, `unlinked`, `active_work`) are `null` in the default layer; the view shows no
  column for them and ignores keys it does not know.
- Selecting a row opens the document by its path in Files; Back returns to the area.
- Each area selection and Refresh request the rollup again; no area cache.

### 3.3 Future rollup fields

`PROP-volatile-remarks-store` (`--with-remarks`, a Git drift check) and `PROP-area-blockers-overlay` (`--blockers`,
source open, one option reads branch tips) add opt-in layers. The view requests no opt-in layer, so their fields never
reach it, and an unknown key is ignored. Showing a later layer is its own change, checked against the no-Git rule;
an index-only layer can be added without changing that rule.

### 3.4 Impact

- Capability: `CAP-VIEW-repository-viewer` §2 endpoints, §4 tab list and parsing note, new §4.6 Area status, §6 data
  source members (drafts in `target-docs.md`).
- Use case and screen: new UC-read-area-status, new UX-area-status, one row in `docs/steering/ux-objects.md`.
- Architecture (pending q1 a): `ARCH-05-1-containers` §2.6 dependencies and `ARCH-05-2-components` diagram edge.
- Decision (pending q1 a): one PADR on the data path; the `ADR-viewer-reduction` follow-up condition is recorded as met
  by the user in it.
- Reference: `docs/development/reference/viewer.md` endpoint list; `packages/devkit-viewer/README.md`.
- Unaffected: `CAP-DOCS-document-lookup` (the CLI output and rules stay as they are; the serializer move changes no
  observable byte), domain documents (no new domain term: "area" and "area rollup" are the existing terms of the
  rollup rules), operations guides (no new procedure; `devkit viewer serve` is unchanged).

### 3.5 Planning decisions

- Opt-in layers stay out of the viewer (Q2): the no-Git rule and the 11 s evidence cost decide it.
- One shared serializer plus a parity test pins drift (from the `moonshot` design; blocked by no rule).
- The scope parameter reuses the existing scope selector values, so namespaces read the same everywhere in the page.
- No titles, generic renderer, cache or snapshot: no evidence of need (`materials/20261209-viewer-area-status-view-moonshot.md`).

### 3.6 Verification for Development

Backend unit and integration tests (endpoints, errors, parity, a test that serving the area endpoints starts no Git
or other process), frontend tests tagged with the new rule IDs, and the frontend check
`just viewer install && just viewer lint && just viewer check && just viewer test && just viewer build`, with the
committed `viewer-assets` regenerated.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept viewer-area-status-view --by user`;
  Development starts with `devkit spec proposal handoff viewer-area-status-view`.
- **On Rejection**: one base commit deletes this proposal, recording the user's decision and reason as a decision
  sentence; `devkit worktree finish plan-viewer-area-status-view --discard` deletes any Planning branch unmerged.
