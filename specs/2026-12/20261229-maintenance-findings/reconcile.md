---
reconcile_id: REC-maintenance-findings
status: resolved
targets:
  - file: docs/behavior/capabilities/harness/CAP-HARN-shared-code.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
formal_docs:
  design: "none: shared discovery still uses WorkspaceCache. Choice analysis lives within one snapshot with no change to the persisted index or the graph refresh design."
  domain: "none: eligibility changes which existing markers are shown. No change to symbol identity, choice relationships or revision meaning."
  operations: "none: the gate loader and budget resolver use the same settings and locations. No operator action, recovery step or migration changed."
---

# [REC-maintenance-findings] Maintenance findings

Compared with a377a71dd, shared source discovery applies workspace eligibility before checking configured
paths. `CAP-HARN-shared-code#visibility` owns the observable rule. Its existing shared-feature and harness
entrypoints cover the change. `ARCH-05-2-components` already assigns discovery to the rules workspace cache.
The placement contract remains unchanged. The existing spelling resolver moved from rule targets to workspace
discovery. The shared map, explicit targets and Markdown link checks use the same directory entries. The
resolver keeps its existing behavior and no new dependency between features is required.

`UC-find-the-right-documents` distinguishes original content from the index memo. `CAP-DOCS-document-model#memo-writes`
and `CAP-DOCS-document-lookup` retain the writing and non-writing contracts. The latter already requires
independent batch results. Internal declaration reuse does not change the input, output or saved format.
No target is planned and no planned rule ships here.

The gate instruction and file-length guide now agree with the common Git directory loader and path inheritance.
`CAP-DLV-adaptive-kernel#context-staleness` still treats missing revisions as stale. The required resolver
keeps its refusal and ancestry errors still propagate. Stronger fixture assertions change only test verdicts.
No decision, platform, frontend, model, dependency or request ownership change. No deferred scope.

## Batch verification

For finding 2 of `MAT-maintenance-code-sweep`, before and after used the same six owners and the same
base workspace. The one-minute load average went from 4.71 to 4.61 during the retained block.
All timed lookups exited 0 with empty stderr and 51,655 stdout bytes (SHA-256 prefix `08995af009f3f711`).
The table reports milliseconds after the discarded warmup for each version and case. The noise floor
uses the larger trimmed range. These measurements describe this corpus and machine only.

| Memo | Base median (min–max) | Changed median (min–max) | Noise floor | Reduction |
| --- | --- | --- | --- | --- |
| Warm | 1,044.57 (1,035.15–1,075.50) | 596.66 (594.63–607.95) | 11.49 | 42.88% |
| Cold | 2,092.95 (2,083.17–2,094.71) | 1,641.02 (1,630.93–1,665.62) | 22.29 | 21.59% |
