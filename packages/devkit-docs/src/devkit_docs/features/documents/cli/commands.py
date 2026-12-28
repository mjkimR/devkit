"""``devkit docs resolve``, ``refs`` and ``list``: find documents by ID, follow their references, browse them.

Text output (paths are relative to the workspace root):

- ``resolve``: one ``[DOCUMENT: <id> kind= status= path=]`` line per resolved ID, with ``alias=<alias>`` when the
  ID given is an alias of ``<id>`` (JSON: ``alias``, ``null`` for a declared ID), and one
  ``[CAP_RULE: <document ID>#<slug> document= document_status= path= line= name=]`` line per rule ID (JSON: ``rules``),
  and one ``[KNOWLEDGE_ENTRY: ...]`` per glossary entry (JSON: ``entries``), in argument order.
  Unresolved or duplicated IDs and fragments are errors after the lines that did resolve.
- ``refs``: ``[REF: <id> path= status= fields= count=]`` per referenced (``--direction out``) or referencing
  (``--direction in``) document, in ID order; ``path=-`` is a reference to an ID no document declares. References
  written with an alias count as references to its document: ``--direction out`` groups them under the canonical
  ID and ``--direction in`` includes them. For a rule ID ``<document ID>#<slug>``, ``in`` lists the documents citing that
  rule and ``out`` the references written inside its extent. ``--supersedes`` (an ADR or PADR only) lists the
  supersession pairs instead: ``[REF: <id> path= status= scope=whole|partial line= text=]`` per decision ``ID``
  supersedes (``out``) or ADR superseding ``ID`` (``in``), in ID order; JSON adds ``"supersedes": true``.
- ``list``: ``[DOCUMENT: <id> kind= status= path= title=]`` per document in kind, then ID order (feedback by
  severity first); a spec line adds ``tasks=<checked>/<total>`` of its ``tasks.md`` (``-`` without one) after
  ``path=``. Proposal lines add ``task_kind=``, ``planning_effort=`` and ``dev_effort=``; feedback lines add
  ``severity=``, ``scope=`` and ``target=``. JSON document entries leave out keys without a value. ``--where FIELD=A,B`` keeps documents whose frontmatter ``FIELD``
  is one of the values. ``--active-work`` keeps the documents an active-work provider attaches work to and adds
  ``active_work=<work IDs>`` after the overlay fields (JSON: ``active_work``, the items); without it no provider runs.

``refs`` and ``list`` end with ``[PAGE: total= offset= limit= count= next=]`` and, when more items follow,
``[NEXT_CMD: ...]`` for the next page. ``list`` hides historical documents (``DocumentIndex.is_browsing_historical``)
unless ``--history`` or ``--status`` is given, adds ``hidden=`` (how many it hid) to its page line and, when that is
above zero, ``[HISTORY_CMD: ...]`` repeating the command with ``--history``. Files that could not be indexed are
``DOCS_DOCUMENT_INVALID`` warnings; ``list --status`` adds a ``DOCS_LIST_STATUS_UNKNOWN`` notice naming the values no
document of the selected kinds carries, and a status overlay or active-work provider left out is a
``DOCS_OVERLAY_FAILED`` warning; a provider's skipped sources are a ``DOCS_ACTIVE_WORK_PARTIAL`` notice.
"""

from __future__ import annotations

import shlex
from collections.abc import Sequence

import click
from devkit.advisory import AdvisoryError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    echo_page,
    exit_on_problems,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_docs.adapters.cli import COMMAND
from devkit_docs.features.documents import Kind
from devkit_docs.features.documents.models.ids import split_entry
from devkit_docs.features.documents.usecases.browse import (
    ListDocumentsUseCase,
    ReferenceDocumentsUseCase,
    ResolvedEntry,
    ResolveDocumentsUseCase,
    ResolvedRule,
    feedback_fields,
    overlay_fields,
    proposal_fields,
    shown_status,
)
from devkit_docs.features.documents.usecases.supersession import SupersessionDocumentsUseCase

