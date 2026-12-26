"""devkit-docs' project settings: the ``[tool.docs]`` table of ``.devkit/config.toml``.

devkit passes ``[tool.<name>]`` tables through unread, so devkit-docs owns this one.

```toml
[[tool.docs.namespaces]]   # a package of a monorepo with its own Living Spec under docs/packages/<name>/
name = "api"
path = "services/api"

[[tool.docs.evidence.sources]]   # a command writing the contract index of a suite pytest does not collect
name = "web"
command = ["npm", "run", "contract-index"]
capabilities = ["CAP-WEB-pages"]  # optional: it runs only for these capabilities, and its keys must name their rules

[tool.docs.models]   # the TLA+ checker the models of invariant documents run with
path = "~/.cache/devkit/tla2tools-1.7.4.jar"
version = "1.7.4"
sha256 = "<64 lower-case hex digits>"
```

Only the shape of ``evidence`` (a table whose only key is ``sources``, an array of tables) is checked here; each
entry is checked by ``devkit docs evidence`` and ``devkit docs show`` (``CAP-DOCS-contract-evidence``), so a source
typo never fails another reader. In the same way only ``models`` being a table is checked here; its content belongs to
``devkit docs model check`` and ``RULE-invariant-model`` (``CAP-DOCS-invariant-models``).

``template`` is the ``devkit.config_template`` extension: ``devkit config template`` writes this table into
``.devkit/config.toml`` as comments.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from devkit_core.core import is_safe_relpath
from devkit_dist.base.errors import ConfigError
from devkit_dist.features.project.models.templates import TemplateKey, TemplateTable
from devkit_dist.features.project.repositories.project import read_project_config

from devkit_docs.base.errors import DocsConfigError
from devkit_docs.features.documents.models.namespace import GLOBAL, NAMESPACE_NAME, PACKAGES_DIR, Namespace

TABLE = "docs"
KEYS = ("namespaces", "evidence", "models")


@dataclass(frozen=True)
class DocsConfig:
    """``namespaces`` the registry; ``evidence_sources`` the ``[[tool.docs.evidence.sources]]`` entries as written;
    ``models`` the ``[tool.docs.models]`` table as written, ``None`` without one."""

    namespaces: tuple[Namespace, ...] = field(default=())
    evidence_sources: tuple[dict[str, object], ...] = field(default=())
    models: dict[str, object] | None = None


def template() -> list[TemplateTable]:
    """``[tool.docs]`` for devkit's commented config template."""
    return [
        TemplateTable(
            (
                TemplateKey(
                    "name",
                    help=f"lowercase words joined by -, not {GLOBAL!r}; its Living Spec is {PACKAGES_DIR}/<name>/",
                    kind="string",
                    example="api",
                ),
                TemplateKey(
                    "path",
                    help="the package's workspace-relative source directory",
                    kind="string",
                    example="services/api",
                ),
            ),
            path=("namespaces",),
            help="A package of a monorepo with its own Living Spec; one table per package.",
            array=True,
        ),
        TemplateTable(
            (
                TemplateKey(
                    "name",
                    help="lowercase letters, digits and -, unique, not 'pytest'; reported as source=<name>",
                    kind="string",
                    example="web",
                ),
                TemplateKey(
                    "command",
                    help="the argument list run without a shell; it writes the contract index to DEVKIT_CONTRACT_INDEX",
                    kind="array of strings",
                    example=["npm", "run", "contract-index"],
                ),
                TemplateKey(
                    "setup",
                    help="one line naming how to make the source runnable, the fix when it fails or exits 69 (unavailable)",
                    kind="string",
                    example="npm ci",
                ),
                TemplateKey(
                    "capabilities",
                    help=(
                        "capability IDs its tests name; it runs only when a report or lookup selects one of them, "
                        "and a key outside them never counts; unset: it runs for every selection"
                    ),
                    kind="array of strings",
                    example=["CAP-WEB-pages"],
                ),
            ),
            path=("evidence", "sources"),
            help="An evidence source: a suite pytest does not collect whose tests name rules.",
            array=True,
        ),
        TemplateTable(
            (
                TemplateKey(
                    "path",
                    help="the checker file, workspace-relative or starting with ~/; devkit never downloads it",
                    kind="string",
                    example="~/.cache/devkit/tla2tools-1.7.4.jar",
                ),
                TemplateKey("version", help="the version of that file", kind="string", example="1.7.4"),
                TemplateKey(
                    "sha256",
                    help="the SHA-256 of that file, 64 lower-case hex digits",
                    kind="string",
                    example="936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88",
                ),
            ),
            path=("models",),
            help=(
                "The TLA+ checker for the models of invariant documents (devkit docs model check); all three keys "
                "are required. Unset: the project has no checker."
            ),
        ),
    ]


