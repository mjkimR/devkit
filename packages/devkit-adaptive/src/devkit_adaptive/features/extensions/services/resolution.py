"""Resolve the extensions of a workspace: parse each source, map its paths, merge, validate and apply ``disable``."""

from __future__ import annotations

from dataclasses import replace

from devkit.advisory import AdvisoryError

from devkit_adaptive.base.errors import ExtensionInvalid
from devkit_adaptive.features.extensions.models.schema import (
    Contribution,
    Resolution,
    Source,
    kernel_roles,
    parse,
)
from devkit_adaptive.features.extensions.repositories.sources import LoadedSource, Workspace
from devkit_adaptive.features.extensions.services.merge import merge
from devkit_adaptive.features.extensions.services.validate import (
    apply_disable,
    locate,
    references,
    subagents,
    unresolved_commands,
)


def resolve(workspace: Workspace, *, resolve_commands: bool = False) -> Resolution:
    """Every finding of ``workspace`` in one pass, and the merged extensions unless a conflict prevents them.

    ``resolve_commands`` also reports each check whose ``argv[0]`` does not resolve on this machine.
    """
    findings: list[AdvisoryError] = []
    contributions: list[tuple[Source, Contribution]] = []
    project: LoadedSource | None = None
    for loaded in workspace.sources:
        if loaded.source.kind == "project":
            project = loaded
        if loaded.data is None:
            findings.append(
                ExtensionInvalid(
                    f"{loaded.source.name}: {loaded.source.path}: {loaded.error}",
                    target_files=[loaded.source.path] if loaded.source.path else None,
                )
            )
            continue
        contribution, parsed = parse(loaded.data, loaded.source)
        contribution, missing = locate(workspace, loaded, contribution)
        findings += parsed + missing + (subagents(loaded, contribution) if loaded.source.kind == "bundle" else [])
        contributions.append((loaded.source, contribution))
    sources = tuple(loaded.source for loaded in workspace.sources)
    merged, conflicts = merge(kernel_roles(workspace.kernel_files), contributions)
    findings += conflicts
    if merged is None:
        return Resolution(sources, None, tuple(findings))
    merged = replace(merged, sources=sources)
    disable = next((item.disable for source, item in contributions if source.kind == "project"), ())
    findings += references(merged, disable, project)
    extensions = apply_disable(merged, disable)
    if resolve_commands:
        findings += unresolved_commands(extensions, workspace.base)
    return Resolution(sources, extensions, tuple(findings))
