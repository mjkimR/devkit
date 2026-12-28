---
id: SPEC-incomplete-document-scan
title: Report inaccessible directories during document discovery
summary: Distinguish failed directory scans from complete empty selections and keep accessible results visible in document lookup.
status: completed
created: 2026-12-26
related_capabilities: [CAP-DOCS-document-lookup, CAP-DOCS-document-model]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-bugfix
---

# [SPEC-incomplete-document-scan] Report inaccessible directories during document discovery

## 1. Problem Statement & Motivation

**Purpose.** An agent deciding which commitments apply needs to distinguish an incomplete search from a
completed search with no match (the decision discovery milestone, exit condition 1).

## 2. Defect Characterization

- **Current behavior**. The reported reproduction denied directory enumeration during
  `devkit docs choices --subject writing --strict`. One result became zero without a warning.
  The same index walk feeds `devkit docs list decision`.
- **Expected behavior and its basis**. Report missing evidence alongside usable results per
  `CAP-DOCS-document-lookup#partial-selection` and `CAP-DOCS-document-lookup#warnings-and-notices`.
- **Behavior to preserve**. Keep the selection and warning behavior exercised by
  `test_choices.py` and the traversal exclusions in `test_index.py`. Neither verifies a failed directory scan.
- **Reproduction conditions**. In a pytest workspace with a writing passage and accepted decisions,
  inject `PermissionError` into `os.scandir` for a source directory. Run
  `uv run pytest packages/devkit-docs/tests/integration/features/documents/test_scan.py` before and after the fix.

## 3. Non-Goals

1. **Scope Excluded**. No new discovery policy, namespace membership rules, output schema, benchmark or rollout.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Incomplete choice selection
- **Given** the only writing passage sits under an inaccessible directory in the selected scope
- **When** an agent runs `docs choices --subject writing`
- **Then** it returns zero rows with `DOCS_CHOICES_INCOMPLETE`, the relative path, reason and remedy.
  It exits 0 normally and 1 under `--strict` per `CAP-DOCS-document-lookup#partial-selection` and `ARCH-08-1-agent-output` §6.

### [AC-02] Accessible siblings
- **Given** a decision directory fails during discovery and a sibling holds one readable decision
- **When** an agent runs `docs list decision --strict`
- **Then** it keeps that decision, reports `DOCS_DOCUMENT_INVALID` with the failed path and exits 1
  per `CAP-DOCS-document-lookup#warnings-and-notices` and the user in this task.

### [AC-03] Complete empty search
- **Given** empty or absent optional roots
- **When** an agent runs either query under `--strict`
- **Then** it returns zero results, no warnings and exit 0 per the user in this task.

### [AC-04] Hidden package
- **Given** a failed scan confined to another package
- **When** the agent selects the global namespace
- **Then** neither command exposes that package's scan path or contents, and both exit 0
  per the user in this task and `CAP-DOCS-namespaces` §§3.2–3.3.
