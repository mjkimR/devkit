"""Knowledge templates keep evidence separate from the project glossary."""

from __future__ import annotations

import pytest
from devkit_core.core.frontmatter import parse
from docs_support.bundle_text import BUNDLE, raw

from devkit_docs.utils.text import foreign_letters


@pytest.mark.parametrize(("template", "kind"), [("knowledge", "concept"), ("knowledge-glossary", "glossary")])
def test_knowledge_headers_and_evidence(template: str, kind: str) -> None:
    source = raw(f"templates/{template}.md")
    assert "Check internal and external sources alike" in source
    document = parse(source.replace("<Translated spelling, if any>", "피벗"))
    header = document.data
    assert header is not None
    assert set(header) == {"id", "type", "title", "summary", "when"}
    assert header["id"] == "KN-<slug>" and header["type"] == kind
    assert isinstance(header["when"], list) and header["when"]
    for value in (header["title"], header["summary"], *header["when"]):
        assert isinstance(value, str) and value.strip() and not foreign_letters(value)
    assert document.body.lstrip().startswith(f"# [{header['id']}] {header['title']}\n")
    lines = document.body.splitlines()
    assert "Equivalent: 피벗" in lines
    (evidence,) = [line for line in lines if line.startswith("Evidence: ")]
    assert evidence.split(" | ") == [
        "Evidence: `MAT-<slug>`",
        "<Passage>",
        "<Revision or unversioned>",
        "<YYYY-MM-DD>",
        "<Limits>",
    ]


def test_page_prompts_and_explicit_glossary_key() -> None:
    page = raw("templates/knowledge.md")
    for kind in ("concept", "method", "pattern", "standard", "case"):
        assert f"\n{kind}: " in page
    glossary = raw("templates/knowledge-glossary.md")
    entry = glossary.split("\n## <English name> {#<key>}\n")[1]
    labels = [line.split(":", 1)[0] for line in entry.splitlines() if line]
    assert labels == ["Definition", "Terms", "Equivalent", "When", "Evidence"]


def test_templates_are_listed_and_unseeded() -> None:
    assert "templates/{knowledge,knowledge-glossary}.md" in raw("AGENTS.md")
    assert not (BUNDLE / "seed/docs/reference/knowledge").exists()
