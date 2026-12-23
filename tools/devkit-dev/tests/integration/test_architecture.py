"""Run the bundled structure rule against the repository's single declaration."""

import ast
from pathlib import Path

import pytest
from devkit_dev.bundle.rules.architecture.rule import inspect_architecture, workspace_members


def member_sources(root: Path) -> list[Path]:
    """The ``src/`` directories of every workspace member; a members pattern matching nothing fails the test."""
    patterns = workspace_members(root)
    assert patterns, "root pyproject.toml declares no [tool.uv.workspace] members"
    empty = [pattern for pattern, members in patterns.items() if not members]
    assert not empty, f"workspace members patterns match no directory: {empty}"
    return [member / "src" for members in patterns.values() for member in members if (member / "src").is_dir()]


def test_repository_architecture() -> None:
    root = Path(__file__).resolve().parents[4]
    findings = inspect_architecture(root)
    assert not findings, "\n".join(f"{path}:{line}: {message}" for path, line, message in findings)


def test_repository_usecase_boundaries() -> None:
    from importlib import import_module

    rule = import_module("devkit_dev.bundle.rules.usecase-boundaries.rule")
    root = Path(__file__).resolve().parents[4]
    findings = rule.inspect_usecases(root)
    assert not findings, "\n".join(f"{path}:{line}: {message}" for path, line, message in findings)


def test_workspace_modules_use_shared_logger() -> None:
    root = Path(__file__).resolve().parents[4]
    violations: list[str] = []
    for py_file in (path for source in member_sources(root) for path in source.rglob("*.py")):
        if py_file.name == "logs.py" or "devkit_cli" in py_file.parts:
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "getLogger"
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "logging"
                and node.args
                and isinstance(node.args[0], ast.Name)
                and node.args[0].id == "__name__"
            ):
                violations.append(f"{py_file.relative_to(root)}:{node.lineno}")
    assert not violations, f"Workspace modules must use devkit_core.core.logs.get_logger(__name__): {violations}"


def _direct_output(tree: ast.AST) -> list[int]:
    """Lines of ``print()``, ``click.echo``/``secho`` calls and ``sys.stdout``/``sys.stderr`` references."""
    lines: list[int] = []
    for node in ast.walk(tree):
        if (
            (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print")
            or (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and (node.value.id, node.attr)
                in {("sys", "stdout"), ("sys", "stderr"), ("click", "echo"), ("click", "secho")}
            )
            or (
                isinstance(node, ast.ImportFrom)
                and node.module == "click"
                and {"echo", "secho"} & {a.name for a in node.names}
            )
        ):
            lines.append(node.lineno)
    return lines


@pytest.mark.contract("CAP-HARN-command-mount#libraries-never-print")
def test_development_and_docs_libraries_write_no_output_outside_command_adapters() -> None:
    root = Path(__file__).resolve().parents[4]
    scanned = 0
    violations: list[str] = []
    for package in (
        "devkit-development/src/devkit_spec",
        "devkit-development/src/devkit_adaptive",
        "devkit-docs/src/devkit_docs",
    ):
        for py_file in (root / "packages" / package).rglob("*.py"):
            parts = py_file.relative_to(root / "packages" / package).parts
            if "cli" in parts or "adapters" in parts or "tests" in parts or py_file.name == "cli.py":
                continue  # command adapters write through devkit_dist.adapters.cli
            scanned += 1
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
            violations.extend(f"{py_file.relative_to(root)}:{line}" for line in _direct_output(tree))
    assert scanned > 50
    assert not violations, violations
