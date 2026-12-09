# Moonshot return and classification (Planning turn 1)

`moonshot` was briefed with the goal, success outcomes, hard invariants and the user's settled constraints only
(devkit-docs stays workflow-neutral and extends only through entry-point groups, no markdown output, existing output
contracts unchanged, read-only, secrets never exposed, medium size); it read no repository content.

## Return (condensed)

- **Design 1: impediment graph.** devkit-docs defines a neutral vocabulary (items with `state` `open|waiting|resolved`,
  `affects` edges to document paths, `waits_on` edges between items) and a provider group; docs walks `waits_on` to
  report root causes, detects cycles, lists unattached items, runs providers in threads under a docs-side deadline
  with `GIT_OPTIONAL_LOCKS=0`, redacts token-like text, versions the JSON (`blockers_schema`) and offers
  `--fail-on-blockers` (exit 3). Recommends a separate `docs blockers <area>` subcommand over a rollup flag.
- **Design 2: rollup facets.** A generic per-document facet group; blockers become one namespaced facet.
- **Design 3: out-of-process provider.** The entry point returns an argv; docs runs it with a hard kill and a
  sanitized environment, reading JSON Lines.
- **Design 4: streaming.** Providers yield items; docs prints as they arrive.
- **Ideas:** `--why <doc>`, `--since <token>`, blocker `age`, a `--providers` doctor listing, a provider kind-label
  registry, an explicit note when no provider is registered; it dropped a cached blockers index as non-neutral.

## Classification against the Planning design

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| 1 | `waits_on` graph and root-cause walk | no better: no dependency chain exists to walk (0 unresolved `depends_on` at HEAD, scout-02); the walk is unbacked complexity | counted |
| 2 | Separate `docs blockers` subcommand | lacked context: `ADR-area-rollup` adds opt-in layers to `devkit docs area` as flags, and both concurrent proposals follow it | counted |
| 3 | Docs-side thread deadline and `GIT_*` environment | lacked context: the provider already bounds discovery (`CAP-DLV-proposal-planning#bounded-discovery`), and devkit-docs runs no Git | counted |
| 4 | Redaction pass | no better: summaries come from committed records the agent can read anyway; the design keeps one-line summaries | counted |
| 5 | Unattached items reported | no better: an item attached to no area document is not that area's blocker | counted |
| 6 | `action` hint per item | no better: the `source` reference names the record to act on | counted |
| 7 | `--fail-on-blockers` exit code | no better: no requirement asks for gating; `CAP-DOCS-document-lookup#area-notices-never-fail` keeps the area exit code stable | counted |
| 8 | Explicit note when no provider is registered | rule-forced by `CAP-DOCS-document-lookup#no-overlay-without-a-provider`, which the user already settled to keep | counted, not raised (settled) |
| 9 | Generic facet group | no better: `ADR-active-work-overlay` chose typed items; a facet would be the untyped option it rejected, and no second facet is recorded | counted |
| 10 | Out-of-process provider | lacked context: every `devkit.*` group is in-process (`ARCH-05-2-components`) | counted |
| 11 | Streaming output | no better: the provider returns within its bound and agents read the whole output | counted |
| 12 | `--why`, `--since`, `age`, doctor, kind registry | no better: no recorded requirement | counted |

No divergence rests on a fact the Living Spec lacks.

divergences 12, raised 0, adopted 0
