"""Viewer uses shared primitives and distribution project/CLI support.

It never imports devkit-development, so it stays independent of SDD models. Only the area use case imports ``devkit_docs``,
inside its functions, from the optional extra ``docs``; the base wheel requires no harness package
(``ADR-viewer-without-harness-dependency``, ``ADR-viewer-area-status-data-path``).
"""

from __future__ import annotations

import ast
import re
import subprocess
import sys
import tomllib
from pathlib import Path

PACKAGE = Path(__file__).parents[2]
SRC = PACKAGE / "src/devkit_viewer"
AREA = Path("features/browse/usecases/area.py")
DOCS = "devkit_docs"
ALLOWED = (
    "devkit_core.base",
    "devkit_core.core",
    "devkit_dist.adapters.cli",
    "devkit_dist.features.project.repositories",
    "devkit.advisory",
    "devkit_viewer",
    "click",
)


def _imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module)
    return names


def _module_level_imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module)
    return names


def _is_docs(name: str) -> bool:
    return name == DOCS or name.startswith(f"{DOCS}.")


def test_imports_stay_on_the_shared_core() -> None:
    offending = {
        f"{path.relative_to(SRC)}: {name}"
        for path in SRC.rglob("*.py")
        for name in _imports(path)
        if name.split(".")[0] not in sys.stdlib_module_names
        and not any(name == allowed or name.startswith(f"{allowed}.") for allowed in ALLOWED)
        and not (path.relative_to(SRC) == AREA and _is_docs(name))
    }
    assert not offending


def test_only_the_area_use_case_imports_devkit_docs_inside_its_functions() -> None:
    importers = {path.relative_to(SRC) for path in SRC.rglob("*.py") if any(map(_is_docs, _imports(path)))}
    assert importers == {AREA}
    assert not any(map(_is_docs, _module_level_imports(SRC / AREA)))


def test_base_requirements_name_no_harness_and_the_docs_extra_pins_the_workspace_version() -> None:
    project = tomllib.loads((PACKAGE / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    base = {re.split(r"[\s\[<>=!~;]", raw, maxsplit=1)[0].lower().replace("_", "-") for raw in project["dependencies"]}
    assert not base & {"devkit-docs", "devkit-agt", "devkit-development"}
    docs_version = tomllib.loads(
        (PACKAGE.parents[1] / "packages/devkit-docs/pyproject.toml").read_text(encoding="utf-8")
    )["project"]["version"]
    assert project["optional-dependencies"]["docs"] == [f"devkit-docs=={docs_version}"]


def test_importing_the_http_server_loads_no_devkit_docs_module() -> None:
    probe = (
        "import sys, devkit_viewer.features.browse.http.server\n"
        "print(sorted(m for m in sys.modules if m == 'devkit_docs' or m.startswith('devkit_docs.')))"
    )
    completed = subprocess.run([sys.executable, "-c", probe], check=True, capture_output=True, text=True)
    assert completed.stdout.strip() == "[]"


def test_browse_layers_do_not_import_transport_or_application_layers() -> None:
    feature = "devkit_viewer.features.browse."
    prohibited = {
        "models": {"repositories", "services", "usecases", "cli", "http"},
        "repositories": {"services", "usecases", "cli", "http"},
        "services": {"usecases", "cli", "http"},
        "usecases": {"cli", "http"},
    }
    violations = {
        f"{path.relative_to(SRC)}: {name}"
        for layer, forbidden in prohibited.items()
        for path in (SRC / "features/browse" / layer).rglob("*.py")
        for name in _imports(path)
        if name.startswith(feature) and name.removeprefix(feature).split(".")[0] in forbidden
    }
    assert not violations
