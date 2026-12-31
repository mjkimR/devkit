"""Compare installed starter files with their recorded origins and project copies."""

from __future__ import annotations

import difflib
import tomllib
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from devkit_agt.features.rules import load_rules_config, match_path
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.docs_layout import check_docs_root
from devkit_dist.base.errors import ConfigError
from devkit_dist.base.invocation import devkit_command
from devkit_dist.features.project.repositories.receipt import parse_receipt

from devkit_docs.features.documents.repositories.skeleton import (
    SkeletonError,
    create_file,
    document_files,
    read_file,
    read_ledger,
    save_ledger,
)
from devkit_docs.features.documents.services.skeleton import eligible_paths, full_selection, seed_files


@dataclass(frozen=True)
class SkeletonReport:
    full: bool
    files: list[dict[str, str]]
    guidance: list[str]

    @property
    def created(self) -> int:
        return sum(row["status"] == "created" for row in self.files)


def _status(local: bytes, seed: bytes, baseline: str | None) -> str:
    if local == seed:
        return "current"
    if not baseline:
        return "unknown"
    if sha256(local).hexdigest() == baseline:
        return "update"
    return "customized" if sha256(seed).hexdigest() == baseline else "both_changed"


def _diff(path: str, local: bytes, seed: bytes) -> str:
    lines = difflib.unified_diff(
        local.decode(errors="backslashreplace").splitlines(keepends=True),
        seed.decode(errors="backslashreplace").splitlines(keepends=True),
        f"local/{path}",
        f"installed/{path}",
    )
    return "".join(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n" for line in lines)


def _guidance(statuses: set[str], full: bool) -> list[str]:
    guidance = []
    if statuses & {"missing", "new"}:
        command = devkit_command("sync" if full else "docs skeleton --fix")
        guidance.append(f"Run {command} to create absent files.")
    if statuses & {"update", "customized", "both_changed", "unknown"}:
        guidance.append(
            f"Review {devkit_command('docs skeleton --diff')} (local to installed). "
            "Manually copy desired additions into the project file and retain local links and wording."
        )
    if "blocked" in statuses:
        guidance.append("Inspect occupied or inaccessible paths and their parents. Leave symlink targets untouched.")
    return guidance


class SkeletonUseCase(BaseUseCase):
    def execute(self, root: Path, *, diff: bool = False, fix: bool = False) -> SkeletonReport:
        try:
            return self._compare(root, diff=diff, fix=fix)
        except OSError as exc:
            raise SkeletonError(f"Cannot inspect or restore skeleton files: {exc}") from exc

    def _compare(self, root: Path, *, diff: bool, fix: bool) -> SkeletonReport:
        raw = read_file(root, ".devkit/installation.json")
        receipt = parse_receipt(raw) if raw is not None else None
        config = read_file(root, ".devkit/config.toml") or b""
        exclude = load_rules_config(root).exclude
        presets = tomllib.loads(config.decode()).get("presets", {})
        if not isinstance(presets, dict):
            raise ConfigError("config: expected a presets table")
        docs = presets.get("docs", "core")
        if docs is False:
            return SkeletonReport(False, [], [])
        names = [docs] if isinstance(docs, str) else docs
        if (
            not isinstance(names, list)
            or not names
            or any(name not in ("core", "docs-skeleton", "all") for name in names)
        ):
            raise ConfigError("config: invalid presets.docs")
        full = full_selection(config, raw or b"")

        def included(name: str) -> bool:
            return not any(match_path(pattern, name) for pattern in exclude)

        ledger = read_ledger(root)
        origins: dict[str, str | None] = dict(ledger)
        if receipt:
            for record in receipt.seeded:
                if (record.bundle, record.id) == ("docs", "docs-skeleton"):
                    origins[record.path] = record.baseline_sha256 or ledger.get(record.path)

        seeds = seed_files()
        targets = {path for path in eligible_paths(seeds, (), full=True) if included(path)}
        sources = set() if full else {path for path in document_files(root) if included(path)}
        eligible = targets if full else eligible_paths(seeds, sources, full=False)
        rows: list[dict[str, str]] = []
        for path in sorted(targets):
            seed = seeds[path]
            try:
                local = read_file(root, path)
            except OSError:
                rows.append({"path": path, "status": "blocked"})
                continue
            if local is not None:
                row = {"path": path, "status": _status(local, seed, origins.get(path))}
                if diff and local != seed:
                    row["diff"] = _diff(path, local, seed)
                rows.append(row)
            elif path in eligible:
                status = "new" if full and path not in origins else "missing"
                rows.append({"path": path, "status": status})

        if fix and not full and any(row["status"] == "missing" for row in rows):
            check_docs_root(root / "docs")
            for row in rows:
                if row["status"] != "missing":
                    continue
                path = row["path"]
                try:
                    create_file(root, path, seeds[path])
                except FileExistsError:
                    row["status"] = "blocked"
                else:
                    row["status"] = "created"
                    ledger[path] = sha256(seeds[path]).hexdigest()
                    save_ledger(root, ledger)

        return SkeletonReport(full, rows, _guidance({row["status"] for row in rows}, full))
