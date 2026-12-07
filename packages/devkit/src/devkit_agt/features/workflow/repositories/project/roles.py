"""The subagent role vocabulary a project has: receipt subagents, bundle role files and ``roles_dir`` contracts.

A stage names a ``role``; ``validate`` requires that role to exist, and
``[DELEGATE]`` cites the contract that defines it. Three sources are merged,
each later one replacing an earlier entry of the same role:

- every ``kind = "subagent"`` asset recorded by ``devkit sync`` in the
  installation receipt (the asset id is the role, plus the ``role`` its contract
  declares; the contract path is the managed or overridden Markdown contract
  when one exists, else the first projected file);
- every receipt ``document`` file at ``.devkit/managed/<bundle>/roles/<name>.md``
  (or its override under ``.devkit/overrides/<bundle>/roles/``) whose
  frontmatter declares ``role`` and ``subagent``: a role file the named subagent
  carries. The same role shipped as a role file by two bundles is a
  ``ROLE_FILE_CONFLICT``; the first in receipt order is kept;
- ``<roles_dir>/<role>.md`` files the project authors itself: a full contract
  spawned under its own name, or an overlay when its frontmatter declares
  ``subagent``.

A role file's ``subagent`` must name a subagent asset or a full ``roles_dir``
contract, else ``ROLE_SUBAGENT_UNKNOWN``. When neither the receipt nor
``roles_dir`` exists the vocabulary is unknown (``None``) and the role check is
skipped, so definitions can be authored before any bundle is synchronized.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath

from devkit_core.base.errors import FrontmatterError
from devkit_dist.features.project.repositories.receipt import (
    MANAGED_PATH,
    OVERRIDES_PATH,
    AssetRecord,
    Receipt,
)

import devkit_agt.features.workflow.repositories.unit.frontmatter as frontmatter
from devkit_agt.features.workflow.models.errors import (
    RoleFileConflictError,
    RoleSubagentUnknownError,
    WorkflowError,
)
from devkit_agt.features.workflow.models.ids import is_ident
from devkit_agt.features.workflow.models.roles import RoleContract, RoleVocabulary

BUILTIN_ROLES = ("developer", "-", "")
ROLES_DIR = "roles"  # the directory of a bundle's role files, under its managed or override root


def is_builtin_role(role: str) -> bool:
    return role in BUILTIN_ROLES


def _declared(path: Path, key: str) -> str:
    """The frontmatter value ``key`` of ``path``; empty when the file or its frontmatter cannot be read."""
    try:
        return frontmatter.field(frontmatter.read(path), key)
    except (FrontmatterError, OSError, UnicodeError):
        return ""


def _contract_path(asset: AssetRecord) -> str | None:
    """The file that documents the role: a contract under ``.devkit/`` first, else any projected file."""
    markdown = asset.files(".md")
    for prefix in (f"{OVERRIDES_PATH}/", f"{MANAGED_PATH}/"):
        for rel in markdown:
            if rel.startswith(prefix):
                return rel
    every = asset.files()
    return sorted(every)[0] if every else None


def receipt_roles(workspace_root: Path, receipt: Receipt | None) -> dict[str, RoleContract]:
    """``role -> contract`` for every subagent asset in the receipt."""
    roles: dict[str, RoleContract] = {}
    for asset in receipt.assets("subagent") if receipt is not None else ():
        if not is_ident(asset.id):
            continue
        path = _contract_path(asset) or ""
        roles.setdefault(asset.id, RoleContract(path))
        contract = workspace_root / path if path else None
        if contract is not None and path.endswith(".md") and contract.is_file():
            declared = _declared(contract, "role")
            if is_ident(declared):
                roles.setdefault(declared, RoleContract(path))
    return roles


def _is_role_file_path(bundle: str, rel: str) -> bool:
    parent = PurePosixPath(rel).parent.as_posix()
    return rel.endswith(".md") and parent in (
        f"{MANAGED_PATH}/{bundle}/{ROLES_DIR}",
        f"{OVERRIDES_PATH}/{bundle}/{ROLES_DIR}",
    )


def bundle_role_files(
    workspace_root: Path, receipt: Receipt | None
) -> tuple[dict[str, RoleContract], list[WorkflowError]]:
    """``role -> role file`` for every receipt ``document`` file under a bundle's ``roles/``, and the conflicts."""
    roles: dict[str, RoleContract] = {}
    owners: dict[str, str] = {}
    problems: list[WorkflowError] = []
    for asset in receipt.assets("document") if receipt is not None else ():
        for rel in asset.paths:
            if not _is_role_file_path(asset.bundle, rel) or not (workspace_root / rel).is_file():
                continue
            role = _declared(workspace_root / rel, "role")
            subagent = _declared(workspace_root / rel, "subagent")
            if not (is_ident(role) and is_ident(subagent)):
                continue
            if role in roles:
                if owners[role] != asset.bundle:
                    first = roles[role].path
                    problems.append(
                        RoleFileConflictError(
                            f"role {role!r} has role files in two bundles: {first} and {rel}",
                            target_files=(first, rel),
                        )
                    )
                continue
            roles[role] = RoleContract(rel, subagent)
            owners[role] = asset.bundle
    return roles, problems


def local_roles(workspace_root: Path, roles_dir: str) -> dict[str, RoleContract]:
    """``role -> contract`` for every ``<roles_dir>/<role>.md``; one that declares ``subagent`` is an overlay."""
    directory = workspace_root / roles_dir
    if not directory.is_dir():
        return {}
    roles: dict[str, RoleContract] = {}
    for path in sorted(directory.glob("*.md")):
        if path.is_file() and is_ident(path.stem):
            subagent = _declared(path, "subagent")
            roles[path.stem] = RoleContract(f"{roles_dir}/{path.name}", subagent if is_ident(subagent) else None)
    return roles


def discover_roles(workspace_root: Path, roles_dir: str, receipt: Receipt | None) -> RoleVocabulary | None:
    """The project's role vocabulary, or ``None`` when no source exists at all.

    ``receipt`` is the workspace's installation receipt (``None`` when absent).
    """
    if receipt is None and not (workspace_root / roles_dir).is_dir():
        return None
    subagents = receipt_roles(workspace_root, receipt)
    role_files, problems = bundle_role_files(workspace_root, receipt)
    local = local_roles(workspace_root, roles_dir)
    roles = {**subagents, **role_files, **local}
    spawnable = set(subagents) | {role for role, contract in local.items() if contract.subagent is None}
    for role, contract in sorted(roles.items()):
        if contract.subagent is not None and contract.subagent not in spawnable:
            problems.append(
                RoleSubagentUnknownError(
                    f"role {role!r}: subagent {contract.subagent!r} named by {contract.path} is not in the project",
                    target_files=(contract.path,),
                )
            )
    return RoleVocabulary(roles, tuple(problems))
