"""SDD policy and lifecycle applicability."""

from devkit_spec.features.policy.services.lifecycle import LifecycleInactiveError
from devkit_spec.features.policy.usecases.inspect import require_sdd

__all__ = ["LifecycleInactiveError", "require_sdd"]
