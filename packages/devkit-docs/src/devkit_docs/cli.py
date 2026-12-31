"""``devkit docs``: the command group devkit-docs mounts under the ``devkit`` command line.

devkit's root group finds it through the ``devkit.commands`` entry point
``docs`` and imports this module only when ``devkit docs`` runs. Commands
follow devkit's output contract: each one is built on ``devkit_dist.adapters.cli``
(``boundary``, ``FORMAT_OPTION``, ``workspace_option``) and raises
``AdvisoryError`` subclasses with ``DOCS_`` codes. ``--version`` prints one
``[VERSION: devkit-docs <version>]`` line; ``devkit --version`` reports devkit
itself.
"""

from __future__ import annotations

import click
from devkit_dist.adapters.cli import version_option

from devkit_docs.features.documents.cli.choices import choices_cmd
from devkit_docs.features.documents.cli.commands import list_cmd, refs_cmd, resolve_cmd
from devkit_docs.features.documents.cli.graph import graph_cmd
from devkit_docs.features.documents.cli.knowledge import knowledge_cmd, terms_cmd
from devkit_docs.features.documents.cli.search import search_cmd
from devkit_docs.features.documents.cli.skeleton import skeleton_cmd
from devkit_docs.features.evidence.cli.commands import evidence_cmd
from devkit_docs.features.evidence.cli.show import show_cmd
from devkit_docs.features.invariant_models.cli.commands import model_cmd
from devkit_docs.features.remarks.cli.commands import remarks_cmd

DISTRIBUTION = "devkit-docs"


@click.group(name="docs")
@version_option(DISTRIBUTION)
def cli() -> None:
    """Living Spec documents: resolve IDs, follow references, list and search documents."""


cli.add_command(resolve_cmd)
cli.add_command(refs_cmd)
cli.add_command(graph_cmd)
cli.add_command(list_cmd)
cli.add_command(choices_cmd)
cli.add_command(knowledge_cmd)
cli.add_command(terms_cmd)
cli.add_command(search_cmd)
cli.add_command(skeleton_cmd)
cli.add_command(evidence_cmd)
cli.add_command(show_cmd)
cli.add_command(remarks_cmd)
cli.add_command(model_cmd)
