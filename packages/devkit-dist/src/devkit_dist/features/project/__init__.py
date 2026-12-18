"""Shared project configuration and development approach inspection."""

from devkit_dist.features.project.models.deprecation import DEPRECATED_TABLES, ConfigTableDeprecatedNotice
from devkit_dist.features.project.models.development import (
    DevelopmentApproach,
    DevelopmentConfigError,
    development_approach,
)
from devkit_dist.features.project.models.settings import (
    PLAYBOOK_KEYS,
    PLAYBOOK_LIMIT_MAX,
    PLAYBOOK_LIMIT_MIN,
    PLAYBOOK_MAX_BYTES_MAX,
    PLAYBOOK_MAX_BYTES_MIN,
    PLAYBOOK_MODES,
    SLUG,
    playbook_value,
)
from devkit_dist.features.project.models.task_approach import (
    TaskApproach,
    TaskApproachResult,
    TaskApproachUnresolvedError,
)
from devkit_dist.features.project.repositories.development import read_development_approach
from devkit_dist.features.project.services.deprecation import deprecated_table_notices
from devkit_dist.features.project.usecases.task_approach import ResolveTaskApproach

__all__ = [
    "DEPRECATED_TABLES",
    "PLAYBOOK_KEYS",
    "PLAYBOOK_LIMIT_MAX",
    "PLAYBOOK_LIMIT_MIN",
    "PLAYBOOK_MAX_BYTES_MAX",
    "PLAYBOOK_MAX_BYTES_MIN",
    "PLAYBOOK_MODES",
    "SLUG",
    "ConfigTableDeprecatedNotice",
    "DevelopmentApproach",
    "DevelopmentConfigError",
    "ResolveTaskApproach",
    "TaskApproach",
    "TaskApproachResult",
    "TaskApproachUnresolvedError",
    "deprecated_table_notices",
    "development_approach",
    "playbook_value",
    "read_development_approach",
]
