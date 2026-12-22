"""``devkit spec proposal new|padr|accept|accept-plan|handoff|prune|settle-conflicts|check|report``: plan a
proposal, record its preliminary decisions, record the user's acceptance, hand it off, settle the base-merge conflicts
its ID rewrites cause, and guard Backlog changes.

Text output (paths are relative to the workspace root):

- ``new``: ``[PROPOSAL: <id> path= dir= target_docs= workflow= planning_effort= dev_effort=]``, with a trailing
  ``namespace=`` when the bundle reports one (``CreatedProposal.namespace``), and, when ``proposal.md`` is bound to a
  workflow, ``[NEXT_CMD: uv run devkit workflow next --unit <dir>]``.
- ``padr``: ``[PADR: <id> path= proposal=]``.
- ``prune``: ``[PRUNED: <dir>]`` per empty proposal directory removed, else ``[OK: nothing to prune]``.
- ``settle-conflicts``: ``[SETTLED: <path> kept=base|task result=content|deleted]`` per settled path,
  ``[UNSETTLED: <path> reason=]`` per path left unmerged, ``[CONFLICTS: settled= unsettled=]`` and, when no unmerged
  path remains, ``[NEXT_CMD: uv run devkit rules fix]``; exit ``1`` with ``SPEC_CONFLICTS_REMAIN`` while any remains,
  ``2`` with ``SPEC_MERGE_NOT_IN_PROGRESS`` outside a merge.
- ``report``: the report template Markdown of the source itself, read-only and nothing published (JSON: ``proposal``,
  ``source_sha``, ``report``); ``source_sha`` defaults to the workspace ``HEAD``.
- ``accept`` (``--direct`` only): ``[ACCEPTED: ... form=direct|repair]`` for a direct acceptance or a repair on the
  base checkout, and ``[ACCEPT_CHECK: ... eligible=yes|no]`` with ``--check`` and nothing written (exit ``1`` when not
  eligible). Without ``--direct`` it writes nothing and exits ``2`` with ``SPEC_PROPOSAL_ACCEPT_REFUSED``, whose fix
  names ``accept-plan`` for a proposal in review. Refusals: ``SPEC_PROPOSAL_ACCEPT_REFUSED``,
  ``SPEC_PROPOSAL_NOT_ELIGIBLE``, ``SPEC_PROPOSAL_WRONG_WORKTREE``, ``SPEC_PROPOSAL_GATE_NOT_OPEN``,
  ``SPEC_PROPOSAL_POLICY_NOT_AUTO``.
- ``accept-plan`` (the composed acceptance) and ``handoff --effort`` print through ``_echo_composed``: the success
  kind, ``<KIND>_STOPPED`` after partial effects (exit ``1``), or the refusal itself (exit ``2``). A composed
  acceptance that integrated adds ``target_sha=`` (the merged target), ``landed_sha=`` and the delivery provider's
  ``verification=``; ``accept-plan --mode accept_and_handoff`` adds ``handoff=not_started``. ``handoff --effort``
  adds ``commit=``: the handoff's own commit, ``-`` when none landed (``SPEC_HANDOFF_COMMIT_REFUSED``).
- ``check``: ``[PROPOSAL: <id> path= status=draft editable=yes]`` when Backlog may edit, split or delete the proposal;
  ``SPEC_PROPOSAL_IN_PLANNING`` (exit ``1``) while its ``plan-<slug>`` exists or once it left ``draft``.
- ``handoff``: ``[HANDOFF: <proposal id> spec= dir= workflow=]`` (with ``dev_effort=`` when the proposal declared it),
  then ``[TARGET_DOCS: <path>]``,
  ``[MATERIALS: <dir>]`` (``merged=yes`` when the materials were merged into an existing directory), one
  ``[DROPPED_DUPLICATE: <path>]`` per kept file whose byte-identical proposal copy was dropped, one
  ``[PROMOTED_ADR: <id> path= padr=]`` per promoted decision, one
  ``[SUPERSEDED_IN_PART: <adr> path= line= by=]`` per "Superseded in part by" line written into an ADR a promoted
  decision supersedes in part, one
  ``[DROPPED_RECORD: <path>]`` per workflow record of the proposal unit removed with it, one
  ``[CARRIED_GATE: <request> decision=<path>]`` per approval of the proposal (``gate:plan-accept``) recorded in the spec under its name, one
  ``[REWRITTEN: <path>:<line> kind=link|id|path from= to=]`` per rewritten link, reference or code-span path, one
  ``[UNRESOLVED_LINK: <path>:<line> kind= target= reason=]`` per link or reference left as it was,
  ``[SCOPE: <task> namespace= ... token=]`` when it registered the bundle's work scope, and
  ``[NEXT_CMD: uv run devkit workflow next --unit <dir>]`` when ``spec.md`` is bound to a workflow. With ``--effort``,
  it composes Development worktree creation and handoff, reporting status and authority.

A handoff inside a linked worktree registers the new bundle in the work-scope registry (``devkit spec scope
register``) at either ``[tool.spec] worktree`` level; a registration failure is only a verbose diagnostic and leaves
the handoff done.

A gate of the spec that could not be recorded is a ``SPEC_PROPOSAL_GATE_NOT_CARRIED`` warning, unresolved links a
``SPEC_PROPOSAL_LINK_UNRESOLVED`` warning, rewritten ID references a ``SPEC_PROPOSAL_REFS_REWRITTEN`` notice and an
unbound proposal or spec a ``SPEC_PROPOSAL_UNBOUND`` notice, all on stderr.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import click
from devkit.advisory import Actor, AdvisoryError, ExitCode, Retry
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    exit_on_warnings,
    fields_line,
    is_json,
    output_settings,
    resolve_root,
    sentinel,
    workspace_option,
)
from devkit_docs.base.layout import EFFORTS

from devkit_spec.adapters.cli import TASK_CONTEXT, single_context
from devkit_spec.base.errors import SpecError
from devkit_spec.features.delivery.usecases.handoff import HandoffProposalUseCase
from devkit_spec.features.delivery.usecases.native_handoff import HandoffUseCase
from devkit_spec.features.delivery.usecases.native_plan_accept import PlanAcceptUseCase
from devkit_spec.features.proposals import SettleConflictsUseCase
from devkit_spec.features.proposals.usecases.accept import ACTOR, DirectAcceptProposalUseCase
from devkit_spec.features.proposals.usecases.backlog import CheckBacklogUseCase
from devkit_spec.features.proposals.usecases.prune import PruneProposalsUseCase
from devkit_spec.features.proposals.usecases.scaffold import CreateProposalDecisionUseCase, CreateProposalUseCase
from devkit_spec.features.scope.cli.output import echo_registered, registered_dict
from devkit_spec.utils.advisory import restore_advisory

WORKSPACE = workspace_option()


SUCCESS = frozenset({"accepted", "handed_off"})


def _advisory(item: dict[str, Any]) -> AdvisoryError:
    """Rebuild a serialized lifecycle advisory; its ``ERROR`` keeps its exit code."""
    return restore_advisory(
        item,
        actor=Actor.DEVELOPER,
        retry=Retry.AFTER_FIX,
        message="Lifecycle operation reported an advisory",
        restore_exit_code=True,
    )


def _result_advisories(result: dict[str, Any]) -> tuple[list[AdvisoryError], list[AdvisoryError]]:
    """The errors and the warnings and notices of a composed result, its handoff's included, each once."""
    handoff = result.get("handoff") or {}
    seen: set[tuple[object, object]] = set()
    errors: list[AdvisoryError] = []
    notices: list[AdvisoryError] = []
    for key, into in (("errors", errors), ("notices", notices)):
        for item in [*result.get(key, []), *handoff.get(key, [])]:
            identity = (item.get("code"), item.get("message"))
            if identity not in seen:
                seen.add(identity)
                into.append(_advisory(item))
    return errors, notices


