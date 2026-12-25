"""``devkit shared``: the map of shared code a planner reads before writing a helper.

``map --for <directory>`` prints one ``[SHARED_MAP: ...]`` line and then one step. The first screen has one
``[TOPIC: <name> count= symbols=]`` line per topic with a visible symbol and one ``[FEATURE: <directory> count=]`` line
per group of unmarked functions. ``--topic`` prints the ``[SHARED: ...]``, ``[USE_WHEN: ...]`` and ``[NOT_WHEN: ...]``
lines of a topic, ``--functions`` one ``[MODULE: <file> functions=]`` line per file. ``--format json`` prints one object.
"""

from __future__ import annotations

import json
import shlex

import click
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)
from devkit_dist.base.invocation import devkit_command

from devkit_agt.features.shared.models.listing import SharedMap, SharedSymbol
from devkit_agt.features.shared.usecases.map import FUNCTION_LIMIT, MapShared


@click.group(name="shared")
def cli() -> None:
    """Shared code: the marked symbols by topic and the functions of the package a task works in."""


def _echo_symbol(item: SharedSymbol) -> None:
    marker = item.marker
    kind = {"kind": marker.kind} if marker.kind else {}
    click.echo(
        sentinel(
            "SHARED",
            marker.symbol,
            topic=marker.topic,
            **kind,
            path=item.path,
            line=marker.line,
            summary=marker.summary,
        )
    )
    click.echo(f"[USE_WHEN: {json.dumps(marker.use_when, ensure_ascii=False)}]")
    click.echo(f"[NOT_WHEN: {json.dumps(marker.not_when, ensure_ascii=False)}]")


def _echo_features(found: SharedMap) -> None:
    for path, count in found.features:
        click.echo(sentinel("FEATURE", path, count=count))


def _echo_functions(found: SharedMap, following: str) -> None:
    if found.package is None:
        click.echo("[OK: no pyproject.toml or package.json at or above this directory, so no package to list]")
        return
    if not found.python:
        click.echo("[OK: function names cover Python only; search this package for its helpers]")
        return
    if found.too_many:
        _echo_features(found)
        click.echo(f"[OK: more than {FUNCTION_LIMIT} functions; name one directory]")
        click.echo(f"[NEXT_CMD: {following} --functions <directory>]")
        return
    for module in found.modules or ():
        click.echo(sentinel("MODULE", module.path, functions=" ".join(module.functions)))


@cli.command(name="map")
@click.option("--for", "target", required=True, help="Directory the task works in; it may not exist yet")
@click.option("--topic", "topics", multiple=True, help="Print the markers of this topic (repeatable)")
@click.option(
    "--functions",
    is_flag=False,
    flag_value="",
    default=None,
    metavar="[DIRECTORY]",
    help="Print the unmarked Python function names of the package, or of one directory in it",
)
@workspace_option()
@FORMAT_OPTION
@boundary
def map_cmd(
    target: str, topics: tuple[str, ...], functions: str | None, workspace_root: str | None, output_format: str
) -> None:
    """Show the shared code a task in --for can reuse, one step at a time.

    Without --topic and --functions it prints the topics with their symbol names and the package's function counts.
    It reads the source on every call and takes no query.
    """
    found = MapShared().execute(resolve_root(workspace_root), target, topics=topics, functions=functions)
    if is_json(output_format):
        echo_json(found.to_dict())
        exit_on_warnings(found.notices)
        return
    following = devkit_command(f"shared map --for {shlex.quote(found.target)}")
    click.echo(
        fields_line(
            "SHARED_MAP",
            **{"for": found.target},
            package=found.package,
            source=found.source,
            topics=len(found.by_topic()),
            symbols=len(found.symbols),
            functions=found.functions,
        )
    )
    if not found.configured:
        click.echo("[OK: .devkit/config.toml configures no shared topic]")
    if found.selected:
        for item in found.symbols:
            if item.marker.topic in found.selected:
                _echo_symbol(item)
    if found.modules is not None:
        _echo_functions(found, following)
    if not found.selected and found.modules is None:
        for name, items in found.by_topic():
            click.echo(
                sentinel("TOPIC", name, count=len(items), symbols=" ".join(item.marker.symbol for item in items))
            )
        _echo_features(found)
        if found.symbols:
            click.echo(f"[NEXT_CMD: {following} --topic <name>]")
        if found.functions:
            click.echo(f"[NEXT_CMD: {following} --functions]")
    echo_notices(found.notices)
    exit_on_warnings(found.notices)
