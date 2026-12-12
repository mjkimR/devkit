---
id: ADR-viewer-area-status-data-path
title: The viewer computes area status with devkit-docs as an optional extra
summary: For the viewer's area status, we compute the devkit docs area object in process with devkit-docs as an optional extra imported lazily by two read-only endpoints, to match the CLI without a harness in the base wheel, accepting counts that follow the viewer's devkit-docs version.
proposal: SPEC-viewer-area-status-view
supersedes: [ADR-internal-repository-viewer, ADR-viewer-reduction]
status: accepted
created_at: 2026-12-09
---

# [ADR-viewer-area-status-data-path] The viewer computes area status with devkit-docs as an optional extra

Superseded in part by `ADR-cli-leaf-pruning`: the clauses that the viewer answers the exact object `devkit docs area <AREA> --all-namespaces --format json` prints and that one serializer serves the CLI and the endpoint; the viewer answers the object `AreaRollupUseCase` returns with `all_namespaces` and `read_only`.

## 1. Context & Problem Statement

The owner reads a capability area's status (its capabilities and rule status, related documents, decisions and
operations guides) as a recurring task and wants it in the repository viewer. `devkit docs area <AREA>` computes that
status in the `devkit_docs` `evidence` feature; the viewer has no area view and shows no document's `area`.

Every way to bring the status into the viewer conflicts with an accepted decision or rule:

- `ADR-internal-repository-viewer` decided that the browser parses documents, so the viewer needs no `devkit-docs`
  code, and that the server adds no other new runtime dependency.
- `ADR-viewer-reduction` fixed the page's one data source at five members and recorded that a TypeScript duplicate of
  document query semantics was a recurring cost worth removing. Its follow-up allows reconsidering a view only for a
  recurring reading task that Files, `devkit docs` and the kept views do not serve; the owner decided that the area
  status is such a task.
- `ADR-viewer-without-harness-dependency` keeps the viewer wheel free of `devkit-agt`, and `devkit-docs` requires
  `devkit-agt`.
- `CAP-VIEW-repository-viewer` §2 lets no content request start Git; the `devkit docs area` process runs
  `git rev-parse` at start.

## 2. Decision Drivers

- The viewer and `devkit docs area` show the same numbers for the same working tree.
- One implementation of the rollup: a second one drifts and costs upkeep, as the removed supersession panel showed.
- The base viewer wheel and its release variant stay free of the harness.
- Content requests stay GET only, write nothing and start no Git or other process.
- Reversible locally: the change stays inside the viewer, its optional dependency and one serializer move.

## 3. Considered Options

- **Optional extra `devkit-viewer[docs]`, imported lazily** (selected): one rollup implementation and no Git; the
  base wheel stays harness-free; without the extra the Areas tab explains that the status is unavailable and how to
  install it. The numbers follow the `devkit-docs` installed with the viewer.
- **`devkit-docs` as a required dependency**: the tab always works, but the viewer wheel and its release variant carry
  the harness again, which also supersedes in part `ADR-viewer-without-harness-dependency`.
- **A subprocess of each repository's own `devkit docs area`**: each repository gets its own version's numbers and the
  viewer gains no dependency, but the CLI starts Git, which breaks the no-Git rule; about 0.85 s per area, and each
  repository needs its own installed environment.
- **A browser recomputation from the parsed documents**: no dependency and no rule change, but a second rollup
  implementation that drifts from the CLI, the recurring cost `ADR-viewer-reduction` removed.
- Keeping the current state was not viable: the owner's reading task is unserved.

## 4. Decision Outcome

We decided to compute the area status in process with `devkit-docs` as the optional extra `devkit-viewer[docs]`,
imported lazily by two read-only endpoints.

- The viewer answers an area's status with the exact object `devkit docs area <AREA> --all-namespaces --format json`
  prints, computed on each request with the `devkit-docs` installed with the viewer.
  → `CAP-VIEW-repository-viewer#area-rollup-endpoint` (MUST)
- The viewer lists areas with the same function the `DOCS_AREA_UNKNOWN` fix uses.
- The area endpoints request only the default layer, load the document index read-only and start no Git or other
  process; no area request writes a file. → `CAP-VIEW-repository-viewer` §4.6 (MUST)
- `devkit-docs` is an optional extra of `devkit-viewer`, imported only by the area endpoints; without it they answer
  `VIEWER_AREA_UNAVAILABLE` and the other tabs work unchanged. → `ARCH-05-1-containers` (`devkit-viewer` entry).
- The area status follows the viewer's `devkit-docs` version; a repository pinning another version may count
  differently from its own CLI, and the other tabs keep parsing in the browser.
- One serializer of the area object serves the CLI and the endpoint, and a parity test pins them together.
- The owner's recurring area-status reading task meets the follow-up condition of `ADR-viewer-reduction`.
- The viewer server adds no runtime dependency beyond the optional `docs` extra.
- A `viewer-docs` release variant installs the viewer with the extra; the Areas tab names it and the Git form when the
  extra is missing. → `ARCH-07-deployment` §1.1.
- The extra meets the first two drivers with one implementation and the third because the base wheel requires no
  harness package; the read-only, default-layer load meets the fourth.

Supersedes in part `ADR-internal-repository-viewer`: the viewer needs no `devkit-docs` code; no other new runtime dependency is added.

Supersedes in part `ADR-viewer-reduction`: the page's one data source has the members `info`, `tree`, `treeRecursive`, `blob` and `dashboardList` only.

## 5. Consequences

- **Positive**: the owner reads an area's status in the viewer with the CLI's numbers; the area JSON gains one
  owner, the `AreaRollup` serializer, where later rollup layers add their keys.
- **Negative / Risks**:
  - Installing the extra brings `devkit-docs` and with it `devkit-agt` into the viewer's environment; the base wheel
    does not.
  - The extra's requirement is pinned to the exact `devkit-docs` version, so `devkit-viewer` is re-versioned whenever
    `devkit-docs`, and through it `devkit-agt`, is.
  - A repository pinning another `devkit-docs` version may show counts that differ from its own CLI, or be refused
    with `VIEWER_AREA_UNAVAILABLE`.
  - The process-wide parse cache of `devkit-docs` holds up to its bound of parsed documents in a long-running viewer.
- **Follow-ups**: showing an opt-in rollup layer (evidence, active work, blockers, remarks) in the viewer is a new
  change, checked against the no-Git and no-write rules, when a reader asks for it.

## 6. Confirmation

The rules of `CAP-VIEW-repository-viewer` §4.6 with their tests: a parity test of CLI and endpoint output, a test
that an area request starts no process and leaves `.devkit/transient/` unchanged, and a test that the endpoints answer
`VIEWER_AREA_UNAVAILABLE` without the extra; `packages/devkit-viewer/tests/integration/test_imports.py` admits
`devkit_docs` only in the area endpoints' module.
