"""Errors and warnings of ``devkit_agt.features.shared``: ``AdvisoryError`` subclasses, one class per code."""

from __future__ import annotations

from devkit.advisory import Actor, AdvisoryError, Level, Retry
from devkit_dist.base.errors import ConfigError


class SharedError(AdvisoryError):
    """Base class of every error raised by ``devkit_agt.features.shared``; on its own an internal defect."""

    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX


class SharedConfigError(SharedError, ConfigError):
    """``[tool.shared]`` is malformed or names a missing path (``INPUT_ERROR``, as ``CONFIG_INVALID``)."""

    code = "SHARED_CONFIG_INVALID"
    target_files = (".devkit/config.toml",)
    fix = "Correct [tool.shared] in .devkit/config.toml"


class TopicUnknownError(SharedError):
    """``--topic`` names no configured topic (``INPUT_ERROR``)."""

    code = "SHARED_TOPIC_UNKNOWN"
    input_error = True
    target_files = ("--topic",)


class MarkerInvalidWarning(SharedError):
    """A marker breaks the grammar or names an unconfigured topic; the map leaves its symbol out (``WARNING``)."""

    code = "SHARED_MARKER_INVALID"
    level = Level.WARNING
    fix = "Correct the marker lines above the definition"
