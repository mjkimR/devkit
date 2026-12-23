"""``devkit spec``: the command group devkit-development mounts under the ``devkit`` command line.

devkit's root group finds it through the ``devkit.commands`` entry point
``spec`` and imports this module only when ``devkit spec`` runs. Commands
follow devkit's output contract: each one is built on ``devkit_dist.adapters.cli``
(``boundary``, ``FORMAT_OPTION``, ``workspace_option``) and raises
``AdvisoryError`` subclasses with ``SPEC_`` codes. ``--version`` prints one
``[VERSION: devkit-spec <version>]`` line; ``devkit --version`` reports devkit
itself.
"""

from __future__ import annotations

import click
from devkit_dist.adapters.cli import LazyGroup, version_option

DISTRIBUTION = "devkit-development"


@click.group(
    name="spec",
    cls=LazyGroup,
    lazy_commands={
        "entrypoints": "devkit_spec.features.entrypoints.cli.commands:entrypoints_group",
        "new": "devkit_spec.features.delivery.cli.specs:spec_new_cmd",
        "policy": "devkit_spec.features.policy.cli.commands:policy_cmd",
        "proposal": "devkit_spec.features.delivery.cli.proposals:proposal_group",
        "scope": "devkit_spec.features.scope.cli.commands:scope_group",
        "wave": "devkit_spec.features.worker.cli.wave:wave_group",
        "worker": "devkit_spec.features.worker.cli.commands:worker_group",
    },
)
@version_option(DISTRIBUTION, label="devkit-spec")
def cli() -> None:
    """Spec-driven development: proposals, feature specs, their workflows and reconciliation."""
