"""One modelled invariant document in memory: ``source`` builds a ``ModelSource`` from a document text and files."""

from __future__ import annotations

from devkit_docs.features.documents import parse_document
from devkit_docs.features.invariant_models.models.source import ModelSource, model_directory

PATH = "docs/direction/invariants/shop/INV-order-owner.md"
HEAD = """---
id: INV-order-owner
title: Order ownership
status: active
area: shop
aliases: [INV-order-holder]
---
# [INV-order-owner] Order ownership

"""
SUBJECT = """## 1. Subject

An order is open or owned, see `DOMAIN-order`.

### States

Two states.

"""
RULES = """## 2. Rules

1. **One owner**: An order MUST have at most one owner.
2. **Named owner**: An owner MUST have a name.
"""
MANIFEST = """[rules]
model = ["INV-order-owner#one-owner"]
uncovered = ["INV-order-owner#named-owner"]

[[run]]
config = "Holds.cfg"
module = "Orders"
expect = "holds"

[[run]]
config = "Stuck.cfg"
module = "Orders"
expect = "temporal"
"""
FILES = {
    "model.toml": MANIFEST,
    "Orders.tla": 'Rules == {"one-owner"}',
    "Holds.cfg": "SPECIFICATION Spec\n",
    "Stuck.cfg": "SPECIFICATION Spec\nPROPERTY Ends\n",
}


def source(
    text: str = HEAD + SUBJECT + RULES, files: dict[str, str] | None = None, links: tuple[str, ...] = ()
) -> ModelSource:
    """The model of ``text`` with ``files`` over ``FILES``; an empty content removes a file."""
    document = parse_document(PATH, text)
    assert document is not None
    merged = {name: content.encode() for name, content in {**FILES, **(files or {})}.items() if content}
    return ModelSource(document, text, model_directory(PATH), merged, frozenset(links))
