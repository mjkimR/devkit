"""``context check``: the structure and freshness of the current-context record."""

from __future__ import annotations

from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.invocation import devkit_command

from devkit_adaptive.base.errors import ContextInvalid, ContextStale, ExtensionsRefused
from devkit_adaptive.features.context.models.headings import DEFAULT_PATH, KERNEL_HEADINGS
from devkit_adaptive.features.context.models.record import ContextCheck
from devkit_adaptive.features.context.services.record import is_commit_id, missing_headings, parse_record
from devkit_adaptive.features.context.services.staleness import commit_to_record, staleness
from devkit_adaptive.features.extensions.repositories.worktree import repository
from devkit_adaptive.features.extensions.usecases.resolve import ResolveExtensionsUseCase

RERUN = devkit_command("adaptive context check")


def _invalid_fix(headings: tuple[str, ...]) -> str:
    return (
        "Give the record an H1 title, put a Source: line naming the landed commit as the first line after it, and "
        f"keep these H2 headings of the adaptive-dev current-context template: {'; '.join(headings)}; then rerun "
        f"{RERUN}"
    )


def _stale_fix(commit: str | None) -> str:
    if commit is None:
        return f"Commit the work, update the current context, record the landed commit on its Source: line and rerun {RERUN}"
    return (
        f"Update the current context for the work since Source, record {commit} on its Source: line, then rerun {RERUN}"
    )


def _source_fix(commit: str | None) -> str:
    if commit is None:
        return (
            f"Commit the work, record the landed commit's hexadecimal commit ID on the Source: line and rerun {RERUN}"
        )
    return f"Record {commit} on the Source: line as a hexadecimal commit ID, then rerun {RERUN}"


def _record_path(repo: Path, path: str | None) -> tuple[Path, str]:
    """The record file and its worktree-relative POSIX path; a relative ``path`` is under the worktree top level."""
    value = DEFAULT_PATH if path is None else path
    if not value.strip():
        raise ArgumentError("--path is empty", target_files=["--path"], fix="Pass the current-context record's path")
    candidate = Path(value)
    resolved = (candidate if candidate.is_absolute() else repo / candidate).resolve()
    try:
        relative = resolved.relative_to(repo)
    except ValueError as exc:
        raise ArgumentError(
            f"--path {value} is outside the worktree {repo}",
            target_files=["--path"],
            fix="Pass a path inside the worktree, relative to its top level",
        ) from exc
    if not relative.parts:
        raise ArgumentError(
            f"--path {value} names the worktree itself",
            target_files=["--path"],
            fix="Pass the current-context record's file path",
        )
    return resolved, relative.as_posix()


class CheckContextUseCase(BaseUseCase):
    """Check the current-context record without writing anything and without reading the approach.

    ``execute(root, path=None, bundle=None) -> ContextCheck``: ``root`` is the workspace root (any directory of the
    Git worktree); ``path`` the record, relative to the worktree top level (default ``.devkit/adaptive-dev.md``);
    ``bundle`` an unsynced bundle source whose extension headings replace the project's.

    Errors (``ADAPTIVE_CONTEXT_INVALID``, one per problem, or the extension refusal's findings) fail the check;
    staleness is one ``ADAPTIVE_CONTEXT_STALE`` warning naming the commit to record. Raises
    ``RepositoryUnsupported`` outside Git and ``ArgumentError`` for a path outside the worktree.
    """

    def execute(self, root: Path, path: str | None = None, bundle: Path | None = None) -> ContextCheck:
        repo = repository(root)
        record_file, record = _record_path(repo, path)
        errors: list[AdvisoryError] = []
        extension_headings: tuple[str, ...] = ()
        try:
            extension_headings = ResolveExtensionsUseCase().execute(repo, bundle).headings
        except ExtensionsRefused as refused:
            errors.extend(refused.findings)
        headings = tuple(dict.fromkeys((*KERNEL_HEADINGS, *extension_headings)))
        fix = _invalid_fix(headings)
        if not record_file.is_file():
            errors.append(
                ContextInvalid(f"current-context record {record} does not exist", fix=fix, target_files=[record])
            )
            return ContextCheck(record, None, headings, headings, None, None, tuple(errors))
        parsed = parse_record(record_file.read_text(encoding="utf-8", errors="replace"))
        if parsed.title is None:
            errors.append(ContextInvalid(f"{record} has no H1 title", fix=fix, target_files=[record]))
        if parsed.source is None:
            errors.append(
                ContextInvalid(
                    f"{record} has no Source: line as the first non-blank line after its H1 title",
                    fix=fix,
                    target_files=[record],
                )
            )
        missing = missing_headings(parsed, headings)
        errors.extend(
            ContextInvalid(f"{record} lacks the H2 heading: {heading}", fix=fix, target_files=[record])
            for heading in missing
        )
        if parsed.source is None:
            return ContextCheck(record, None, headings, missing, None, None, tuple(errors))
        if not is_commit_id(parsed.source):
            # A symbolic revision (HEAD, a branch) follows HEAD, so Source..HEAD would never show later work.
            target = commit_to_record(repo, record)
            errors.append(
                ContextInvalid(
                    f"{record} Source: {parsed.source} is no hexadecimal commit ID",
                    fix=_source_fix(target),
                    target_files=[record],
                )
            )
            return ContextCheck(record, parsed.source, headings, missing, None, target, tuple(errors))
        found = staleness(repo, parsed.source, record)
        notices: tuple[AdvisoryError, ...] = ()
        if found.stale:
            notices = (
                ContextStale(
                    f"current context {record} is stale: {found.reason}",
                    *found.commits,
                    fix=_stale_fix(found.commit),
                    target_files=[record],
                ),
            )
        return ContextCheck(record, parsed.source, headings, missing, found.stale, found.commit, tuple(errors), notices)
