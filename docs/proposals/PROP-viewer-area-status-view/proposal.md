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
    - architecture/                   # ARCH-05-1-containers section 2.6 and the ARCH-05-2-components edge
    - decisions/                      # the data-path PADR and the superseded-in-part lines
    - steering/                       # the ux-objects register row
    - development/                    # reference/viewer.md endpoint lines
    - packages/devkit-viewer/
    - scripts/releases/               # the viewer-docs release variant
    - packages/devkit-docs/src/devkit_docs/features/evidence/   # shared serializer, area list, read-only load; no CLI behavior change
    - .devkit/                        # architecture.toml dependency and feature edge
    - uv.lock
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
  index only (0.16 s in process, no Git or process). `--with-evidence` runs pytest collection (11.4 s); `--active-work`
  reads branch tips through devkit-spec. The JSON object is assembled in the CLI module, not by the model.
- A default `DocumentIndex.load` writes the parse memo `.devkit/transient/docs/document-index.json` when an entry
  changed (`CAP-DOCS-document-model` §3.4); a load given a `read` function never writes it.
- A CLI process (`devkit docs area`) runs `git rev-parse --show-toplevel` at start even with `--workspace-root`
  (`devkit_dist.adapters.cli` root resolution), observed through a wrapped `git`.
- devkit-viewer imports only devkit-core, devkit-dist and devkit-advisory; the browser parses documents.
  `ADR-internal-repository-viewer` decided "the viewer needs no `devkit-docs` or `devkit-spec` code and repositories
  pinning different versions stay readable"; `ADR-viewer-reduction` fixed the data source at five members;
  `ADR-viewer-without-harness-dependency` (accepted) keeps the viewer wheel free of `devkit-agt`, and `devkit-docs`
  requires `devkit-agt`. `CAP-VIEW-repository-viewer` §4 and `ARCH-05-1-containers` §2.6 restate these, and
  `packages/devkit-viewer/tests/integration/test_imports.py` enforces the import list.
- `CAP-VIEW-repository-viewer` §2: no content request starts Git; §3: GET only, no endpoint writes.
- No areas-list command exists; the `DOCS_AREA_UNKNOWN` fix lists the areas of the selected documents, historical
  ones included. 17 distinct non-empty frontmatter areas exist on this branch.
- The page's scope selector derives namespaces from paths in the browser; devkit-docs accepts only registered
  namespace names, so the two do not map one to one.

## 2. Technical Spike Questions (answered)

- **Q1 (data path)**: every option was blocked by a current rule or decision, so the user chose (q1, `answer-01`):
  option d, `devkit-docs` as the optional extra `devkit-viewer[docs]`, imported lazily by the area endpoints. The base
  wheel stays harness-free; without the extra the Areas tab says the area status is unavailable and how to install it.
  `PADR-viewer-area-status-data-path` records the choice, the rejected options (a required dependency, a CLI
  subprocess, a browser recomputation) and its supersessions in part of `ADR-internal-repository-viewer` and
  `ADR-viewer-reduction`. Drift between CLI and viewer is pinned by one shared serializer of the area object plus a
  parity test.
- **Q2 (opt-in layers)**: none. The endpoint requests only the default layer; evidence (pytest collection) and active
  work (branch tips) stay CLI-only.
- **Q3 (screens)**: two contrasting candidates were drafted; the user chose candidate a, a new Areas tab (q2,
  `answer-01`). `target-docs.md` §5 keeps it as UX-area-status.

## 3. Proposed Design & Impact

Settled by the first turn's review and the answers to q1 and q2.

### 3.1 Server

- Two GET endpoints in the `browse` feature, reading every namespace (as `--all-namespaces`):
  - `/api/repos/<id>/areas` answers `{"areas": [...]}`: the list the `DOCS_AREA_UNKNOWN` fix shows, from one function
    in the devkit-docs `evidence` feature that both use (historical documents included, case kept, sorted
    case-insensitively).
  - `/api/repos/<id>/area?name=<AREA>` answers exactly the object `devkit docs area <AREA> --all-namespaces --format
    json` prints, computed on each request.