def read_docs_config(root: Path) -> DocsConfig:
    """The ``[tool.docs]`` table of the project at ``root``; defaults when absent."""
    return _docs_config(read_project_config(root).get("tool", {}))


def captured_docs_config(text: str | None) -> DocsConfig:
    """Validate the captured configuration without consulting the working tree."""
    try:
        config = tomllib.loads(text) if text is not None else {}
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"invalid config .devkit/config.toml: {exc}", target_files=[".devkit/config.toml"]) from exc
    return _docs_config(config.get("tool", {}))


def _docs_config(tool: object) -> DocsConfig:
    table = tool.get(TABLE, {}) if isinstance(tool, dict) else None
    if not isinstance(table, dict):
        raise DocsConfigError("config tool.docs: expected a table")
    unknown = sorted(set(table) - set(KEYS))
    if unknown:
        raise DocsConfigError(f"config tool.docs: unknown keys: {', '.join(unknown)}")
    models = table.get("models")
    if models is not None and not isinstance(models, dict):
        raise DocsConfigError("config tool.docs.models: expected a table")
    return DocsConfig(
        namespaces=_namespaces(table.get("namespaces", [])),
        evidence_sources=_evidence(table.get("evidence", {})),
        models=models,
    )


def _evidence(value: object) -> tuple[dict[str, object], ...]:
    """The source entries of ``[tool.docs.evidence]``; only the table's shape is checked."""
    if not isinstance(value, dict):
        raise DocsConfigError("config tool.docs.evidence: expected a table")
    unknown = sorted(set(value) - {"sources"})
    if unknown:
        raise DocsConfigError(f"config tool.docs.evidence: unknown keys: {', '.join(unknown)}")
    sources = value.get("sources", [])
    if not isinstance(sources, list) or not all(isinstance(entry, dict) for entry in sources):
        raise DocsConfigError("config tool.docs.evidence.sources: expected an array of tables")
    return tuple(sources)


def _namespaces(value: object) -> tuple[Namespace, ...]:
    if not isinstance(value, list):
        raise DocsConfigError("config tool.docs.namespaces: expected an array of tables")
    found: list[Namespace] = []
    for position, entry in enumerate(value):
        where = f"config tool.docs.namespaces[{position}]"
        if not isinstance(entry, dict) or set(entry) != {"name", "path"}:
            raise DocsConfigError(f"{where}: expected exactly the keys name and path")
        name, path = entry["name"], entry["path"]
        if not isinstance(name, str) or not NAMESPACE_NAME.match(name) or name == GLOBAL:
            raise DocsConfigError(f"{where}: name must be lowercase words joined by - and not {GLOBAL!r}, got {name!r}")
        if not isinstance(path, str) or not is_safe_relpath(path):
            raise DocsConfigError(f"{where}: path must be a workspace-relative directory, got {path!r}")
        if not is_safe_relpath(path, canonical=True):
            canonical = PurePosixPath(path).as_posix()
            raise DocsConfigError(
                f"{where}: path must be in canonical form (no ./, //, or trailing /), got {path!r}",
                fix=f"Write path = {canonical!r} in [[tool.docs.namespaces]] of .devkit/config.toml",
            )
        if any(other.name == name for other in found) or any(other.path == path for other in found):
            raise DocsConfigError(f"{where}: name {name!r} or path {path!r} is already registered")
        found.append(Namespace(name, path))
    return tuple(found)
