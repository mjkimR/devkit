"""``devkit docs search``: find documents by meaning, not only by exact ID.

Text output: ``[SEARCH: query= mode= count=]``, then one ``[HIT: <id> score= pinned= kind= status= path= title=]``
line per document, best first; a pinned exact match comes first with ``score=-``. ``mode`` is the ranking that ran
(``auto`` resolves to ``hybrid`` with ``devkit-docs[search]`` installed, else ``lexical``).
"""

from __future__ import annotations

from dataclasses import asdict

import click
from devkit_core.base.errors import ArgumentError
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
from devkit_dist.features.search import SearchMode

from devkit_docs.features.documents import Kind
from devkit_docs.features.documents.cli.commands import ALL_NAMESPACES, HISTORY_HELP, NAMESPACE
from devkit_docs.features.documents.usecases.search import (
    DEFAULT_LIMIT,
    DEFAULT_MIN_SIMILARITY,
    SearchDocumentsUseCase,
    SpecHit,
)


def _evidence(hit: SpecHit) -> dict[str, object]:
    return {
        "contributions": [asdict(item) for item in hit.contributions],
        "pins": [asdict(pin) for pin in hit.pins],
    }


@click.command(name="search")
@click.argument("words", nargs=-1, required=True, metavar="QUERY...")
@click.option("--query", "extra_queries", multiple=True, help="Add an independent search phrase (repeatable)")
@click.option("--explain", is_flag=True, help="Show which queries pinned or ranked each hit")
@click.option(
    "--kind",
    "kinds",
    multiple=True,
    type=click.Choice([str(kind) for kind in Kind]),
    help="Only this kind (repeatable)",
)
@click.option("--history", is_flag=True, help=HISTORY_HELP)
@NAMESPACE
@ALL_NAMESPACES
@click.option(
    "--mode",
    type=click.Choice([str(mode) for mode in SearchMode]),
    default=str(SearchMode.AUTO),
    show_default=True,
    help="Ranking: auto (hybrid when devkit-docs[search] is installed, else lexical), lexical, dense, hybrid",
)
@click.option("--limit", "-n", type=int, default=DEFAULT_LIMIT, show_default=True, help="Hits to return; 0 for all")
@click.option(
    "--min-similarity",
    type=float,
    default=DEFAULT_MIN_SIMILARITY,
    show_default=True,
    help="Cosine floor of the dense ranking (dense and hybrid modes)",
)
@workspace_option()
@FORMAT_OPTION
@boundary
def search_cmd(
    words: tuple[str, ...],
    extra_queries: tuple[str, ...],
    explain: bool,
    kinds: tuple[str, ...],
    history: bool,
    namespace: str | None,
    all_namespaces: bool,
    mode: str,
    limit: int,
    min_similarity: float,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Rank documents for QUERY (English works best: frontmatter is the main signal).

    An exact ID, alias, path or file name is pinned first. Global and selected namespace
    glossary synonyms expand each query independently. The limit applies to the combined list.
    """
    if limit < 0:
        raise ArgumentError(
            f"--limit {limit}: must not be negative", target_files=["--limit"], fix="Pass --limit 0 or more"
        )
    query = " ".join(words)
    if not query.strip():
        raise ArgumentError(
            "QUERY: must not be empty or only whitespace",
            target_files=["QUERY"],
            fix="Pass at least one non-blank word as QUERY",
        )
    if any(not member.strip() for member in extra_queries):
        raise ArgumentError(
            "--query: must not be empty or only whitespace",
            target_files=["--query"],
            fix="Pass a non-blank phrase for each --query",
        )
    result, notices, scope = SearchDocumentsUseCase().execute(
        resolve_root(workspace_root),
        query,
        kinds,
        namespace,
        all_namespaces,
        history,
        mode,
        limit,
        min_similarity,
        extra_queries=extra_queries,
    )
    if is_json(output_format):
        echo_json(
            {
                "query": result.query,
                "expanded": result.expanded,
                **({"queries": [asdict(member) for member in result.queries]} if extra_queries else {}),
                "mode": str(result.mode),
                "namespace": scope.selection.name,
                "hits": [
                    hit.document.to_dict()
                    | {"namespace": scope.namespace_of(hit.document), "score": hit.score, "pinned": hit.pinned}
                    | (_evidence(hit) if explain else {})
                    for hit in result.hits
                ],
                "notices": [notice.to_dict() for notice in notices],
            }
        )
    else:
        count = {"queries": len(result.queries)} if extra_queries and not explain else {}
        click.echo(fields_line("SEARCH", query=result.query, mode=str(result.mode), count=len(result.hits), **count))
        if extra_queries and explain:
            for ordinal, member in enumerate(result.queries, start=1):
                click.echo(fields_line("QUERY", ordinal=ordinal, **asdict(member)))
        for hit in result.hits:
            document = hit.document
            score = None if hit.score is None else f"{hit.score:.4f}"
            click.echo(
                sentinel(
                    "HIT",
                    document.id,
                    score=score,
                    pinned=hit.pinned,
                    kind=document.kind,
                    status=document.status,
                    path=document.path,
                    **scope.fields(document),
                    title=document.title,
                )
            )
            if explain:
                for item in hit.contributions:
                    click.echo(fields_line("CONTRIBUTION", **asdict(item)))
                for pin in hit.pins:
                    click.echo(fields_line("PIN", **asdict(pin)))
    echo_notices(notices)
    exit_on_warnings(notices)
