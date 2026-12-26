"""Steering documents in the ``docs`` bundle guidance: the manifest's context directory, the constitution item, the
seeded steering glossary, the moved glossary paths (SPEC-foundation-documents) and the namespace steering directories
``docs/packages/<name>/reference/background/`` beside ``docs/reference/background/``."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest
from devkit_core.core import frontmatter
from distsupport.guidance import assert_rule
from docs_support.bundle_text import flat, raw, text

from devkit_docs.utils.text import foreign_letters

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_docs/bundles/docs/bundle"


def _items(markdown: str) -> list[str]:
    return markdown.split("\n- ")


def test_the_constitution_item_names_both_directories_and_the_for_request() -> None:
    items = [item for item in _items((BUNDLE / "AGENTS.md").read_text()) if "`docs/reference/background/`" in item]
    assert len(items) == 1, items
    assert_rule(items[0], "`docs/packages/<name>/reference/background/`", "registered namespace", "working directory")
    assert_rule(items[0], "`documents_elsewhere`", "other packages", "background directories")
    assert_rule(items[0], "`documents_elsewhere`", "`uv run devkit get-context docs --for <dir>`")


def test_living_spec_writing_sends_package_background_to_the_namespace_directory() -> None:
    body = (BUNDLE / "instructions/living-spec-writing.md").read_text()
    section = body[body.index("## Steering documents") : body.index("## Glossary")]
    assert_rule(section, "package background", "`docs/packages/<name>/reference/background/`", "registered namespace")
    glossary = body[body.index("## Glossary") :]
    assert_rule(glossary, "`docs/packages/<name>/reference/background/glossary.md`")
    assert_rule(glossary, "namespace's", "`reference/background/glossary.yaml`")
    assert_rule(glossary, "read together with the root glossary", "package redefinition", "package's documents only")
    assert_rule(glossary, "`docs/packages/<name>/glossary.md`", "move", "merge", "English `summary`")
    assert_rule(glossary, "never copy the global glossary")


def test_the_steering_rule_guide_names_both_directories_and_the_glossary_findings() -> None:
    guide = (BUNDLE / "rules/steering_documents/guide.md").read_text()
    assert_rule(
        guide, "`docs/reference/background/`", "`docs/packages/<name>/reference/background/`", "one directory at a time"
    )
    assert_rule(guide, "optional `glossary.md`", "`glossary.yaml`", "`ux-objects.md`")
    assert_rule(guide, "legacy `docs/packages/<name>/glossary.md`", "manual move/merge")
    assert "unregistered" in guide
    reference = (BUNDLE / "rules/document_reference/guide.md").read_text()
    assert_rule(
        reference, "Background files", "`docs/reference/background/`", "`docs/packages/<name>/reference/background/`"
    )


def test_ux_objects_are_optional_local_rows_read_with_global_rows() -> None:
    guide = (BUNDLE / "instructions/ux-writing.md").read_text()
    assert_rule(
        guide,
        "namespace UX",
        "root register together with",
        "`docs/packages/<name>/reference/background/ux-objects.md`",
    )
    assert_rule(guide, "namespace-specific object rows", "namespace register", "shared object rows", "root register")
    assert_rule(guide, "only when local rows are needed", "never copy")
    assert_rule(guide, "link and coverage rules do not parse", "object registers")


def test_seed_ux_creates_only_registers_with_needed_rows() -> None:
    guide = (BUNDLE / "seed/docs/behavior/ux/README.md").read_text()
    assert_rule(guide, "`docs/reference/background/ux-objects.md`", "created only when shared rows are needed")
    assert_rule(
        guide,
        "existing root",
        "`docs/packages/<name>/reference/background/ux-objects.md`",
        "only for needed local rows",
    )


def test_a_planned_marker_is_bare_and_names_no_work() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: the docs bundle writes a bare `[planned]`; an argument is a malformed
    marker whose ID is no reference."""
    for relative in ("AGENTS.md", "instructions/capability-writing.md", "templates/capability.md"):
        content = (BUNDLE / relative).read_text()
        assert "[planned: <work ID>]" not in content and "[planned: PROP-<slug>]" not in content, relative
        assert "[planned]" in content, relative
    writing = (BUNDLE / "instructions/capability-writing.md").read_text()
    assert_rule(
        writing, "bare `[planned]`", "name no work item", "`[planned: <id>]` is a malformed marker", "no reference"
    )
    guide = (BUNDLE / "rules/document_reference/guide.md").read_text()
    assert_rule(guide, "planned markers", "names no document", "no reference", "neither reports nor rewrites")
    assert "never\n  reported, so a missing or ended work item" not in guide


