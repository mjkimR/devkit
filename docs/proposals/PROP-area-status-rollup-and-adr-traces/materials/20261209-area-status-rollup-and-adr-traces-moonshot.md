---
id: MAT-area-status-rollup-and-adr-traces-moonshot
created_at: 2026-12-09
---

# [MAT-area-status-rollup-and-adr-traces-moonshot] Moonshot Designs and Their Classification

The `moonshot` subagent ran from a brief holding only the goal, success outcomes, hard invariants and the settled
constraints (remarks layer owned elsewhere, no viewer, size L). It read no repository content.

## Return (condensed)

- **Design A, one index with two projections**: an in-memory fact graph per call (capabilities, rules, spec documents,
  decisions, clauses, guides; edges for area membership and clause traces). The area status is one projection; the
  decisions touching an area are derived from trace edges. Trace hygiene is the second projection with states
  `planned-ok`, `stale-planned` (soft when the target rule is still planned, firm when active) and `dangling`
  (unmarked trace, missing target). Notices carry a printed suggested edit. A `docs traces [--stale-only]` command lists
  them across areas. Section providers declare `name`, `cost` and `provide(area, index)`; a missing provider shows
  `"unavailable": "no provider"`. Built-in `tests` and `inflight` providers; the workflow package registers `blockers`.
  Command sketch `docs status <area> [--with tests,inflight,blockers]`, JSON schema `area-status/1`.
- **Variant A2**: providers as executables on PATH speaking JSON over stdout.
- **Variant A3**: decisions touch an area only through traces.
- **Design B**: the fact graph as an in-memory relational or Datalog model with named queries.
- **Design C**: one parser pass shared with validation, so status and validation agree.
- **Ideas**: reverse trace view on rules; graded staleness; VCS "since when" age; nearest-ID typo suggestion;
  `--explain` provenance; `--all` digest; `--strict` exit; provider cost handshake; golden-file schema tests.

## Classification against the Planning design

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| 1 | `--with a,b,c` list instead of separate flags | lacked context: `list --active-work` sets the per-flag convention | counted |
| 2 | Decisions touching an area derived from trace edges | genuinely better, no rule blocks | adopted, Planning decision 3 |
| 3 | Graded staleness (soft vs firm) | genuinely better, no rule blocks | adopted as firm grade only, Planning decision 4 |
| 4 | `dangling` notice for unmarked traces | lacked context: `RULE-document-reference` already reports a backticked ID or rule citation that resolves to nothing | counted |
| 5 | Separate `docs traces` command | lacked context: `devkit rules check -p hygiene` already lists hygiene notices workspace-wide | counted |
| 6 | Suggested edit printed with the notice | genuinely better, no rule blocks | adopted, Planning decision 5 |
| 7 | `"unavailable": "no provider"` section | lacked context: `CAP-DOCS-document-lookup#no-overlay-without-a-provider` sets the silent-empty convention | counted |
| 8 | Variant A2, subprocess providers on PATH | rule-forced: `ARCH-05-2-components` keeps dependency inversion on entry-point groups | raised, q2 |
| 9 | Variant A3, traces-only association | no better: 235 traces carry no rule fragment and reference edges already cover backticked IDs | counted |
| 10 | Design B, relational or Datalog model | no better: a second internal query contract for one projection | counted |
| 11 | Design C, shared parser with validation | lacked context: rules and lookups already share `DocumentIndex` | counted |
| 12 | Generic VCS in-flight scan inside the docs package | rule-forced: `CAP-DOCS-document-lookup#no-overlay-without-a-provider` (devkit-docs reads no branch or work status) | raised, q2 |
| 13 | Reverse trace view on rules | lacked context: `devkit docs show <rule>` prints the citing decisions | counted |
| 14 | VCS "since when" age on stale notices | no better: adds Git history reads to a hygiene notice for urgency only | counted |
| 15 | Nearest-ID typo suggestion | no better within this goal: unknown titles stay `planned` and need an author's judgment | counted |
| 16 | `--explain` provenance per count | no better: rows already carry paths | counted |
| 17 | `--all` whole-system digest | no better: no recurring task asks for it (`CAP-HARN-command-design`) | counted |
| 18 | Opt-in `--strict` turning notices into failures | lacked context: the global `--strict` exists and notices never change the exit code by contract | counted |
| 19 | Provider cost handshake | no better: one provider per group, each behind its own flag | counted |
| 20 | Versioned JSON schema and golden-file tests | lacked context: `ARCH-08-1-agent-output` governs JSON shape; Development writes contract tests | counted |

Divergence 7 and 18 rest on facts the Living Spec holds; no feedback is needed for them.

The user kept both rules for divergences 8 and 12 (q2), so neither raised divergence was adopted; the three
adopted divergences are 2, 3 and 6.

divergences 20, raised 2, adopted 3
