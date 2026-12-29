"""Read a page of declared choices from the current workspace."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.base.errors import ChoicesIncompleteWarning
from devkit_docs.features.documents.models.choices import Source
from devkit_docs.features.documents.models.ids import Kind, is_id, is_rule_slug, kind_of
from devkit_docs.features.documents.models.namespace import GLOBAL, Namespace
from devkit_docs.features.documents.repositories.choices import location, snapshot, source, visible_problems
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.repositories.index import DocumentIndex
from devkit_docs.features.documents.services.choice_paths import valid_path
from devkit_docs.features.documents.services.choices import Choice, ChoiceReader, Consumer
from devkit_docs.features.documents.services.namespaces import check_selection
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


@dataclass(frozen=True, kw_only=True)
class ChoiceRequest:
    owner: str | None = None
    subject: str | None = None
    area: str | None = None
    mode: str | None = None
    paths: tuple[str, ...] = ()
    namespace: str | None = None
    all_namespaces: bool = False
    text: bool = False
    limit: int = 20
    offset: int = 0

    def __post_init__(self) -> None:
        owner, subject, area, mode, paths = self.owner, self.subject, self.area, self.mode, self.paths
        namespace, all_namespaces = self.namespace, self.all_namespaces
        check_page(self.limit, self.offset, item="choice")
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
        check_selection(namespace, all_namespaces)


class ChoicesUseCase(BaseUseCase):
    def execute(self, root: Path, requests: list[ChoiceRequest]) -> list[ChoicesResult | AdvisoryError]:
        namespaces = read_docs_config(root).namespaces
        index, texts = snapshot(root.resolve(), namespace_names={entry.name for entry in namespaces})
        documents = {doc.path: doc for doc in index.documents}

        @cache
        def read_source(path: str) -> Source | None:
            return source(path, texts[path], documents.get(path))

        results: list[ChoicesResult | AdvisoryError] = []
        for request in requests:
            try:
                results.append(self._select(index, texts, namespaces, request, read_source))
            except AdvisoryError as exc:
                results.append(exc)
        return results

    @staticmethod
    def _select(
        index: DocumentIndex,
        texts: dict[str, str],
        namespaces: tuple[Namespace, ...],
        request: ChoiceRequest,
        read_source: Callable[[str], Source | None],
    ) -> ChoicesResult:
        scope = NamespaceScope.of(index, request.namespace, request.all_namespaces, namespaces=namespaces)
        registered = {GLOBAL, *(entry.name for entry in scope.namespaces)}
        visible = {name for name in registered if scope.selection.matches(name)}
        problems = visible_problems(scope.problems(index), visible, request.paths)
        sources = []
        for path in texts:
            if (path in problems and len(problems[path].target_files) == 1) or location(path)[0] not in visible:
                continue
            if item := read_source(path):
                sources.append(item)
        reader = ChoiceReader(index, texts, sources)
        for path, issue in problems.items():
            reader.warn(path, issue.message)
        reader.select(
            request.owner,
            request.subject,
            request.area,
            scope.selection.name,
            mode=request.mode,
            paths=request.paths,
            namespaces=scope.namespaces,
        )
        rows = sorted(reader.rows, key=Choice.key)
        items = page(rows, request.offset, request.limit)
        edges = purposes(reader, items) if request.mode is not None else []
        return ChoicesResult(len(rows), items, sorted(reader.consumers), list(reader.problems.values()), edges)
