"""Explicit glossary keys, citation offsets and repository-wide lookup."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from devkit_docs.base.errors import DuplicateEntryError, DuplicateIdError, UnresolvedEntryError, UnresolvedIdError
from devkit_docs.features.documents import Document, DocumentIndex, Kind, body_references, parse_document
from devkit_docs.features.documents.models.ids import is_knowledge_topic, split_citation, split_entry
from devkit_docs.features.documents.models.model import KnowledgeEntry
from devkit_docs.features.documents.repositories.memo import decode_entry, digest, encode_entry

_PATH = "docs/reference/knowledge/animation/glossary.md"
_HEADER = "---\nid: KN-sprites\ntype: glossary\naliases: [KN-old]\n---\n# [KN-sprites] Sprites\n"


def _parse(body: str, *, path: str = _PATH, header: str = _HEADER) -> Document:
    document = parse_document(path, header + body)
    assert document is not None
    return document


def test_entry_extents_follow_unfenced_headings_including_invalid_ones() -> None:
    body = (
        "## Pivot {#pivot}\n"
        "### Context\n"
        "~~~md\n## Fenced {#fenced}\n~~~\n"
        "<!--\n## Hidden {#hidden}\n-->\n"
        " ## Indented {#indented}\n"
        "## Missing\n"
        "## Invalid {#42-bad}\n"
        "## {#empty}\n"
        "## Frame origin {#origin}\n"
        "Definition: Top-left corner.\n"
    )
    doc = _parse(body)
    assert doc.kind is Kind.KNOWLEDGE and doc.topic == "animation" and doc.rules == ()
    assert doc.entries == (
        KnowledgeEntry("pivot", "Pivot", 7, 15),
        KnowledgeEntry(None, "Missing", 16, 16),
        KnowledgeEntry("42-bad", "Invalid", 17, 17),
        KnowledgeEntry("empty", "", 18, 18),
        KnowledgeEntry("origin", "Frame origin", 19, 20),
    )
    assert [entry.valid for entry in doc.entries] == [True, False, False, False, True]
    assert _parse(body.rstrip()).entries == doc.entries
    assert _parse(body, header=_HEADER.replace("glossary", "concept")).entries == ()
    assert _parse(body, header="---\nid: UC-a\ntype: glossary\n---\n").entries == ()


@pytest.mark.parametrize("key", ["pivot", "", "BAD Name", "two--words", "2-name", "foo#again"])
def test_written_fragment_keeps_exact_offsets_and_stays_out_of_rule_ids(key: str) -> None:
    address = f"KN-sprites#{key}"
    assert split_entry(address) == ("KN-sprites", key)
    assert split_citation(address) is None
    text = f"피벗 `{address}`\r\n[{address}] and `KN-sprites` and `INV-name#rule`"
    refs = body_references(text, path="README.md")
    assert [ref.bracket for ref in refs] == [False, True, False, False]
    for ref in refs[:2]:
        assert ref.rule is ref.rule_end is None
        assert ref.entry == ref.to_dict()["entry"] == key
        assert text[ref.start : ref.end] == ref.target == "KN-sprites"
        assert text[ref.start : ref.entry_end] == address
    assert (refs[0].line, refs[0].column, refs[1].line, refs[1].column) == (1, 5, 2, 2)
    assert refs[2].entry is refs[2].entry_end is refs[2].rule is None
    assert refs[3].entry is None and refs[3].rule == "rule"


@pytest.mark.parametrize("key", ["[pivot]", "pivot]", "pi`vot", "pi\nvot"])
def test_lookup_keeps_the_whole_key_even_with_markdown_delimiters(key: str) -> None:
    assert split_entry(f"KN-sprites#{key}") == ("KN-sprites", key)
    refs = body_references(f"`KN-sprites#{key}`", path="README.md")
    assert [r.entry for r in refs] == (["pi"] if "`" in key else [])


def test_entry_prose_obeys_existing_exclusions() -> None:
    text = "~~[KN-g#x]~~ [KN-g#x](url) ``KN-g#x`` `UC-x#x`\n<!-- `KN-g#x` -->\n```\n[KN-g#x]\n```\n"
    assert not body_references(text, path="README.md")


def test_knowledge_related_is_a_typed_list_and_keeps_quotes() -> None:
    header = "---\nid: KN-frames\nrelated: ['KN-sprites']\n---\n"
    doc = _parse("", header=header)
    (ref,) = doc.references
    assert (ref.target, ref.field, ref.line) == ("KN-sprites", "related", 3)
    assert header[ref.start : ref.end] == "'KN-sprites'"
    assert _parse("", header=header.replace("['KN-sprites']", "KN-sprites")).issues
    other = _parse("", header=header.replace("KN-frames", "UC-frames"))
    assert not other.references and not other.issues


def test_alias_lookup_and_refs_are_scoped_to_the_exact_key(tmp_path: Path) -> None:
    index = DocumentIndex(tmp_path)
    sprite = _parse("## Renamed pivot {#pivot}\n`MAT-demo`\n## Origin {#origin}\n`MAT-other`\n")
    machine = _parse(
        "## Pivot {#pivot}\n",
        path="docs/packages/materials/reference/knowledge/equipment/glossary.md",
        header="---\nid: KN-tools\ntype: glossary\n---\n",
    )
    source = _parse(
        "`KN-sprites#pivot` [KN-old#pivot] `KN-sprites` `KN-sprites#origin` `KN-tools#pivot`",
        path="docs/guide.md",
        header="---\nid: UC-guide\n---\n",
    )
    for doc in (sprite, machine, source):
        index.add(doc)
    parent, entry, alias = index.lookup_entry("KN-old#pivot")
    assert (parent, entry.name, alias) == (sprite, "Renamed pivot", "KN-old")
    assert index.entry_id(parent, entry) == "KN-sprites#pivot"
    assert index.lookup_entry("KN-tools#pivot")[0].topic == "equipment"
    assert index.incoming(parent.id) == {source.id: source.references[:4]}
    assert index.entry_incoming(parent, entry.key) == {source.id: source.references[:2]}
    assert index.entry_outgoing(parent, entry) == {"MAT-demo": [sprite.references[0]]}
    with pytest.raises(UnresolvedEntryError) as error:
        index.lookup_entry("KN-tools#origin")
    assert error.value.fix is not None
    assert error.value.input_error and "docs show KN-tools" in error.value.fix


def test_document_failures_take_precedence_over_bad_or_repeated_keys(tmp_path: Path) -> None:
    index = DocumentIndex(tmp_path)
    with pytest.raises(UnresolvedIdError):
        index.lookup_entry("KN-sprites#")
    index.add(_parse("## First {#pivot}\n## Second {#pivot}\n## Invalid {#1-x}"))
    with pytest.raises(DuplicateEntryError) as error:
        index.lookup_entry("KN-old#pivot")
    assert error.value.target_files == (f"{_PATH}:7", f"{_PATH}:8")
    assert not error.value.input_error
    with pytest.raises(UnresolvedEntryError):
        index.lookup_entry("KN-sprites#1-x")
    other = "docs/packages/equipment/reference/knowledge/arms/glossary.md"
    index.add(_parse("## Another {#pivot}", path=other))
    with pytest.raises(DuplicateIdError) as duplicate:
        index.lookup_entry("KN-sprites#")
    assert duplicate.value.target_files == (_PATH, other)


def test_topics_reserve_only_the_exact_materials_name() -> None:
    assert all(map(is_knowledge_topic, ("materials-1", "2d", "render-3d")))
    assert not any(map(is_knowledge_topic, ("materials", "", "1-d", "bad--name", "한글", "A", "a_1")))


def test_memo_preserves_entries_invalid_keys_and_fragment_offsets() -> None:
    body = "## Pivot {#pivot}\n`MAT-source` [KN-tools#Bad Key] `KN-old#`\n## Invalid\n"
    document = _parse(body)
    stored = json.loads(json.dumps(encode_entry(digest(_HEADER + body), document)))
    assert decode_entry(_PATH, stored) == document
