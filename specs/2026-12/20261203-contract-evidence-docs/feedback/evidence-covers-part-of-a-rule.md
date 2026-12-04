---
id: FB-evidence-covers-part-of-a-rule
title: A contract marker counts a multi-clause rule as covered when a test verifies only one clause
scope: repo
kind: suggestion
category: missing-capability
target: CAP-DOCS-contract-evidence
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-03
---

# [FB-evidence-covers-part-of-a-rule] A contract marker counts a multi-clause rule as covered when a test verifies only one clause

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `devkit docs evidence` counts a rule as covered when any collected test names it. A rule
  whose clauses span components (backend byte preservation and frontend previews in one VIEW rule) is reported
  covered by a backend test that verifies only one clause, and the frontend clauses have no pytest evidence.
- **Proposed Procedure**: when backfill or a later status proposal relies on the counts, either split such rules so
  each clause owns one component, or let the status report show the rule's own `Check:` citations beside the
  counted tests so a partial pytest link is visible.
- **Expected Benefit**: a covered count reads as "verified" without a reviewer re-deriving which clauses are tested.
- **Cost & Risk**: splitting rules changes rule IDs (aliases handle citations); a report change touches the evidence
  output contract.
- **Attempted**: observed in this backfill; the one tagged VIEW rule is covered by backend byte checks only.

## Diagnostic Details

- **Reproduction**: `uv run devkit docs evidence CAP-VIEW-repository-viewer#bytes-and-formats`.
- **Expected / Actual**: expected a signal of partial coverage; actual `counted=12` with no distinction.
- **Versions**: worktree HEAD of `SPEC-contract-evidence-docs` Development.
- **Conditions**: rules whose `Check:` line names frontend TypeScript tests while a pytest test verifies a backend clause.
- **Workarounds Attempted**: the final change report states the partial coverage in prose.
- **Related Assets**: `CAP-VIEW-repository-viewer`, `CAP-DOCS-contract-evidence`, `SPEC-contract-evidence-docs`.

## Evidence

```text
CAP-VIEW-repository-viewer rule 11 Bytes and formats: preserve UTF-8/base64 bytes, preview Markdown/Mermaid ...
Check: frontend/src/api/artifacts.test.ts and frontend/src/features/document/SupportingArtifact.test.ts.
Tagged: test_worktree.py and test_server.py byte-preservation tests (backend only).
```

## Resolution

- **Disposition**: Dismissal: normal behavior; `covered` means a counted contract test under CAP-DOCS-contract-evidence, and `[partial]` describes partial implementation, not partial verification.
