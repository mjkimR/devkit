# Baseline: rule evidence in reach of the owned tests

Measured with `uv run devkit docs evidence -n 0 --format json` at 6c65d74b5 (7,670 collected items, 685 rules in
all areas). Area totals come from `devkit docs evidence --area <value>`.

| Capability | Rules | Covered |
| :--- | ---: | ---: |
| `CAP-ADV-agent-advisory-protocol` | 5 | 0 |
| `CAP-CLI-agent-cli-toolkit` | 19 | 0 |
| `CAP-CMP-bounded-execution` | 6 | 0 |
| `CAP-COLL-work-scope-registry` | 8 | 0 |
| `CAP-DIST-agent-projections` | 6 | 0 |
| `CAP-DIST-in-repo-bundles` | 12 | 0 |
| `CAP-DIST-sync-and-transactions` | 14 | 0 |
| `CAP-DIST-workspace-ownership` | 8 | 0 |
| `CAP-GATE-commit-gates` | 5 | 0 |
| `CAP-GEN-tracked-artifacts` | 6 | 0 |
| `CAP-HARN-agent-guidance` | 14 | 0 |
| `CAP-HARN-command-design` | 7 | 0 |
| `CAP-HARN-command-mount` | 6 | 0 |
| `CAP-INT-mcp-services` | 6 | 0 |
| `CAP-WT-task-worktrees` | 4 | 0 |
| **Subtotal (platform areas)** | **126** | **0** |
| `CAP-DLV-deep-research` | 40 | 0 |
| `CAP-DLV-design-exploration` | 21 | 0 |
| `CAP-DLV-idea-discovery` | 19 | 0 |
| `CAP-DLV-maintenance-history` | 14 | 0 |
| `CAP-DLV-performance-pass` | 30 | 0 |
| `CAP-DLV-release-handbook` | 21 | 0 |
| `CAP-DLV-review-refactor` | 17 | 0 |
| `CAP-DLV-test-management` | 20 | 0 |
| `CAP-DLV-uiux-improvement` | 30 | 0 |
| `CAP-DLV-workflow-envelopes` | 8 | 0 |
| `CAP-GOV-evaluation-lifecycle` | 12 | 0 |
| `CAP-GOV-rule-authoring` | 7 | 0 |
| `CAP-GOV-rules-engine` | 17 | 0 |
| **Total** | **382** | **0** |

Owned area values: `distribution` 40, `harness` 27, `gate` 5, `worktree` 4, `compact` 6, `collaboration` 8, `host` 0,
`integration` 6, `mcp` 0, `cli` 19, `advisory` 5, `generated` 6. An area prefix such as `WT` or `CMP` matches no area
value and reports `rules=0`.

`delivery` and `governance` are shared with the sibling backfill proposals; count their capabilities per capability ID.
Partly owned capabilities (`CAP-DLV-workflow-orchestration` 6, `CAP-DLV-project-policy` 10) are counted when a
marker lands on them.
