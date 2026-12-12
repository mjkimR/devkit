---
id: ADR-viewer-without-harness-dependency
title: The viewer wheel depends on no harness package
summary: "For the devkit-viewer wheel, we drop its devkit-agt dependency and keep devkit-core, devkit-dist, devkit-advisory and click, to install only what the viewer imports, accepting that the viewer release variant no longer brings in the harness."
status: accepted
created_at: 2026-12-09
---

# [ADR-viewer-without-harness-dependency] The viewer wheel depends on no harness package

## 1. Context & Problem Statement

`ADR-repository-viewer` gave the viewer a `devkit-agt` dependency "for `devkit_dist.adapters.cli`". That module
belongs to `devkit-dist`, which the viewer already requires directly, and no viewer source imports `devkit_agt`. The
ADR is superseded by `ADR-internal-repository-viewer`, whose distribution clauses name no harness dependency, yet
`packages/devkit-viewer/pyproject.toml` still required `devkit-agt`. Every install of the `viewer` release variant
therefore carried the harness, its commands and its bundles without using them.

## 2. Decision Drivers

- A wheel requires only the distributions its code imports.
- The `viewer` release variant installs what `devkit viewer serve` needs and nothing else.
- No existing decision is reopened: the old rationale no longer holds, and the in-force viewer decision is silent.

## 3. Considered Options

- **Drop `devkit-agt` from the viewer's dependencies** (selected): the closure shrinks to what the viewer imports;
  a consumer who also wants the harness installs it separately.
- **Keep the dependency**: no install change, but the viewer keeps an unused dependency on the harness and the
  rationale it rests on is wrong.

## 4. Decision Outcome

We decided to drop `devkit-agt` from the viewer's dependencies.

- The `devkit-viewer` wheel requires `devkit-core`, `devkit-dist`, `devkit-advisory` and `click`, each directly, and
  no harness package. → `ARCH-05-1-containers` (`devkit-viewer` entry).
- The rationale of `ADR-repository-viewer` for a `devkit-agt` dependency, reaching `devkit_dist.adapters.cli`, no
  longer holds: that module ships in `devkit-dist`.
- Dropping the dependency best satisfies the first two drivers; the in-force viewer decision needs no change, which
  satisfies the third.

## 5. Consequences

- **Positive**: the `viewer` release variant installs the viewer without the harness.
- **Negative / Risks**: a consumer that relied on the viewer to install the harness now adds `devkit-agt` itself, and a per-module development environment of the viewer
  (`just init devkit-viewer`) lacks the harness runner that `just test` wraps pytest in until the full `just init` runs.
- **Follow-ups**: none.

## 6. Confirmation

`packages/devkit-viewer/pyproject.toml` lists no `devkit-agt` requirement or source, `uv lock --check` passes and the
viewer tests pass; the dependency list of the `devkit-viewer` entry in `ARCH-05-1-containers` restates the clause.
