"""Errors of contract markers and the evidence report: ``AdvisoryError`` subclasses of ``DocsError``.

``CONTRACT_MARKER_INVALID`` is the code of a malformed marker at collection; the four ``EVIDENCE_`` errors are the
ways ``devkit docs evidence`` cannot obtain the collected index, ``EVIDENCE_SOURCE_FAILED`` for a broken evidence
source (``CAP-DOCS-contract-evidence``). ``devkit docs show`` turns those into the warning
``RULE_EVIDENCE_UNCOLLECTED`` and reports a bad ``Entrypoints:`` path as ``RULE_ENTRYPOINT_INVALID``.
``EVIDENCE_SOURCE_UNAVAILABLE`` is the warning of a source that cannot run on this host, ``EVIDENCE_AREA_NO_MATCH`` the
notice of an ``--area`` that keeps no document, ``EVIDENCE_MARKER_INVALID`` the warning of
``devkit docs evidence`` for each invalid marker argument or evidence source key the collected index lists, and
``RULE_PLANNED_LINKED`` the notice of ``devkit docs evidence`` and ``devkit docs show`` for a ``planned``-marked rule
with a counted test.
"""

from __future__ import annotations

from devkit.advisory import Actor, Level
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_docs.base.errors import DocsError

SOURCE_OUT_OF_SCOPE = "EVIDENCE_SOURCE_OUT_OF_SCOPE"
"""The per-key code of a source key whose rule lies outside the source's ``capabilities``, carried in its
``EVIDENCE_MARKER_INVALID`` warning (``ADR-scoped-evidence-sources``)."""

OPT_OUT = "-p no:devkit-contract"
"""The pytest option that turns the contract plugin off in a project whose tests use ``contract`` as their own
marker."""


class ContractMarkerInvalidError(DocsError):
    """A ``contract`` marker has no argument, a keyword argument, a non-string argument or an argument that is not a
    rule ID ``<document ID>#<slug>`` (``INPUT_ERROR``)."""

    code = "CONTRACT_MARKER_INVALID"
    input_error = True
    fix = (
        'Pass one or more rule IDs as positional strings, e.g. @pytest.mark.contract("CAP-X-name#rule-slug") or '
        f"INV-name#rule-slug; {DEVKIT} docs list capability and {DEVKIT} docs list invariant show the documents"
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
    """A declared evidence source is broken: it could not start while not unavailable, exited other than ``0`` and
    ``69``, or wrote no valid index (``INPUT_ERROR``); the message names the source and carries the end of its output
    or the start error. The raiser passes the source's ``setup`` as the ``fix`` when it declares one."""

    code = "EVIDENCE_SOURCE_FAILED"
    input_error = True
    fix = (
        "Fix the source the message names (its command in [[tool.docs.evidence.sources]] of .devkit/config.toml and "
        "the index it writes), then rerun"
    )


class EvidenceSourceUnavailableWarning(DocsError):
    """A declared evidence source cannot run on this host: it exited ``69`` or its bare command is not on ``PATH``
    (``WARNING``); the report continued without it. The message names the source and its scope and carries the end of
    its output; the raiser passes the source's ``setup`` as the ``fix`` when it declares one."""

    code = "EVIDENCE_SOURCE_UNAVAILABLE"
    level = Level.WARNING
    fix = (
        "Install the toolchain of the source the message names (its command in [[tool.docs.evidence.sources]] of "
        ".devkit/config.toml), then rerun to collect its tests"
    )


class EvidenceAreaNoMatchNotice(DocsError):
    """``devkit docs evidence --area``: no area of the selected documents contains the text, so the report is empty
    (``NOTICE``); the message names the text and the ``fix`` the existing areas of the selection."""

    code = "EVIDENCE_AREA_NO_MATCH"
    level = Level.NOTICE
    fix = f"Pass a text the frontmatter area of a document with rules contains ({DEVKIT} docs list shows them)"


class RulePlannedLinkedNotice(DocsError):
    """``devkit docs evidence`` and ``devkit docs show``: a rule marked ``planned`` (a malformed marker included) has at
    least one counted test (``NOTICE``, ``ADR-bare-planned-markers``); the message names the rule ID and ``[TARGET]``
    is ``<path>:<line>``. Its status stays ``planned`` and the exit code is unchanged."""

    code = "RULE_PLANNED_LINKED"
    level = Level.NOTICE
    fix = (
        "Remove the [planned] marker when the behavior is built; otherwise remove the test's contract link to the rule"
    )


class EvidenceMarkerInvalidWarning(DocsError):
    """``devkit docs evidence``: the collected index lists an invalid or unresolved ``contract`` marker argument, or
    an evidence source key that is invalid, unresolved or outside the source's scope, whose link was dropped
    (``WARNING``); the message names the argument or key and its code (and the source) and ``[TARGET]`` the test's
    node ID."""

    code = "EVIDENCE_MARKER_INVALID"
    level = Level.WARNING
    fix = (
        "Correct the argument in the contract marker of the test in [TARGET] to a rule ID that resolves "
        f"({DEVKIT} docs resolve checks it), or remove it; if contract is the project's own marker, opt out with "
        f"{OPT_OUT}"
    )
    source_fix = (
        "Correct the rule ID the test in [TARGET] names for the source to one that resolves "
        f"({DEVKIT} docs resolve checks it) and lies in the source's capabilities, extend its capabilities in "
        "[[tool.docs.evidence.sources]] of .devkit/config.toml, or remove the link"
    )


class RuleEvidenceUncollectedWarning(DocsError):
    """``devkit docs show`` or ``AreaRollupUseCase`` given ``with_evidence`` could not collect the evidence and
    returned its lookup without tests (``WARNING``); the message names the collection's code and the ``fix`` is that
    code's own."""

    code = "RULE_EVIDENCE_UNCOLLECTED"
    level = Level.WARNING


UNCOLLECTED_CAUSES: tuple[type[DocsError], ...] = (
    EvidenceCollectionFailedError,
    EvidencePluginDisabledError,
    EvidenceCollectionUnavailableError,
    EvidenceSourceFailedError,
)
"""The collection failures a lookup (``show``, ``AreaRollupUseCase`` given ``with_evidence``) turns into
``RULE_EVIDENCE_UNCOLLECTED``."""


class RuleEntrypointInvalidWarning(DocsError):
    """A path of a rule's ``Entrypoints:`` line breaks the entrypoint path contract, names a directory or does not
    exist, and was left out of the lookup (``WARNING``)."""

    code = "RULE_ENTRYPOINT_INVALID"
    level = Level.WARNING
    fix = (
        "Write each Entrypoints: item as a code span holding the workspace-relative path of an existing file "
        "(no directory, glob or absolute path), or remove the line"
    )
