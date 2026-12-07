"""Errors of contract markers and the evidence report: ``AdvisoryError`` subclasses of ``DocsError``.

``CONTRACT_MARKER_INVALID`` is the code of a malformed marker at collection; the four ``EVIDENCE_`` errors are the
ways ``devkit docs evidence`` cannot obtain the collected index, ``EVIDENCE_SOURCE_FAILED`` for a declared evidence
source (``CAP-DOCS-contract-evidence``). ``devkit docs show`` turns those into the warning
``RULE_EVIDENCE_UNCOLLECTED`` and reports a bad ``Entrypoints:`` path as ``RULE_ENTRYPOINT_INVALID``.
``EVIDENCE_AREA_NO_MATCH`` is the notice of an ``--area`` that keeps no capability, and ``EVIDENCE_MARKER_INVALID`` the
warning of ``devkit docs evidence`` for each invalid marker argument the collected index lists.
"""

from __future__ import annotations

from devkit.advisory import Actor, Level

from devkit_docs.base.errors import DEVKIT, DocsError

OPT_OUT = "-p no:devkit-contract"
"""The pytest option that turns the contract plugin off in a project whose tests use ``contract`` as their own
marker."""


class ContractMarkerInvalidError(DocsError):
    """A ``contract`` marker has no argument, a keyword argument, a non-string argument or an argument that is not a
    rule ID ``<CAP ID>#<slug>`` (``INPUT_ERROR``)."""

    code = "CONTRACT_MARKER_INVALID"
    input_error = True
    fix = (
        'Pass one or more rule IDs as positional strings, e.g. @pytest.mark.contract("CAP-X-name#rule-slug"); '
        f"{DEVKIT} docs list capability shows the capabilities"
    )


class EvidenceCollectionFailedError(DocsError):
    """The ``pytest --collect-only`` run of ``devkit docs evidence`` exited other than ``0`` or ``5``, or wrote no
    readable index (``INPUT_ERROR``); the message carries the end of its output."""

    code = "EVIDENCE_COLLECTION_FAILED"
    input_error = True
    fix = "Fix the collection errors the output names (uv run pytest --collect-only -q shows them), then rerun"


class EvidencePluginDisabledError(DocsError):
    """The project runs pytest with the contract plugin turned off (``-p no:devkit-contract`` or plugin autoloading
    disabled), so ``--contract-index`` is not recognized (``INPUT_ERROR``)."""

    code = "EVIDENCE_PLUGIN_DISABLED"
    actor = Actor.USER
    input_error = True
    fix = (
        f"The project has opted out of contract evidence ({OPT_OUT} or plugin autoload off); remove the opt-out "
        "from its pytest configuration to collect it"
    )


class EvidenceCollectionUnavailableError(DocsError):
    """pytest cannot be imported by the interpreter running devkit, so no collection can run (``INPUT_ERROR``)."""

    code = "EVIDENCE_COLLECTION_UNAVAILABLE"
    input_error = True
    fix = f"Run it through the project environment, which has pytest: {DEVKIT} docs evidence"


class EvidenceSourceFailedError(DocsError):
    """A declared evidence source could not start, exited other than ``0``, wrote no valid index, or wrote rule IDs
    that are invalid or do not resolve (``INPUT_ERROR``); the message names the source and carries the end of its
    output or the failing keys. The raiser passes the source's ``setup`` as the ``fix`` when it declares one."""

    code = "EVIDENCE_SOURCE_FAILED"
    input_error = True
    fix = (
        "Make the source the message names runnable (its command and toolchain in [[tool.docs.evidence.sources]] of "
        ".devkit/config.toml) or fix the rule IDs it lists, then rerun"
    )


class EvidenceAreaNoMatchNotice(DocsError):
    """``devkit docs evidence --area``: no area of the selected capabilities contains the text, so the report is empty
    (``NOTICE``); the message names the text and the ``fix`` the existing areas of the selection."""

    code = "EVIDENCE_AREA_NO_MATCH"
    level = Level.NOTICE
    fix = f"Pass a text a capability's frontmatter area contains ({DEVKIT} docs list capability shows them)"


class EvidenceMarkerInvalidWarning(DocsError):
    """``devkit docs evidence``: the collected index lists an invalid or unresolved ``contract`` marker argument whose
    link was dropped (``WARNING``); the message names the argument and its code and ``[TARGET]`` the test's node ID."""

    code = "EVIDENCE_MARKER_INVALID"
    level = Level.WARNING
    fix = (
        "Correct the argument in the contract marker of the test in [TARGET] to a rule ID that resolves "
        f"({DEVKIT} docs resolve checks it), or remove it; if contract is the project's own marker, opt out with "
        f"{OPT_OUT}"
    )


class RuleEvidenceUncollectedWarning(DocsError):
    """``devkit docs show`` could not collect the evidence and printed its lookup without tests (``WARNING``); the
    message names the collection's code and the ``fix`` is that code's own."""

    code = "RULE_EVIDENCE_UNCOLLECTED"
    level = Level.WARNING


class RuleEntrypointInvalidWarning(DocsError):
    """A path of a rule's ``Entrypoints:`` line breaks the entrypoint path contract, names a directory or does not
    exist, and was left out of the lookup (``WARNING``)."""

    code = "RULE_ENTRYPOINT_INVALID"
    level = Level.WARNING
    fix = (
        "Write each Entrypoints: item as a code span holding the workspace-relative path of an existing file "
        "(no directory, glob or absolute path), or remove the line"
    )
