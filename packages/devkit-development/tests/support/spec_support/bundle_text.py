"""Read the ``development`` bundle's source documents as an installed environment renders them.

Guidance tests pin wording, not line layout: phrase assertions run against ``text()``, which collapses every
whitespace run, and ``raw()`` stays for structure (frontmatter, headings, table rows, links, byte budgets).
The reader is ``distsupport.bundle_text`` bound to the ``development`` bundle root.

A bundle-relative path names a ``development`` bundle file. Tests of ``docs`` bundle text live in ``devkit-docs``; ``DOCS``
serves only the tests of the development bundle's relationship to docs bundle files.
"""

from __future__ import annotations

from pathlib import Path

from distsupport.bundle_text import bundle_reader, flat

__all__ = ["BUNDLE", "DOCS", "flat", "raw", "text"]

DOCS = Path(__file__).resolve().parents[5] / "packages/devkit-docs/src/devkit_docs/bundles/docs/bundle"

BUNDLE = Path(__file__).resolve().parents[3] / "src/devkit_spec/bundles/development/bundle"

_READER = bundle_reader(BUNDLE)
raw = _READER.raw
text = _READER.text