WORKSPACE = workspace_option()
DEFAULT_LIMIT = 20
LIMIT = click.option(
    "--limit", "-n", type=int, default=DEFAULT_LIMIT, show_default=True, help="Items per page; 0 for all"
)
OFFSET = click.option("--offset", type=int, default=0, show_default=True, help="Items to skip")
# What ``DocumentIndex.is_browsing_historical`` hides from ``list``, ``search`` and the graph.
HISTORY_HELP = (
    "Include historical documents: completed or returned spec bundles (open feedback stays visible), done or "
    "dropped milestones, and terminal statuses (feedback resolved, promoted, dismissed, forwarded; decision "
    "superseded; proposal rejected; retired Living Spec documents)"
)

NAMESPACE = click.option(
    "--namespace", default=None, help="Show this namespace and the global documents; global shows only those"
)
ALL_NAMESPACES = click.option("--all-namespaces", is_flag=True, help="Show every namespace")


def _paging_args(workspace_root: str | None, limit: int) -> list[str]:
    return [*(["-w", workspace_root] if workspace_root is not None else []), "--limit", str(limit)]


def echo_browsing_page(
    total: int, offset: int, limit: int, count: int, hidden: int, next_args: list[str], history_args: list[str]
) -> None:
    """``[PAGE: ... hidden=]``, then ``[NEXT_CMD: ...]`` when more items follow and ``[HISTORY_CMD: ...]`` when
    historical documents were hidden. ``next_args`` is the command without its ``--offset``."""
    following = offset + count if limit and offset + count < total else None
    click.echo(fields_line("PAGE", total=total, offset=offset, limit=limit, count=count, next=following, hidden=hidden))
    if following is not None:
        click.echo(f"[NEXT_CMD: {COMMAND} {shlex.join([*next_args, '--offset', str(following)])}]")
    if hidden:
        click.echo(f"[HISTORY_CMD: {COMMAND} {shlex.join(history_args)}]")


def _finish(notices: Sequence[AdvisoryError]) -> None:
    echo_notices(notices)
    exit_on_warnings(notices)


@click.command(name="resolve")
@click.argument("ids", nargs=-1, required=True, metavar="ID...")
@WORKSPACE
@FORMAT_OPTION
@boundary
def resolve_cmd(ids: tuple[str, ...], workspace_root: str | None, output_format: str) -> None:
    """Print the workspace-relative path of each document ID.

    A rule ID (CAP-X#slug or INV-x#slug) or glossary entry (KN-x#key) also prints its line.
    """
    found, errors, notices = ResolveDocumentsUseCase().execute(resolve_root(workspace_root), ids)
    if is_json(output_format):
        echo_json(
            {
                "documents": [{**item[0].to_dict(), "alias": item[1]} for item in found if isinstance(item, tuple)],
                "rules": [item.to_dict() for item in found if isinstance(item, ResolvedRule)],
                **(
                    {"entries": [item.to_dict() for item in found if isinstance(item, ResolvedEntry)]}
                    if any(split_entry(written) is not None for written in ids)
                    else {}
                ),
                "errors": [error.to_dict() for error in errors],
                "notices": [notice.to_dict() for notice in notices],
            }
        )
    else:
        for item in found:
            if isinstance(item, ResolvedEntry):
                fields = item.to_dict()
                fields.pop("id")
                click.echo(sentinel("KNOWLEDGE_ENTRY", item.id, **fields))
                continue
            if isinstance(item, ResolvedRule):
                click.echo(
                    sentinel(
                        "CAP_RULE",
                        item.id,
                        document=item.document.id,
                        document_status=item.document.status,
                        path=item.document.path,
                        line=item.rule.line,
                        name=item.rule.name,
                        **({"alias": item.alias} if item.alias else {}),
                    )
                )
                continue
            document, alias = item
            click.echo(
                sentinel(
                    "DOCUMENT",
                    document.id,
                    kind=document.kind,
                    status=document.status,
                    path=document.path,
                    **({"alias": alias} if alias else {}),
                )
            )
    echo_notices(notices)
    exit_on_problems(errors)
    exit_on_warnings(notices)