- The rollup loads the index read-only for the viewer (a `read` function, so the parse memo is read and never
  written); no area request writes a file.
- Errors: a missing or empty `name` is `400 VIEWER_AREA_INVALID`; an unknown area is `404` with code
  `DOCS_AREA_UNKNOWN` and the rollup's message; any other advisory of the load, a missing YAML binding or a
  missing extra is `500 VIEWER_AREA_UNAVAILABLE` with the cause and its code in the message; other endpoints are
  unaffected.
- The endpoint requests neither evidence nor active work, and starts no Git or other process.
- The area status follows the devkit-docs installed with the viewer: a repository pinning another version may count
  differently from its own CLI, or be refused with `VIEWER_AREA_UNAVAILABLE`. The other tabs keep parsing in the
  browser.
- Dependency (q1 d): `devkit-docs` is the optional extra `docs` of `devkit-viewer`; only the area endpoints' module
  imports `devkit_docs`, inside the request, so the base wheel and the other endpoints never load it. Without the
  extra both area endpoints answer `500 VIEWER_AREA_UNAVAILABLE` naming the extra, the `viewer-docs` release variant
  and the viewer README.
- Install forms: a new `viewer-docs` release variant (`devkit-viewer` with `docs`) in `scripts/releases/install.py`
  gives a released install the complete closure; a Git install uses `devkit-viewer[docs] @ git+...`. The extra pins
  `devkit-docs` exactly, so `devkit-viewer` is re-versioned with `devkit-docs` and `devkit-agt`.
- `.devkit/architecture.toml`: `devkit_viewer` `dependencies` adds `devkit_docs`; the area use case is reached through
  the `evidence` feature's public API; the feature edge `browse -> devkit_docs.features.evidence` and the matching
  allowed import prefix. `PADR-viewer-area-status-data-path` records the decision.
- Shared serializer: the dict assembly now in `devkit_docs/features/evidence/cli/area.py` moves to one `to_dict` on
  `AreaRollup`; the CLI prints it unchanged and the endpoint answers it. Every key the CLI prints stays in `to_dict`,
  an opt-in layer's key `null` when its flag is off, so a later layer adds its key there. A parity test compares the
  CLI JSON with the endpoint answer on a fixture repository.

### 3.2 Page

- Areas tab (q2 a): a new **Areas** tab with the area list as secondary navigation and the selected area's
  rollup as the primary region. No scope selector in this change: the tab reads every namespace, because the page's
  path-derived namespaces and devkit-docs' registered namespaces do not map one to one; a selector can be added later
  without changing the endpoints' answers for `all`.
- The view renders the summary, capability rows, other documents, related decisions with their trace counts,
  operations guides and notices. It computes no count. Rows show the full ID, kind or status and counts; the area
  JSON carries no titles, and the view adds none.
- Fields of opt-in layers (`linked`, `unlinked`, `active_work`) are `null` in the default layer; the view shows no
  column for them and ignores keys it does not know at any level of the object, the summary included.
- Without the extra, the tab shows that the area status is unavailable, the cause and the install command; the other
  tabs stay usable.
- Selecting a row's full ID opens the document by its path in Files with "Back to area <name>"; Back returns to the
  Areas tab with the same area and requests it again.
- Each area selection requests the rollup again; Refresh requests the list and the selected area, and an area no
  longer listed leaves none selected with a note; no area cache.
- Sections follow a fixed order with labelled counts, empty sections read "None", and an unselected state prompts a
  selection (`ux-review-01`).

### 3.3 Future rollup fields

