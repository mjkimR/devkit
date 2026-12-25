"""Steering documents in the ``development`` bundle: the role contracts load the SDD context, and the development bundle names the
moved glossary paths (SPEC-foundation-documents). The ``docs`` bundle's steering guidance is tested in
``devkit-docs``."""

from __future__ import annotations

import pytest
from spec_support.bundle_text import BUNDLE, text

# Every spec subagent contract and spec role file (``CAP-HARN-agent-guidance#context-first``).
ROLES = sorted(
    [
        *(f"subagents/{path.name.removesuffix('.jinja')}" for path in (BUNDLE / "subagents").glob("*.md*")),
        *(f"roles/{path.name}" for path in (BUNDLE / "roles").glob("*.md")),
    ]
)
OLD_PATHS = ("docs/glossary.md", "docs/glossary.yaml", "../glossary.md")


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.contract("CAP-HARN-agent-guidance#context-first")
def test_every_role_contract_loads_the_spec_context(role: str) -> None:
    contract = text(role)
    assert "`uv run devkit get-context development`" in contract
    assert ".devkit/managed/development/context/sdd.md" in contract
    assert ".devkit/managed/development/AGENTS.md" not in contract


def _sources() -> list[str]:
    return sorted(
        path.relative_to(BUNDLE).as_posix()
        for path in BUNDLE.rglob("*")
        if path.is_file()
        and "tests" not in path.relative_to(BUNDLE).parts
        and "__pycache__" not in path.parts
        and path.suffix in {".md", ".jinja", ".toml", ".yaml"}
    )


@pytest.mark.parametrize("source", _sources())
def test_no_bundle_source_names_the_old_glossary_path(source: str) -> None:
    content = (BUNDLE / source).read_text()
    assert not [old for old in OLD_PATHS if old in content]


@pytest.mark.parametrize(
    "source",
    [
        "skills/spec-sync/SKILL.md",
        "playbooks/adr-consolidation/SKILL.md",
        "playbooks/brownfield-adoption/references/migration.md",
        "rules/proposal_boundaries/guide.md",
    ],
)
def test_the_glossary_guidance_names_the_steering_path(source: str) -> None:
    assert "`docs/reference/background/glossary.md`" in text(source)
