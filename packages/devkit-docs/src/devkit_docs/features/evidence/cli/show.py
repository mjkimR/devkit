"""``devkit docs show``: each rule's status, decisions, entrypoints, evidence tests and text, each Living Spec
document's metadata, the invariant documents each capability follows and the active work (``ADR-rule-show``,
``ADR-active-work-overlay``, ``ADR-invariant-documents``).

Text output, first the result lines of every rule and document in argument order, then the followed invariant
documents, then the active work, then the summary, then the rule texts:

- ``[RULE_STATUS: <rule ID> status= marker= counted= excluded= conditional= document= document_status= path= line=
  name=]``, with ``alias=<alias>`` when the argument used one;
- ``[RULE_DECISION: <rule ID> decision= status= path=]`` per cited decision;
- ``[RULE_ENTRYPOINT: <rule ID> path= source=rule|document]`` per entrypoint;
- ``[EVIDENCE_TEST: <node ID> rule= counted= reason= conditional= source=]`` per collected test;
- ``[DOCUMENT_SHOW: <document ID> kind= status= path= title=]`` per document argument, with ``alias=<alias>``;
- ``[KNOWLEDGE: <address> document= topic= type= path= line= title= lines=]`` followed by the selected Markdown;
- ``[INVARIANT_SHOW: <capability ID> document= status= rules= path=]`` per invariant document that a named capability,
  or the capability of a named rule, follows, once per capability (``status=unresolved rules=- path=-`` for an ID that
  resolves to none); the text of a followed rule is never printed;
- ``[ACTIVE_WORK: <document ID> work= kind= status= ref= via=]`` per active-work item of each named document and of
  each rule's document, once per document, documents in first-argument order (``ref=-``: the current checkout);
- ``[RULE_SHOW: rules= documents= collected= head=]`` (``collected=-`` without a rule argument);
- ``[RULE_TEXT: <rule ID> lines=<n>]`` followed by the ``n`` lines of the rule as written.

JSON: one object ``{"head", "collected", "rules", "documents", "invariants", "active_work", "notices"}``, an
``invariants`` item ``{"capability", "document", "status", "rules", "path"}``; on argument errors
``{"errors", "notices"}``. Exit ``0`` when the lookup is produced, a degraded one included; ``2`` on argument errors;
warnings ``1`` under ``--strict``.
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

from devkit_docs.features.evidence.usecases.show import KnowledgeLookup, RuleLookup, ShowRulesUseCase


def _echo_rule(lookup: RuleLookup) -> None:
    rule_id = lookup.id
    click.echo(
        sentinel(
            "RULE_STATUS",
            rule_id,
            status=lookup.status,
            marker=lookup.rule.marker,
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
@click.argument("ids", nargs=-1, required=True, metavar="ID...")
@workspace_option()
@FORMAT_OPTION
@boundary
def show_cmd(ids: tuple[str, ...], workspace_root: str | None, output_format: str) -> None:
    """Show each rule CAP-X#slug or INV-x#slug (status, cited decisions, entrypoints, tests, text) or Living Spec
    document ID, with the active proposals and specs targeting each document or rule's document. A capability,
    or a rule of one, also names each invariant document (INV-x) the capability follows, with its path and rule count
    but not its rules; pass the INV rule ID to show one.

    A knowledge ID (KN-x) shows the full Markdown. KN-x#key shows one glossary entry with its evidence.
    Pass knowledge and rule IDs in separate calls.

    Status is planned or partial by the rule's marker, else linked when a collected contract test counts, else
    unlinked. One pytest --collect-only run serves every rule ID and none runs for documents alone; when it cannot
    run, the lookup is printed without tests and with only the marker's status. Pass several IDs in one call.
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
                "documents": [lookup.to_dict() for lookup in shown.documents],
                "invariants": [item.to_dict() for item in shown.invariants],
                "active_work": {
                    document_id: [item.to_dict() for item in items] for document_id, items in shown.active_work.items()
                },
                "notices": [notice.to_dict() for notice in shown.notices],
            }
        )
    else:
        for lookup in shown.rules:
            _echo_rule(lookup)
        for found in shown.documents:
            document = found.document
            if isinstance(found, KnowledgeLookup):
                click.echo(
                    sentinel(
                        "KNOWLEDGE",
                        found.id,
                        document=document.id,
                        topic=document.topic,
                        type=document.knowledge_type,
                        path=document.path,
                        line=found.line,
                        title=found.title,
                        lines=len(found.text),
                        **({"alias": found.alias} if found.alias else {}),
                    )
                )
                for line in found.text:
                    click.echo(line)
                continue
            click.echo(
                sentinel(
                    "DOCUMENT_SHOW",
                    document.id,
                    kind=document.kind,
                    status=document.status,
                    path=document.path,
                    title=document.title,
                    **({"alias": found.alias} if found.alias else {}),
                )
            )
        for followed in shown.invariants:
            click.echo(
                sentinel(
                    "INVARIANT_SHOW",
                    followed.capability,
                    document=followed.id,
                    status=followed.status,
                    rules=followed.rules,
                    path=followed.path,
                )
            )
        for document_id, items in shown.active_work.items():
            for item in items:
                click.echo(
                    sentinel(
                        "ACTIVE_WORK",
                        document_id,
                        work=item.id,
                        kind=item.kind,
                        status=item.status,
                        ref=item.ref,
                        via=item.via,
                    )
                )
        click.echo(
            fields_line(
                "RULE_SHOW",
                rules=len(shown.rules),
                documents=len(shown.documents),
                collected=shown.collected,
                head=shown.head,
            )
        )
        for lookup in shown.rules:
            click.echo(sentinel("RULE_TEXT", lookup.id, lines=len(lookup.text)))
            for line in lookup.text:
                click.echo(line)
    echo_notices(shown.notices)
    exit_on_warnings(shown.notices)