def _composed_exit(result: dict[str, Any], errors: list[AdvisoryError], effects: bool) -> int:
    """``0`` for a completed outcome, ``2`` when nothing was done, ``1`` when effects stopped part-way."""
    if result.get("status") in SUCCESS and not errors:
        return 0
    return 1 if effects else 2


def _echo_composed(kind: str, slug: str, result: dict[str, Any], effects: bool, **fields: object) -> None:
    """Print a composed acceptance or handoff and exit with its outcome (``ARCH-08-1-agent-output``).

    A completed outcome prints ``[<kind>: ...]``; one that stopped part-way prints ``[<kind>_STOPPED: ...]`` with the
    completed effects, exits ``1`` and renders its errors last; one that did nothing is its errors, the last
    one deciding (always exit ``2``; ``{"error": <last>, "errors": [<the others>], "notices": [...]}`` under
    ``--format json``). The next command, when there is one, follows as
    ``[NEXT_CMD: ...]``, else the next action as ``[NEXT_ACTION: ...]``.
    """
    errors, notices = _result_advisories(result)
    code = _composed_exit(result, errors, effects)
    if code == 2:
        if not errors:
            errors = [SpecError(f"PROP-{slug}: the composed operation stopped with status {result.get('status')}")]
        if output_settings().json:
            # One error document: the decisive (last) error, the earlier ones beside it, exit 2 whatever they carry.
            document: dict[str, Any] = {"error": errors[-1].to_dict()}
            if len(errors) > 1:
                document["errors"] = [error.to_dict() for error in errors[:-1]]
            echo_json(document | {"notices": [notice.to_dict() for notice in notices]})
        else:
            echo_notices(notices)
            for error in errors:  # every error once; the last one ends the output
                click.echo(error.render(), err=True)
        raise click.exceptions.Exit(int(ExitCode.ERROR))
    if output_settings().json:
        echo_json(result)
    else:
        name = kind if code == 0 else f"{kind}_STOPPED"
        click.echo(sentinel(name, f"PROP-{slug}", status=result.get("status", "-"), **fields))
        handoff = result.get("handoff") or {}
        # A nested handoff's next command holds only for a completed outcome; a stopped one names its own next step.
        command = result.get("next_command") or (handoff.get("next_command") if code == 0 else None)
        if command:
            click.echo(f"[NEXT_CMD: {command}]")
        elif result.get("next_action"):
            click.echo(sentinel("NEXT_ACTION", result["next_action"]))
    echo_notices(notices)
    if code == 0:
        exit_on_warnings(notices)
        return
    if not output_settings().json:
        for error in errors:
            click.echo(error.render(), err=True)
    raise click.exceptions.Exit(code)


