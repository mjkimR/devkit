"""Offline inspection and explicit missing-only repair of documentation entry points."""

from __future__ import annotations

import click
from devkit_dist.adapters.cli import FORMAT_OPTION, boundary, echo_json, fields_line, is_json, resolve_root, sentinel

from devkit_docs.features.documents.cli.commands import WORKSPACE
from devkit_docs.features.documents.usecases.skeleton import SkeletonUseCase


@click.command(name="skeleton")
@click.option("--diff", is_flag=True, help="Include local-to-installed differences, which can contain project text")
@click.option("--fix", is_flag=True, help="Create absent core READMEs only. For the full skeleton use devkit sync")
@WORKSPACE
@FORMAT_OPTION
@boundary
def skeleton_cmd(diff: bool, fix: bool, workspace_root: str | None, output_format: str) -> None:
    """Compare project files with the installed documentation skeleton offline."""
    report = SkeletonUseCase().execute(resolve_root(workspace_root), diff=diff, fix=fix)
    if is_json(output_format):
        echo_json(
            {
                "full": report.full,
                "files": report.files,
                "created": report.created,
                "guidance": report.guidance,
                "notices": [],
            }
        )
        return
    for row in report.files:
        click.echo(sentinel("SEED", row["path"], status=row["status"]))
        if "diff" in row:
            click.echo(sentinel("DIFF", row["path"], patch=row["diff"]))
    for instruction in report.guidance:
        click.echo(sentinel("GUIDANCE", instruction))
    click.echo(fields_line("SUMMARY", full=report.full, files=len(report.files), created=report.created))