def test_the_manifest_declares_the_steering_directory() -> None:
    manifest = tomllib.loads((BUNDLE / "bundle.toml").read_text())
    assert manifest["context_documents"] == "docs/reference/background"
    core = manifest["presets"]["core"]["assets"]
    assert "steering-documents" in core
    assert any(asset["id"] == "steering-documents" and asset["kind"] == "rule" for asset in manifest["assets"])


def test_the_constitution_names_the_list_and_its_trigger() -> None:
    constitution = raw(BUNDLE / "AGENTS.md")
    lines = [line for line in constitution.split("\n- ") if "`docs/reference/background/`" in line]
    assert len(lines) == 1, lines
    assert_rule(lines[0], "`devkit get-context docs`", "lists", "title", "summary", "`documents`")
    assert_rule(lines[0], "read", "body", "before", "naming", "decision", "summary")


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_the_seed_holds_the_steering_glossary_and_no_root_copy() -> None:
    seed = BUNDLE / "seed/docs"
    assert not (seed / "glossary.md").exists() and not (seed / "glossary.yaml").exists()
    assert (seed / "reference/background/glossary.yaml").is_file()
    parsed = frontmatter.parse(raw("seed/docs/reference/background/glossary.md"))
    assert parsed.data is not None and set(parsed.data) == {"title", "summary"}
    summary = parsed.data["summary"]
    assert isinstance(summary, str) and not foreign_letters(summary) and len(summary) <= 300
    assert "| Term | Definition | Owner | Avoid | Code identifiers |" in parsed.body
    assert sorted(path.name for path in (seed / "reference/background").iterdir()) == ["glossary.md", "glossary.yaml"]
    assert "`../../reference/background/glossary.md`" in raw("seed/docs/system/architecture/README.md")
    assert "**`reference/background/`**" in raw("seed/docs/README.md") and "`glossary.md`" in raw("seed/docs/README.md")


@pytest.mark.parametrize(
    "source",
    [
        "instructions/living-spec-writing.md",
        "instructions/architecture-writing.md",
        "rules/document_reference/guide.md",
        "rules/id_convention/guide.md",
    ],
)
def test_the_glossary_guidance_names_the_steering_path(source: str) -> None:
    assert "`docs/reference/background/glossary.md`" in text(source)


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_living_spec_writing_defines_steering_documents() -> None:
    body = raw("instructions/living-spec-writing.md")
    section = flat(body[body.index("## Steering documents") : body.index("## Glossary")])
    assert "`docs/reference/background/`" in section and "no `id`" in section
    # The rule guide owns placement, caps and checks; the instruction keeps the authoring essence and points to it.
    assert "`devkit rules explain RULE-steering-documents`" in section
    guide = flat(raw("rules/steering_documents/guide.md"))
    assert (
        "`docs/reference/background/` holds project-wide background" in guide
        and "background files carry no id" in guide
    )
    assert "behavior goes in capabilities and evidence in materials" in guide
    seed = flat(raw("seed/docs/README.md"))
    for source in (guide, seed):
        assert "docs/direction/steering/" in source and "in full" in source and "README.md" in source
    assert "Read the body before a decision its summary covers" in guide
    assert "Use background summaries to choose which bodies to read" in seed


def test_project_direction_is_free_prose_with_optional_scoped_values() -> None:
    assert_rule(raw("AGENTS.md"), "`docs/direction/steering/`", "living-spec-writing")
    section = raw("instructions/living-spec-writing.md").split("## Steering documents")[1].split("## Glossary")[0]
    assert_rule(section, "directly", "ID-free", "no header", "access.md", "keyboard")
    assert_rule(section, "direction/steering/<area>/", "one key per root", "exact project passage", "project grant")
    assert_rule(section, "Intent", "adopts no scope", "fence literal declaration examples")
    before, example = section.split("```text", 1)
    example, after = example.split("```", 1)
    assert "Choice: #access" in example and "Choice:" not in before + after
