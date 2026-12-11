"""The ``CODEX_`` advisories of ``devkit codex``.

Each is an ``AdvisoryError`` the CLI boundary renders. A refusal before Codex starts exits ``2``; a Codex run that
started and then failed (``CODEX_TIMEOUT``, ``CODEX_QUOTA``, ``CODEX_AUTH``, ``CODEX_FAILED``) exits ``1``. No ``fix``
names a devkit command: the commands run outside any devkit project, so a fix names a Codex or user action.
Malformed options (sandbox, ``--add-dir``, effort, timeout, prompt, directories) are ``devkit.advisory.ArgumentError``
(``ARGUMENT_INVALID``, exit ``2``).
"""

from __future__ import annotations

from devkit.advisory import Actor, AdvisoryError, ExitCode, Retry


class CodexError(AdvisoryError):
    """Base class of every ``CODEX_`` advisory; on its own a halted run."""

    actor = Actor.NONE
    retry = Retry.UNSAFE


class CodexNotInstalledError(CodexError):
    """The Codex executable (``DEVKIT_CODEX_BIN``, default ``codex`` on ``PATH``) cannot be found or started."""

    code = "CODEX_NOT_INSTALLED"
    actor = Actor.USER
    retry = Retry.AFTER_FIX
    fix = "Install the Codex CLI so that codex is on PATH, or set DEVKIT_CODEX_BIN to its executable"
    what_to_report = "The Codex CLI is not installed, or DEVKIT_CODEX_BIN does not name its executable"


class CodexWriterActiveError(CodexError):
    """Another live ``workspace-write`` run holds the writer lock of the same workspace or session."""

    code = "CODEX_WRITER_ACTIVE"
    retry = Retry.SAFE
    what_to_report = "Another Codex run is still writing to this workspace or session; wait until it ends"


class CodexStateInvalidError(CodexError):
    """The run state directory cannot be created or is not private to the current user."""

    code = "CODEX_STATE_INVALID"
    actor = Actor.USER
    retry = Retry.AFTER_FIX
    fix = "Set DEVKIT_CODEX_STATE_DIR to a directory owned by you that no other user can write"
    what_to_report = "The devkit codex state directory is unusable; the message names it"


class CodexModelInvalidError(CodexError):
    """The Codex models cache is unreadable or malformed, or it cannot resolve the requested model."""

    code = "CODEX_MODEL_INVALID"
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX
    input_error = True


class CodexGitFailedError(CodexError):
    """A Git read the workspace fingerprint needs failed; no digest is reported."""

    code = "CODEX_GIT_FAILED"
    actor = Actor.USER
    retry = Retry.AFTER_FIX
    what_to_report = "Git could not read the workspace, so no fingerprint was computed; the Git error is in [DETAIL]"


class CodexRunError(CodexError):
    """Base of the failures of a Codex run that started: the run's result is printed before the advisory."""

    exit_code = ExitCode.FINDINGS


class CodexTimeoutError(CodexRunError):
    """The run exceeded ``--timeout`` and was stopped."""

    code = "CODEX_TIMEOUT"
    what_to_report = "Codex timed out; inspect partial workspace changes before resuming the session"


class CodexQuotaError(CodexRunError):
    """Codex reported a quota or rate limit."""

    code = "CODEX_QUOTA"
    retry = Retry.SAFE
    retry_after = "the Codex usage limit resets"
    what_to_report = "Codex hit a quota or rate limit; do not retry before it resets"


class CodexAuthError(CodexRunError):
    """Codex reported missing or expired authentication."""

    code = "CODEX_AUTH"
    actor = Actor.USER
    retry = Retry.AFTER_FIX
    fix = "codex login"
    what_to_report = "Codex is not logged in; ask the user to run codex login, then start the run again"


class CodexFailedError(CodexRunError):
    """Codex exited non-zero, emitted an error event, or wrote an event line that is not a JSON object."""

    code = "CODEX_FAILED"
    what_to_report = "The Codex run failed; inspect partial workspace changes before resuming the session"
