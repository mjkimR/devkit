"""The agent-facing form of a devkit command named in output.

A consumer has devkit through its project environment, so every command an advisory, sentinel or next-step field
suggests is ``uv run devkit ...`` (``ADR-keep-uv-run-as-the-agent-facing-devkit-invocation``).
"""

AGENT_INVOCATION = "uv run devkit"
# The executable a user-global advisory names (CAP-DIST-global-scope): a global installation is not run from a project
# environment, so its commands are the bare form with ``--global``, never ``uv run devkit``.
GLOBAL_EXECUTABLE = "devkit"


def devkit_command(arguments: str) -> str:
    """``arguments`` as the command an agent runs: ``devkit_command("sync")`` is ``uv run devkit sync``."""
    return f"{AGENT_INVOCATION} {arguments}"


def global_command(arguments: str) -> str:
    """``arguments`` as the user-global command an agent runs: ``global_command("sync --recover")`` names
    ``sync --global --recover`` in the bare form."""
    verb, _, rest = arguments.partition(" ")
    return " ".join([GLOBAL_EXECUTABLE, verb, "--global", *([rest] if rest else [])])
