---
id: PLAN-shared-code-catalog
spec: SPEC-shared-code-catalog
---

# Technical Plan: `SPEC-shared-code-catalog` Find and reuse shared code through source markers and a topic map

## 1. Constitution & Invariant Review

- `ADR-shared-code-map` and `ADR-function-copy-check` are accepted and hold the direction. No other ADR changes.
- `ARCH-05-2-components`: `shared` is a feature of `devkit-agt` with `cli`, `usecases`, `services`, `repositories` and `models`. It needs an entry in the
  component table and in `.devkit/architecture.toml`.
- `ARCH-05-3-command-plugins`: the command mounts through `devkit.commands`, and `HARNESS_COMMANDS` names it.
- `ARCH-08-1-agent-output`: `USE_WHEN` and `NOT_WHEN` are output kinds of their own. `WHEN` stays reserved for stderr.
- `ADR-cli-leaf-pruning`: `map` is the only leaf.
- `CAP-DIST-essential-bundle`: the sweep skill names no tool outside its bundle.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `devkit_agt.features.shared` | New: marker grammar, configuration, scan, map and command |
| `harness` bundle | New rule folders `shared_marker` (two rules, one severity each) and `function_copy`, preset `shared-code` |
| `devkit_dist.cli` | `HARNESS_COMMANDS` gains `shared` |
| `development` bundle | New `context/shared-code.md` and links to it |
| `essential` bundle | Three questions in the cleanup checklist |
| This repository | `[tool.shared]`, preset, markers, five merged or explained groups |

**Deviation from the target docs**: the feature `shared` also depends on `devkit_agt.features.rules`, for `WorkspaceCache`. A file scan of its own would repeat its
handling of ignored files, pinned copies, symlinks and name normalization. `rules` never imports `shared`, so no cycle arises. The two rules reach the parser as
deployed bundle content through public modules of `shared`.

Reuse decisions: `use` `WorkspaceCache.find_files` and `get_python_ast` for discovery and parsing, `use` `read_project_config` for the table, `use` `sentinel` and
`fields_line` for output, `use` `FileFactsDescriptor` for the per-file facts of the copy check.

## 3. Component & Interface Design

```text
cli.py -> usecases/map.py -> repositories/scan.py -> models/marker.py
                          -> services/visibility.py    models/config.py
rules/shared_marker/rule.py  -> models/marker.py, models/config.py
rules/function_copy/rule.py  -> models/marker.py (field grammar), equality.py
```

```python
# models/marker.py
@dataclass(frozen=True)
class Marker:
    symbol: str; topic: str; kind: str | None; summary: str
    use_when: str; not_when: str; line: int; declared: str | None

@dataclass(frozen=True)
class MarkerProblem:
    line: int; message: str

def parse_markers(text: str, path: str) -> tuple[list[Marker], list[MarkerProblem]]: ...
def parse_fields(body: str) -> tuple[str, dict[str, str]]: ...   # "<name> key=value ..."; ValueError names the defect

# models/config.py
@dataclass(frozen=True)
class SharedPath:
    path: str; target: str | None        # the key `for`
@dataclass(frozen=True)
class SharedConfig:
    topics: tuple[str, ...]; paths: tuple[SharedPath, ...]
def shared_config(data: Mapping[str, Any]) -> SharedConfig | None: ...   # None without [tool.shared]
```

- **Comment syntax**: `#` for Python and shell, `//` for JavaScript, TypeScript, Svelte, Vue, Go, Rust, Java, Kotlin, Swift and C#. Files with another suffix are not scanned.
  A Python file counts only real comment tokens, so a marker inside a string is no marker.
- **Declared name**: the first line after the marker that is neither a comment nor part of a decorator is matched against a declaration pattern per language. No match
  gives `declared=None`.
- **Source base**: `src/<package>` when `src/` holds exactly one directory with Python files, else `src`, else the package directory. `FEATURE` and `MODULE` names are
  relative to it, and `SHARED_MAP` prints it as `source=`. `--functions <directory>` takes such a name or a workspace path.
- **Grouping**: `features/<name>` below the base, else the first directory, else `.`.
- **Unmarked** means that no visible topic shows the symbol. A symbol that is marked for another directory stays in the function names.
- **JSON**: `{for, package, source, topics: [{name, symbols: [...]}], features: [{path, count}], modules: [{path, functions}], notices}`.

| Code | Exit | When |
| --- | --- | --- |
| `SHARED_CONFIG_INVALID` | 2 | The table is malformed or names a path that does not exist |
| `SHARED_TOPIC_UNKNOWN` | 2 | `--topic` names no configured topic |
| `SHARED_MARKER_INVALID` | 0, warning | A marker is malformed or has an unconfigured topic |

**Equality** (`function_copy/equality.py`): dump a copy of the tree without name, decorators, docstring and annotations, with parameters and assigned local names replaced by
their order of appearance. Names declared `global` or `nonlocal` count as outside names. Facts per function: name, line, node count, digest and `SEPARATE` comments. The digest does not
depend on `min_nodes`, so the setting needs no new extraction.

## 4. Storage & State Management

The marker in the source is the only record. The map writes nothing. The copy check uses the disposable facts cache of the rules engine.

## 5. Error Handling & Edge Cases

- A file that does not parse is left out of both the function names and the copy check. The linter of the language reports it.
- An undecodable byte in a file does not stop the scan.
- A nested package below the target package is not part of it.
- An invalid `[tool.shared]` table is one error of `RULE-shared-marker` at `.devkit/config.toml`.
- Methods, nested functions and classes are not compared.

## 6. Verification & Test Plan

| Scenarios | Evidence |
| --- | --- |
| AC-01 to AC-05 | Unit tests of the grammar and the configuration, integration tests of the command on small repositories |
| AC-06 to AC-08 | The rules' own tests, including targets, inputs and settings |
| AC-09 | A test that selects the bundle with and without the preset |
| AC-10 | The existing test of `HARNESS_COMMANDS` and `just test-dist` |
| AC-11, AC-12 | The bundle's link and reference checks, and a read of each changed file |
| AC-13 | `devkit rules check`, the map on four packages with its token count, and the marker decision list in the final report |

Before completion: `just lint-check`, `just check`, `just rules-check`, `just test-affected`, `just test-dist`.
