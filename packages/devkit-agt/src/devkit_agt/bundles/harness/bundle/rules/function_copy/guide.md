# [RULE-function-copy] Equal Copies of a Function

## 1. Overview

Two equal functions have to be changed together, and nothing says so. The rule reports a Python function that repeats
another one, so that the copy is removed or explained before it lands.

- **Phase and severity**: `linter`, `warning`. Raise it with `[rules.severity_overrides]`. Shipped by the `shared-code` preset of the
  `harness` bundle (`devkit add harness:shared-code`).
- **What is checked**: the top-level functions of every Python file outside `exclude`.
- **When two are equal**: their syntax trees agree without the function name, decorators, docstring and annotations, and with parameters and
  local names numbered in their scope in order of appearance. Everything else counts: names from outside the function, attributes, literals, the text
  of f-strings and the annotations of a nested class.
- **Not checked**: methods, nested functions, functions with a smaller tree than `min_nodes`, other languages and the same behavior written
  differently.

## 2. Cause of Violation

- `<name> is equal to <path>#<symbol>, ...` at the function. Every function of the group is reported.
- `The SEPARATE comment does not apply: ...` at a comment that stands above no top-level function, cannot be read, or names a function that is
  missing, not compared or no longer equal.

A run with explicit targets reports only the targeted files but compares them with the whole workspace.

## 3. Remediation

1. Keep one function, at an owner that every caller may import, and move it there if necessary. Update the callers and delete the copies.
2. If the copy has to stay, for example because the two parts may not import each other, write the reason in the comment lines directly above
   one of the two:

   ```python
   # [SEPARATE: packages/tool/src/tool/files.py#sync_directory reason="this module runs without the tool package"]
   def _sync_directory(path: Path) -> None: ...
   ```

   One comment covers the pair. In a larger group each remaining pair is still reported.

There is no autofix: the owner is a design decision.

## 4. Configuration

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `min_nodes` | integer | `30` | Smallest compared tree, in syntax nodes |
| `exclude` | list of patterns | `["**/tests/**", "**/test_*.py", "**/*_test.py", "**/conftest.py"]` | Files that are not compared |

## 5. Exceptions

Use the `SEPARATE` comment for one copy. Leave generated or vendored sources out with `exclude`, with the reason in a comment above the
setting.
