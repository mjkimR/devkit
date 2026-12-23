"""Applicability boundary for explicit SDD mutations."""

from devkit_dist.base.errors import ConfigError


class LifecycleInactiveError(ConfigError):
    code = "SPEC_LIFECYCLE_INACTIVE"
    fix = (
        "For active SDD work, recover the original evidence and pass --task-context with mode continue. "
        "Keep Adaptive work in its selected approach. Use /spec and a fresh task ID for a separate request."
    )
