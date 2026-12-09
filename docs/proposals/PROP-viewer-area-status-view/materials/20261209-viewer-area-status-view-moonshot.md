# Moonshot return and classification (first Planning turn)

Brief given: the goal and success outcomes in plain words (open one area, see its status at a glance, navigate to its
documents; viewer and CLI never disagree; reads stay fast), the hard invariants (read-only local viewer, no Git on
ordinary content requests, no secrets, no destructive operation), the fact that later work adds rollup fields, and
size M. No repository, contract or architecture content.

## Returned designs (summary)

- **A, projection of the CLI JSON**: extract the rollup into one library function; the viewer calls it in process and
  serves the same JSON at a rollup endpoint; a parity test compares CLI and endpoint output; a three-layer renderer
  (known widgets, per-field display hints, generic fallback for unknown keys); status values as open map keys;
  evidence and work in progress shown only from CLI-written snapshot artifacts; a memo cache keyed by an input
  fingerprint; navigation by repository-relative paths behind the existing path guard.
- **B, snapshot-first status ledger**: the CLI writes `rollup/<area>.json` on every run; the viewer renders the
  snapshot with a fresh or stale badge.
- **Variants**: A1 subprocess call of the CLI; A2 hybrid of live default plus snapshot layers; JSON Schema with display
  annotations; a drift hash in the footer; a repository-wide areas index with per-area counts; reverse "used by areas"
  links; reading `.git` ref files without a Git process (flagged reject); a POST refresh-evidence action (flagged
  against read-only); client-side rendering of the endpoint JSON.

## Classification against the Planning design

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| 1 | In-process call of the rollup code from the viewer (A core) | better (one computation; measured 0.16 s, no Git), blocked by `ADR-internal-repository-viewer` ("the viewer needs no `devkit-docs` code") | question q1 |
| 2 | Subprocess call of the CLI (A1) | blocked by `CAP-VIEW-repository-viewer` §2 "No content request starts Git": the probe saw `git rev-parse --show-toplevel` at CLI start | question q1 (option) |
| 3 | Parity test comparing CLI JSON and endpoint JSON | better, blocked by no rule | adopted as a Planning decision (shared serializer plus one parity test) |
| 4 | Display hints and generic fallback renderer for unknown keys | no better: every planned addition is an opt-in layer the view never requests, so no unknown key reaches it; no evidence of need | counted |
| 5 | Status values as open map keys | lacked context: `CAP-DOCS-contract-evidence#computed-status` fixes the statuses and the JSON carries named counts | counted |
| 6 | Evidence and work-in-progress from CLI-written snapshots | no better: the rollup rule writes nothing; the owner asked for live status, not evidence | counted |
| 7 | Fingerprint memo cache | no better: in-process rollup measured 0.16 s | counted |
| 8 | B snapshot ledger | no better: a stale snapshot works against "never disagree" | counted |
| 9 | JSON Schema with display annotations | no better: one in-repository consumer; the key set is pinned by the rollup rules | counted |
| 10 | Drift hash in the footer | no better: the parity test covers drift | counted |
| 11 | Repository-wide areas index with per-area counts | no better: one rollup per area on every load with no reported need; the area list carries names | counted |
| 12 | Reverse "used by areas" panel | no better: outside the reading task; the area row already links documents | counted |
| 13 | Reading `.git` ref files; POST refresh action | no better: both break the no-Git or GET-only rules for a layer the view does not show | counted |

At the q1 fold the user chose option d, an in-process call through an optional extra: divergence 1 is adopted,
divergence 2 (the subprocess) is not.

Not divergent: client-side rendering of the endpoint JSON, path-based navigation behind the existing guard.

divergences 13, raised 2, adopted 1