@click.group(name="proposal")
def proposal_group() -> None:
    """Plan proposals in docs/proposals/ and hand approved ones off to spec bundles."""


@proposal_group.command(name="new")
@click.argument("slug")
@click.option("--title", "-t", default=None, help="Proposal title [default: the slug]")
@click.option("--target-area", "-a", default=None, help="Capability area the proposal targets (capabilities/<area>/)")
@click.option(
    "--milestone", "-m", default=None, help="Existing MS-<slug> milestone ID at the global or a namespace roadmap root"
)
@click.option(
    "--task-kind",
    default=None,
    help="task-kind of the work: feature or bugfix; the spec follows sdd-spec-<task-kind> after handoff "
    "[default: feature]",
)
@click.option(
    "--planning-effort",
    default=None,
    help="Recommended activity-effort hint for Planning: low, medium or high [default: medium]",
)
@click.option(
    "--dev-effort",
    default=None,
    help="Recommended activity-effort hint for Development: low, medium or high [default: medium]",
)
@click.option(
    "--namespace",
    default=None,
    help="Document namespace of the bundle: global or a registered package; carried to spec.md "
    "[default: the current directory's]",
)
@click.option(
    "--summary",
    default=None,
    help="One or two English sentences: what the proposal changes and why; carried to spec.md [default: none]",
)
@click.option(
    "--supersedes",
    default=None,
    help="PROP-<slug> of the accepted proposal this draft replaces (close by supersede) [default: none]",
)
@click.option("--decomposed-from", default=None, help="PROP-<slug> of the editable draft being decomposed")
@click.option("--needs-decompose", is_flag=True, help="Mark the draft to be split in Backlog before Planning starts")
@click.option(
    "--from-queue",
    is_flag=True,
    help="Adopt the published queued proposal in place. Supply --task-kind and --task-context only.",
)
@click.option(
    "--with-target-docs",
    is_flag=True,
    help="Also scaffold target-docs.md, the Living Spec blueprint; to an existing bundle without it, add only that"
    " file (the other options of new are refused)",
)
@TASK_CONTEXT
@WORKSPACE
@FORMAT_OPTION
@boundary
def new_cmd(
    slug: str,
    title: str | None,
    target_area: str | None,
    milestone: str | None,
    task_kind: str | None,
    planning_effort: str | None,
    dev_effort: str | None,
    namespace: str | None,
    summary: str | None,
    supersedes: str | None,
    decomposed_from: str | None,
    needs_decompose: bool,
    from_queue: bool,
    with_target_docs: bool,
    task_context: tuple[str, ...],
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Scaffold the proposal bundle docs/proposals/PROP-<SLUG>/, or add target-docs.md to it (--with-target-docs)."""
    created = CreateProposalUseCase().execute(
        resolve_root(workspace_root),
        slug,
        title=title,
        target_area=target_area,
        milestone=milestone,
        task_kind=task_kind,
        planning_effort=planning_effort,
        dev_effort=dev_effort,
        namespace=namespace,
        summary=summary,
        supersedes=supersedes,
        decomposed_from=decomposed_from,
        needs_decompose=needs_decompose,
        from_queue=from_queue,
        with_target_docs=with_target_docs,
        cwd=Path.cwd(),
        task_context=single_context(task_context),
    )
    if is_json(output_format):
        echo_json(created.to_dict())
    else:
        click.echo(
            sentinel(
                "PROPOSAL",
                created.id,
                path=created.path,
                dir=created.dir,
                target_docs=created.target_docs,
                workflow=created.workflow,
                planning_effort=created.planning_effort,
                dev_effort=created.dev_effort,
                **({"namespace": created.namespace} if created.namespace else {}),
            )
        )
        if created.next_command:
            click.echo(f"[NEXT_CMD: {created.next_command}]")
    echo_notices(created.notices)
    exit_on_warnings(created.notices)


@proposal_group.command(name="padr")
@click.argument("slug")
@click.argument("title")
@click.option(
    "--summary",
    default=None,
    help="One or two English sentences: what the decision defines; kept by the promoted ADR [default: none]",
)
@click.option(
    "--slug",
    "padr_slug",
    default=None,
    help="Slug of the PADR ID and file name; its first word needs a letter [default: the title's slug]",
)
@TASK_CONTEXT
@WORKSPACE
@FORMAT_OPTION
@boundary
def padr_cmd(
    slug: str,
    title: str,
    summary: str | None,
    padr_slug: str | None,
    task_context: tuple[str, ...],
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Record a preliminary decision PADR-<slug> in proposal SLUG's decisions/ (the title's slug unless --slug)."""
    created = CreateProposalDecisionUseCase().execute(
        resolve_root(workspace_root),
        slug,
        title,
        summary=summary,
        padr_slug=padr_slug,
        task_context=single_context(task_context),
    )
    if is_json(output_format):
        echo_json(created.to_dict())
        return
    click.echo(sentinel("PADR", created.id, path=created.path, proposal=created.proposal))


@proposal_group.command(name="accept")
@click.argument("slug")
@click.option(
    "--by",
    "actor",
    required=True,
    type=click.Choice([ACTOR, "policy"]),
    help="Decision authority: user acceptance or owning plan-accept=auto policy",
)
@click.option(
    "--note",
    default="",
    help="The decision note; with --direct the reason the draft was eligible (required) [default: none]",
)
@click.option(
    "--direct",
    is_flag=True,
    help="Required: accept an eligible draft on the base checkout without Planning, or repair an accepted proposal "
    "that has no gate:plan-accept record and no worker envelope (after Planning use accept-plan)",
)
@click.option("--check", "check_only", is_flag=True, help="Run every check and write nothing")
@TASK_CONTEXT
@WORKSPACE
@FORMAT_OPTION
@boundary
def accept_cmd(
    slug: str,
    actor: str,
    note: str,
    direct: bool,
    check_only: bool,
    task_context: tuple[str, ...],
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Accept an eligible draft SLUG directly (--direct), or repair an accepted proposal without its record.

    Requires --direct: a proposal in review is accepted after Planning with `accept-plan`, which also merges the
    Planning branch. Policy authority is available only when the owning plan-accept policy is auto.
    """
    result = DirectAcceptProposalUseCase().execute(
        resolve_root(workspace_root),
        slug,
        by=actor,
        note=note,
        direct=direct,
        check=check_only,
        task_context=single_context(task_context),
    )
    if is_json(output_format):
        echo_json(result.to_dict())
    elif result.checked:
        click.echo(
            sentinel(
                "ACCEPT_CHECK",
                result.proposal,
                form=result.form,
                path=result.path,
                eligible=result.eligible,
                pending=",".join(result.pending) or "-",
            )
        )
    if result.checked or is_json(output_format):
        if not result.eligible:
            # The real run refuses a pending condition (SPEC_PROPOSAL_NOT_ELIGIBLE): the check's answer is negative.
            raise click.exceptions.Exit(int(ExitCode.FINDINGS))
        return
    click.echo(
        sentinel(
            "ACCEPTED",
            result.proposal,
            form=result.form,
            path=result.path,
            status=result.status,
            decision=result.decision,
        )
    )


@proposal_group.command(name="accept-plan")
@click.argument("slug")
@click.option(
    "--by",
    "actor",
    required=True,
    type=click.Choice([ACTOR, "policy"]),
    help="Decision authority: user acceptance or owning plan-accept=auto policy",
)
@click.option(
    "--mode",
    required=True,
    type=click.Choice(["accept_only", "accept_and_handoff"]),
    help="Accept and integrate plan-<slug> (accept_only), or also prepare the Development handoff, leaving it not "
    "started (accept_and_handoff)",
)
@click.option(
    "--effort",
    type=click.Choice(list(EFFORTS)),
    default=None,
    help="The Development activity-effort; required by accept_and_handoff",
)
@TASK_CONTEXT
@WORKSPACE
@FORMAT_OPTION
@boundary
def accept_plan_cmd(
    slug: str,
    actor: str,
    mode: str,
    effort: str | None,
    task_context: tuple[str, ...],
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Accept reviewed proposal SLUG and integrate and clean up plan-SLUG, from the retained base checkout.

    It has no dry run: its readiness refusals come before the first write, and a later failure returns
    needs_recovery with completed_steps. For read-only material run `devkit spec proposal report SLUG` and
    `devkit workflow envelope check --unit <proposal dir>`. Under ask policy it follows the user's approval; policy
    authority is available only when the retained base declares plan-accept=auto.
    """
    result = PlanAcceptUseCase(resolve_root(workspace_root)).execute(
        slug, mode=mode, effort=effort, by=actor, task_context=single_context(task_context)
    )
    merged = {
        key: result[name]
        for key, name in (
            ("target_sha", "target_sha"),
            ("landed_sha", "landed_sha"),
            ("verification", "verification"),
            ("handoff", "handoff_status"),
        )
        if result.get(name)
    }
    _echo_composed(
        "ACCEPTED",
        slug,
        result,
        bool(result.get("completed_steps")),
        mode=result.get("mode", mode),
        authority=result.get("acceptance_authority", "-"),
        completed=",".join(result.get("completed_steps", [])) or "-",
        **merged,
    )


@proposal_group.command(name="handoff")
@click.argument("slug")
@click.option(
    "--effort",
    type=click.Choice(list(EFFORTS)),
    default=None,
    help="Compose from the retained base: create dev-<slug>, run setup and hand off at this Development "
    "activity-effort [default: the plain handoff in the dev-<slug> checkout]",
)
@TASK_CONTEXT
@WORKSPACE
@FORMAT_OPTION
@boundary
def handoff_cmd(
    slug: str, effort: str | None, task_context: tuple[str, ...], workspace_root: str | None, output_format: str
) -> None:
    """Hand off SLUG; with --effort, compose Development worktree creation and handoff."""
    root = resolve_root(workspace_root)
    if effort is not None:
        result = HandoffUseCase(root).execute(slug, effort, task_context=single_context(task_context))
        handoff = result.get("handoff") or {}
        worktree = result.get("worktree") or {}
        _echo_composed(
            "HANDOFF",
            slug,
            result,
            bool(worktree.get("created")) or result.get("status") == "needs_recovery",
            spec=handoff.get("spec", "-"),
            dir=handoff.get("dir", "-"),
            worktree=f"dev-{slug}" if worktree.get("path") else "-",
            effort=effort,
            authority=result.get("authority", "-"),
            commit=result.get("commit") or "-",
        )
        return
    completed = HandoffProposalUseCase().execute(root, slug, task_context=single_context(task_context))
    result, registered = completed.handoff, completed.registered
    if is_json(output_format):
        scope = registered_dict(registered.location, registered.record, registered.token) if registered else None
        echo_json(result.to_dict() | {"scope": scope, "notices": [item.to_dict() for item in completed.notices]})
    else:
        click.echo(
            sentinel(
                "HANDOFF",
                result.proposal,
                spec=result.spec,
                dir=result.dir,
                workflow=result.workflow,
                **({"dev_effort": result.dev_effort} if result.dev_effort else {}),
            )
        )
        if result.target_docs:
            click.echo(sentinel("TARGET_DOCS", result.target_docs))
        if result.materials:
            merged = {"merged": "yes"} if result.materials_merged else {}
            click.echo(sentinel("MATERIALS", result.materials, **merged))
        for path in result.dropped_duplicates:
            click.echo(sentinel("DROPPED_DUPLICATE", path))
        for decision in result.decisions:
            click.echo(sentinel("PROMOTED_ADR", decision.id, path=decision.path, padr=decision.padr))
        for pointer in result.pointers:
            click.echo(sentinel("SUPERSEDED_IN_PART", pointer.adr, path=pointer.path, line=pointer.line, by=pointer.by))
        for path in result.dropped_records:
            click.echo(sentinel("DROPPED_RECORD", path))
        for gate in result.carried_gates:
            click.echo(sentinel("CARRIED_GATE", gate.request, decision=gate.decision))
        for item in result.rewritten:
            click.echo(
                sentinel("REWRITTEN", f"{item.path}:{item.line}", kind=item.kind, **{"from": item.old, "to": item.new})
            )
        for item in result.unresolved:
            click.echo(
                sentinel(
                    "UNRESOLVED_LINK",
                    f"{item.path}:{item.line}",
                    kind=item.kind,
                    target=item.target,
                    reason=item.reason,
                )
            )
        if registered:
            echo_registered(registered.location, registered.record, registered.token)
        if result.next_command:
            click.echo(f"[NEXT_CMD: {result.next_command}]")
    echo_notices(completed.notices)
    exit_on_warnings(completed.notices)


@proposal_group.command(name="prune", hidden=True)
@click.argument("slug", required=False)
@workspace_option()
@FORMAT_OPTION
@boundary
def prune_cmd(slug: str | None, workspace_root: str | None, output_format: str) -> None:
    """Remove the empty docs/proposals/PROP-<SLUG>/ directories a merged handoff left (all of them without SLUG).

    Run it in the base checkout after `devkit worktree finish`; a directory holding any file is kept.
    """
    pruned = PruneProposalsUseCase().execute(resolve_root(workspace_root), slug)
    if is_json(output_format):
        echo_json({"pruned": pruned})
    elif pruned:
        for path in pruned:
            click.echo(sentinel("PRUNED", path))
    else:
        click.echo("[OK: nothing to prune]")


@proposal_group.command(name="settle-conflicts")
@WORKSPACE
@FORMAT_OPTION
@boundary
def settle_conflicts_cmd(workspace_root: str | None, output_format: str) -> None:
    """Settle the merge conflicts that only handoff ID rewrites caused, and stage them.

    Run it in the task worktree while merging the base stops on conflicts, after `devkit generated resolve`. For each
    unmerged Markdown file under docs/ or specs/ where one side only rewrote handed-off PROP- IDs against the merge
    base, the other side wins unchanged. It never commits or aborts the merge; every other conflict is listed as
    unsettled for you to resolve.
    """
    result = SettleConflictsUseCase().execute(resolve_root(workspace_root))
    if is_json(output_format):
        echo_json(result.to_dict())
    else:
        for item in result.settled:
            click.echo(sentinel("SETTLED", item.path, kept=item.kept, result=item.result))
        for item in result.unsettled:
            click.echo(sentinel("UNSETTLED", item.path, reason=item.reason))
        click.echo(fields_line("CONFLICTS", settled=len(result.settled), unsettled=len(result.unsettled)))
        if result.next_command:
            click.echo(f"[NEXT_CMD: {result.next_command}]")
        echo_notices(result.notices)
    if result.remaining:
        # Unmerged paths remain: a negative result, not a warning (--strict changes nothing).
        raise click.exceptions.Exit(int(ExitCode.FINDINGS))


@proposal_group.command(name="check")
@click.argument("slug")
@WORKSPACE
@FORMAT_OPTION
@boundary
def check_cmd(slug: str, workspace_root: str | None, output_format: str) -> None:
    """Check that Backlog may edit, split or delete proposal SLUG: a draft without a plan-<slug> branch.

    Run it before every Backlog change of a proposal. Remote branches count once fetched (git fetch first).
    """
    checked = CheckBacklogUseCase().execute(resolve_root(workspace_root), slug)
    if is_json(output_format):
        echo_json(checked.to_dict())
        return
    click.echo(sentinel("PROPOSAL", checked.id, path=checked.path, status=checked.status, editable="yes"))


@proposal_group.command(name="report")
@click.argument("slug")
@click.option(
    "--source-sha", default=None, help="Exact current committed Planning or accepted base SHA (default: HEAD)"
)
@WORKSPACE
@FORMAT_OPTION
@boundary
def report_cmd(slug: str, source_sha: str | None, workspace_root: str | None, output_format: str) -> None:
    """Print the proposal review report template for SLUG."""
    from devkit_spec.features.proposals.usecases.report import ReportTemplateUseCase

    report = ReportTemplateUseCase().execute(resolve_root(workspace_root), slug, source_sha)
    if is_json(output_format):
        echo_json({"proposal": f"PROP-{slug}", "source_sha": report.source_sha, "report": report.text})
    else:
        click.echo(report.text, nl=False)
