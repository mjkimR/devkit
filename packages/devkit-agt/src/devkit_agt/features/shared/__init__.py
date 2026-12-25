"""devkit_agt.features.shared: shared code by source markers (``devkit shared map``).

A marker above a definition names its topic, the situation the symbol serves and the one it excludes. The map shows the
marked symbols by topic and the unmarked functions of one package, so a planner reuses or moves code instead of writing
a second version. See ``docs/behavior/capabilities/harness/CAP-HARN-shared-code.md``.
"""

from devkit_agt.features.shared.models.config import SharedConfig, SharedPath, contains
from devkit_agt.features.shared.models.errors import MarkerInvalidWarning, SharedConfigError, TopicUnknownError
from devkit_agt.features.shared.models.listing import Module, SharedMap, SharedSymbol
from devkit_agt.features.shared.models.marker import (
    SEPARATE,
    SUFFIXES,
    Marker,
    MarkerProblem,
    comment_lines,
    marker_line,
    parse_fields,
    parse_markers,
)
from devkit_agt.features.shared.repositories.config import load_shared_config, missing_paths, shared_config
from devkit_agt.features.shared.repositories.source import without_links
from devkit_agt.features.shared.services.layout import is_test_file
from devkit_agt.features.shared.usecases.map import MapShared

__all__ = [
    "SEPARATE",
    "SUFFIXES",
    "MapShared",
    "Marker",
    "MarkerInvalidWarning",
    "MarkerProblem",
    "Module",
    "SharedConfig",
    "SharedConfigError",
    "SharedMap",
    "SharedPath",
    "SharedSymbol",
    "TopicUnknownError",
    "comment_lines",
    "contains",
    "is_test_file",
    "load_shared_config",
    "marker_line",
    "missing_paths",
    "parse_fields",
    "parse_markers",
    "shared_config",
    "without_links",
]
