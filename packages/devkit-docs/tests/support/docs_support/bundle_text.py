"""Read the ``docs`` bundle's source documents as an installed environment renders them.

Guidance tests pin wording, not line layout: phrase assertions run against ``text()``, which collapses every
whitespace run, and ``raw()`` stays for structure (frontmatter, headings, table rows, links, byte budgets).
The reader is ``distsupport.bundle_text`` bound to the ``docs`` bundle root.
"""

from __future__ import annotations

from pathlib import Path

from distsupport.bundle_text import bundle_reader, flat

import devkit_docs

__all__ = ["BUNDLE", "flat", "raw", "text"]

BUNDLE = Path(devkit_docs.__file__).resolve().parent / "bundles/docs/bundle"

_READER = bundle_reader(BUNDLE)
raw = _READER.raw
text = _READER.text
