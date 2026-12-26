# Evidence for `SPEC-planning-scouts`

## AC-03 local checks

Source revision `2013c75cfba98c6b7c831ea2b2207fb2b52e70a6`. These are independent local checks
of the retrieval results and their treatment under `ADR-decision-discovery` §4. The Scout role's Return
section (lines 22–27) and `spec-delegate` step 3 define which returns count. No trial session was used.

| Probe from the worktree root | Observation | Disposition |
| --- | --- | --- |
| `uv run devkit docs search b31ad7c04c617471 --kind decision --mode lexical`, repeated with `aa9b5d6d0758b929` | Both exited 0 and reported `mode=lexical count=0`. | Completed with empty findings for these terms in the default decision search. No claim about unsearched terms or history. |
| `rg -n -F "universal delegation source mandate"` on the resolved file of `CAP-DLV-adaptive-development` | Exit 1, no literal occurrence. | Empty findings limited to that phrase and file. |
| Same `rg` command on `.devkit/transient/dev-probes/absent-clause` | Exit 2, no such file. | Failed read. The clause in that source remains unverified. Exclude it and keep any dependent choice open. |
| `test "$(git rev-parse HEAD)" = 62d3be7d35bc37dba22d4cf27902f06a2e745563` at the source revision above | Exit 1. | A return naming that earlier head fails the freshness check. Exclude it and repeat discovery at the intended revision. |

The two competing interpretations were that a one-line Adaptive assignment can omit every document,
or that every assignment requires sources. Neither covers both cases. `ADR-adaptive-host-discretion` §4
leaves the form open. It supersedes the reviewer requirement of `ADR-adaptive-kernel-recast` §4
without removing the duty to name governing documents. `CAP-DLV-adaptive-development#governing-documents`
(lines 162–164) resolves the conflict. When project documents govern delegated work, name them by ID
or by absolute path for a document without an ID. A one-line assignment with no governing document
does not acquire a source requirement. The rule has two linked integration tests according to
`uv run devkit docs show CAP-DLV-adaptive-development#governing-documents`. This check inspected the rule
and evidence links only.

## Matched comparison pending

The Host reported that automatic approval review blocked sending private source excerpts and fixture replies
to new Codex CLI sessions without explicit user consent. The user's decision remains pending.
AC-01 and AC-02 have no paired results here. Keep ordinary Planning in force under `SPEC-planning-scouts` §6.
Before running `MAT-planning-scouts-trial`, confirm permission and pin the same revision for both arms.
