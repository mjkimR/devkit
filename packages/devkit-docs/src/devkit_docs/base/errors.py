"""Errors, warnings and notices of devkit-docs: ``AdvisoryError`` subclasses with ``DOCS_`` codes.

Each class carries the code and the Agent Advisory Protocol fields that fit
its condition, so a caller branches on ``error.code`` and the CLI boundary
renders the error as it is. devkit's own errors (``ARGUMENT_INVALID``,
``CONFIG_INVALID``, ``FRONTMATTER_INVALID``, ...) pass through unchanged.
"""

from __future__ import annotations

from devkit.advisory import Actor, AdvisoryError, Level, Retry
from devkit_dist.base.errors import ConfigError
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT


class DocsError(AdvisoryError):
    """Base class of every devkit-docs error; on its own an internal defect (``MAINTENANCE``)."""

    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX


class DocumentInvalidWarning(DocsError):
    """A file under ``docs/`` or ``specs/`` could not be read as a document and was left out (``WARNING``)."""

    code = "DOCS_DOCUMENT_INVALID"
    level = Level.WARNING
    fix = "Correct the file's frontmatter (devkit's frontmatter grammar; id, reconcile_id and status are strings)"


class ChoicesIncompleteWarning(DocsError):
    """A declaration, passage or decision basis could not be established during choice selection."""

    code = "DOCS_CHOICES_INCOMPLETE"
    level = Level.WARNING
    fix = "Repair the declaration or restore its source, then rerun the query"


class UnresolvedIdError(DocsError):
    """A document ID given to a command names no document (``INPUT_ERROR``)."""

    code = "DOCS_ID_UNRESOLVED"
    input_error = True
    fix = f"Pass the exact ID of an existing document ({DEVKIT} docs list shows them)"


class DuplicateIdError(DocsError):
    """More than one document declares the ID (``MAINTENANCE``); references to it are ambiguous."""

    code = "DOCS_ID_DUPLICATE"
    fix = "Give each document its own ID: the ID follows the document's path (RULE-id-convention)"


class UnresolvedRuleError(DocsError):
    """A rule ID given to a command names a capability with no rule of that slug, or its fragment is not a valid slug
    (``INPUT_ERROR``)."""

    code = "DOCS_RULE_UNRESOLVED"
    input_error = True
    fix = (
        "Pass the capability ID, '#' and the slug of one of its rules: the ID inside the {#...} suffix written after "
        "its bold name, else the slug the Rule IDs steps of the capability-writing instruction derive from that name"
    )


class DuplicateRuleError(DocsError):
    """Several rules of one capability share the slug (``MAINTENANCE``); the rule ID is ambiguous."""

    code = "DOCS_RULE_DUPLICATE"
    fix = (
        "Rename one of the rules, or write an explicit ASCII ID such as {#equipment-upgrade} after one rule's bold "
        "name, so each rule ID of the capability is unique (RULE-capability-rule-ids)"
    )


class UnresolvedEntryError(DocsError):
    """The requested glossary entry key is missing or malformed."""

    code = "DOCS_ENTRY_UNRESOLVED"
    input_error = True
    fix = "Show the parent glossary and use the explicit key from a glossary heading"


class DuplicateEntryError(DocsError):
    """Several headings in one glossary declare the same entry key."""

    code = "DOCS_ENTRY_DUPLICATE"
    fix = "Give each glossary entry a unique {#key} and update citations to the renamed entries"


class DocsConfigError(DocsError, ConfigError):
    """The ``[tool.docs]`` table of ``.devkit/config.toml`` is malformed (``INPUT_ERROR``)."""

    code = "DOCS_CONFIG_INVALID"
    target_files = (".devkit/config.toml",)
    fix = "Correct the value the message names in the [tool.docs] table of .devkit/config.toml, then rerun"


class GlossaryInvalidError(DocsError):
    """A selected ``steering/glossary.yaml`` (global or of a registered namespace) cannot be read or does not hold
    ``terms: [{primary, synonyms}]`` (``INPUT_ERROR``); the raiser names that file as the target and in the fix."""

    code = "DOCS_GLOSSARY_INVALID"
    input_error = True