`PROP-volatile-remarks-store` (`--with-remarks`, a Git drift check; its summary may gain index-only keys) and
`PROP-area-blockers-overlay` (`--blockers`) extend the area object. `PROP-area-blockers-overlay` is accepted on main
and in Development (`dev-area-blockers-overlay`); its accepted Planning decided that each layer adds a JSON key that is `null` without its flag (`blockers` at the top
level and in the summary), that fields and line kinds follow landing order, and that the `blockers` value is built
wherever the area JSON is assembled, naming `AreaRollup.to_dict` once this proposal lands it. That is compatible with
this design: whichever lands second adds its key to the one assembly point, the endpoint answers it as `null` because
it requests no opt-in layer, the parity test still holds, and the view ignores the key. No sequencing is required. If
the blockers layer lands first, the serializer move carries every key `cli/area.py` prints at that time into
`to_dict`, and a test pins the CLI's key set before and after the move. Showing a later field is its own
change, checked against the no-Git and no-write rules; an index-only field can be shown without changing them.

### 3.4 Impact

- Capability: `CAP-VIEW-repository-viewer` §2 endpoints and errors, §4 tab list and parsing note, new §4.6 Area
  status, §6 data source members (drafts in `target-docs.md`).
- Use case and screen: new UC-read-area-status, new UX-area-status, one row in `docs/steering/ux-objects.md`.
- Architecture: `ARCH-05-1-containers` §2.6 dependencies and diagram edge, `ARCH-05-2-components` diagram edge,
  `ARCH-07-deployment` §1.1 release variants and Git example.
- Decisions: `PADR-viewer-area-status-data-path`, with "Superseded in part" lines on
  `ADR-internal-repository-viewer` and `ADR-viewer-reduction`; it records the `ADR-viewer-reduction` follow-up
  condition as met. `ADR-viewer-without-harness-dependency` stays whole: the base wheel requires no harness package.
- Reference and guide: `docs/development/reference/viewer.md` endpoint list; `packages/devkit-viewer/README.md`.
- Unaffected: `CAP-DOCS-document-lookup` (the CLI output and rules stay; the serializer move and the shared area list
  change no observable byte), domain documents (no new domain term), operations guides (no new procedure).

### 3.5 Planning decisions

- Opt-in layers stay out of the viewer (Q2): the no-Git rule and the 11 s evidence cost decide it.
- One shared serializer plus a parity test pins drift (from the `moonshot` design; blocked by no rule).
- No scope selector in this change; the endpoints read every namespace (challenger finding 4).
- One area-list function in the `evidence` feature serves the endpoint and the `DOCS_AREA_UNKNOWN` fix (finding 5).
- A read-only index load keeps the GET-only, no-write contract (finding 2).
- Data path: the optional extra with a lazy import (q1 d, by the user); screen: the Areas tab, candidate a (q2 a, by
  the user); candidate b is dropped.
- A `viewer-docs` release variant rather than a bare pointer: the user's constraint that the tab says how to install
  the extra needs a command that works for a released install (challenger-02 finding 1).
- The PADR adds a clause limiting server runtime dependencies to the `docs` extra and records the exact-pin
  re-versioning cost (challenger-02 findings 2 and 5).
- No titles, generic renderer, cache or snapshot: no evidence of need (`materials/20261209-viewer-area-status-view-moonshot.md`).

### 3.6 Verification for Development

Backend unit and integration tests: endpoints and every error code, the parity test, a test that an area request
starts no Git or other process and leaves `.devkit/transient/` unchanged, and two concurrent area requests answering
identical objects. The viewer tests that need `devkit_docs` use `pytest.importorskip`, so a per-module environment
without the extra skips them, and the unavailable test simulates the failed import. A test that the endpoints answer `VIEWER_AREA_UNAVAILABLE` without the extra. Frontend
tests tagged with the new rule IDs, and the frontend check
`just viewer install && just viewer lint && just viewer check && just viewer test && just viewer build`, with the
committed `viewer-assets` regenerated.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept viewer-area-status-view --by user`;
  Development starts with `devkit spec proposal handoff viewer-area-status-view`.
- **On Rejection**: one base commit deletes this proposal, recording the user's decision and reason as a decision
  sentence; `devkit worktree finish plan-viewer-area-status-view --discard` deletes any Planning branch unmerged.
