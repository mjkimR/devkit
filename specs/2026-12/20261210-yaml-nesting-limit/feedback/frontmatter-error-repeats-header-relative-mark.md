---
id: FB-frontmatter-error-repeats-header-relative-mark
title: FrontmatterError messages repeat the parser's header-relative position after the document position
scope: repo
kind: change-request
category: other
target: packages/devkit-core/src/devkit_core/core/frontmatter.py
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-frontmatter-error-repeats-header-relative-mark] FrontmatterError messages repeat the parser's header-relative position after the document position

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `load_header` builds an invalid-YAML message as `invalid YAML frontmatter at document line
  L, column C: {exc}`. `str(exc)` of a PyYAML `MarkedYAMLError` ends with its own mark, relative to the header string
  (`in "<unicode string>", line L', column C'`), where L' is one less than the document line for a parsed document.
- **Proposed Change**: Render only the parser's context and problem text after the document position, dropping the
  header-relative mark, so one message names one position (`CAP-DOCS-document-model#frontmatter-grammar` asks for
  document lines and columns).
- **Reason**: The nesting-limit message reads "at document line 3, column 53: ... in \"<unicode string>\", line 2,
  column 53"; a reader sees two different line numbers for one error.

## Evidence

```text
invalid YAML frontmatter at document line 3, column 53: while increasing flow level
exceeded maximum nesting depth
  in "<unicode string>", line 2, column 53
```

## Disposition

- **Disposition (resolved)**: session change to `packages/devkit-core/src/devkit_core/core/frontmatter.py`:
  `load_header` builds the detail after the document position from the parser's context, problem and note, falling
  back to the exception text, so the header-relative mark no longer appears; an error without a position keeps its
  message. `packages/devkit-core/tests/unit/core/test_frontmatter.py` asserts the absence of `"<unicode string>"`.
  Verified by `just test-affected`.
