"""Codes of the model check: ``AdvisoryError`` subclasses of ``DocsError`` (``CAP-DOCS-invariant-models``).

``MODEL_RESULT_UNEXPECTED`` and ``MODEL_INPUT_CHANGED`` are findings of a run (exit ``1``); the other three say that no
configuration was started (exit ``2``).
"""

from __future__ import annotations

from devkit.advisory import Actor, ExitCode, Retry
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_docs.base.errors import DocsError

CHECK_COMMAND = f"{DEVKIT} docs model check"


class ModelResultUnexpectedError(DocsError):
    """An entry gave another result than the manifest expects, an error or no result in its time limit; the message
    names each entry with its expected and actual result. No run record is written."""

    code = "MODEL_RESULT_UNEXPECTED"
    exit_code = ExitCode.FINDINGS
    input_error = True
    fix = f"Correct the rule, the model or the manifest entry, then run {CHECK_COMMAND} again"


class ModelInputChangedError(DocsError):
    """An input in the workspace differs at the end from the copy that ran; the message names each one. No run record is
    written."""

    code = "MODEL_INPUT_CHANGED"
    exit_code = ExitCode.FINDINGS
    actor = Actor.NONE
    retry = Retry.SAFE
    fix = f"Finish editing the named inputs, then run {CHECK_COMMAND} again"


class ModelCheckerUnavailableError(DocsError):
    """Java cannot start, or the pinned checker file is missing, unreadable or has another SHA-256; the message names
    each missing part. No configuration was started."""

    code = "MODEL_CHECKER_UNAVAILABLE"
    actor = Actor.USER
    fix = "Install Java and put the pinned checker file in place"


class ModelCheckerUndeclaredError(DocsError):
    """``[tool.docs.models]`` of ``.devkit/config.toml`` is missing or its content is malformed (``INPUT_ERROR``)."""

    code = "MODEL_CHECKER_UNDECLARED"
    input_error = True
    target_files = (".devkit/config.toml",)
    fix = (
        "Declare the checker file with path, version and sha256 in [tool.docs.models] of .devkit/config.toml "
        f"({DEVKIT} config template shows the keys)"
    )


class ModelManifestInvalidError(DocsError):
    """``model.toml`` is missing, malformed or does not fit the document and the model files (``INPUT_ERROR``); the
    message names every failing entry. No configuration was started."""

    code = "MODEL_MANIFEST_INVALID"
    input_error = True
    fix = "Correct each entry the message names in model.toml or the file it concerns, then rerun"
