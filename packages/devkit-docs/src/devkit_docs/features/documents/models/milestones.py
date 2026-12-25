"""The milestone locations of a docs root and their lifecycle placement (``CAP-DOCS-document-model``).

On a namespace-mapped physical path (``living_path(..., logical=False)``), a planned or active milestone lives at
``docs/work/roadmap/MS-<slug>.md`` and a done or dropped one at ``docs/_archive/roadmap/MS-<slug>.md``. The legacy archive
``docs/work/roadmap/_archive/MS-<slug>.md`` is valid only for readers that discover it (``legacy=True``); the rules report
a milestone there as misplaced.
"""

import re

from devkit_dist.base.docs_layout import previous_path

from devkit_docs.features.documents.models.ids import word_led

MILESTONE_CURRENT_STATUSES: tuple[str, ...] = ("planned", "active")
"""The statuses of a milestone that lives at ``docs/roadmap/``."""
# [SHARED: MILESTONE_ARCHIVED_STATUSES topic=documents summary="The statuses of a closed milestone"]
# [USE_WHEN: "checking whether a milestone is closed"]
# [NOT_WHEN: "checking whether a document of another kind is settled"]
MILESTONE_ARCHIVED_STATUSES: tuple[str, ...] = ("done", "dropped")
"""The statuses of a milestone that lives at ``docs/_archive/roadmap/``: its work is history."""
MILESTONE_STATUSES: tuple[str, ...] = MILESTONE_CURRENT_STATUSES + MILESTONE_ARCHIVED_STATUSES
"""Every milestone lifecycle status, in lifecycle order. Each reader keeps its own case handling."""

_CURRENT = "roadmap"
_LEGACY = "roadmap/_archive"
_LAYOUT = re.compile(r"docs/(roadmap|_archive/roadmap|roadmap/_archive)/MS-([a-z0-9]+(?:-[a-z0-9]+)*)\.md")


def milestone_path_valid(path: str, status: str | None = None, *, legacy: bool = False) -> bool:
    """Validate layout and, when supplied, lifecycle placement without reading or moving a file: archived exactly
    when ``status`` is done or dropped. ``legacy`` also accepts the legacy archive ``docs/roadmap/_archive/``."""
    match = _LAYOUT.fullmatch(previous_path(path))
    if match is None or not word_led(match[2]) or (match[1] == _LEGACY and not legacy):
        return False
    if status is None:
        return True
    return status in (MILESTONE_CURRENT_STATUSES if match[1] == _CURRENT else MILESTONE_ARCHIVED_STATUSES)
