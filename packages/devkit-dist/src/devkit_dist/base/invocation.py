"""The agent-facing form of a devkit command named in output.

A consumer has devkit through its project environment, so every command an advisory, sentinel or next-step field
suggests is ``uv run devkit ...`` (``ADR-keep-uv-run-as-the-agent-facing-devkit-invocation``).
"""

AGENT_INVOCATION = "uv run devkit"


# [SHARED: devkit_command topic=diagnostics summary="Spell a devkit command as an agent runs it"]
# [USE_WHEN: "naming a devkit command in a fix, an error or a next step"]
# [NOT_WHEN: "starting a devkit command as a process"]
def devkit_command(arguments: str) -> str:
    """``arguments`` as the command an agent runs: ``devkit_command("sync")`` is ``uv run devkit sync``."""
    return f"{AGENT_INVOCATION} {arguments}"
