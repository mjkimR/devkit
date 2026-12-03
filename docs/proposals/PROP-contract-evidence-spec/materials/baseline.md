# Baseline measurement (Planning turn 1)

Measured in the Planning worktree at base `6c65d74b5da011dfd97dd3004684d148c22f1adf` (no change applied), on the
same machine. Development reproduces it in its worktree with the same commands before adding markers.

## Rule coverage

`uv run devkit docs evidence --area <area> -n 0 --format json` (collected 7670 tests project-wide):

| Area | Rules | Covered | Uncovered |
| --- | ---: | ---: | ---: |
| delivery | 361 | 0 | 361 |
| governance | 57 | 0 | 57 |

Five DLV capabilities have no numbered rules and do not appear in the report: `CAP-DLV-cli-and-output`,
`CAP-DLV-drift-reconciliation`, `CAP-DLV-human-interaction`, `CAP-DLV-weekly-report`, `CAP-DLV-workflow-definitions`.

### Rules per capability, grouped by where the capability's entrypoints live

Owned by this proposal's test paths (devkit-spec, devkit-adaptive), 162 rules:

| Capability | Rules | Entrypoint packages |
| --- | ---: | --- |
| CAP-DLV-adaptive-assignments | 13 | devkit-adaptive |
| CAP-DLV-adaptive-development | 39 | devkit-adaptive |
| CAP-DLV-delivery-roles | 2 | devkit-spec |
| CAP-DLV-delivery-workflows | 23 | devkit, devkit-spec |
| CAP-DLV-project-policy | 10 | devkit, devkit-spec |
| CAP-DLV-proposal-acceptance | 2 | devkit-spec |
| CAP-DLV-proposal-authoring | 1 | devkit-spec |
| CAP-DLV-proposal-handoff | 10 | devkit-spec |
| CAP-DLV-proposal-planning | 16 | devkit-spec |
| CAP-DLV-sdd-baseline-adoption | 10 | devkit-spec |
| CAP-DLV-spec-bundles | 9 | devkit-spec |
| CAP-DLV-workflow-orchestration | 6 | none declared |
| CAP-GOV-spec-rules | 21 | devkit-spec, devkit-docs |

Entrypoints outside this proposal's test paths, 220 DLV rules; their candidate tests sit in paths owned by
`PROP-contract-evidence-platform`:

| Capability | Rules | Entrypoint | Candidate test files (examples) |
| --- | ---: | --- | --- |
| CAP-DLV-deep-research | 40 | devkit-catalog | `packages/devkit-catalog/tests/**/test_deep_research.py` |
| CAP-DLV-design-exploration | 21 | devkit-catalog | `test_design_explore.py` |
| CAP-DLV-idea-discovery | 19 | devkit-catalog | not inspected |
| CAP-DLV-performance-pass | 30 | devkit-catalog | not inspected |
| CAP-DLV-review-refactor | 17 | devkit-catalog | not inspected |
| CAP-DLV-test-management | 20 | devkit-catalog | `test_verification_ownership.py` |
| CAP-DLV-uiux-improvement | 30 | devkit-catalog | `test_app_uiux_improve.py` |
| CAP-DLV-maintenance-history | 14 | devkit | `packages/devkit/tests/integration/features/maintenance_history/` |
| CAP-DLV-workflow-envelopes | 8 | devkit | `packages/devkit/tests/integration/features/workflow/test_envelope_*.py` |
| CAP-DLV-release-handbook | 21 | tools/devkit-dev, scripts | `tools/devkit-dev/tests/integration/test_handbook_script.py` |

The other GOV capabilities (`CAP-GOV-evaluation-lifecycle` 12, `CAP-GOV-rule-authoring` 7, `CAP-GOV-rules-engine` 17)
are implemented in devkit-agt. Under the answer `dlv-outside-paths` (`by-test-path`), `PROP-contract-evidence-platform`
covers them and the 220 DLV rules above; tags this proposal's tests add for them still count in its report.

## Owned test inventory

`uv run pytest --collect-only -q` on the owned paths: 1934 collected items (parametrized cases counted).

| Path | Test files (git) | Collected items |
| --- | ---: | ---: |
| `packages/devkit-spec/tests/unit` | | 39 |
| `packages/devkit-spec/tests/integration` | | 1580 |
| `packages/devkit-spec/tests/e2e` | | 96 |
| `packages/devkit-spec/tests` total | 108 | 1715 |
| `packages/devkit-adaptive/tests` (unit 15, integration 86, e2e 7) | 13 | 108 |
| five in-source rule test directories under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/` | 5 (one each) | 111 |

Every `owns` path is tracked in git (`git ls-files`); the five in-source rule directories are the only rule test
directories in devkit-spec, and devkit-adaptive has none in source.