@click.command(name="refs")
@click.argument("document_id", metavar="ID")
@click.option(
    "--direction",
    type=click.Choice(["out", "in"]),
    default="out",
    show_default=True,
    help="out: documents referenced inside ID, in: documents citing ID, including a specific rule or entry",
)
@click.option(
    "--supersedes",
    is_flag=True,
    help="For an ADR or PADR: out lists the decisions ID supersedes, in the ADRs superseding ID, with scope and statement",
)
@LIMIT
@OFFSET
@WORKSPACE
@FORMAT_OPTION
@boundary
def refs_cmd(
    document_id: str,
    direction: str,
    supersedes: bool,
    limit: int,
    offset: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Follow references to or from a document, rule (CAP-X#slug or INV-x#slug) or glossary entry (KN-x#key)."""
    if supersedes:
        _supersession_page(document_id, direction, limit, offset, workspace_root, output_format)
        return
    try:
        subject, keys, items, notices = ReferenceDocumentsUseCase().execute(
            resolve_root(workspace_root), document_id, direction, limit, offset
        )
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    if is_json(output_format):
        echo_json(
            {
                "id": subject,
                "direction": direction,
                "total": len(keys),
                "offset": offset,
                "limit": limit,
                "items": [item.to_dict() for item in items],
                "notices": [notice.to_dict() for notice in notices],
            }
        )
    else:
        for item in items:
            click.echo(
                sentinel(
                    "REF",
                    item.id,
                    path=item.document.path if item.document else None,
                    status=item.document.status if item.document else None,
                    fields=",".join(sorted({ref.field for ref in item.references})),
                    count=len(item.references),
                )
            )
        args = ["refs", subject, "--direction", direction, *_paging_args(workspace_root, limit)]
        echo_page(COMMAND, len(keys), offset, limit, len(items), args)
    _finish(notices)


def _supersession_page(
    document_id: str, direction: str, limit: int, offset: int, workspace_root: str | None, output_format: str
) -> None:
    """``refs --supersedes``: one ``[REF: <id> path= status= scope= line= text=]`` per supersession pair, paged."""
    try:
        subject, total, records, notices = SupersessionDocumentsUseCase().execute(
            resolve_root(workspace_root), document_id, direction, limit, offset
        )
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    if is_json(output_format):
        echo_json(
            {
                "id": subject,
                "direction": direction,
                "supersedes": True,
                "total": total,
                "offset": offset,
                "limit": limit,
                "items": records,
                "notices": [notice.to_dict() for notice in notices],
            }
        )
    else:
        for item in records:
            click.echo(
                sentinel(
                    "REF", str(item["id"]), **{key: item[key] for key in ("path", "status", "scope", "line", "text")}
                )
            )
        args = ["refs", subject, "--supersedes", "--direction", direction, *_paging_args(workspace_root, limit)]
        echo_page(COMMAND, total, offset, limit, len(records), args)
    _finish(notices)


def _present(entry: dict[str, object]) -> dict[str, object]:
    """``entry`` without the keys that have no value: an absent key means none (context budget)."""
    return {key: value for key, value in entry.items() if value is not None}


@click.command(name="list")
@click.argument("kinds", nargs=-1, type=click.Choice([str(kind) for kind in Kind]), metavar="[KIND]...")
@click.option("--status", "-s", default=None, help="Comma-separated statuses to keep (case-insensitive)")
@click.option("--area", "-a", default=None, help="Keep documents whose frontmatter area contains this text")
@click.option("--topic", default=None, help="With knowledge alone, keep documents in this exact topic directory")
@click.option(
    "--history",
    is_flag=True,
    help=f"{HISTORY_HELP}. --status shows the statuses it names without it",
)
@click.option(
    "--where",
    "where_items",
    multiple=True,
    metavar="FIELD=VALUE[,VALUE...]",
    help="Keep documents whose frontmatter FIELD is one of the values (case-insensitive; a list field when one "
    "element is); repeat to require several fields",
)
@click.option(
    "--file",
    "file",
    default=None,
    help="Keep documents whose frontmatter entrypoints overlap this workspace-relative file or directory",
)
@click.option(
    "--active-work",
    "active_work",
    is_flag=True,
    help="Keep documents an active proposal or spec targets and add their work IDs (asks the active-work providers)",
)
@NAMESPACE
@ALL_NAMESPACES
@LIMIT
@OFFSET
@WORKSPACE
@FORMAT_OPTION
@boundary
def list_cmd(
    kinds: tuple[str, ...],
    status: str | None,
    area: str | None,
    topic: str | None,
    history: bool,
    where_items: tuple[str, ...],
    file: str | None,
    active_work: bool,
    namespace: str | None,
    all_namespaces: bool,
    limit: int,
    offset: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """List documents of the given KINDs (default: all), current ones only unless --history.

    --file finds the documents that own a code path through their ``entrypoints``; --where filters by any
    frontmatter field, such as a feedback document's severity or scope. Feedback is ordered by severity. KIND is one
    of: capability, usecase, ux, architecture, decision, proposal, proposal-decision, spec, plan, tasks, reconcile,
    feedback, material, milestone, design, domain, operations, invariant, knowledge. In a workspace with namespaces,
    the namespace of the current directory (plus the global documents) is shown unless --namespace or --all-namespaces
    says otherwise.
    """
    result = ListDocumentsUseCase().execute(
        resolve_root(workspace_root),
        kinds,
        status,
        area,
        file,
        history,
        namespace,
        all_namespaces,
        where_items,
        offset,
        limit,
        active_work,
        topic=topic,
    )
    work = result.active_work
    selected, shown, tasks, notices = result.selected, result.shown, result.tasks, result.notices
    scope, overlays, where, historical = result.scope, result.overlays, result.where, result.historical
    if is_json(output_format):
        echo_json(
            {
                "total": len(selected),
                "hidden": result.hidden,
                "offset": offset,
                "limit": limit,
                "namespace": scope.selection.name,
                "documents": [
                    _present(
                        document.to_dict()
                        | overlay_fields(document, overlays)
                        | {
                            "namespace": scope.namespace_of(document),
                            "historical": historical[document.path],
                            "tasks": tasks[document.path],
                        }
                        | proposal_fields(document)
                        | feedback_fields(document)
                        | (
                            {"active_work": [item.to_dict() for item in work.of(document.id)]}
                            if work is not None
                            else {}
                        )
                    )
                    for document in shown
                ],
                "notices": [notice.to_dict() for notice in notices],
            }
        )
    else:
        for document in shown:
            click.echo(
                sentinel(
                    "DOCUMENT",
                    document.id,
                    kind=document.kind,
                    status=shown_status(document, overlays),
                    path=document.path,
                    **{key: value for key, value in overlay_fields(document, overlays).items() if key != "status"},
                    **({"active_work": ",".join(item.id for item in work.of(document.id))} if work is not None else {}),
                    **({"tasks": tasks[document.path]} if document.kind == "spec" else {}),
                    **proposal_fields(document),
                    **feedback_fields(document),
                    **scope.fields(document),
                    title=document.title,
                )
            )
        args = ["list", *kinds]
        for flag, given in (("--status", status), ("--area", area), ("--topic", topic), ("--file", file)):
            if given is not None:
                args += [flag, given]
        args += ["--history"] if history else []
        args += ["--active-work"] if active_work else []
        for item in where:
            args += ["--where", item.given]
        args += scope.args(namespace, all_namespaces)
        next_args = [*args, *_paging_args(workspace_root, limit)]
        workspace = ["-w", workspace_root] if workspace_root is not None else []
        paging = ["--limit", str(limit)] if limit != DEFAULT_LIMIT else []
        history_args = [*args, "--history", *workspace, *paging]
        echo_browsing_page(len(selected), offset, limit, len(shown), result.hidden, next_args, history_args)
    _finish(notices)
