"""``RULE-id-convention`` skips the remark stores: a legacy-shaped reference in a remark body is no violation, while
the same text in another ``docs/`` file still is (``CAP-DOCS-volatile-remarks``)."""

from __future__ import annotations

from pathlib import Path

from devkit_agt.features.rules.services.testing import check

from devkit_docs.features.governance.usecases.id_convention import IdConventionRule

TEXT = (
    "---\nkind: caveat\ntargets:\n  - CAP-X-alpha\nanchors: []\nrenewals: 0\ncreated_at: 2026-12-09\n---\nSee UC-010.\n"
)
NAMESPACE_CONFIG = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'


def test_remark_stores_are_not_checked_for_legacy_references(tmp_path: Path) -> None:
    files = {
        ".devkit/config.toml": NAMESPACE_CONFIG,
        "docs/remarks/alpha/20261201T000000Z-0000000a-legacy.md": TEXT,
        "docs/packages/pkg/remarks/alpha/20261201T000000Z-0000000b-legacy.md": TEXT,
        "docs/notes/legacy.md": TEXT,
    }
    found = {(v.file, v.line) for v in check(IdConventionRule(), tmp_path, files) if "UC-010" in v.message}
    assert found == {("docs/notes/legacy.md", 9)}
