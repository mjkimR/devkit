"""Stateless reminder for the Host after Codex compaction."""

from devkit_dist.features.host.models.hooks import HookEvent, HookResponse


def remind(event: HookEvent) -> HookResponse:
    """Recheck the source because dispatch leaves matcher evaluation to Codex."""
    if event.host != "codex" or event.name != "SessionStart" or event.payload.get("source") != "compact":
        return HookResponse()
    return HookResponse(
        additional_context=(
            "For the Host only. After compaction, reload required project guidance. "
            "If permitted and your thread is unshared, try `uv run devkit context refresh` "
            "even if you forgot the assignment. If uncertain, recover the brief. "
            "Verify current work independently before acting."
        )
    )
