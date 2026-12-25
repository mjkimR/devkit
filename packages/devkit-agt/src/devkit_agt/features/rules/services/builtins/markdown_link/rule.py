from __future__ import annotations

import os
import re
import tomllib
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from devkit_agt.features.rules.models.contracts import Autofixable, Phase, RuleContext, Severity, Violation
from devkit_agt.features.rules.models.markdown import (
    LocalTarget,
    MarkdownLink,
    encode_destination,
    local_target,
    split_lines,
)
from devkit_agt.features.rules.models.settings import match_path
from devkit_agt.features.rules.repositories.workspace.cache import is_pinned
from devkit_agt.features.rules.services.builtins.base import BaseRule
from devkit_agt.features.rules.services.targets import _on_disk

_FILE_URL = re.compile(r"file:", re.IGNORECASE)


def _exists(path: Path) -> bool:
    try:
        return path.exists()
    except (OSError, ValueError):
        return False


def _template_target(source: Path, target: Path, root: Path) -> bool:
    """A final Markdown link inside one bundle may name its declared raw template."""
    if target.suffix != ".md":
        return False
    try:
        template = target.with_name(target.name + ".jinja").resolve(strict=True)
        if not template.is_file() or not template.is_relative_to(root):
            return False
        for parent in source.parents:
            if not parent.is_relative_to(root):
                break
            manifest = parent / "bundle.toml"
            if not manifest.is_file():
                continue
            if not template.is_relative_to(parent):
                return False
            relative = template.relative_to(parent).as_posix()
            if relative == "AGENTS.md.jinja":
                return True
            data = tomllib.loads(manifest.read_text(encoding="utf-8"))
            for asset in data.get("assets", []):
                kind = asset.get("kind")
                sources = (
                    [asset["source"]]
                    if "source" in asset
                    else (list(asset.get("variants", {}).values()) if kind == "skill" else [])
                )
                if kind not in {"instruction", "guidance", "document", "skill", "subagent"}:
                    continue
                for declared in sources:
                    if relative == declared or (kind != "subagent" and relative.startswith(declared.rstrip("/") + "/")):
                        return True
            return False
    except (OSError, ValueError, TypeError, AttributeError, RuntimeError):
        return False
    return False


# [SEPARATE: packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py#in_remark_store reason="devkit-docs owns the store layout and devkit-agt may not depend on it; a devkit-docs test keeps both equal"]
def in_remark_store(relative: str) -> bool:
    """Whether a workspace-relative POSIX path lies under a remark store: ``docs/remarks/`` or
    ``docs/packages/<name>/remarks/``.

    A copy of ``devkit_docs.features.documents.in_remark_store``: devkit-docs owns the store layout and devkit-agt does
    not depend on it, so a devkit-docs test keeps the two equal. Remark files change only by an authored edit or by
    ``devkit docs remarks`` (``CAP-DOCS-volatile-remarks#authored-resolution``), so the fix never rewrites one.
    """
    parts = relative.split("/")
    if len(parts) > 2 and parts[0] == "docs" and parts[1] == "remarks":
        return True
    return len(parts) > 4 and parts[0] == "docs" and parts[1] == "packages" and parts[3] == "remarks"


def _written_in_remark_store(path: Path, root: Path) -> bool:
    """Whether the file a fix of ``path`` would write (symlinks followed, each name spelled as on disk) lies in a
    remark store; a path that does not resolve inside ``root`` is in none."""
    try:
        written = _on_disk(root, path.resolve())
    except (OSError, RuntimeError, ValueError):
        return False
    return written.is_relative_to(root) and in_remark_store(written.relative_to(root).as_posix())


@dataclass(frozen=True)
class BrokenLink:
    """A relative link whose file does not exist, with its unique repair candidate if any.

    ``remark`` marks a linking file in a remark store: it is reported with its candidate but never repaired.
    """

    file: Path
    rel: str
    link: MarkdownLink
    target: LocalTarget
    candidate: str | None
    remark: bool = False

    @property
    def repairable(self) -> bool:
        return self.candidate is not None and not self.remark


