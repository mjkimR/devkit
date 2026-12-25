"""The ``RULE-markdown-link`` copy of the remark-store path rule matches ``in_remark_store``, which devkit-docs owns."""

from __future__ import annotations

import pytest
from devkit_agt.features.rules.services.builtins.markdown_link import rule as markdown_link

from devkit_docs.features.documents import in_remark_store

_INSIDE = (
    "docs/remarks/area/r1.md",
    "docs/remarks/",
    "docs/packages/pkg/remarks/area/r2.md",
    "docs/packages/pkg/remarks/",
)
_NEAR_MISSES = (
    "docs/remarks",
    "docs/packages/pkg/remarks",
    "docs/remarksx/a.md",
    "docs/behavior/capabilities/remarks/x.md",
    "docs/packages/remarks/a.md",
    "docs/packages/pkg/remarksx/a.md",
    "specs/remarks/a.md",
    "remarks/a.md",
    "doc/remarks/a.md",
)


@pytest.mark.parametrize("relative", [*_INSIDE, *_NEAR_MISSES])
def test_the_markdown_link_copy_agrees_with_in_remark_store(relative: str) -> None:
    assert markdown_link.in_remark_store(relative) is in_remark_store(relative) is (relative in _INSIDE)
