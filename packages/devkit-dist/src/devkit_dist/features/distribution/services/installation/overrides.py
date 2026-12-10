"""Project overrides: which file a deployment reads, and how drift behind an override is tracked.

An override is a project-owned replacement for upstream asset files under
``.devkit/overrides/<bundle>/<path in the bundle>``. Tracking is per asset and
covers every upstream file of it: the receipt records a digest over all of
them (``asset_digest``) when the override is first seen, and a later sync
whose upstream digest differs reports drift, whichever file changed. The
commands that create, review, accept and remove overrides are in
``override_commands``.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping, Sequence
from pathlib import Path, PurePosixPath

from devkit.advisory import ExitCode

from devkit_dist.base.invocation import devkit_command
from devkit_dist.features.distribution.models.content import sha256
from devkit_dist.features.distribution.models.drift import Drift
from devkit_dist.features.distribution.models.errors import OverrideDriftError, OverrideOrphanedNotice, override_drift
from devkit_dist.features.distribution.services.bundles.manifest import Asset, Bundle, source_files
from devkit_dist.features.distribution.services.bundles.templates import output_path
from devkit_dist.features.distribution.services.installation.workspace import BASELINE, checked_path
from devkit_dist.features.project.repositories.receipt import MANAGED_PATH, OVERRIDES_PATH, OverrideRecord


def copy_overrides(overrides: Mapping[str, Mapping[str, OverrideRecord]]) -> dict[str, dict[str, OverrideRecord]]:
    """A mutable copy of override records by bundle and asset ID (a receipt's ``overrides`` are read-only)."""
    return {bundle: dict(records) for bundle, records in overrides.items()}


def override_rel(bundle: str, rel: str) -> str:
    """Workspace-relative override path of a file at ``rel`` in ``bundle``."""
    return f"{OVERRIDES_PATH}/{bundle}/{rel}"


def drift_advisory(
    drifted: Iterable[tuple[str, str, str]], *, blocked: bool, exit_code: ExitCode | None = None
) -> OverrideDriftError:
    """One ``OVERRIDE_DRIFT`` for every override whose upstream changed, given as ``(bundle, asset, path in the
    bundle)``, as ``devkit sync`` and ``devkit status`` report it: the refusal under ``override_drift = "block"``,
    else a warning."""
    items = list(drifted)
    return override_drift(
        [f"{bundle}:{asset}" for bundle, asset, _ in items],
        [override_rel(bundle, rel) for bundle, _, rel in items],
        blocked=blocked,
        exit_code=exit_code,
    )


def baseline_rel(bundle: str, rel: str) -> str:
    return f"{BASELINE}/{bundle}/{rel}"


def has_override(root: Path | None, bundle: str, rel: str) -> bool:
    """Whether the project overrides ``rel`` of ``bundle``.

    A symlink anywhere on the override path (``.devkit/overrides`` itself, the
    bundle directory, the file) is ``UnsafeWorkspaceError``: an override is
    project content and is never read from outside the project.
    """
    if root is None:
        return False
    return checked_path(root, override_rel(bundle, rel)).is_file()


def resolve_source(root: Path | None, bundle: Bundle, rel: str) -> tuple[Path, str]:
    """The file a deployment reads for ``rel`` and the workspace path it cites: the override, or the managed copy."""
    if has_override(root, bundle.name, rel):
        assert root is not None
        return root / override_rel(bundle.name, rel), override_rel(bundle.name, rel)
    return bundle.root / rel, f"{MANAGED_PATH}/{bundle.name}/{rel}"


def consumer_path(root: Path | None, bundle: Bundle, rel: str) -> str:
    if rel.endswith(".md.jinja"):
        return f"{MANAGED_PATH}/{bundle.name}/{output_path(rel)}"
    return resolve_source(root, bundle, rel)[1]


def asset_files(bundle: Bundle, asset: Asset) -> list[str]:
    """Bundle-relative paths of every upstream file of ``asset``, sorted and unique."""
    return sorted(
        {
            path.relative_to(bundle.root).as_posix()
            for _, source in asset.sources
            for path in source_files(bundle.root, source)
        }
    )


def primary_path(bundle: Bundle, asset: Asset) -> str:
    """The path that names an asset in reports: ``SKILL.md`` of a skill directory, else its first source."""
    source = asset.sources[0][1]
    for name in ("SKILL.md", "SKILL.md.jinja"):
        if (bundle.root / source / name).is_file():
            return f"{source}/{name}"
    return source


def asset_digest(files: Iterable[tuple[str, bytes]]) -> str:
    """SHA-256 over ``path NUL sha256`` lines of every file, sorted by path."""
    lines = sorted(f"{rel}\0{sha256(data)}\n" for rel, data in files)
    return sha256("".join(lines).encode())


def upstream_digest(bundle: Bundle, asset: Asset) -> str:
    return asset_digest((rel, (bundle.root / rel).read_bytes()) for rel in asset_files(bundle, asset))


def record_source(record: OverrideRecord) -> str | None:
    """The bundle-relative source a record names: a skill's directory for its ``SKILL.md``, else the path itself;
    ``None`` when that is the bundle root, which holds every override of the bundle.

    It locates the override of an asset the installed bundle no longer has, whose upstream files are unknown.
    """
    path = PurePosixPath(record.relative_path)
    source = path.parent.as_posix() if path.name in ("SKILL.md", "SKILL.md.jinja") else record.relative_path
    return None if source in ("", ".") else source


def record_overridden(root: Path, bundle: str, record: OverrideRecord) -> bool:
    """Whether any file remains under the override path of ``record`` (see ``record_source``); never for a record at
    the bundle root, which names no asset's own override directory (other overrides must not keep it)."""
    source = record_source(record)
    if source is None:
        return False
    path = root / override_rel(bundle, source)
    return path.is_file() or (path.is_dir() and any(p.is_file() for p in path.rglob("*")))


def installed_asset(bundles: Mapping[str, Bundle], bundle: str, asset: str) -> tuple[Bundle, Asset] | None:
    """The installed bundle named ``bundle`` and its asset ``asset``; ``None`` when either is gone."""
    item = bundles.get(bundle)
    found = item.asset(asset) if item is not None else None
    return (item, found) if item is not None and found is not None else None


def moved(bundle: Bundle, asset: Asset, record: OverrideRecord) -> bool:
    """Whether the installed ``asset`` no longer sits where ``record`` was taken (its kind and source path changed, as
    from ``instructions/`` to ``playbooks/``): an override applies by path, so the recorded one no longer does."""
    return record.relative_path != primary_path(bundle, asset)


def orphaned_overrides(
    bundles: Mapping[str, Bundle],
    overrides: Mapping[str, Mapping[str, OverrideRecord]],
    *,
    skip: Collection[str] = (),
) -> list[tuple[str, str, OverrideRecord]]:
    """The override records, sorted by bundle and asset, that no installed bundle ships an asset for at the recorded
    path: the asset is gone (``installed_asset`` is ``None``) or ``moved``. These are the ones ``devkit override list``
    lists without a current upstream digest. ``skip`` names bundles to leave out (installed but unusable, so their
    assets are unknown)."""
    return [
        (bundle, asset, record)
        for bundle, records in sorted(overrides.items())
        if bundle not in skip
        for asset, record in sorted(records.items())
        if (found := installed_asset(bundles, bundle, asset)) is None or moved(*found, record)
    ]


def _orphan_label(bundles: Mapping[str, Bundle], bundle: str, asset: str, record: OverrideRecord) -> str:
    """``<bundle>:<asset>``, followed for a moved asset by its recorded and current kind and path."""
    found = installed_asset(bundles, bundle, asset)
    if found is None:
        return f"{bundle}:{asset}"
    item, current = found
    return (
        f"{bundle}:{asset} ({record.kind} {record.relative_path} is now {current.kind} {primary_path(item, current)})"
    )


def orphaned_advisory(
    orphans: Sequence[tuple[str, str, OverrideRecord]], bundles: Mapping[str, Bundle]
) -> OverrideOrphanedNotice:
    """One ``OVERRIDE_ORPHANED`` warning for ``orphans`` (see ``orphaned_overrides``) given the installed ``bundles``:
    each orphan in the message (a moved one with its old and new kind and path), each override path as a target and,
    for each one whose bundle is still installed, its ``override remove`` command as a detail."""
    return OverrideOrphanedNotice(
        "overrides no longer apply, no installed bundle ships their assets at the recorded path: "
        + ", ".join(_orphan_label(bundles, bundle, asset, record) for bundle, asset, record in orphans),
        *(devkit_command(f"override remove {bundle}:{asset}") for bundle, asset, _ in orphans if bundle in bundles),
        target_files=[
            override_rel(bundle, record_source(record) or record.relative_path) for bundle, _, record in orphans
        ],
    )


def overridden_files(root: Path | None, bundle: Bundle, asset: Asset) -> list[str]:
    return [rel for rel in asset_files(bundle, asset) if has_override(root, bundle.name, rel)]


def track_override(
    root: Path | None, bundle: Bundle, asset: Asset, previous: OverrideRecord | None
) -> tuple[OverrideRecord | None, Drift | None]:
    """The receipt record for an overridden asset (``None`` when nothing is overridden) and its drift.

    The baseline is carried over from ``previous``; a first sighting takes the
    current upstream digest as the baseline.
    """
    if root is None or asset.seeded:
        return None, None
    overridden = overridden_files(root, bundle, asset)
    if not overridden:
        return None, None
    current = upstream_digest(bundle, asset)
    baseline = previous.baseline_upstream_sha256 if previous is not None else current
    record = OverrideRecord(
        kind=asset.kind,
        relative_path=primary_path(bundle, asset),
        baseline_upstream_sha256=baseline,
        override_sha256=asset_digest((rel, (root / override_rel(bundle.name, rel)).read_bytes()) for rel in overridden),
    )
    drift = Drift(bundle.name, asset.id, record.relative_path) if current != baseline else None
    return record, drift
