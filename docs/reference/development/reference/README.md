# Module References

CLI/API quick references for devkit modules: commands, configuration, error codes, and library examples.
Each reference points to the canonical capability and architecture documents by full ID. The tables follow the
layers of `ARCH-05-1-containers`, which owns each package's role and dependency boundary; the wheel column names the
distribution that ships the module. A package without a module reference links its README.

## Foundation and runtime libraries

| Module | Wheel | Reference | Contract or structure |
| --- | --- | --- | --- |
| `devkit.advisory` | `devkit-advisory` | [Advisory](advisory.md) | `CAP-ADV-agent-advisory-protocol` |
| `devkit_cli` | `devkit-cli` | [devkit-cli README](../../../../libs/devkit-cli/README.md) | `CAP-CLI-agent-cli-toolkit` |
| `devkit_core` / `devkit_dist.features.project` | `devkit-core` / `devkit-dist` | [Core](core.md) | `ARCH-05-2-components` |

## Platform and delivery

| Module | Wheel | Reference | Contract or structure |
| --- | --- | --- | --- |
| `devkit_dist.features.distribution` | `devkit-dist` | [Distribution](distribution.md) | `CAP-DIST-manifest-spec`, `ARCH-05-4-distribution-components` |
| `devkit_dist.features.project` | `devkit-dist` | [Working context](working-context.md) | `CAP-DIST-working-context` |
| `devkit_dist.features.host` | `devkit-dist` | [Host](host.md) | `CAP-HOST-lifecycle-observation` |
| `devkit_dist.features.search` | `devkit-dist` | [Search](search.md) | `CAP-SRCH-document-search` |
| `devkit_agt.features.rules` | `devkit-agt` | [Rules](rules.md) | `CAP-GOV-rules-engine`, `CAP-GOV-rule-authoring` |
| `devkit_agt.features.rules` (library) | `devkit-agt` | [Rules library](rules-library.md) | `CAP-GOV-rules-engine`, `CAP-GOV-rule-authoring` |
| `devkit_agt.features.workflow` | `devkit-agt` | [Workflow](workflow.md) | `CAP-DLV-workflow-orchestration`, `CAP-DLV-cli-and-output` |
| `devkit_agt.features.gate` | `devkit-agt` | [Gate](gate.md) | `CAP-GATE-commit-gates` |
| `devkit_agt.features.worktree` | `devkit-agt` | [Worktree](worktree.md) | `CAP-WT-task-worktrees` |
| `devkit_agt.features.integration` | `devkit-agt` | [Integration](integration.md) | `CAP-INT-mcp-services` |
| `devkit_agt.features.generated` | `devkit-agt` | [Generated](generated.md) | `CAP-GEN-tracked-artifacts` |
| `devkit_agt.features.compact` | `devkit-agt` | [Compact](compact.md) | `CAP-CMP-bounded-execution` |
| `devkit_agt.features.isolated_execution` | `devkit-agt` | [Exec](exec.md) | `CAP-HARN-isolated-execution` |
| `devkit_agt.features.shared` | `devkit-agt` | [Shared](shared.md) | `CAP-HARN-shared-code` |
| `devkit_docs` | `devkit-docs` | [Docs](docs.md) | `CAP-DOCS-document-model`, `CAP-DOCS-docs-bundle`, `CAP-DOCS-document-lookup`, `CAP-DOCS-contract-evidence` |
| `devkit_spec` | `devkit-development` | [Spec](spec.md) | `CAP-HARN-command-mount`, `CAP-DLV-delivery-workflows` |
| `devkit_adaptive` | `devkit-development` | [Adaptive kernel commands](adaptive.md) | `CAP-DLV-adaptive-kernel`, `CAP-DLV-adaptive-development` |

## Content bundles

| Package | Wheel | Reference | Contract or structure |
| --- | --- | --- | --- |
| `essential` bundle | `devkit-essential` | [devkit-essential README](../../../../bundles/devkit-essential/README.md) | `CAP-DIST-essential-bundle` |
| Opt-in catalog bundles | `devkit-catalog` | [devkit-catalog README](../../../../bundles/devkit-catalog/README.md) | `CAP-DIST-content-packages` |
| `starter` bundle | `devkit-starter` | [devkit-starter README](../../../../bundles/devkit-starter/README.md) | `CAP-DIST-content-packages` |

## Optional CLI extensions

| Module | Wheel | Reference | Contract or structure |
| --- | --- | --- | --- |
| `devkit_dispatch.features.codex` | `devkit-dispatch` | [Dispatch](dispatch.md) | `CAP-DLV-codex-dispatch` |
| `devkit_viewer` | `devkit-viewer` | [Viewer](viewer.md) | `CAP-VIEW-repository-viewer` |

## Repository tooling

| Package | Wheel | Reference | Contract or structure |
| --- | --- | --- | --- |
| `devkit-dev` bundle | `devkit-dev` | [devkit-dev README](../../../../tools/devkit-dev/README.md) | `CAP-DIST-in-repo-bundles`, `CAP-DLV-release-handbook` |

## Model and examples

| Package | Wheel | Reference | Contract or structure |
| --- | --- | --- | --- |
| Embedding model | `devkit-embed` | [devkit-embed README](../../../../models/devkit-embed/README.md) | `CAP-SRCH-document-search` |
| `delivery-workflow` example bundle | none | [delivery-workflow README](../../../../examples/bundles/delivery-workflow/README.md) | `CAP-DLV-workflow-definitions` |
