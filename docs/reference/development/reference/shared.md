# devkit_agt.features.shared

Find shared code before writing a second version: markers in the source, a map by topic and opt-in rules. Semantics: `CAP-HARN-shared-code`.

## Usage

```bash
uv run devkit shared map --for packages/app                          # topics with their symbols, functions per feature
uv run devkit shared map --for packages/app --topic paging           # the markers of one topic (repeatable)
uv run devkit shared map --for packages/app --functions              # unmarked Python function names of the package
uv run devkit shared map --for packages/app --functions features/plan
uv run devkit add harness:shared-code                                # the rules
```

`--for` is the directory the task works in, relative to the workspace root. It may not exist yet. The command also takes `-w/--workspace-root`,
`--format text|json` and the shared output options. It reads the source on every call and writes nothing.

## Output

```text
[SHARED_MAP: for=packages/app package=packages/app source=packages/app/src/app topics=1 symbols=1 functions=3]
[TOPIC: paging count=1 symbols=check_page]
[FEATURE: features/plan count=3]
[NEXT_CMD: uv run devkit shared map --for packages/app --topic <name>]
[NEXT_CMD: uv run devkit shared map --for packages/app --functions]
[SHARED: check_page topic=paging path=libs/core/src/core/paging.py line=14 summary="Validate list paging arguments"]
[USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
[NOT_WHEN: "adding a listing command that must cap the page size"]
[MODULE: features/plan/git.py functions="_revision fetch"]
```

- Without `--topic` and `--functions`: `TOPIC` and `FEATURE` lines. `FEATURE` and `MODULE` names are relative to `source`, which is
  `src/<name>` if every Python file outside the tests lies in it, `src` if they lie in several such directories, and otherwise the package.
- `--topic`: the three marker lines per symbol. `--functions`: `MODULE` lines, without test files and visible shared symbols. More than 1000 functions print
  the counts per directory instead.
- An `[OK: ...]` line says that no topic is configured or that the package has no Python file.

JSON: `for`, `configured`, `package`, `source`, `topics` (`name`, `symbols`), `features` (`path`, `count`), `notices`, with `--topic` also `symbols`
(`symbol`, `topic`, `kind`, `path`, `line`, `summary`, `use_when`, `not_when`), and with `--functions` also `modules` (`path`, `functions`),
`python` (`false`: the package has no Python file) and `too_many` (`true`: the limit left `modules` empty).

## Configuration

```toml
[tool.shared]
topics = ["files", "paging"]

[[tool.shared.paths]]
path = "libs/core/src"          # every task sees its symbols

[[tool.shared.paths]]
path = "frontend/src/ui"
for = "frontend"                # only tasks at or below this directory do
```

## Rules

| Rule | Severity | Reports |
| --- | --- | --- |
| `RULE-shared-marker` | `error` | A malformed marker, an unconfigured topic, a name that differs from the definition, an invalid `[tool.shared]`, a configured path that does not exist |
| `RULE-shared-marker-placement` | `warning` | A marker outside the configured paths, a name marked twice where one task sees both |
| `RULE-function-copy` | `warning` | Equal Python top-level functions without a `SEPARATE` comment, and a comment that no longer applies |

`uv run devkit rules explain <ID>` prints the guide and the settings of each.

## Error codes

Exit codes: `0` success, `2` an error. Warnings exit `0` (`1` under `--strict`).

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `SHARED_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `SharedConfigError` | `[tool.shared]` is malformed or names a path that does not exist. |
| `SHARED_TOPIC_UNKNOWN` | `ERROR` (`INPUT_ERROR`) | `TopicUnknownError` | `--topic` names no configured topic; the message lists them. |
| `SHARED_MARKER_INVALID` | `WARNING` | `MarkerInvalidWarning` | A marker is malformed or names an unconfigured topic. Its symbol is left out. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `ArgumentError` | `--for` lies outside the workspace, or `--functions` names no directory of the package. |

## Library

`MapShared().execute(root, target, topics=(), functions=None)` returns a `SharedMap`. `parse_markers(text, path)` returns the markers and the broken lines of one
file, and `shared_config(data)` checks a parsed configuration.
