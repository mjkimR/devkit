"""What only the user-global installation needs (CAP-DIST-global-scope): its configuration, the eligibility of what it
deploys, the advisory command form, the bundle downgrade comparison and the skill overlap a workspace reports.

The installation itself is the workspace mechanism at ``GLOBAL_LAYOUT`` (receipt, lock, journal, ownership); this
module never writes a file.
"""

from __future__ import annotations

import re
import sys
import tomllib
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import tomlkit
from devkit.advisory import AdvisoryError
from tomlkit.exceptions import TOMLKitError

from devkit_dist.base.errors import ConfigError, ReceiptError
from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import (
    GlobalAssetIneligibleError,
    GlobalBundleDowngradeNotice,
    GlobalSkillOverlapNotice,
    UnsafeWorkspaceError,
)
from devkit_dist.features.distribution.models.layout import GLOBAL_LAYOUT
from devkit_dist.features.distribution.models.settings import global_command
from devkit_dist.features.distribution.repositories import home
from devkit_dist.features.distribution.services.bundles.guidance import requires_context
from devkit_dist.features.distribution.services.installation.config import ProjectConfig, parse_config
from devkit_dist.features.distribution.services.installation.config_template import set_entry, set_table_entry
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.services.installation.workspace import checked_path
from devkit_dist.features.project.repositories.local_config import validate_runtime_tables
from devkit_dist.features.project.repositories.receipt import PackageRecord
from devkit_dist.features.project.services.presentation import (
    PRESENTATION_LANGUAGES,
    PresentationLanguage,
    PresentationLanguageUnsupportedNotice,
)

# How the global configuration is named in messages and targets.
CONFIG_DISPLAY = f"~/{GLOBAL_LAYOUT.config}"
# The top-level keys a global ``config.toml`` may hold; every other table is ``CONFIG_INVALID``.
GLOBAL_CONFIG_KEYS = frozenset({"schema", "agents", "presets", "bundles", "subagents", "presentation"})
# Workspace skill directory -> the global skill directories the same host reads (Claude Code; Codex and Antigravity).
SKILL_OVERLAP = (
    (".claude/skills/", (".claude/skills/",)),
    (".agents/skills/", (".agents/skills/", ".gemini/config/skills/")),
)
_WORKSPACE_COMMAND = re.compile(r"uv run devkit ([a-z][a-z-]*)")
# A project environment's package installation step, which a global installation does not have.
_PROJECT_INSTALL = "then run `uv sync`"
_TOOL_INSTALL = (
    "into the environment that runs `devkit` (a uv tool: `uv tool install` it again with `--with <package>`)"
)
# A project environment's package removal; a uv tool installation removes one by reinstalling without it.
_PROJECT_REMOVE = re.compile(r"`uv remove ([^`]+)`")
_TOOL_REMOVE = r"in the environment that runs `devkit`; a uv tool: `uv tool install` it again without `--with \1`"


def _globalized(text: str | None) -> str | None:
    if text is None:
        return None
    text = _PROJECT_REMOVE.sub(_TOOL_REMOVE, text.replace(_PROJECT_INSTALL, _TOOL_INSTALL))
    return _WORKSPACE_COMMAND.sub(lambda match: global_command(match.group(1)), text)


def _home_path(target: str) -> str:
    """A home-relative installation path as the user reads it (``~/<path>``); other targets as they are."""
    if target.startswith(("~", "/", "-")) or not target.startswith("."):
        return target
    return f"~/{target}"


def globalize(advisory: AdvisoryError) -> AdvisoryError:
    """``advisory`` with every workspace command it names (``uv run devkit <verb> ...``) in the global form and its
    home-relative target paths as ``~/<path>``."""
    advisory.target_files = tuple(_home_path(target) for target in advisory.target_files)
    advisory.message = _globalized(advisory.message) or advisory.message
    advisory.args = (advisory.message, *advisory.args[1:])
    advisory.details = tuple(_globalized(detail) or detail for detail in advisory.details)
    advisory.fix = _globalized(advisory.fix)
    advisory.what_to_report = _globalized(advisory.what_to_report)
    return advisory


@contextmanager
def global_advisories() -> Iterator[None]:
    """Raise every advisory raised inside with its devkit commands and targets in the global form."""
    try:
        yield
    except AdvisoryError as exc:
        raise globalize(exc) from None


