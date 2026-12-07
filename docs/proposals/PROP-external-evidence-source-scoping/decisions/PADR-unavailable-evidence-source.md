---
id: PADR-unavailable-evidence-source
title: Unavailable evidence source degrades the report
summary: For an evidence source whose toolchain is missing, we report without it under EVIDENCE_SOURCE_UNAVAILABLE and leave its untested rules without status, to keep evidence usable on any host while no status depends on the host, accepting a summary bucket.
proposal: PROP-external-evidence-source-scoping
supersedes: [ADR-evidence-source-failure]
status: draft
created_at: 2026-12-07
---

# [PADR-unavailable-evidence-source] Unavailable evidence source degrades the report

## 1. Context & Problem Statement

A declared source that cannot run fails `devkit docs evidence` with `EVIDENCE_SOURCE_FAILED` (exit `2`), and
`devkit docs show` drops to the lookup without any collection (`ADR-evidence-source-failure` clauses 1 and 4). The
user chose that to keep every status host-independent, accepting Node as a precondition of evidence and of creating a
worktree here (clause 3: `.devkit/config.toml` `[worktree]` `setup = "just init && just viewer install"`). Two
different situations share that one code: a source whose toolchain is missing on this host (no `node`, no
`frontend/node_modules`), which says nothing about the tree, and a source that ran and is broken (a crash, a
malformed index), which is a defect of the tree. An invalid, unresolved or out-of-scope key is neither: it becomes a
warning (`PADR-warning-source-keys`). The first blocks every report on
a Python-only host; the second must stay loud. `MS-living-spec-status-simplification` asks for graceful degradation
when a source is unavailable.

## 2. Decision Drivers

- The same tree and configuration never give a host-dependent status: a status is right or absent
  (`ADR-evidence-source-failure` driver kept).
- A missing toolchain never stops a report or lookup of the evidence that could be collected.
- A broken source still fails with one code (`ARCH-08-1-agent-output`).
- The unavailable case is runner-neutral and decided by the source, which knows its own preconditions.
- `--strict` turns the degradation into a failure for a caller that needs every source (CI).

## 3. Considered Options

| Option | Determinism | Cost |
| --- | --- | --- |
| A. Unavailable (bare command not on `PATH`, or exit `69`) is a warning; rules in its scope with no counted test and no `planned` or `partial` marker get no status and count as `uncollected`; anything else still fails (selected) | Statuses right or absent | A summary bucket and a nullable status |
| B. Unavailable is a warning; statuses computed as if the source had no tests | A rule reads untested on one host and tested on another | No schema change |
| C. Keep failing (`ADR-evidence-source-failure`) | Complete or no report | Node needed for every report and worktree |
| D. Treat every source failure as a warning | Broken writers hide behind the warning | Least code |

## 4. Decision Outcome

Chosen option: A (the user's choice in this Planning), because it keeps every shown status host-independent (determinism driver) while a Python-only host
still gets its report (availability driver), a broken source keeps `EVIDENCE_SOURCE_FAILED` (one-code driver), the
source signals its own unavailability with a fixed exit code (runner-neutral driver), and the warning fails under
`--strict` (strict driver).

Supersedes in part `ADR-evidence-source-failure`: decisions 1 and 3, so a source whose bare command is not on PATH or that exits 69 is reported unavailable with a warning instead of failing, and the repository's worktree setup no longer installs the viewer's frontend dependencies.

1. A source is unavailable when its command exits `69` (`EX_UNAVAILABLE` of `sysexits.h`) or its first element is a
   bare name (no `/`) that names no executable on `PATH`; a path-like command that cannot start, a mistyped script
   path or a missing executable bit, stays broken. devkit then
   ignores any index it wrote, continues without its tests and returns one `EVIDENCE_SOURCE_UNAVAILABLE` warning per
   such source, naming it and its scope, with the last 40 lines of its output and its `setup` as `[FIX]` when
   declared. The report exits `0`, `1` under `--strict`.
   → CAP-DOCS-contract-evidence (planned) rule "Unavailable source" (MUST).
2. Any other start failure or non-zero exit and a missing or malformed index still fail with `EVIDENCE_SOURCE_FAILED`
   (exit `2`), and the first failing step still stops the collection; an invalid, unresolved or out-of-scope key is a
   warning instead (`PADR-warning-source-keys`).
   → CAP-DOCS-contract-evidence (planned) rule "Broken source failure" (MUST).
3. While a source is unavailable, a selected rule in its scope (every rule when it declares no `capabilities`) keeps
   its computed status only when a counted test or its `planned` or `partial` marker gives it; any other such rule has
   no status instead of its computed one and is matched by no `--status` value.
   → CAP-DOCS-contract-evidence (planned) rule "Status without a source" (MUST).
4. The summary always carries `uncollected` (`0` without an unavailable source); the status counts and `uncollected`
   add up to `rules`, and an uncollected rule is neither `covered` nor `uncovered`, so `--uncovered` never lists a rule
   only because a toolchain is missing.
   → CAP-DOCS-contract-evidence (planned) rule "Uncollected in the summary" (MUST).
5. `devkit docs show` prints the lookup with the evidence that was collected and the statuses of clause 3, and returns
   the warning; `EVIDENCE_SOURCE_FAILED` keeps the lookup without collection of `ADR-evidence-source-failure` clause 4.
   → CAP-DOCS-contract-evidence (planned) rules "Lookup with an unavailable source" and "Lookup without a collection"
   (MUST).
6. `scripts/viewer.sh contract-index` exits `69` naming the fix when `node` or `frontend/node_modules` is missing.
   → CAP-VIEW-repository-viewer (planned) rule "Unavailable frontend source" (MUST).
7. The repository's worktree setup becomes `just init` (user decision, replacing the user decision of
   `ADR-evidence-source-failure` clause 3): a worktree that needs the viewer's evidence or frontend checks runs
   `just viewer install`, which the source's `setup` and the `[FRONTEND_CHECK: ...]` line already name; until then the
   viewer rules without a pytest test are `uncollected` there, never `uncovered`.

## 5. Consequences

- Good: a Python-only host, a fresh worktree included, gets every report and lookup; only viewer rules without a
  pytest test lose their status, visibly.
- Good: creating a worktree no longer needs Node or the `npm ci` time.
- Bad: a consumer reading the JSON status must handle `null` and the `uncollected` count.
- Bad: `uncovered` and `--uncovered` now leave out uncollected rules, a narrowing of their counted-test meaning that
  only applies while a source is unavailable.
- Bad: a source that exits `69` for an unrelated reason degrades instead of failing; `--strict` still fails it.
- Follow-up: if a consumer workflow still names `EVIDENCE_SOURCE_FAILED` as a skipped-check cause when this
  Development starts, this proposal's Development adds `EVIDENCE_SOURCE_UNAVAILABLE` beside it.

## 6. Confirmation

The restating rules named in Decision Outcome; integration tests of the evidence feature with a missing executable,
an exit `69`, another non-zero exit and a malformed index; a test of `scripts/viewer.sh contract-index` without
`node_modules`.
