"""Stable advisories of the ``devkit adaptive`` commands.

Kernel codes (extensions, boundary, plan and context) follow the assignment codes, which the assignment feature still
raises until it is trimmed into the boundary feature.
"""

from collections.abc import Sequence

from devkit.advisory import Actor, AdvisoryError, ExitCode, Level, Retry
from devkit_dist.base.invocation import devkit_command


class AdaptiveError(AdvisoryError):
    """Base for adaptive advisories: an input or returned-work problem the caller corrects, then reruns."""

    input_error = True
    retry = Retry.AFTER_FIX
    fix = "Correct the command input, the extension or the returned work, then rerun the command"


class RepositoryUnsupported(AdaptiveError):
    code = "ADAPTIVE_REPOSITORY_UNSUPPORTED"


class LedgerUnreadable(AdaptiveError):
    code = "ADAPTIVE_LEDGER_UNREADABLE"
    input_error = False
    actor = Actor.USER
    fix = "Ask whether to move the damaged ledger aside before recording further assignments"


class LedgerUnwritable(AdaptiveError):
    code = "ADAPTIVE_LEDGER_UNWRITABLE"
    input_error = False
    actor = Actor.USER
    fix = "Report assignments as unrecorded and ask the user to restore write access to the ledger"


class AssignmentUnknown(AdaptiveError):
    code = "ADAPTIVE_ASSIGNMENT_UNKNOWN"


class AssignmentExists(AdaptiveError):
    code = "ADAPTIVE_ASSIGNMENT_EXISTS"


class AssignmentClosed(AdaptiveError):
    code = "ADAPTIVE_ASSIGNMENT_CLOSED"


class AssignmentNotReturned(AdaptiveError):
    code = "ADAPTIVE_ASSIGNMENT_NOT_RETURNED"


class WorktreeUnavailable(AdaptiveError):
    code = "ADAPTIVE_WORKTREE_UNAVAILABLE"


class RevisionUnresolved(AdaptiveError):
    code = "ADAPTIVE_REVISION_UNRESOLVED"


class GoverningUnresolved(AdaptiveError):
    code = "ADAPTIVE_GOVERNING_UNRESOLVED"
    fix = "Correct the governing value, bring the document into the assignment worktree, or pass an absolute path of a readable copy"


class ScopeOverlap(AdaptiveError):
    code = "ADAPTIVE_SCOPE_OVERLAP"
    fix = "Narrow the write scope, close the other assignment when finished, or name it in --depends-on for sequenced work"


class AuthorityNotNarrowed(AdaptiveError):
    code = "ADAPTIVE_AUTHORITY_NOT_NARROWED"


class ChildrenOutstanding(AdaptiveError):
    code = "ADAPTIVE_CHILDREN_OUTSTANDING"


class ReturnNotCompleted(AdaptiveError):
    exit_code = ExitCode.FINDINGS

    code = "ADAPTIVE_RETURN_NOT_COMPLETED"


class BaseNotAncestor(AdaptiveError):
    exit_code = ExitCode.FINDINGS

    code = "ADAPTIVE_BASE_NOT_ANCESTOR"


class HeadMoved(AdaptiveError):
    exit_code = ExitCode.FINDINGS

    code = "ADAPTIVE_HEAD_MOVED"


class CommitNotGranted(AdaptiveError):
    exit_code = ExitCode.FINDINGS

    code = "ADAPTIVE_COMMIT_NOT_GRANTED"


class ScopeViolation(AdaptiveError):
    exit_code = ExitCode.FINDINGS

    code = "ADAPTIVE_SCOPE_VIOLATION"


class CheckOutcomeMissing(AdaptiveError):
    exit_code = ExitCode.FINDINGS

    code = "ADAPTIVE_CHECK_OUTCOME_MISSING"


class CheckNotPassed(AdaptiveError):
    exit_code = ExitCode.FINDINGS

    code = "ADAPTIVE_CHECK_NOT_PASSED"


class UncommittedChanges(AdaptiveError):
    code = "ADAPTIVE_UNCOMMITTED_CHANGES"
    level = Level.WARNING


class ClosedUnverified(AdaptiveError):
    code = "ADAPTIVE_CLOSED_UNVERIFIED"
    level = Level.WARNING


class LedgerFragmentIgnored(AdaptiveError):
    code = "ADAPTIVE_LEDGER_FRAGMENT_IGNORED"
    level = Level.WARNING


class PreexistingDirty(AdaptiveError):
    """``verify``: paths already dirty at assignment are excluded from the check (``NOTICE``); nothing to correct."""

    code = "ADAPTIVE_PREEXISTING_DIRTY"
    level = Level.NOTICE
    fix = None  # the base's input-correction fix does not apply to a notice
    brief = True  # informational: nothing to do, so no [ACTION] line


# Kernel codes.


