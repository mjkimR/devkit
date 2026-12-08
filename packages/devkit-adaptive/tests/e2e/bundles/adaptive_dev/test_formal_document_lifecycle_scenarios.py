"""Scripted formal-document maintenance under adaptive-dev using actual CLI, Git snapshots and source comparisons.

These scenarios execute author procedures; they do not claim autonomous semantic judgment. The spec suite covers
every role and docs root; adaptive-dev keeps one representative role on the same harness.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from docs_support.formal_lifecycle import ADAPTIVE, ROLES, composed_formal_maintenance, formal_exercise, formal_template


@pytest.fixture(scope="session")
def adaptive_template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return formal_template(tmp_path_factory, ADAPTIVE)


@pytest.mark.parametrize("docs_root", ["docs"])
@pytest.mark.parametrize(("directory", "prefix", "kind"), ROLES[:1])
def test_composed_formal_maintenance(
    tmp_path: Path, adaptive_template: Path, docs_root: str, directory: str, prefix: str, kind: str
) -> None:
    e = formal_exercise(adaptive_template, tmp_path / "consumer", ADAPTIVE)
    composed_formal_maintenance(e, docs_root, directory, prefix, kind)
