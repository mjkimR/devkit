"""``devkit docs evidence``: per rule, the collected tests marked with ``contract`` (CAP-DOCS-contract-evidence).

Text output: one ``[RULE_EVIDENCE: <rule ID> counted= excluded= conditional= status= marker=]`` line per rule in
document ID, then rule order; after the line of a rule an ``ID`` argument named, one ``[EVIDENCE_TEST: <node ID>
rule= counted= reason= conditional= source=]`` line per test; then one ``[EVIDENCE_AREA: <area|-> rules= linked=
unlinked= planned= partial=]`` line per area and ``[EVIDENCE_SUMMARY: rules= covered= uncovered= linked= unlinked=
planned= partial= uncollected= collected= head=]`` over the whole selection, ``[PAGE: ...]`` and, when more rules
follow, ``[NEXT_CMD: ...]``. JSON: one object with ``head``, ``summary`` (with ``uncollected``, ``statuses`` and
``areas``), ``rules`` (each with ``status``, ``null`` for an uncollected rule, ``marker`` and ``tests``), the paging keys and
``notices``. Uncovered rules and every status are data: the command exits ``0`` when the report is produced; the
warnings ``EVIDENCE_MARKER_INVALID`` and ``EVIDENCE_SOURCE_UNAVAILABLE`` exit ``1`` only under ``--strict``, and the
notices ``EVIDENCE_AREA_NO_MATCH`` and ``RULE_PLANNED_LINKED`` never change the exit.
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
@click.option("--area", "-a", default=None, help="Keep documents whose frontmatter area contains this text")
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
    """Report the collected tests marked @pytest.mark.contract per rule, from one pytest --collect-only run.

    ID is a capability or invariant document ID (all its rules) or a rule ID CAP-X#slug or INV-x#slug (that rule, with
    its tests listed); without ID every current document of both kinds is reported. A test counts unless it carries skip
    or an xfail without condition; skipif and conditional xfail count and are flagged conditional. The project's pytest
    configuration selects the tests. Each rule's status is planned or partial by its marker, else linked with a counted
    test, else unlinked; linked proves only that a test names the rule. One EVIDENCE_AREA line per document area counts
    the statuses. An evidence source scoped to capabilities runs only when the selection holds one, and links no rule of
    an invariant document. While a source is unavailable, the untested rules of its scope show status - and count as
    uncollected.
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
                    "uncollected": report.uncollected,
                    "collected": report.collected,
                    "statuses": report.statuses,
                    "areas": [
                        {"area": name, "rules": count, "statuses": counts} for name, count, counts in report.areas
                    ],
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
        for name, count, counts in report.areas:
            click.echo(sentinel("EVIDENCE_AREA", name or "-", rules=count, **counts))
        click.echo(
            fields_line(
                "EVIDENCE_SUMMARY",
                rules=len(report.selected),
                covered=report.covered,
                uncovered=report.uncovered,
                **report.statuses,
                uncollected=report.uncollected,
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
