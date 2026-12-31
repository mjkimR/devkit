"""Validate shared documentation guides in the evaluated workspace or Git snapshot."""

from __future__ import annotations

from pathlib import Path
from stat import S_ISDIR, S_ISREG

from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation, match_path
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_dist.base.docs_layout import GUIDE_PATHS, render_guide

from devkit_docs.utils.paths import covers

_GUIDES = Path(__file__).resolve().parents[3] / "bundles/docs/bundle/guides"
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


def _problem(ctx: RuleContext, name: str) -> str | None:
    kind = _kind(ctx, name)
    if kind == "missing":
        return "Missing"
    if kind != "file":
        return "Unsafe path for"
    body = (_GUIDES / name.removeprefix("docs/")).read_bytes()
    try:
        actual = ctx.cache.read_bytes(name)
    except OSError:
        return "Unreadable"
    return None if actual == render_guide(name, body) else "Modified"


class DocsEntrypointRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-docs-entrypoint",
            name="docs-entrypoint",
            description="Shared area READMEs must match the installed docs bundle.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
            inputs=(*GUIDE_PATHS, _CONFIG, _RECEIPT),
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        def included(name: str) -> bool:
            return not any(match_path(pattern, name) for pattern in ctx.exclude)

        deleted = ctx.snapshot.deleted if ctx.snapshot else ()
        targets = {name for name in (*ctx.changed_files, *deleted) if included(name)}
        all_areas = not ctx.has_targets or bool(targets & {_CONFIG, _RECEIPT})
        findings = []
        for name in GUIDE_PATHS:
            if not included(name) or not (all_areas or any(covers(target, name) for target in targets)):
                continue
            if problem := _problem(ctx, name):
                findings.append(
                    Violation(
                        rule_id=self.id,
                        file=name,
                        line=1,
                        message=f"{problem} shared documentation guide {name}",
                        remediation=(
                            "Keep project notes in a sibling LOCAL.md. Back up and move any conflicting file "
                            "or unsafe path before running `uv run devkit sync`."
                        ),
                    )
                )
        return findings
