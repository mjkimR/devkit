"""Validate decomposition sources before authoring writes."""

from pathlib import Path

from devkit_core.core import ArgumentError
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT


def decomposition_source(root: Path, value: str | None, slug: str) -> str | None:
    if value is None:
        return None
    from devkit_spec.features.proposals.usecases.backlog import CheckBacklogUseCase
    from devkit_spec.features.proposals.usecases.scaffold import clean_slug

    value = value.strip()
    if not value.startswith("PROP-") or clean_slug(value) == slug:
        raise ArgumentError(
            "--decomposed-from must name another draft proposal",
            target_files=["--decomposed-from"],
            fix=f"Pass the PROP- ID of the draft being decomposed ({DEVKIT} docs list proposal lists them)",
        )
    return CheckBacklogUseCase().execute(root, value, decomposition=True).id
