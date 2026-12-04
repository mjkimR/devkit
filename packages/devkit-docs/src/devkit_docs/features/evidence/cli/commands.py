"""``devkit docs evidence``: per capability rule, the collected tests marked with ``contract`` (CAP-DOCS-contract-evidence).

Text output: one ``[RULE_EVIDENCE: <rule ID> counted= excluded= conditional= status= marker= work=]`` line per rule in
capability ID, then rule order; after the line of a rule an ``ID`` argument named, one ``[EVIDENCE_TEST: <node ID>
rule= counted= reason= conditional= source=]`` line per test; then ``[EVIDENCE_SUMMARY: rules= covered= uncovered=
implemented= unverified= planned= partial= review= collected= head=]`` over the whole selection, ``[PAGE: ...]`` and, when
more rules follow, ``[NEXT_CMD: ...]``. JSON: one object with ``head``, ``summary`` (with ``statuses``), ``rules``
(each with ``status``, ``marker``, ``work`` and ``tests``), the paging keys and ``notices``. Uncovered rules and
every status are data: the command exits ``0`` when the report is produced; the notice ``RULE_REVIEW_TESTED`` never
changes it.
"""

from __future__ import annotations

import click
from devkit.advisory import AdvisoryError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    echo_page,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_docs.adapters.cli import COMMAND
from devkit_docs.features.evidence.usecases.report import EvidenceReportUseCase

DEFAULT_LIMIT = 20


@click.command(name="evidence")
@click.argument("ids", nargs=-1, metavar="[ID]...")
@click.option("--area", "-a", default=None, help="Keep capabilities whose frontmatter area contains this text")
@click.option("--uncovered", is_flag=True, help="Keep only the rules with no counted test")
@click.option(
    "--status",
    "statuses",
    multiple=True,
    metavar="STATUS",
    help=f"Keep only the rules with this computed status (repeatable): {', '.join(EvidenceReportUseCase.STATUSES)}",
)
@click.option("--limit", "-n", type=int, default=DEFAULT_LIMIT, show_default=True, help="Rules per page; 0 for all")
@click.option("--offset", type=int, default=0, show_default=True, help="Rules to skip")
@workspace_option()
@FORMAT_OPTION
@boundary
def evidence_cmd(
    ids: tuple[str, ...],
    area: str | None,
    uncovered: bool,
    statuses: tuple[str, ...],
    limit: int,
    offset: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Report the collected tests marked @pytest.mark.contract per capability rule, from one pytest --collect-only run.

    ID is a capability ID (all its rules) or a rule ID CAP-X#slug (that rule, with its tests listed); without ID every
    current capability is reported. A test counts unless it carries skip or an xfail without condition; skipif and
    conditional xfail count and are flagged conditional. The project's pytest configuration selects the tests.
    Each rule's status is planned or partial by its marker, else implemented with a counted test, else review by its
    marker, else unverified; --status unverified lists the rules that lack a test they should have.
    """
    try:
        report = EvidenceReportUseCase().execute(
            resolve_root(workspace_root), ids, area, uncovered, offset, limit, statuses
        )
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    following = offset + len(report.shown) if limit and offset + len(report.shown) < len(report.selected) else None
    if is_json(output_format):
        echo_json(
            {
                "head": report.head,
                "summary": {
                    "rules": len(report.selected),
                    "covered": report.covered,
                    "uncovered": report.uncovered,
                    "collected": report.collected,
                    "statuses": report.statuses,
                },
                "rules": [rule.to_dict() for rule in report.shown],
                "total": len(report.selected),
                "offset": offset,
                "limit": limit,
                "next": following,
                "notices": [notice.to_dict() for notice in report.notices],
            }
        )
    else:
        for rule in report.shown:
            click.echo(
                sentinel(
                    "RULE_EVIDENCE",
                    rule.id,
                    counted=rule.counted,
                    excluded=rule.excluded,
                    conditional=rule.conditional,
                    status=rule.status,
                    marker=rule.marker,
                    work=rule.work,
                )
            )
            if not rule.named:
                continue
            for test in rule.tests:
                click.echo(
                    sentinel(
                        "EVIDENCE_TEST",
                        test.node,
                        rule=rule.id,
                        counted=test.counted,
                        reason=test.reason,
                        conditional=test.conditional,
                        source=test.source,
                    )
                )
        click.echo(
            fields_line(
                "EVIDENCE_SUMMARY",
                rules=len(report.selected),
                covered=report.covered,
                uncovered=report.uncovered,
                **report.statuses,
                collected=report.collected,
                head=report.head,
            )
        )
        args = ["evidence", *ids]
        args += ["--area", area] if area is not None else []
        args += ["--uncovered"] if uncovered else []
        args += [item for status in statuses for item in ("--status", status)]
        args += [*(["-w", workspace_root] if workspace_root is not None else []), "--limit", str(limit)]
        echo_page(COMMAND, len(report.selected), offset, limit, len(report.shown), args)
    echo_notices(report.notices)
    exit_on_warnings(report.notices)
