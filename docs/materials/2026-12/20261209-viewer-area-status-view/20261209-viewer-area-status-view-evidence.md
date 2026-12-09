# Head-pinned evidence (worktree HEAD after 9909a08a7)

Probes ran from the worktree on the owner's machine; outputs are in the ignored probe directory
`scratch/plan-viewer/` (not committed).

## Area rollup

- `devkit docs area viewer --format json`: keys `area, summary, capabilities, documents, decisions, operations,
  notices`; rows carry IDs, status, path and counts, no titles. Opt-in fields read `null` when not requested.
- Default CLI call: 0.29 s through `uv run`, 0.85 s through `.venv/bin/devkit` from a cold cache; `--with-evidence`
  11.4 s (pytest collection at the repository root); `--active-work` 0.71 s (devkit-spec provider reads branch tips).
- A wrapped `git` on `PATH` recorded one call during the CLI run: `git -C <root> rev-parse --show-toplevel`.
- `AreaRollupUseCase().execute(root, "viewer")` in process: 0.16 s, no `git` call, identical counts.
- The JSON object is assembled in the CLI module
  (`packages/devkit-docs/src/devkit_docs/features/evidence/cli/area.py`), not by the use case or model.
- No areas-list command; 17 distinct non-empty frontmatter areas exist; `DOCS_AREA_UNKNOWN` lists them in its fix.

## Viewer

- Backend imports only devkit-core, devkit-dist and devkit-advisory (`.devkit/architecture.toml` `devkit_viewer`,
  `packages/devkit-viewer/tests/integration/test_imports.py`); five GET endpoints; the browser builds the document
  index.
- `ADR-internal-repository-viewer` Decision Outcome: "The browser parses the documents, so the viewer needs no
  `devkit-docs` or `devkit-spec` code and repositories pinning different versions stay readable."
- `CAP-VIEW-repository-viewer` §2: "No content request starts Git or selects another branch."
- Frontend: Svelte 5 and Vite, view ids in `SddViewer.svelte`, navigation rail Dashboard, Read, Proposals, Specs,
  Roadmap, Files; frontmatter `area` is not shown anywhere.

## Concurrent proposals (both `reviewing` on their `plan-*` branches)

- `SPEC-volatile-remarks-store`: `devkit docs area --with-remarks`, a Git drift check, no JSON key specified yet.
- `PROP-area-blockers-overlay`: `devkit docs area --blockers`, a `blockers` key, source still open (one option reads
  branch tips).
