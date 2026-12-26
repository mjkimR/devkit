"""``[tool.docs]`` in devkit's commented config template reads back as ``read_docs_config``'s values."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_dist.features.project.services.config_template import check_tables, render_tool_template, uncomment
from docs_support.types import Write

from devkit_docs.base.errors import DocsConfigError
from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.repositories.config import DocsConfig, read_docs_config, template
from devkit_docs.features.invariant_models.models.pin import checker_pin


def test_the_template_renders() -> None:
    assert [table.path for table in check_tables(template())] == [("namespaces",), ("evidence", "sources"), ("models",)]


def test_an_absent_table_has_no_namespaces(workspace: Path) -> None:
    assert read_docs_config(workspace) == DocsConfig()


def test_uncommented_examples_are_valid(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", uncomment(render_tool_template("docs", template())))
    config = read_docs_config(workspace)
    assert config.namespaces == (Namespace("api", "services/api"),)
    assert config.evidence_sources == (
        {
            "name": "web",
            "command": ["npm", "run", "contract-index"],
            "setup": "npm ci",
            "capabilities": ["CAP-WEB-pages"],
        },
    )
    assert config.models is not None
    assert checker_pin(config.models).version == "1.7.4"


@pytest.mark.contract("CAP-DOCS-invariant-models#invalid-pin")
def test_only_the_shape_of_the_models_table_is_checked(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", "[tool.docs.models]\npath = 1\nother = 2\n")
    assert read_docs_config(workspace).models == {"path": 1, "other": 2}
    write(".devkit/config.toml", '[tool.docs]\nmodels = "x"\n')
    with pytest.raises(DocsConfigError, match=r"tool\.docs\.models: expected a table"):
        read_docs_config(workspace)