class MarkdownLinkRule(BaseRule, Autofixable):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-markdown-link",
            name="relative-markdown-link-check",
            description=(
                "Validates relative markdown link targets, reports machine-local file: links and automatically"
                " corrects broken relative paths."
            ),
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
        )

    def _targeted_links(self, ctx: RuleContext) -> Iterator[tuple[Path, str, MarkdownLink]]:
        """The links of every targeted Markdown file with the file and its workspace-relative path, in file and
        document order.

        A symlinked Markdown file is an alias of its target, which is checked
        (and repaired) at its own path: resolving the alias's links from the
        symlink's directory would report valid links as broken, and a repair
        written through the symlink would break the target. A symlink named
        as an explicit target checks its target instead (once, and only when
        the run does not target it already), so ``check docs/alias.md`` never
        passes without checking anything.
        """
        root = ctx.workspace_root
        aliased: set[Path] = set()
        deleted = set(ctx.snapshot.deleted) if ctx.snapshot and ctx.markdown_relocations else set()
        for path in ctx.cache.find_files(root, extensions=(".md",)):
            rel = ctx.cache.relative_name(path)
            if not ctx.is_file_targeted(rel):
                if not deleted or path.is_symlink() or any(match_path(pattern, rel) for pattern in ctx.exclude):
                    continue
                # The snapshot's lexical deletion scan cannot see a bundle-defined relocation.
                for link in ctx.cache.get_links(path):
                    destination = local_target(link.target)
                    if destination is None:
                        continue
                    lexical = Path(os.path.normpath(path.parent / destination.path))
                    if lexical.is_relative_to(root) and any(
                        resolve(ctx, rel, lexical.relative_to(root).as_posix()) in deleted
                        for resolve in ctx.markdown_relocations
                    ):
                        yield path, rel, link
                continue
            if path.is_symlink():
                target = self._alias_target(ctx, path)
                if target is None or target in aliased:
                    continue
                aliased.add(target)
                path, rel = target, target.relative_to(root).as_posix()
            for link in ctx.cache.get_links(path):
                yield path, rel, link

    def _broken_links(
        self, ctx: RuleContext, targeted: Iterable[tuple[Path, str, MarkdownLink]]
    ) -> Iterator[BrokenLink]:
        """Broken relative links among ``targeted`` (``_targeted_links``), in file and document order.

        A broken link is repairable when its destination stays inside the
        workspace, exactly one Markdown file in the workspace has the same
        basename and the linking file is not in a remark store.
        """
        root = ctx.workspace_root
        catalog = None
        remark: dict[Path, bool] = {}
        for path, rel, link in targeted:
            target = local_target(link.target)
            if target is None:
                continue
            if _exists(path.parent / target.path) or _template_target(path, path.parent / target.path, root):
                continue
            lexical = Path(os.path.normpath(path.parent / target.path))
            candidate = None
            if lexical.is_relative_to(root):
                locations = {
                    resolve(ctx, rel, lexical.relative_to(root).as_posix()) for resolve in ctx.markdown_relocations
                }
                locations.discard(None)
                if locations:
                    if len(locations) == 1 and self._relocated(root, locations.pop()):
                        continue
                    # An explicit but unusable relocation forbids repairing by basename.
                else:
                    if catalog is None:
                        catalog = ctx.cache.get_catalog(root)
                    candidates = catalog.find_paths_by_basename(lexical.name)
                    candidate = candidates[0] if len(candidates) == 1 else None
            if path not in remark:
                remark[path] = _written_in_remark_store(path, root)
            yield BrokenLink(path, rel, link, target, candidate, remark[path])

    @staticmethod
    def _relocated(root: Path, relative: str | None) -> bool:
        """Accept only an exact regular workspace file, without symlinks or redirect chains."""
        if not relative or Path(relative).is_absolute():
            return False
        candidate = root / relative
        try:
            return candidate.resolve() == candidate and candidate.is_file()
        except (OSError, RuntimeError, ValueError):
            return False

    @staticmethod
    def _alias_target(ctx: RuleContext, alias: Path) -> Path | None:
        """The Markdown file an explicitly targeted symlink stands for, when the run would not check it otherwise.

        ``None`` in a whole-workspace run (the target is listed on its own), and for a target outside the
        workspace, not a regular ``.md`` file, receipt-pinned, excluded or already targeted.
        """
        if not ctx.has_targets:
            return None
        root = ctx.workspace_root
        try:
            target = alias.resolve(strict=True)
        except (OSError, RuntimeError):
            return None
        if not target.is_relative_to(root) or target.suffix != ".md" or not target.is_file():
            return None
        rel = target.relative_to(root).as_posix()
        if is_pinned(target, root):
            return None
        if any(match_path(pattern, rel) for pattern in ctx.exclude) or ctx.is_file_targeted(rel):
            return None
        return target

    def check(self, ctx: RuleContext) -> list[Violation]:
        targeted = list(self._targeted_links(ctx))
        machine_local = [
            Violation(
                rule_id=self.id,
                file=rel,
                line=link.line,
                column=link.start + 1,
                message=f"Machine-local file link '{link.target}'",
                remediation="Use a relative link, or the document's full ID in backticks for an ID-bearing document",
                fixable=False,
            )
            for _, rel, link in targeted
            if _FILE_URL.match(link.target)
        ]
        return machine_local + [
            Violation(
                rule_id=self.id,
                file=broken.rel,
                line=broken.link.line,
                column=broken.link.start + 1,
                message=f"Broken relative markdown link '{broken.link.target}'",
                remediation=_remediation(broken),
                fixable=broken.repairable,
            )
            for broken in self._broken_links(ctx, targeted)
        ]

    def fix(self, ctx: RuleContext) -> list[str]:
        """Rewrite each repairable destination in place, keeping link text, title, query and fragment.

        A file that is not valid UTF-8 is left untouched (rewriting it would
        replace its undecodable bytes); its findings stay unfixed. A file in a
        remark store is never written: its findings are not fixable.
        """
        by_file: dict[Path, list[BrokenLink]] = {}
        for broken in self._broken_links(ctx, self._targeted_links(ctx)):
            if broken.repairable:
                by_file.setdefault(broken.file, []).append(broken)
        modified: list[str] = []
        for path, items in by_file.items():
            text = ctx.cache.read_text_strict(path)
            if text is None:
                continue
            lines = split_lines(text)
            # Right to left, so earlier offsets on the same line stay valid.
            for broken in sorted(items, key=lambda b: (b.link.line, b.link.target_start), reverse=True):
                link = broken.link
                assert broken.candidate is not None
                new_path = Path(os.path.relpath(ctx.workspace_root / broken.candidate, path.parent)).as_posix()
                destination = encode_destination(new_path, broken.target.suffix, angle=link.angle)
                line = lines[link.line - 1]
                lines[link.line - 1] = line[: link.target_start] + destination + line[link.target_end :]
            ctx.cache.write_text(path, "\n".join(lines), dry_run=ctx.dry_run)
            modified.append(items[0].rel)
        return modified


def _remediation(broken: BrokenLink) -> str:
    fix = (
        f"update path to '{broken.candidate}'"
        if broken.candidate
        else f"verify relative path '{broken.target.path}' exists"
    )
    if broken.remark:
        return f"Edit the remark by hand in the change that broke the link (devkit never rewrites remark files): {fix}"
    return fix[0].upper() + fix[1:]
