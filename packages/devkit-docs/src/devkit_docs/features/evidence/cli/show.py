"""``devkit docs show``: each rule's status, decisions, entrypoints, evidence tests and text (``ADR-rule-show``).

Text output, first the result lines of every rule in argument order, then the summary, then the rule texts:

- ``[RULE_STATUS: <rule ID> status= marker= work= work_status= counted= excluded= conditional= document=
  document_status= path= line= name=]``, with ``alias=<alias>`` when the argument used one;
- ``[RULE_DECISION: <rule ID> decision= status= path=]`` per cited decision;
- ``[RULE_ENTRYPOINT: <rule ID> path= source=rule|document]`` per entrypoint;
- ``[EVIDENCE_TEST: <node ID> rule= counted= reason= conditional= source=]`` per collected test;
- ``[RULE_SHOW: rules= collected= head=]``;
- ``[RULE_TEXT: <rule ID> lines=<n>]`` followed by the ``n`` lines of the rule as written.

JSON: one object ``{"head", "collected", "rules", "notices"}``; on argument errors ``{"errors", "notices"}``. Exit
``0`` when the lookup is produced, a degraded one included; ``2`` on argument errors; warnings ``1`` under
``--strict``.
"""

from __future__ import annotations

import click
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    exit_on_problems,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_docs.features.evidence.usecases.show import RuleLookup, ShowRulesUseCase


def _echo_rule(lookup: RuleLookup) -> None:
    rule_id = lookup.id
    click.echo(
        sentinel(
            "RULE_STATUS",
            rule_id,
            status=lookup.status,
            marker=lookup.rule.marker,
            work=lookup.rule.work,
            work_status=lookup.work_status,
            counted=lookup.counted,
            excluded=lookup.excluded,
            conditional=lookup.conditional,
            document=lookup.document.id,
            document_status=lookup.document.status,
            path=lookup.document.path,
            line=lookup.rule.line,
            name=lookup.rule.name,
            **({"alias": lookup.alias} if lookup.alias else {}),
        )
    )
    for decision in lookup.decisions:
        click.echo(sentinel("RULE_DECISION", rule_id, decision=decision.id, status=decision.status, path=decision.path))
    for path, source in lookup.entrypoints:
        click.echo(sentinel("RULE_ENTRYPOINT", rule_id, path=path, source=source))
    for test in lookup.tests or ():
        click.echo(
            sentinel(
                "EVIDENCE_TEST",
                test.node,
                rule=rule_id,
                counted=test.counted,
                reason=test.reason,
                conditional=test.conditional,
                source=test.source,
            )
        )


@click.command(name="show")
@click.argument("ids", nargs=-1, required=True, metavar="RULE_ID...")
@workspace_option()
@FORMAT_OPTION
@boundary
def show_cmd(ids: tuple[str, ...], workspace_root: str | None, output_format: str) -> None:
    """Show each capability rule CAP-X#slug: its computed status, cited decisions, entrypoints, tests and text.

    Status is planned or partial by the rule's marker, else implemented when a collected contract test counts, else
    review by its marker, else unverified. One pytest --collect-only run serves every RULE_ID; when it cannot run, the lookup is printed without
    tests and with only the marker's status. Pass several RULE_IDs in one call.
    """
    shown = ShowRulesUseCase().execute(resolve_root(workspace_root), ids)
    if shown.errors:
        if is_json(output_format):
            echo_json(
                {
                    "errors": [error.to_dict() for error in shown.errors],
                    "notices": [notice.to_dict() for notice in shown.notices],
                }
            )
        echo_notices(shown.notices)
        exit_on_problems(shown.errors)
    if is_json(output_format):
        echo_json(
            {
                "head": shown.head,
                "collected": shown.collected,
                "rules": [lookup.to_dict() for lookup in shown.rules],
                "notices": [notice.to_dict() for notice in shown.notices],
            }
        )
    else:
        for lookup in shown.rules:
            _echo_rule(lookup)
        click.echo(fields_line("RULE_SHOW", rules=len(shown.rules), collected=shown.collected, head=shown.head))
        for lookup in shown.rules:
            click.echo(sentinel("RULE_TEXT", lookup.id, lines=len(lookup.text)))
            for line in lookup.text:
                click.echo(line)
    echo_notices(shown.notices)
    exit_on_warnings(shown.notices)
