"""Read a page of declared choices from the current workspace."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.base.errors import ChoicesIncompleteWarning
from devkit_docs.features.documents.models.ids import Kind, is_id, is_rule_slug, kind_of
from devkit_docs.features.documents.models.namespace import GLOBAL
from devkit_docs.features.documents.repositories.choices import location, snapshot, source, visible_problems
from devkit_docs.features.documents.services.choice_paths import valid_path
from devkit_docs.features.documents.services.choices import Choice, ChoiceReader, Consumer
from devkit_docs.features.documents.services.purposes import Purpose, purposes
from devkit_docs.features.documents.usecases.owners import NamespaceScope
from devkit_docs.utils.paging import check_page, page


@dataclass
class ChoicesResult:
    total: int
    items: list[Choice]
    consumers: list[Consumer]
    notices: list[ChoicesIncompleteWarning]
    purposes: list[Purpose]


def _owner_key(value: str) -> bool:
    if is_id(value):
        return True
    match value.split("/"):
        case [root, "steering" | "intent", stem]:
            return bool(root and stem) and not any(c.isspace() for c in value)
        case _:
            return value.startswith("INV-") and is_rule_slug(value[4:])


class ChoicesUseCase(BaseUseCase):
    def execute(
        self,
        root: Path,
        *,
        owner: str | None = None,
        subject: str | None = None,
        area: str | None = None,
        mode: str | None = None,
        paths: tuple[str, ...] = (),
        namespace: str | None = None,
        all_namespaces: bool = False,
        limit: int = 20,
        offset: int = 0,
    ) -> ChoicesResult:
        check_page(limit, offset, item="choice")
        if mode is not None and (mode == "all" or not is_rule_slug(mode)):
            raise ArgumentError(
                "Expected a concrete mode",
                target_files=["--mode"],
                fix="Pass a lowercase scope key such as --mode adaptive, excluding all",
            )
        if paths and (
            mode is None
            or area is not None
            or subject is not None
            or (owner is not None and kind_of(owner) not in {Kind.CAPABILITY, Kind.USECASE})
        ):
            raise ArgumentError(
                "File selection requires a mode and accepts only a feature as an optional seed",
                target_files=["--path", "--mode", "--owner", "--subject", "--area"],
                fix="Pass --mode KEY with --path FILE and optionally --owner CAP-... or --owner UC-...",
            )
        for path in paths:
            if not valid_path(path):
                raise ArgumentError(
                    f"Invalid workspace-relative file {path!r}",
                    target_files=["--path"],
                    fix="Pass a literal file path such as --path src/cart.py without wildcards or relative segments",
                )
        seeds = [seed for seed in (owner, subject, area) if seed is not None]
        if (
            len(seeds) > 1
            or (not seeds and not paths and not namespace and not all_namespaces)
            or any(not seed.strip() for seed in seeds)
            or (owner is not None and not _owner_key(owner))
            or any(not is_rule_slug(key) for key in (subject, area) if key is not None)
        ):
            raise ArgumentError(
                "Expected one owner, subject or area, or an explicit namespace selection",
                target_files=["--owner", "--subject", "--area"],
                fix="Pass one --owner ID, --subject key or --area name, or use --namespace NAME or --all-namespaces",
            )
        index, texts = snapshot(root.resolve())
        scope = NamespaceScope.of(index, namespace, all_namespaces)
        registered = {GLOBAL, *(entry.name for entry in scope.namespaces)}
        visible = {name for name in registered if scope.selection.matches(name)}
        documents = {doc.path: doc for doc in index.documents}
        problems = visible_problems(scope.problems(index), visible, paths)
        sources = []
        for path, text in texts.items():
            if (path in problems and len(problems[path].target_files) == 1) or location(path)[0] not in visible:
                continue
            if item := source(path, text, documents.get(path)):
                sources.append(item)
        reader = ChoiceReader(index, texts, sources)
        for path, issue in problems.items():
            reader.warn(path, issue.message)
        reader.select(owner, subject, area, scope.selection.name, mode=mode, paths=paths, namespaces=scope.namespaces)
        rows = sorted(reader.rows, key=Choice.key)
        items = page(rows, offset, limit)
        edges = purposes(reader, items) if mode is not None else []
        return ChoicesResult(len(rows), items, sorted(reader.consumers), list(reader.problems.values()), edges)
