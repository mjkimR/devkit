"""Browse current Knowledge topics and exact spellings."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.features.search import tokenize

from devkit_docs.base.errors import DocumentInvalidWarning
from devkit_docs.features.documents import DocumentIndex, Kind
from devkit_docs.features.documents.repositories.index import read_only_index
from devkit_docs.features.documents.services.knowledge import check_topic, senses
from devkit_docs.features.documents.usecases.owners import NamespaceScope
from devkit_docs.utils.paging import check_page, page


@dataclass(frozen=True)
class Topic:
    namespace: str
    topic: str
    pages: int
    entries: int


@dataclass(frozen=True)
class Term:
    namespace: str
    topic: str
    address: str
    name: str
    meaning: str
    path: str
    line: int


@dataclass(frozen=True)
class KnowledgePage:
    rows: list[Topic | Term]
    total: int
    scope: NamespaceScope
    notices: list[DocumentInvalidWarning]


class BrowseKnowledgeUseCase(BaseUseCase):
    def execute(
        self,
        root: Path,
        *,
        overview: bool,
        namespace: str | None,
        all_namespaces: bool,
        offset: int,
        limit: int,
        spelling: str | None = None,
        topic: str | None = None,
    ) -> KnowledgePage:
        check_page(limit, offset)
        check_topic(topic)
        words = tokenize(spelling) if spelling is not None else None
        if words == []:
            raise ArgumentError(
                "Empty spelling", target_files=["SPELLING"], fix="Pass a spelling with words or omit SPELLING"
            )
        with read_only_index():
            index = DocumentIndex.load(root)
            scope = NamespaceScope.of(index, namespace, all_namespaces)
            documents = [
                doc
                for doc in index.documents
                if doc.kind is Kind.KNOWLEDGE and scope.accepts(doc) and (topic is None or doc.topic == topic)
            ]
            notices = list(scope.problems(index))
            with index.problems_on_refusal():
                selected = senses(index, documents, notices)
        rows: list[Topic | Term]
        if overview:
            keys = {(scope.namespace_of(doc), doc.topic) for doc in documents}
            counts = Counter(
                (scope.namespace_of(item.document), item.document.topic, item.document.knowledge_type == "glossary")
                for item in selected
            )
            rows = [Topic(ns, name, counts[ns, name, False], counts[ns, name, True]) for ns, name in sorted(keys)]
        else:
            selected.sort(key=lambda item: (scope.namespace_of(item.document), item.document.topic, item.address))
            rows = [
                Term(
                    scope.namespace_of(item.document),
                    item.document.topic,
                    item.address,
                    item.spellings[0].text,
                    item.meaning.text,
                    item.document.path,
                    item.line,
                )
                for item in selected
                if words is None or any(tokenize(part.text) == words for part in item.spellings)
            ]
        return KnowledgePage(page(rows, offset, limit), len(rows), scope, notices)
