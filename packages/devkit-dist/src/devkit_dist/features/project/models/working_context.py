"""Advisories for unconfirmed assignments and superseded working notes."""

from devkit.advisory import Actor, Retry
from devkit_core.base.errors import DevkitCoreError


class ContextUnverifiedError(DevkitCoreError):
    code = "CONTEXT_UNVERIFIED"
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX
    input_error = True
    fix = (
        "Use the independent handoff and original task evidence. No note is required. "
        "If the thread is missing, shared or uncertain, stop reads. "
        "Read only on a distinct thread with read permission in the verified checkout."
    )


class ContextStaleError(DevkitCoreError):
    code = "CONTEXT_STALE"
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX
    input_error = True
    fix = (
        "Confirm the assignment independently. On a shared or uncertain thread, stop reads and use the "
        "independent handoff. Refresh only on a distinct thread with read permission. Review changes before retrying. "
        "For retirement, stop and drain writes and verify the handoff covers the exact version."
    )
