# Shared Code

Reuse a behavior the repository holds instead of writing it again; separate code stays a normal result. Decide while planning
or, without a plan, before the first edit. If your brief carries the decision, follow it. If its symbol does not fit, stop and report.
In Adaptive work, sections 1 to 3 are recommendations, except that you ask the user where section 3 says so.

## 1. Find

1. Once per plan or task, run `uv run devkit shared map --for <directory>` for the directory the change works in, also one that
   does not exist yet. It prints the topics with their shared symbols, then the number of unmarked functions per feature.
2. For each topic the change touches, add `--topic <name>` (repeatable) and compare your task with `USE_WHEN` and `NOT_WHEN`.
3. If no topic covers a helper you would add, add `--functions` once. It names the Python functions of the package by file,
   private helpers of sibling features included. If it asks for a directory, pass `--functions <directory>`.
4. Open the source of each candidate and check its contract: input, result, errors and side effects.

If the command is unavailable, `.devkit/config.toml` has no `[tool.shared]` or `--functions` does not support the language, search
the repository for the behavior and its usual names instead and use the same table.

## 2. Decide

Decide once for each behavior whose second version would risk an inconsistent contract, such as file replacement, locking,
parsing, process execution, validation or a design system's picker. The first matching row applies:

| Situation | Decision |
| --- | --- |
| The symbol fits as it is and the new code may import it | `use` |
| The behavior fits and only the input or output form differs | `use`, with the conversion at the call site |
| The behavior exists where the new code may not import it, or a compatible addition serves both | `extend` |
| Anything else, or doubt about the contract | `separate`, with the contract difference |

- Record each decision with `path#symbol` and no line number in the plan or brief, or in your stated approach without one.
- A listed symbol grants no import across a declared dependency boundary. Change no requirement to fit one.

## 3. Move before reuse

`extend` is a task of its own that finishes before the work that uses it. If the move changes a published interface, crosses a
package boundary without a declared dependency or needs a new package, ask the user before the work starts, unless a
decision of the user in force already covers that change. Then name it and go on.

1. Move the helper to a module both callers may import, or make the compatible addition there. Move only what the task needs.
2. Keep the behavior, update every caller in the same change and run the tests of the previous callers.
3. Search for the old definition and remove what the move left behind. If the project selects the `harness:shared-code` preset,
   `uv run devkit rules check` also reports equal Python functions.
4. Use the shared symbol in the new code and leave no local copy as a stand-in.

## 4. Mark

A marker puts a symbol on the map. It stands directly above the definition and its decorators, in the language's comment syntax:

```python
# [SHARED: check_page topic=paging summary="Validate list paging arguments"]
# [USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
# [NOT_WHEN: "adding a listing command that must cap the page size"]
```

- Take `topic` from `[tool.shared]`, and name the reader's work in progress in `USE_WHEN` and `NOT_WHEN`. If the file lies outside
  the configured paths, add its path, with `for = "<directory>"` when only that directory may import it.
- A symbol qualifies if two features or packages import it outside tests, an agent unaware of it would write it again and a
  different version would cause a problem you can name. It also qualifies if an existing decision or published interface
  designates it for that use; cite that basis in the change. In doubt, leave it unmarked.

When a change merges copies of a behavior into one symbol, new or existing, for example to apply a sweep finding, and
`[tool.shared]` is configured, this table replaces those conditions. Deciding is required; marking is not.

| Decision | When |
| --- | --- |
| Mark | Code outside the current callers could need the behavior, and its author would not come across the symbol |
| Leave unmarked | Only the current callers can need it, the next author would edit the file that holds it, or a second version would do no harm |

In doubt, mark it if the copies came from different features or packages, otherwise leave it unmarked; an obvious name is no
reason to. Record the decision with a one-line reason in the commit message, and in the plan if there is one, such as
"`page` left unmarked: only the two listing commands in its file can need it".