@dataclass(frozen=True)
class GlobalConfig:
    """The global ``config.toml``: the workspace configuration model restricted to the tables it accepts."""

    config: ProjectConfig
    language: str
    notices: tuple[AdvisoryError, ...] = ()
    # The file as read; ``None`` when it does not exist.
    before: Content | None = None


def _invalid(message: str) -> ConfigError:
    return ConfigError(f"{CONFIG_DISPLAY}: {message}", target_files=[CONFIG_DISPLAY])


def parse_global_config(data: Mapping[str, Any] | None) -> tuple[ProjectConfig, str, list[AdvisoryError]]:
    """Validate the global configuration's tables; return the model, the resolved language and its notices."""
    if data is None:
        return ProjectConfig(), "en", []
    unknown = sorted(set(data) - GLOBAL_CONFIG_KEYS)
    if unknown:
        raise _invalid(f"tables not accepted at global scope: {unknown}")
    if "schema" in data and (type(data["schema"]) is not int or data["schema"] != 1):
        raise _invalid("unsupported config schema")
    validate_runtime_tables(dict(data), CONFIG_DISPLAY)
    try:
        config = parse_config(dict(data))
    except ConfigError as exc:
        raise _invalid(exc.message) from exc
    requested = data.get("presentation", {}).get("language", "auto")
    fallback = requested not in PRESENTATION_LANGUAGES
    language = PresentationLanguage(requested, "en" if fallback else requested, CONFIG_DISPLAY, fallback)
    notices: list[AdvisoryError] = [PresentationLanguageUnsupportedNotice.of(language)] if fallback else []
    return config, language.resolved, notices


def read_global_config(root: Path, text: str | None = None) -> GlobalConfig:
    """The global configuration under ``root`` (the home directory), or ``text`` as it will be written."""
    path = checked_path(root, GLOBAL_LAYOUT.config)
    before = Content(path.read_bytes(), path.stat().st_mode & 0o777) if path.exists() else None
    source = text if text is not None else (before.data.decode("utf-8", "replace") if before is not None else None)
    try:
        data = tomllib.loads(source) if source is not None else None
    except tomllib.TOMLDecodeError as exc:
        raise _invalid(f"invalid TOML: {exc}") from exc
    config, language, notices = parse_global_config(data)
    return GlobalConfig(config, language, tuple(notices), before)


@dataclass(frozen=True)
class GlobalConfigUpdate:
    """A rendered edit of the global ``config.toml``; the sync writes ``text`` in its transaction."""

    text: str | None
    before: Content | None = None
    notices: tuple[AdvisoryError, ...] = field(default=())


def prepare_global_config_update(
    root: Path,
    *,
    agents: list[str] | None = None,
    presets: dict[str, list[str]] | None = None,
    deselect: Iterable[str] = (),
) -> GlobalConfigUpdate:
    """Render a selection edit of the global ``config.toml`` without writing; a new file holds ``schema`` and the
    edited entries only (the workspace template documents tables the global file refuses)."""
    current = read_global_config(root)
    deselect = list(deselect)
    if agents is None and not presets and not deselect:
        return GlobalConfigUpdate(None, current.before)
    try:
        doc = tomlkit.parse(current.before.data.decode("utf-8")) if current.before is not None else tomlkit.document()
    except (UnicodeError, TOMLKitError) as exc:
        raise _invalid(f"invalid TOML: {exc}") from exc
    if current.before is None:
        doc["schema"] = 1
    if agents is not None:
        doc = set_entry(doc, "agents", sorted(set(agents)))
    if presets or deselect:
        if doc.get("presets") is None:
            doc["presets"] = tomlkit.table()
        for name, values in (presets or {}).items():
            doc = set_table_entry(doc, "presets", name, values[0] if len(values) == 1 else values)
        table = doc["presets"]
        for name in deselect:
            if name in table:
                del table[name]
    return GlobalConfigUpdate(tomlkit.dumps(doc), current.before)


