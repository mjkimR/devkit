"""Read a bundle's source documents as an installed environment renders them.

Guidance tests pin wording, not line layout: phrase assertions run against ``text()``, which collapses every
whitespace run, and ``raw()`` stays for structure (frontmatter, headings, table rows, links, byte budgets).
``bundle_reader(root)`` binds both to one bundle root; a package's support module exposes the bound pair.
Templates render with an empty ``vars`` mapping only. The ``environment`` argument of ``raw()`` and ``text()`` is the
former render input, still accepted so callers that pass it keep running, and ignored.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from devkit_dist.features.distribution.services.bundles.templates import render_template


def flat(value: str) -> str:
    """``value`` with every whitespace run collapsed to one space, so a rewrapped phrase still matches."""
    return " ".join(value.split())


@dataclass(frozen=True)
class BundleReader:
    """Reads the documents of the bundle at ``root``."""

    root: Path

    def raw(self, path: str | Path, environment: str = "local") -> str:
        """The document's rendered text; a bundle-relative path or a missing file falls back to its ``.jinja`` source.

        ``environment`` is ignored (see the module docstring).
        """
        source = self.root / path if isinstance(path, str) else path
        if not source.exists():
            source = source.with_name(source.name + ".jinja")
        data = source.read_bytes()
        if source.name.endswith(".jinja"):
            data = render_template(data, {}, str(source))
        return data.decode("utf-8")

    def text(self, path: str | Path, environment: str = "local") -> str:
        """The document's rendered text with whitespace collapsed by ``flat``; ``environment`` is ignored."""
        return flat(self.raw(path))


def bundle_reader(root: Path) -> BundleReader:
    """A reader whose bundle-relative paths resolve under ``root``."""
    return BundleReader(root)
