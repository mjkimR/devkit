# Architecture violations

The rule reads `.devkit/architecture.toml`, the root `pyproject.toml`, every
Python file under `<member>/src` of each `[tool.uv.workspace] members` match,
each member's `pyproject.toml`, the declared packages' sources and tests and
the location of every `bundle.toml`, and reports findings anywhere in the
workspace. It declares these
inputs (`**/*.py`, `**/pyproject.toml`, `**/bundle.toml`,
`.devkit/architecture.toml`), so a run with explicit targets that match none of
them, such as `lint-clean` on a documentation-only unit, skips it; full runs,
the commit gate and CI always run it.

Move modules to their owning feature and layer; update imports and entry-point
module paths together. Put shared contracts in base and execution in features.
Expose intentional cross-feature APIs through a facade or declare a narrow
public module in `.devkit/architecture.toml`. Resolve reverse dependencies by
moving a contract down or coordinating the operation in a usecase. Every feature
must declare permitted feature dependencies, using qualified feature names. The
actual import graph must remain acyclic; declaring both directions or using a
public facade does not make a cycle valid.

If a members pattern matches no member directory (a directory holding a
`pyproject.toml`), fix or remove the pattern; the rule reports it at its line
instead of scanning nothing.

A member's `[project]` `dependencies` and `optional-dependencies` may reach
only these roots; `[dependency-groups]` and imports are not checked:

| Member root | Allowed requirement roots |
| --- | --- |
| `libs/` | `libs/` |
| `packages/` | `libs/`, `packages/`, `bundles/`, `models/` |
| `bundles/` | `bundles/` |
| `extensions/` | unchecked |
| `tools/` | unchecked, except no `extensions/` member |

No member outside `extensions/` may require an `extensions/` member. A
requirement maps to the root of the member that provides it or, for a
non-member, to the root of its `[tool.uv.sources]` `path` (the member's own
sources first); a third-party name maps to nothing. If a requirement violates
the table, move the shared code down into an allowed root or invert the
dependency through an entry-point group; no declaration exempts a requirement.

The check parses regular, relative, nested, constant dynamic imports and module
path strings. It cannot infer computed dynamic paths or prove function behavior.
An exact import exception documents an existing mixed responsibility; it is
checked for continued use and must be removed when that responsibility is split.


Place package tests in `tests/{unit,integration,e2e}/` as needed and shared helpers
in `tests/support/`; root `conftest.py` and `__init__.py` are allowed. Keep embedded
rule tests beside their deployed rule. Executable bundle manifests belong at
`bundles/<name>/bundle/bundle.toml`; content-only layouts remain declared exceptions.

`__init__.py` may contain import/export control, dynamic loaders, lazy attributes
and other package management code. Business logic belongs in named layer modules.
The static check enforces import directions there but cannot distinguish package
management from business semantics; review that responsibility explicitly rather
than treating any function/class declaration as a violation.