class ExtensionInvalid(AdaptiveError):
    """``extensions check``: one invalid item of an adaptive extension; ``show`` and ``plan`` refuse on it."""

    exit_code = ExitCode.FINDINGS
    code = "ADAPTIVE_EXTENSION_INVALID"
    fix = (
        f"Correct the named entry in the bundle's adaptive/extension.toml or in [tool.devkit-adaptive] of "
        f".devkit/config.toml (schema 1), then rerun {devkit_command('adaptive extensions check')}"
    )


class ExtensionConflict(AdaptiveError):
    """Two sources define one role ID, one check ID in a tier or gate, one gate name or one route condition."""

    exit_code = ExitCode.FINDINGS
    code = "ADAPTIVE_EXTENSION_CONFLICT"
    fix = (
        "Rename the entry in the project configuration, or list the bundle entry's ID in disable under "
        "[tool.devkit-adaptive] and add the project's own"
    )


class CommandUnresolved(AdaptiveError):
    """``extensions check --resolve-commands``: a check's ``argv[0]`` does not resolve on this machine."""

    exit_code = ExitCode.FINDINGS
    code = "ADAPTIVE_COMMAND_UNRESOLVED"
    fix = f"Install the named command or put it on PATH, run {devkit_command('sync')} for a missing bundle script, or disable the check"


class BoundaryExists(AdaptiveError):
    """``boundary snapshot`` of a task that already has a record."""

    exit_code = ExitCode.FINDINGS
    code = "ADAPTIVE_BOUNDARY_EXISTS"
    fix = "Pass --replace to record the task again, or choose another task ID"


class BoundaryUnknown(AdaptiveError):
    """``boundary audit|clear`` or ``plan --task`` names a task without a record."""

    exit_code = ExitCode.FINDINGS
    code = "ADAPTIVE_BOUNDARY_UNKNOWN"
    fix = (
        f"Run {devkit_command('adaptive boundary list')} for the recorded task IDs, or record the task with "
        f"{devkit_command('adaptive boundary snapshot')}"
    )


class BoundaryRecordInvalid(AdaptiveError):
    """A boundary record that cannot be parsed; the command skips it and continues."""

    level = Level.WARNING
    code = "ADAPTIVE_BOUNDARY_RECORD_INVALID"
    fix = (
        f"Record the task again with {devkit_command('adaptive boundary snapshot --replace')}, or remove it with "
        f"{devkit_command('adaptive boundary clear')}"
    )


class BoundaryViolation(AdaptiveError):
    """``boundary audit``: a returned task changed what its record does not grant."""

    exit_code = ExitCode.FINDINGS
    code = "ADAPTIVE_BOUNDARY_VIOLATION"
    fix = "Return the task for a bounded repair that reverts the named change, or record a wider scope first"


class ProjectCheckMissing(AdaptiveError):
    """``plan --tier batch``: no project-sourced batch check names the project's complete verification."""

    level = Level.WARNING
    code = "ADAPTIVE_PROJECT_CHECK_MISSING"
    fix = (
        "Declare the project's complete verification as a [[tool.devkit-adaptive.checks.batch]] entry in "
        ".devkit/config.toml"
    )


class ContextInvalid(AdaptiveError):
    """``context check``: the current-context record is missing, or lacks a heading or its ``Source:`` line."""

    exit_code = ExitCode.FINDINGS
    code = "ADAPTIVE_CONTEXT_INVALID"
    fix = "Restore the record's headings and Source: line from the adaptive-dev current-context template"


class ContextStale(AdaptiveError):
    """``context check``: commits after the record's ``Source`` changed other paths, or ``Source`` is unusable."""

    level = Level.WARNING
    code = "ADAPTIVE_CONTEXT_STALE"
    fix = "Update the current context and record the landed commit on its Source: line"


class ExtensionsRefused(AdaptiveError):
    """The extensions could not be resolved: ``findings`` holds every ``ADAPTIVE_EXTENSION_INVALID``,
    ``ADAPTIVE_EXTENSION_CONFLICT`` or ``ADAPTIVE_COMMAND_UNRESOLVED`` finding, and this error carries the first
    one's code and fix so an uncaught refusal still renders one coded advisory with every finding as a detail."""

    exit_code = ExitCode.FINDINGS

    def __init__(self, findings: Sequence[AdvisoryError]) -> None:
        if not findings:
            raise ValueError("a refusal needs at least one finding")
        first = findings[0]
        targets = sorted({target for finding in findings for target in finding.target_files})
        super().__init__(
            f"adaptive extensions are invalid: {len(findings)} finding(s)",
            *(f"{finding.code}: {finding.message}" for finding in findings),
            code=first.code,
            fix=first.fix,
            target_files=targets,
        )
        self.findings: tuple[AdvisoryError, ...] = tuple(findings)
