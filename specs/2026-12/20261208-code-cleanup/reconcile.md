---
reconcile_id: REC-code-cleanup
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/development/reference/host.md
    resolution: modified
  - file: docs/development/reference/exec.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
  - file: docs/development/reference/gate.md
    resolution: modified
  - file: docs/development/reference/core.md
    resolution: modified
  - file: docs/development/reference/rules.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/capabilities/gate/CAP-GATE-commit-gates.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document names a removed flag, alias, class, parameter or moved module (searched docs/designs for each name the diff removes or renames)"
  domain: "none: the change introduces, renames or retires no domain term; it removes dead code and consolidates duplicates"
  operations: "none: no operations procedure runs config show --effective, test-affected --e2e or the removed hooks (searched docs/operations)"
---

# Reconcile: `SPEC-code-cleanup`

## Living Spec changes

- `CAP-DIST-sync-and-transactions`: the `config show` paragraph no longer names `--effective` (decision 3, DI5). No
  rule changes meaning: `config show` already printed the effective configuration by default.
- Development reference: `distribution.md` and `host.md` drop `--effective` (DI5); `exec.md` drops the `--e2e`
  compatibility alias of `just test-affected` (S6); `adaptive.md` drops the legacy `NestingDepth` sentence (S4);
  `gate.md`, `core.md` and `rules.md` state the missing-asset fix as `uv run devkit sync`, the value DI1 now renders.
- `CAP-GATE-commit-gates`: the receipt-asset row quotes the drifted-asset fix as DI1 renders it (`uv run devkit sync`,
  `uv run devkit override create <bundle>:<asset>`); `rules.md` does the same for a drifted rule. No rule changes meaning.
- `ARCH-05-1-containers`: the Dependencies lines of devkit-docs and devkit-spec and the devkit-adaptive entry add
  `devkit-dist` and `devkit-advisory` (decision 7). The container graph, which does not list every runtime edge,
  is unchanged.
- Outside `docs/`: `guides/INSTALL_GUIDE.md`, the devkit bundle's `consumption.md` instruction and the devkit-dev
  bundle's `testing.md` instruction drop the removed flag and alias; the justfile recipe text drops `[--e2e]`.

## Contract agreement with the diff

- AC-03: `devkit config show --effective` exits 2 with Click's `No such option '--effective'.`
  (`test_config_show_has_no_effective_option`); no current document names the flag (history under `docs/materials/`
  and completed specs is left as written).
- AC-04: `scripts/affected_tests.py --help` lists no `--e2e`; `--tier all` keeps selecting E2E
  (`test_all_tier_option_selects_all_tiers_without_a_compatibility_alias`); `exec.md` and the justfile agree.
- AC-05: no document names `NestingDepth` or `ADAPTIVE_NESTING_DEPTH`.
- AC-02 H1: `CAP-WT-task-worktrees` and the worktree reference describe only `finish(before_step=...)`, which is
  unchanged; no document described the removed `start` hook, so neither needed a change. H2's
  `before_registration` was not documented.
- AC-06 and AC-09: no current document names `devkit_dist.features.project.models.invocation` or the renamed private
  helpers; the old names remain only in history (`docs/materials/`, the `GhRunner` mention in the body of
  `ADR-local-and-pull-request-integration`, which stays as written).
- `CAP-DLV-adaptive-development#independent-installation` still holds after decision 7: devkit-adaptive requires
  devkit-docs and installs without devkit-spec; its evidence test now pins the extended dependency set.

## Planned direction

The targets carry no `[planned]` rule or `status: planned` frontmatter that this change delivers; none was changed.

## Entrypoints

`devkit spec entrypoints derive --spec specs/2026-12/20261208-code-cleanup` was reviewed: the only capability target,
`CAP-DIST-sync-and-transactions`, changed for wording only, so no entrypoint was written. Its existing entrypoints
still exist.

## Deferred work and source feedback

No source feedback is linked. Findings left by decision (R3, R4 and the report-only list in the spec's Non-Goals)
and R9's cross-feature copies in `compact/cli.py` and `workflow/cli/render.py` (no shared module without a new feature
edge) are recorded in the worker envelope, not as new work items.
