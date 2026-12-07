# Option comparison and head-pinned baseline

Evidence gathered in the first Planning turn of `SPEC-opt-in-contract-evidence` at the assigned worktree HEAD
(`6862c59bb` plus the `status: reviewing` commit). Counts come from `uv run devkit docs evidence --format json -n 0`
and `rg` over the worktree; the impact inventory is historical Git `6de14b893940520a3dfece9c3917b440b549f372:docs/proposals/PROP-opt-in-contract-evidence/envelopes/scout-01.yaml`.

## Baseline at the Planning head

- `devkit docs evidence`: `rules=730 covered=593 uncovered=137 collected=8157`, statuses `implemented=593
  unverified=0 planned=0 partial=0 review=137`, over 62 `status: active` capabilities in 18 areas.
- The 593 `implemented` rules: 561 with pytest tests only, 31 with viewer (Vitest source) tests only, 1 with both;
  2,201 test links in total across both sources.
- 958 `@pytest.mark.contract` decorators in `*.py` files (965 mentions of `pytest.mark.contract`, the plugin's own
  tests and docstrings included); the draft's 966 counted a slightly different pattern.
- 137 `[review]` markers, all in `docs/capabilities/`.

## Plugin default (Q2)

| Option | Behavior | Signal kept | Cost / risk |
| --- | --- | --- | --- |
| A. Warn by default, strict on request (selected; the user chose no repository opt-in) | Validation runs when a marked item is collected; each invalid or unresolved argument is a pytest warning and its link is dropped; `--contract-strict` (or the ini `contract_strict = true`) restores today's collection error | A stale marker is visible in the warnings summary of every run and in `devkit docs evidence` | Same project load as today on runs with markers; a project that turns pytest warnings into errors (`-W error`) blocks by its own choice |
| B. No validation by default | The plugin only registers the marker and the options; validation runs only under `--contract-strict` or `--contract-index` | Only `devkit docs evidence` shows a stale marker | No project load on ordinary runs; a stale marker is silent in test runs |
| C. Keep blocking, relax only consumers | Today's collection error in this repository (opted in through configuration), warnings elsewhere | Strongest in this repository | Keeps the in-repository `build-verify` friction the proposal targets; package-directory runs read package `pyproject.toml` files the proposal does not own, so a root opt-in covers root runs only |

Evidence report with invalid markers:

| Option | Behavior | Trade-off |
| --- | --- | --- |
| E1. `--contract-index` implies strict | `devkit docs evidence` fails with `EVIDENCE_COLLECTION_FAILED` on one stale marker, as today | One stale marker hides every rule's evidence; contradicts "missing evidence is data" |
| E2. Index records invalid arguments (selected) | The index lists each invalid argument with its code; the report excludes it from every rule and returns the warning `EVIDENCE_MARKER_INVALID` per argument | The report stays available; a stale marker is named with its node, argument and code |

## Status tokens (Q1)

| Option | Tokens | Trade-off |
| --- | --- | --- |
| Rename (selected) | `planned`, `partial`, `linked`, `unlinked`; `review` retired | Honest: collection proves a link, not verification; avoids `covered`/`uncovered`; breaking for JSON consumers and `--status` callers |
| Keep `implemented`/`unverified`, drop only `review` | `planned`, `partial`, `implemented`, `unverified` | No rename, but `implemented` keeps overstating a collected link and `unverified` reads as a defect queue that opt-in evidence no longer means |
| Alias old `--status` values | New tokens plus old values accepted with a notice | Softer migration for scripts; two spellings of one fact in an agent-facing interface |

The old `--status` values become `ARGUMENT_INVALID` whose `[FIX]` names the replacement (`implemented` → `linked`,
`unverified` → `unlinked`, `review` → none, retired).

## Retired `[review]` text (Q1/Q3)

| Option | Behavior | Trade-off |
| --- | --- | --- |
| Plain rule text (selected) | `review` is no longer a marker keyword; `[review]` at the marker position reads as rule text | No parser branch or notice survives the retirement; a consumer project's leftover `[review]` changes only its rule's status to `linked`/`unlinked` |
| Retired-marker notice | Keep `review` as a lookalike keyword raising a hygiene notice | Keeps a parser keyword, a hygiene code and its tests alive only to announce a removal |

## Review obligations (Q3)

| Option | spec-sync / reconcile-reviewer | spec-review / code-reviewer | drift-reconciliation |
| --- | --- | --- | --- |
| Opt-in links (selected) | No evidence run or statement is required for a delivered rule; no finding for a rule without a counted test | No dedicated marker-assertion audit; a marker the diff adds is reviewed as any other test change | A rule without a counted test is neither a mismatch nor a coverage gap; collected tests stay supporting evidence |
| Keep the reconcile list as advice | `spec-sync` still runs `--uncovered` and lists rules, without a P2 | unchanged | unchanged |

## Probe: pytest warnings at collection

A throwaway conftest under the ignored probe path (`tmp/planning-probe/warn/`) issued
`item.warn(ContractMarkerWarning(...))` (a `pytest.PytestWarning` subclass) from `pytest_collection_modifyitems`:

- `pytest --collect-only -q`: the warning appears under "warnings summary" with the test's location; exit `0`.
- `pytest -n 2` (xdist): the run passes and the summary reports the warning once per worker (`2 warnings` for two
  workers), since each worker collects; the text is identical.
