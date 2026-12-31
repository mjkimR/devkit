"""Report missing documentation seeds in the evaluated workspace or Git snapshot."""

from __future__ import annotations

from pathlib import Path
from stat import S_ISDIR, S_ISREG

from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation, match_path
from devkit_agt.features.rules.services.builtins import BaseRule

from devkit_docs.features.documents.services.skeleton import eligible_paths, full_selection, seed_files
from devkit_docs.utils.paths import covers

_CONFIG = ".devkit/config.toml"
_RECEIPT = ".devkit/installation.json"


def _kind(ctx: RuleContext, name: str) -> str:
    """Check metadata before cache methods which resolve links even inside the workspace."""

    def inspect() -> str:
        path = ctx.cache.workspace_root
        for part in Path(name).parts:
            path /= part
            try:
                mode = path.lstat().st_mode
            except FileNotFoundError:
                return "missing"
            except OSError:
                return "blocked"
            if not S_ISDIR(mode):
                return "file" if S_ISREG(mode) and path == ctx.cache.workspace_root / name else "blocked"
        return "directory"

    return ctx.cache.get_or_compute(f"docs-entrypoint:{name}", inspect)


def _read(ctx: RuleContext, name: str) -> bytes:
    return ctx.cache.read_bytes(name) if _kind(ctx, name) == "file" else b""


class DocsEntrypointRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-docs-entrypoint",
            name="docs-entrypoint",
            description="Missing documentation entry points can be restored from the installed docs bundle.",
            phase=Phase.LINTER,
            severity=Severity.WARNING,
            guide="guide.md",
            inputs=("docs/**", _CONFIG, _RECEIPT),
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        def included(name: str) -> bool:
            return not any(match_path(pattern, name) for pattern in ctx.exclude)

        full = full_selection(_read(ctx, _CONFIG), _read(ctx, _RECEIPT))
        files: set[str] = set()
        if not full and _kind(ctx, "docs") == "directory":
            files = {
                name
                for path in ctx.cache.find_files(ctx.workspace_root / "docs")
                if included(name := path.relative_to(ctx.workspace_root).as_posix()) and _kind(ctx, name) == "file"
            }
        deleted = ctx.snapshot.deleted if ctx.snapshot else ()
        targets = {name for name in (*ctx.changed_files, *deleted) if included(name)}
        all_areas = not ctx.has_targets or bool(targets & {_CONFIG, _RECEIPT})
        command = "uv run devkit sync" if full else "uv run devkit docs skeleton --fix"
        return [
            Violation(
                rule_id=self.id,
                file=name,
                line=1,
                message=f"Missing documentation file {name}",
                remediation=f"Run `{command}` to restore missing files from the installed docs bundle.",
            )
            for name in sorted(eligible_paths(seed_files(), files, full=full))
            if included(name)
            and (all_areas or any(covers(name.rsplit("/", 1)[0], target) for target in targets))
            and _kind(ctx, name) == "missing"
        ]
