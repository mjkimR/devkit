"""Advisories for unconfirmed assignments and superseded working notes."""

from devkit.advisory import Actor, Retry
from devkit_core.base.errors import DevkitCoreError


class ContextUnverifiedError(DevkitCoreError):
    code = "CONTEXT_UNVERIFIED"
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX
    input_error = True
    fix = (
        "Recover the current brief from the Host or independent handoff. "
        "Verify the original task, checkout, assignment and caller before using context refresh --confirm."
    )


class ContextStaleError(DevkitCoreError):
    code = "CONTEXT_STALE"
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX
    input_error = True
    fix = (
        "Confirm the current assignment again. Refresh before checkpointing or repeat the Host preview "
        "before correction, replacement or retirement. Review any changes before retrying."
    )