def ineligible_assets(installed: list[InstalledBundle], presets: Mapping[str, Iterable[str]]) -> list[str]:
    """``<bundle>:<asset> (<reason>)`` for every asset the selected presets deploy that global scope refuses.

    Admitted: a skill or subagent whose manifest entry sets ``global_eligible = true`` (a skill also only when it
    receives no generated context prerequisite) and an unseeded document.
    """
    found: list[str] = []
    for item in installed:
        bundle = item.bundle
        if bundle.name not in presets:
            continue
        selected = bundle.select(list(presets[bundle.name]))
        chosen = [asset for asset in bundle.assets if asset.id in selected]
        context = requires_context(
            constitution=bundle.constitution is not None,
            instructions=any(asset.kind == "instruction" for asset in chosen),
            documents=bundle.context_documents,
        )
        for asset in chosen:
            reason = None
            if asset.kind == "document":
                reason = "seeded document" if asset.seeded else None
            elif asset.kind not in {"skill", "subagent"}:
                reason = f"{asset.kind} assets are never installed globally"
            elif not asset.global_eligible:
                reason = "global_eligible is not set"
            elif asset.kind == "skill" and context and asset.context_prerequisite:
                reason = "it would receive the context prerequisite; set context_prerequisite = false"
            if reason is not None:
                found.append(f"{bundle.name}:{asset.id} ({reason})")
    return found


def require_eligible(installed: list[InstalledBundle], presets: Mapping[str, Iterable[str]]) -> None:
    """``GLOBAL_ASSET_INELIGIBLE`` naming every refused asset; nothing when the selection is eligible."""
    refused = ineligible_assets(installed, presets)
    if refused:
        raise GlobalAssetIneligibleError(
            f"the global selection deploys assets that cannot be installed outside a workspace: {len(refused)}",
            *refused,
            target_files=[CONFIG_DISPLAY],
            fix=f"Select a preset without these assets, then run `{global_command('sync')}`",
        )


def _version(value: str) -> tuple[int, ...] | None:
    try:
        return tuple(int(part) for part in value.split("."))
    except ValueError:
        return None


def downgrade_notices(previous: Iterable[PackageRecord], current: Iterable[PackageRecord]) -> list[AdvisoryError]:
    """One ``GLOBAL_BUNDLE_DOWNGRADE`` naming each bundle the global receipt records at a higher version than the
    running environment provides; an unparsable version compares as no downgrade."""
    recorded = {item.bundle: item.bundle_version for item in previous}
    older = []
    for item in current:
        before = recorded.get(item.bundle)
        old, new = _version(before or ""), _version(item.bundle_version)
        if before is not None and old is not None and new is not None and old > new:
            older.append(f"{item.bundle} {before} -> {item.bundle_version}")
    if not older:
        return []
    return [
        GlobalBundleDowngradeNotice(
            f"the global installation now has older bundles than it recorded: {', '.join(older)}",
            *older,
            f"environment running devkit: {sys.prefix}",
        )
    ]


def _skill_ids(files: Iterable[str], prefix: str) -> set[str]:
    return {name[len(prefix) :].split("/", 1)[0] for name in files if name.startswith(prefix)}


def overlap_notices(workspace_files: Iterable[str]) -> list[AdvisoryError]:
    """One ``GLOBAL_SKILL_OVERLAP`` naming each skill a workspace deploys (``workspace_files``, its receipt paths) in a
    directory one host reads that the global receipt also records; nothing when there is none.

    The global receipt is only read: an absent, unparsable or unsafe one (behind a symlink) reports nothing, and no
    global file is checked on disk.
    """
    try:
        receipt = read_receipt(home.user_home(), check_disk=False, layout=GLOBAL_LAYOUT)
    # RuntimeError and KeyError: no HOME and no password entry, so there is no global installation to read.
    except (ReceiptError, UnsafeWorkspaceError, OSError, RuntimeError, KeyError):
        return []
    if receipt is None:
        return []
    files = list(workspace_files)
    details: dict[str, list[str]] = {}
    for workspace_prefix, global_prefixes in SKILL_OVERLAP:
        local = _skill_ids(files, workspace_prefix)
        for global_prefix in global_prefixes:
            for skill in sorted(local & _skill_ids(receipt.file_records, global_prefix)):
                details.setdefault(skill, []).append(f"{workspace_prefix}{skill} and ~/{global_prefix}{skill}")
    if not details:
        return []
    skills = sorted(details)
    return [
        GlobalSkillOverlapNotice(
            f"skills installed both in this workspace and globally: {', '.join(skills)}",
            *(f"{skill}: {'; '.join(details[skill])}" for skill in skills),
        )
    ]
