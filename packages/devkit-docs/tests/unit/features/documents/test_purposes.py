"""Purpose ancestry is evidence for the page, independent of the selection and its consumers."""

from __future__ import annotations

from pathlib import Path

from devkit_docs.features.documents.repositories.choices import source
from devkit_docs.features.documents.repositories.index import DocumentIndex
from devkit_docs.features.documents.services.choices import Choice, ChoiceReader
from devkit_docs.features.documents.services.purposes import Purpose, purposes

_GLOBAL = "docs/direction/intents"
_SHOP = "docs/packages/shop/direction/intents"
_PRIORITY = "\n## Priority\nKeep checkout accessible."


def _reader(texts: dict[str, str]) -> ChoiceReader:
    sources = [item for path, text in texts.items() if (item := source(path, text, None))]
    return ChoiceReader(DocumentIndex(Path()), texts, sources)


def _select(reader: ChoiceReader, name: str) -> Choice:
    item = reader.resolve(name)
    row = Choice("checkout", item.namespace, "shop/adaptive", item.passage("#priority"), item.path, "basis")
    reader.rows.add(row)
    return row


def _record(*parents: str) -> str:
    return "## Purpose\n" + "\n".join(f"Advances: global/intent/{name}" for name in parents) + _PRIORITY


def test_complete_diamond_and_chain_with_independent_pages() -> None:
    links = {
        "cart": ("price", "access"),
        "price": ("common",),
        "access": ("common",),
        "common": ("d",),
        "d": ("e",),
        "e": ("f",),
        "f": (),
    }
    texts = {f"{_GLOBAL}/shop/{name}.md": _record(*parents) for name, parents in links.items()}
    texts[f"{_GLOBAL}/shop/common.md"] = "Scope: explicit\n" + texts[f"{_GLOBAL}/shop/common.md"]
    texts[f"{_GLOBAL}/shop/other.md"] = _record("missing", "f")
    texts[f"{_GLOBAL}/shop/unselected.md"] = _record("absent")
    reader = _reader(texts)
    cart = _select(reader, "global/intent/cart")
    other = _select(reader, "global/intent/other")
    access = _select(reader, "global/intent/access")
    edges = purposes(reader, [cart])
    assert [(edge.child, edge.parent) for edge in edges] == sorted(
        (f"global/intent/{child}", f"global/intent/{parent}") for child, parents in links.items() for parent in parents
    )
    assert len(edges) == 7
    (warning,) = reader.problems.values()
    assert warning.code == "DOCS_CHOICES_INCOMPLETE"
    assert "other.md:2" in warning.message and "global/intent/missing" in warning.message
    assert purposes(reader, [cart, access]) == edges
    assert len(purposes(reader, [access])) == 4
    assert [edge.parent for edge in purposes(reader, [other])] == ["global/intent/f"]
    assert purposes(reader, []) == []
    assert reader.rows == {cart, other, access} and not reader.consumers
    assert list(reader.problems) == [warning.message]


def test_stable_owner_and_fresh_coordinates_after_edit_and_area_move() -> None:
    before = f"{_SHOP}/cart/keyboard.md"
    after = f"{_SHOP}/access/keyboard.md"
    parent = f"{_GLOBAL}/access/goal.md"
    key = "shop/intent/keyboard"
    original = _reader({before: _PRIORITY, parent: _PRIORITY})
    old = _select(original, key)
    assert not purposes(original, [old])

    edited = _reader({before: _record("goal"), parent: _PRIORITY})
    moved = _reader({after: _record("goal"), parent: _PRIORITY})
    for reader, path in ((edited, before), (moved, after)):
        row = _select(reader, key)
        assert row.passage.owner == old.passage.owner == f"{key}#priority"
        assert row.passage.text == old.passage.text
        assert row.passage.extent.offset > old.passage.extent.offset
        assert row.passage.start == old.passage.start + 1
        assert purposes(reader, [row]) == [Purpose(key, "global/intent/goal", path, 2, parent, "active")]
        assert reader.rows == {row} and not reader.consumers
        assert not reader.problems


