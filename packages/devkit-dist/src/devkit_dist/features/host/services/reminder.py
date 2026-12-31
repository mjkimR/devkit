"""Stateless reminder for recipients of Codex compaction events."""

from devkit_dist.features.host.models.hooks import HookEvent, HookResponse


def remind(event: HookEvent) -> HookResponse:
    """Recheck the source because dispatch leaves matcher evaluation to Codex."""
    if event.host != "codex" or event.name != "SessionStart" or event.payload.get("source") != "compact":
        return HookResponse()
    return HookResponse(
        additional_context=(
            "After compaction, reload required project guidance. If permitted, run `uv run devkit context refresh` "
            "even if you forgot the assignment. Verify current work independently before acting. "
            "If uncertain, recover the brief."
        )
    )
