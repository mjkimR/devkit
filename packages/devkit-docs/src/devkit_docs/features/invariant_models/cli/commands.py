"""``devkit docs model``: check the TLA+ model of an invariant document (``CAP-DOCS-invariant-models``).

Text output of ``check``: ``[MODEL_UNEXPECTED: <config> module= expected= actual= seconds=]`` per unexpected entry, then
``[MODEL_CHECK: <INV ID> runs= total= unexpected= seconds= record=]`` (``record`` is ``-`` when none was written); JSON
``{"document", "entries": [{"config", "module", "expected", "actual", "passed", "seconds", "detail"?}], "total",
"unexpected", "record", "seconds", "error"?}`` with every entry that ran, in manifest order.

Exit ``0`` when every selected entry gave its expected result; ``1`` for ``MODEL_RESULT_UNEXPECTED`` and
``MODEL_INPUT_CHANGED``, after the result; ``2`` when no configuration was started: ``MODEL_MANIFEST_INVALID``,
``MODEL_CHECKER_UNDECLARED``, ``MODEL_CHECKER_UNAVAILABLE`` or an argument error.
"""

from __future__ import annotations

import click
from devkit.advisory import AdvisoryError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    Reported,
    boundary,
    echo_json,
    echo_notices,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_docs.features.invariant_models.usecases.check import CheckModelUseCase


@click.group(name="model")
def model_cmd() -> None:
    """TLA+ models of invariant documents, kept in <INV ID>/model/ beside the document."""


@model_cmd.command(name="check")
@click.argument("document_id", metavar="INV-ID")
@click.option(
    "--only",
    multiple=True,
    metavar="CONFIG",
    help="Run only this .cfg file of the manifest (repeatable); no run record is written",
)
@click.option(
    "--workers",
    type=int,
    default=None,
    help="TLC processes at the same time; they share the processors [default: half the processors, at most 5]",
)
@workspace_option()
@FORMAT_OPTION
@boundary
def check_cmd(
    document_id: str, only: tuple[str, ...], workers: int | None, workspace_root: str | None, output_format: str
) -> None:
    """Run every configuration of the model of INV-ID with TLC and compare each result with the expected one.

    A complete passing run writes record.json, which RULE-invariant-model compares with the rules. The command needs
    Java and the checker file that [tool.docs.models] of .devkit/config.toml pins; it downloads nothing. An entry
    without timeout_seconds may take 600 seconds. Exit 1 for an unexpected result or an input changed during the run;
    exit 2 when nothing was run.
    """
    try:
        report = CheckModelUseCase().execute(resolve_root(workspace_root), document_id, only=only, workers=workers)
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    if is_json(output_format):
        echo_json(report.to_dict())
    else:
        for entry in report.unexpected:
            click.echo(
                sentinel(
                    "MODEL_UNEXPECTED",
                    entry.config,
                    module=entry.module,
                    expected=entry.expected,
                    actual=entry.actual,
                    seconds=entry.seconds,
                )
            )
        click.echo(
            sentinel(
                "MODEL_CHECK",
                report.document,
                runs=len(report.entries),
                total=report.total,
                unexpected=len(report.unexpected),
                seconds=report.seconds,
                record=report.record,
            )
        )
    if report.problem is not None:
        raise Reported(report.problem)