def test_only_visible_direct_declarations_and_numeric_locations() -> None:
    path = f"{_SHOP}/cart/cart.md"
    goal = f"{_GLOBAL}/other/goal.md"
    text = """---
Advances: global/intent/ignored
---
## Purpose
Advances: global/intent/goal
    Advances: global/intent/code
 Advances: global/intent/indented
<!-- Advances: global/intent/hidden -->
~~Advances: global/intent/struck~~
`Advances: global/intent/inline`
```text
Advances: global/intent/fenced
```
Advances global/intent/goal through keyboard support.
Advances: global/intent/goal
### Example
Advances: global/intent/nested
## Examples
Advances: global/intent/other
"""
    reader = _reader({path: text + _PRIORITY, goal: "---\nstatus: planned\n---\n" + _PRIORITY})
    row = _select(reader, "shop/intent/cart")
    assert purposes(reader, [row]) == [
        Purpose("shop/intent/cart", "global/intent/goal", path, line, goal, "planned") for line in (5, 15)
    ]
    assert not reader.problems


def test_reject_invalid_links_keep_independent_evidence() -> None:
    path = f"{_SHOP}/cart/cart.md"
    reader = _reader(
        {
            path: """## Purpose
Advances: shop/intent/ambiguous
Advances: global/intent/retired
Advances: books/intent/other
Advances: shop/steering/value
Advances: global/intent/base#priority
Advances: global/intent/base shop/intent/ambiguous
Advances:
Advances global/intent/base
## Purpose
Advances: shop/intent/local
"""
            + _PRIORITY,
            f"{_SHOP}/other/local.md": _record("base"),
            f"{_SHOP}/a/ambiguous.md": _PRIORITY,
            f"{_SHOP}/b/ambiguous.md": _PRIORITY,
            f"{_GLOBAL}/a/base.md": "## Purpose\nAdvances: shop/intent/cart",
            f"{_GLOBAL}/a/retired.md": "---\nstatus: retired\n---\n" + _PRIORITY,
            "docs/packages/books/direction/intents/a/other.md": _PRIORITY,
        }
    )
    row = _select(reader, "shop/intent/cart")
    assert [edge.parent for edge in purposes(reader, [row])] == ["shop/intent/local", "global/intent/base"]
    messages = list(reader.problems)
    assert len(messages) == 10
    assert "ambiguous" in messages[0] and "duplicate" in messages[0]
    assert "retired" in messages[1] and "missing" in messages[1]
    assert "out-of-scope" in messages[2] and "out-of-scope" in messages[-1]
    assert all("malformed" in message for message in messages[3:8])
    assert "duplicate Purpose" in messages[8]
    assert [message.split(": ", 1)[0] for message in messages[:-1]] == [f"{path}:{line}" for line in range(2, 11)]
    assert reader.rows == {row}


def test_remove_all_internal_edges_and_recompute_reachability() -> None:
    reader = _reader(
        {
            f"{_GLOBAL}/a/a.md": _record("b", "c", "d"),
            f"{_GLOBAL}/a/b.md": _record("c", "hidden"),
            f"{_GLOBAL}/a/c.md": _record("a", "a"),
            f"{_GLOBAL}/a/d.md": _record("e", "visible"),
            f"{_GLOBAL}/a/e.md": _record("d", "e"),
            f"{_GLOBAL}/a/visible.md": _PRIORITY,
            f"{_GLOBAL}/a/hidden.md": _PRIORITY,
        }
    )
    row = _select(reader, "global/intent/a")
    assert [edge.parent for edge in purposes(reader, [row])] == ["global/intent/d", "global/intent/visible"]
    assert {message.split(": ", 1)[0] for message in reader.problems} == {
        f"{_GLOBAL}/a/{location}"
        for location in ("a.md:2", "a.md:3", "b.md:2", "c.md:2", "c.md:3", "d.md:2", "e.md:2", "e.md:3")
    }
    assert all("cyclic purpose" in message for message in reader.problems)


def test_iterative_traversal_of_deep_chain() -> None:
    texts = {f"{_GLOBAL}/a/{i}.md": _record(str(i + 1)) for i in range(1500)}
    texts[f"{_GLOBAL}/a/1500.md"] = _PRIORITY
    reader = _reader(texts)
    row = _select(reader, "global/intent/0")
    assert len(purposes(reader, [row])) == 1500
    assert not reader.problems


def test_indented_purpose_still_ends_priority() -> None:
    path = f"{_GLOBAL}/shop/cart.md"
    for indent in range(4):
        for target in ("price", "access"):
            body = _PRIORITY + "\n\n" + " " * indent + f"## Purpose\nAdvances: global/intent/{target}"
            reader = _reader({path: body, f"{_GLOBAL}/shop/{target}.md": _PRIORITY})
            row = _select(reader, "global/intent/cart")
            assert row.passage.text == "Keep checkout accessible."
            assert [edge.parent for edge in purposes(reader, [row])] == [f"global/intent/{target}"]
            assert not reader.problems
