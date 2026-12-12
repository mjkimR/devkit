"""Rule packages recorded by ``devkit sync`` in ``.devkit/installation.json``.

Bundles ship rules as ``kind = "rule"`` assets, each a plugin package
directory. The receipt lists each deployed file under the asset's ``paths``
(an override under ``.devkit/overrides/`` replaces the managed copy there), so
the CLI loads them without a ``--rules-dir`` flag. Each asset is one package:
every listed ``.py`` file is one of its modules, whatever its name, except test
files; any other file under the asset is ignored.

Packages are found and their files checked with
``devkit_dist.features.project.repositories.receipt.verified_asset_packages``, as the commit gate registry
finds its packages:

- a file the receipt records under ``files`` must match its SHA-256, so a
  managed rule edited by hand is a load error (``devkit sync`` restores it,
  ``devkit override create`` keeps the edit as a project override); a file
  without a record (a project override) is loaded as it is;
- a listed file that does not exist is an error, never a silent skip: the
  receipt says the rule is installed, so running without it would be a false
  pass.

Git snapshot gates materialize only tracked files, and the managed copies
under ``.devkit/managed/`` are normally Git-ignored. For a snapshot the caller
passes the working tree as ``source_root``; a file missing from the snapshot
is taken from there only when its SHA-256 matches the hash recorded in the
snapshot's receipt, so the committed receipt still pins what the gate runs. A
receipt the project Git-ignores is supplied to the snapshot from the working
tree (``workspace.snapshot.supply_ignored_receipt``) and pins the same way.
The receipt is read with ``devkit_dist.features.project.repositories.receipt``: a receipt that exists but is
malformed is an error as well, never an empty rule set.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from devkit.advisory import Actor
from devkit_core.core import PluginPackage
from devkit_dist.base.errors import AssetFileError, ReceiptError
from devkit_dist.features.project.repositories.receipt import RECEIPT_PATH, load_receipt, verified_asset_packages

from devkit_agt.features.rules.models.errors import SYNC_FIX, RuleLoadError

RULE_KIND = "rule"


@dataclass(frozen=True)
class ManagedRules:
    """Rule packages to load, in receipt order, and the receipt entries that could not be resolved."""

    packages: tuple[PluginPackage, ...] = ()
    errors: tuple[RuleLoadError, ...] = ()


def _unusable(error: AssetFileError) -> RuleLoadError:
    """The rule-level problem for an unusable rule file; a missing file keeps its ``AUTO`` ``devkit sync`` fix."""
    if error.actor is Actor.TOOL:
        return RuleLoadError(
            f"synchronized rule {error.message}", target_files=error.target_files, actor=Actor.TOOL, fix=error.fix
        )
    fix = SYNC_FIX if error.fix == AssetFileError.fix else error.fix
    return RuleLoadError(f"synchronized rule {error.message}", target_files=error.target_files, fix=fix)


def resolve_managed_rules(workspace_root: Path, *, source_root: Path | None = None) -> ManagedRules:
    """The plugin package of every synchronized rule asset, in receipt order.

    ``source_root`` is the working tree a Git snapshot was taken from. Files
    absent from ``workspace_root`` are read from there when their content
    matches the hash in the receipt; otherwise they are reported in ``errors``.
    A receipt that exists but cannot be read or does not match its schema is
    reported in ``errors`` too: running without the rules it records would be
    a false pass.
    """
    try:
        receipt = load_receipt(workspace_root)
    except ReceiptError as exc:
        return ManagedRules(
            errors=(RuleLoadError(f"invalid installation receipt: {exc}", target_files=[RECEIPT_PATH], fix=exc.fix),)
        )
    if receipt is None:
        return ManagedRules()
    packages, errors = verified_asset_packages(workspace_root, receipt, RULE_KIND, source_root=source_root)
    return ManagedRules(packages, tuple(_unusable(error) for error in errors))
