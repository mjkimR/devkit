# Area measurement (Planning turn 1)

Measured at worktree HEAD 8981c7992 (base 6c65d74b5 plus the status commit; no test or capability change between them)
with `uv run devkit docs evidence --area <area> -n 0 --format json` and `uv run pytest --collect-only -q <dir>`.

## Baseline coverage (before)

| `--area` | Capabilities with rules (rules) | Rules | Covered |
| --- | --- | --- | --- |
| documents | CAP-DOCS-document-model (39), CAP-DOCS-document-lookup (25), CAP-DOCS-contract-evidence (15), CAP-DOCS-documentation-ownership (15), CAP-DOCS-document-search (8) | 102 | 0 |
| viewer | CAP-VIEW-repository-viewer (28) | 28 | 0 |
| traceability | CAP-TRACE-code-entrypoints (11) | 11 | 0 |
| governance | CAP-GOV-spec-rules (21), CAP-GOV-rules-engine (17), CAP-GOV-evaluation-lifecycle (12), CAP-GOV-rule-authoring (7) | 57 | 0 |
| search | CAP-SRCH-document-search has no numbered rules | 0 | 0 |

CAP-DOCS-namespaces also has no numbered rules. Workspace collection: 7670 items.

## Rule-to-package mapping (from each capability's code links)

- Primary for this proposal: all CAP-DOCS rules (devkit-docs) and CAP-VIEW-repository-viewer (devkit-viewer): 130 rules.
- Shared with `PROP-contract-evidence-spec`: CAP-GOV-spec-rules (devkit-spec and devkit-docs governance) and
  CAP-TRACE-code-entrypoints (devkit-spec entrypoints and the devkit-docs `code_entrypoints` rule): 32 rules.
- Not in this proposal's tests: CAP-GOV-rules-engine, CAP-GOV-evaluation-lifecycle and CAP-GOV-rule-authoring are
  devkit-agt code (`PROP-contract-evidence-platform`): 36 rules.

## Test inventory (write scope)

| Directory | Test files | Collected items |
| --- | --- | --- |
| `packages/devkit-docs/tests/` | 39 | 619 |
| `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/*/tests/` (11 rules) | 11 | 327 |
| `packages/devkit-viewer/tests/` | 8 | 145 |

The viewer frontend has 22 TypeScript test files; the `contract` marker is pytest-only, so a VIEW rule verified only
there stays unverified.

## Estimate

Not measured by tagging; an expectation for sizing only. Rule-shaped behavior (lookup, model, search, contract
evidence, the bundle rules, viewer backend reads) is likely to find a verifying test for roughly half to two thirds of
its rules; CAP-DOCS-documentation-ownership (writing guidance) and frontend-only VIEW rules (layout, loading) are
expected to stay mostly unverified.
