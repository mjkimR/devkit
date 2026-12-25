# [RULE-shared-marker, RULE-shared-marker-placement] Shared Symbol Markers

## 1. Overview

`devkit shared map` shows planners the symbols that carry a marker. A broken marker hides its symbol, and a stale one names
the wrong code. Two rules check every marker:

```python
# [SHARED: check_page topic=paging summary="Validate list paging arguments"]
# [USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
# [NOT_WHEN: "adding a listing command that must cap the page size"]
def check_page(limit: int, offset: int) -> None: ...
```

- **Phase and severity**: both `linter`. `RULE-shared-marker` reports conditions 1 to 3 as errors, `RULE-shared-marker-placement` conditions 4 and 5
  as warnings. Shipped by the `shared-code` preset of the `harness` bundle (`devkit add harness:shared-code`).
- **What is checked**: the comments of Python, Ruby, shell, JavaScript, TypeScript, Svelte, Vue, C#, Go, Java, Kotlin, Rust and Swift files
  outside `exclude`. Without `[tool.shared]` in `.devkit/config.toml` nothing is checked.
- **Not checked**: whether the text is accurate, and the name where no declaration is identified, as in Go or below `if True:`.

## 2. Cause of Violation

1. `Malformed marker: ...`: the three lines are not complete, in this order and directly above the definition or its decorators, or a field
   cannot be read. `SHARED` takes the name, `topic`, `summary` and an optional `kind`. Text is a JSON string.
2. `The topic <name> is not configured`: `topics` in `[tool.shared]` does not list it.
3. `The marker names <a> but stands above <b>`: the symbol was renamed, or the marker stayed behind. A `.svelte` marker carries the file name
   without extension.
4. `... lies outside the configured paths, so no map shows it`.
5. `<name> is also marked at <file>:<line>, and one task sees both`.

An invalid `[tool.shared]` table and a configured path that does not exist are errors at `.devkit/config.toml`, in every run. A run with explicit targets reports only the targeted files.

## 3. Remediation

- Correct the lines. If the symbol is no longer shared, remove all three.
- Add a topic only if no configured one fits. A topic names what the caller works on, not a technical layer.
- Limit a path with `for` when only one directory may import its symbols.

There is no autofix.

## 4. Configuration

Both rules take the same setting.

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `exclude` | list of patterns | `["**/tests/**", "**/test_*.py", "**/*_test.py", "**/conftest.py"]` | Files whose markers are not read |

```toml
[tool.shared]
topics = ["files", "paging"]

[[tool.shared.paths]]
path = "libs/core/src"

[[tool.shared.paths]]
path = "frontend/src/ui"
for = "frontend"
```

## 5. Exceptions

Leave generated or vendored sources out with `exclude`, with the reason in a comment above the setting.
