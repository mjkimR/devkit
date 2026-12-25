---
id: FB-rewritten-shared-owners
title: Three places repeat a shared symbol in different words
scope: repo
kind: change-request
category: other
target: packages/devkit-development/src/devkit_adaptive/features/plan/repositories/git.py
origin: agent
severity: noise
recurring: true
status: open
created_at: 2026-12-25
---

# [FB-rewritten-shared-owners] Three places repeat a shared symbol in different words

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: Duplicated behavior. `write_changed` in the target creates a temporary file and replaces the target itself, although
  `devkit_core.core.files.atomic_write_bytes` does it. `_unique_object` in `task_approach.py` of `devkit-dist` repeats the duplicate key check of
  `strict_json_loads`. `AreasView.svelte` of the viewer has two error banners of its own beside `ErrorBanner`.
- **Proposed Procedure**: Use the shared symbol in each place, or record the difference that forbids it.
- **Expected Benefit**: A change to file replacement, JSON reading or error display is made once.
- **Cost & Risk**: `write_changed` must keep its `surrogateescape` bytes and file mode. The JSON reader must keep its error codes.
- **Attempted**: Not attempted. The changes lie outside `SPEC-shared-code-catalog`.

## Diagnostic Details

- **Reproduction**: Read each place beside the named symbol. `RULE-function-copy` reports none of them, because they are written differently.
- **Expected / Actual**: Expected a use of the shared symbol. Actual a second version.
- **Conditions**: Found while deciding the markers of `SPEC-shared-code-catalog`.
- **Workarounds Attempted**: None needed.
- **Related Assets**: `CAP-HARN-shared-code`

## Evidence

```text
uv run devkit shared map --for packages/devkit-development --topic files --topic yaml-and-json
```
