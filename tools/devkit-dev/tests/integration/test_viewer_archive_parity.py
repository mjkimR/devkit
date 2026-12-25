"""The viewer's archivable directory list equals devkit-docs' kind table.

The viewer frontend keeps the archivable directories as a regex alternation (``ARCHIVED`` in ``api/identity.ts``),
and devkit-viewer's Python package does not depend on devkit-docs, so neither package can compare the two lists.
A kind added to or renamed in the kind table fails here until the viewer classifies its archived documents too.
"""

from __future__ import annotations

import re
from pathlib import Path

# Static import: a change to the kind table or the archive model selects this test in `just test-affected`.
from devkit_docs.features.documents.models.archive import archivable_directories

ROOT = Path(__file__).resolve().parents[4]
IDENTITY = ROOT / "extensions/devkit-viewer/frontend/src/api/identity.ts"
ARCHIVED = re.compile(r"const ARCHIVED =\s*/\^docs\\/_archive\\/\(([^)]*)\)\\//;")


def test_viewer_archived_regex_lists_the_archivable_directories() -> None:
    match = ARCHIVED.search(IDENTITY.read_text(encoding="utf-8"))
    assert match, f"no `const ARCHIVED = /^docs\\/_archive\\/(...)\\//;` in {IDENTITY.relative_to(ROOT)}"
    pairs = match.group(1).replace(r"\/", "/").split("|")
    assert sorted(pairs) == sorted(archivable_directories())
