# Module References

CLI/API quick references for devkit modules: commands, configuration, error codes, and library examples.
Each reference points to the canonical capability and architecture documents by full ID. The wheel column names the
distribution that ships the module (`ARCH-05-1-containers`).

| Module | Wheel | Reference | Contract or structure |
| --- | --- | --- | --- |
| `devkit_core` / `devkit_dist.features.project` | `devkit-core` / `devkit-dist` | [Core](core.md) | `ARCH-05-2-components` |
| `devkit.advisory` | `devkit-advisory` | [Advisory](advisory.md) | `CAP-ADV-agent-advisory-protocol` |
| `devkit_cli` | `devkit-cli` | [devkit-cli README](../../../packages/devkit-cli/README.md) | `CAP-CLI-agent-cli-toolkit` |
| `devkit_dist.features.distribution` | `devkit-dist` | [Distribution](distribution.md) | `CAP-DIST-manifest-spec`, `ARCH-05-4-distribution-components` |
| `devkit_agt.features.rules` | `devkit-agt` | [Rules](rules.md) | `CAP-GOV-rules-engine`, `CAP-GOV-rule-authoring` |
| `devkit_agt.features.rules` (library) | `devkit-agt` | [Rules library](rules-library.md) | `CAP-GOV-rules-engine`, `CAP-GOV-rule-authoring` |
| `devkit_agt.features.workflow` | `devkit-agt` | [Workflow](workflow.md) | `CAP-DLV-workflow-orchestration`, `CAP-DLV-cli-and-output` |
| `devkit_agt.features.gate` | `devkit-agt` | [Gate](gate.md) | `CAP-GATE-commit-gates` |
| `devkit_agt.features.worktree` | `devkit-agt` | [Worktree](worktree.md) | `CAP-WT-task-worktrees` |
| `devkit_dist.features.host` | `devkit-dist` | [Host](host.md) | `CAP-HOST-lifecycle-observation` |
| `devkit_agt.features.integration` | `devkit-agt` | [Integration](integration.md) | `CAP-INT-mcp-services` |
| `devkit_agt.features.generated` | `devkit-agt` | [Generated](generated.md) | `CAP-GEN-tracked-artifacts` |
| `devkit_dist.features.search` | `devkit-dist` | [Search](search.md) | `CAP-SRCH-document-search` |
| `devkit_dist.features.shared` | `devkit-dist` | [Shared artifacts](shared.md) | `CAP-COLL-shared-artifacts` |
| `devkit_agt.features.compact` | `devkit-agt` | [Compact](compact.md) | `CAP-CMP-bounded-execution` |
| `devkit_agt.features.isolated_execution` | `devkit-agt` | [Exec](exec.md) | `CAP-HARN-isolated-execution` |
| `devkit_agt.features.maintenance_history` | `devkit-agt` | [Maintenance history](maintenance-history.md) | `CAP-DLV-maintenance-history` |
| `devkit_docs` | `devkit-docs` | [devkit-docs README](../../../packages/devkit-docs/README.md) | `CAP-DOCS-document-model`, `CAP-DOCS-docs-bundle`, `CAP-DOCS-document-lookup`, `CAP-DOCS-contract-evidence` |
| `devkit_spec` | `devkit-spec` | [devkit-spec README](../../../packages/devkit-spec/README.md) | `CAP-HARN-command-mount`, `CAP-DLV-delivery-workflows` |
| `devkit_viewer` | `devkit-viewer` | [Viewer](viewer.md) | `CAP-VIEW-repository-viewer` |

- [Adaptive assignments](adaptive.md): record authority, resume outstanding work and verify returns.