class ListStatusUnknownNotice(DocsError):
    """``devkit docs list --status``: a requested status occurs on no indexed document of the selected kinds
    (``NOTICE``); the filter still applies, since a valid status may simply be unused so far."""

    code = "DOCS_LIST_STATUS_UNKNOWN"
    level = Level.NOTICE
    fix = f"Pass a status the documents of the selected kinds carry ({DEVKIT} docs list shows them)"


class ListAreaNoMatchNotice(DocsError):
    """``devkit docs list --area``: no area of the documents the other filters select contains the text, so the page is
    empty (``NOTICE``); the message names the text and the ``fix`` the existing areas of that selection."""

    code = "DOCS_LIST_AREA_NO_MATCH"
    level = Level.NOTICE
    fix = f"Pass a text a document's frontmatter area contains ({DEVKIT} docs list shows them)"


class AreaUnknownError(DocsError):
    """``AreaRollupUseCase``: no indexed document of the selected namespaces, historical ones included, has the
    frontmatter ``area`` given (``INPUT_ERROR``); the raiser lists the areas those documents carry in the fix."""

    code = "DOCS_AREA_UNKNOWN"
    input_error = True
    fix = f"Pass an area a document's frontmatter area equals ({DEVKIT} docs list shows them)"


class AdrTracePlannedStaleNotice(DocsError):
    """A Decision Outcome item of an accepted decision marks a trace ``(planned)`` or cites a drafted rule although
    what it names has landed (``NOTICE``); the raiser's fix names the backticked trace that replaces the marker. Reported
    by devkit-docs' ``devkit.hygiene`` extension ``docs-adr-traces``; it never changes the exit code."""

    code = "DOCS_ADR_TRACE_PLANNED_STALE"
    level = Level.NOTICE
    fix = "Replace the marked or drafted-rule trace with the backticked ID of each landed rule or document"


class OverlayFailedWarning(DocsError):
    """A ``devkit.docs.status_overlay`` extension failed to load, raised, returned something other than
    ``{document ID: {field: text}}``, named a field that is no lower-case identifier or set a field ``list`` already
    shows, a ``devkit.docs.active_work`` provider failed to load, raised or returned a malformed result
    (``list --active-work``, ``show`` and ``AreaRollupUseCase`` given ``active_work``), or a ``devkit.docs.blockers``
    provider failed to load, raised or returned a malformed result (``AreaRollupUseCase`` given ``blockers``)
    (``WARNING``); its whole result is left out."""

    code = "DOCS_OVERLAY_FAILED"
    level = Level.WARNING
    fix = "Fix or uninstall the package that registers the named extension"


class ActiveWorkPartialNotice(DocsError):
    """A ``devkit.docs.active_work`` provider skipped sources (``NOTICE``): the active work shown leaves out what those
    sources hold; ``[DETAIL]`` lists ``<source>: <reason>``. It never changes the exit code, also under ``--strict``."""

    code = "DOCS_ACTIVE_WORK_PARTIAL"
    level = Level.NOTICE
    fix = "Rerun the command once the listed sources are readable; the active work shown may be incomplete"


class BlockersPartialNotice(DocsError):
    """A ``devkit.docs.blockers`` provider skipped sources (``NOTICE``; ``AreaRollupUseCase`` given ``blockers``): the
    blockers shown leave out what those sources hold; ``[DETAIL]`` lists ``<source>: <reason>``. It never changes the
    exit code, also under ``--strict``."""

    code = "DOCS_BLOCKERS_PARTIAL"
    level = Level.NOTICE
    fix = "Rerun the command once the listed sources are readable; the blockers shown may be incomplete"


class EntrypointsPathError(DocsError):
    """An entrypoint path is not a literal workspace-relative path: empty, absolute, with a ``..`` segment, a glob,
    a backslash, a drive colon or a control character (``INPUT_ERROR``)."""

    code = "DOCS_ENTRYPOINTS_PATH_INVALID"
    input_error = True
    fix = "Pass a literal workspace-relative file or directory path (no glob, no leading /, no .. segment)"
