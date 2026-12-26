---
id: PLAN-incomplete-document-scan
spec: SPEC-incomplete-document-scan
---

# [PLAN-incomplete-document-scan] Preserve index traversal failures

## 1. Constitution & Invariant Review

No conflicts for `SPEC-incomplete-document-scan`.

- AC-01 and AC-02 follow `CAP-DOCS-document-lookup#partial-selection`,
  `CAP-DOCS-document-lookup#warnings-and-notices` and `ARCH-08-1-agent-output` §§4–6.
- AC-03 and AC-04 keep the user’s valid empty results and scope restrictions in this task.
  Read `CAP-DOCS-namespaces` §§3.2–3.3. The walk claims no ownership under `INV-request-ownership`.

## 2. Architecture Overview & Impact

Use `repositories/index.py#_files` and `repositories/index.py#is_document_path` for the live walk.
Use `utils/paths.py#covers` for directory membership. Keep supplied file lists independent. Collect traversal failures on the same index as unreadable files.
Use `repositories/choices.py#visible_problems` to select failures for choice warnings, including the docs root.
Keep the list command's existing file warnings and exclude scan failures confined to a hidden package.
For AC-04, share the namespace filter in `usecases/owners.py#NamespaceScope` between list and choices.
The registered docs root alone cannot identify a hidden bundle. Use the readable anchor's existing
membership for subdirectories of proposals and specs per `CAP-DOCS-namespaces` §3.2.
An entry inspection failure can skip just that entry. An iterator failure can end enumeration but must preserve
the entries already seen. Avoid raw exception paths in diagnostics.

The index stays in the documents feature per `ARCH-05-2-components`. No feature edge or persistent state changes.
The data model and operations stay unchanged because the reader uses the same sources, warning codes, retries
and exit protocol. Clarify scan failures in `CAP-DOCS-document-lookup`. The Host assigned the corresponding
error table in `CAP-DOCS-document-model` to a separate guide Unit in a separate worktree.

## 6. Verification & Test Plan

Compare the same fixtures before and after the fix in `test_scan.py` with `uv run pytest`.

- AC-01 checks a writing query before and during denial, its warning and strict exit.
- AC-02 checks the exact remaining decision and warning, including a failure during enumeration.
- AC-03 checks both queries with missing or empty roots.
- AC-04 checks a registered package with explicit namespace selection.

Run `just lint-check`, `just check`, `just test-affected`, the document choice E2E tests,
`uv run devkit rules check --ci --base main` and the workflow envelope check.
