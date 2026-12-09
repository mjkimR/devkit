"""``devkit docs remarks add``: write one remark file (``CAP-DOCS-volatile-remarks#add``).

An area no indexed document carries, historical ones included, is ``DOCS_AREA_UNKNOWN`` before any other check.
Every other failing input is collected into one ``REMARK_INPUT_INVALID``: an area that gives no directory segment,
a ``remarks`` or area directory that exists as a symbolic link or a non-directory, an unknown kind, a target or ``tracked_by`` that resolves to nothing, a malformed or taken slug, a ``valid_while``
with a line break, an empty body or one holding merge-conflict marker lines, and an invalid anchor. Body IDs are
never validated. The docs root is ``--namespace``'s, else the one registered namespace holding every document that
carries the area, else ``docs/``. Validation and the write happen under the remark write lock; a refusal writes
nothing.
"""

from __future__ import annotations

import datetime as dt
import secrets
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.base.errors import AreaUnknownError
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.models.namespace import GLOBAL, Namespace
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.services.namespaces import namespace_resolver, require
from devkit_docs.features.remarks.models.errors import RemarkInputInvalidError
from devkit_docs.features.remarks.models.remark import (
    KINDS,
    REMARKS_DIR,
    SUFFIX,
    Anchor,
    Remark,
    area_directory,
    conflict_lines,
    has_line_break,
    is_slug,
    new_remark_id,
    remark_slug,
    render_remark,
)
from devkit_docs.features.remarks.repositories.store import (
    anchor_bytes,
    check_anchor,
    directory_problem,
    docs_roots,
    remarks_lock,
    scan,
    write_remark,
)
from devkit_docs.features.remarks.services.digest import content_digest
from devkit_docs.features.remarks.services.references import target_document, tracked_document

type Failure = tuple[str, str]
"""A failing input as written (``--target CAP-X-y``) and why it fails."""


@dataclass(frozen=True)
class AddedRemark:
    """The remark written: its ``id``, area directory, workspace-relative ``path`` and the index's ``notices``."""

    id: str
    area: str
    path: str
    notices: list[AdvisoryError] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "area": self.area,
            "path": self.path,
            "notices": [notice.to_dict() for notice in self.notices],
        }


def input_invalid(failures: Sequence[Failure]) -> RemarkInputInvalidError:
    """One ``REMARK_INPUT_INVALID`` naming every failing input."""
    named = [f"{written}: {reason}" for written, reason in failures]
    count = len(failures)
    return RemarkInputInvalidError(
        f"{count} input{'s' if count != 1 else ''} invalid: {'; '.join(named)}",
        *named,
        target_files=[written for written, _ in failures],
    )


def _area_names(index: DocumentIndex) -> list[str]:
    return sorted({document.area for document in index.documents if document.area}, key=str.lower)


def _unknown_area(area: str, index: DocumentIndex) -> AreaUnknownError:
    areas = _area_names(index)
    fix = (
        f"Pass one of the areas the indexed documents carry: {', '.join(areas)}"
        if areas
        else "No indexed document has an area; add the area to a document's frontmatter first"
    )
    return AreaUnknownError(f"no document has the area {area}", target_files=[area], fix=fix)


def _docs_root(index: DocumentIndex, namespaces: Sequence[Namespace], wanted: str, namespace: str | None) -> str:
    by_name = {item.name: item.docs for item in namespaces}
    if namespace is not None:
        return by_name.get(namespace, "docs")
    namespace_of = namespace_resolver(index, namespaces)
    owners = {namespace_of(document) for document in index.documents if document.area.strip().lower() == wanted}
    only = next(iter(owners)) if len(owners) == 1 else GLOBAL
    return by_name.get(only, "docs")


class AddRemarkUseCase(BaseUseCase):
    """AddRemark execution boundary: validate every input, then write one remark file under the remark write lock."""

    def execute(
        self,
        root: Path,
        area: str,
        *,
        kind: str,
        targets: Sequence[str],
        slug: str,
        body: str,
        anchors: Sequence[str] = (),
        tracked_by: str | None = None,
        valid_while: str | None = None,
        namespace: str | None = None,
    ) -> AddedRemark:
        index = DocumentIndex.load(root)
        root = index.root
        with index.problems_on_refusal():
            wanted = area.strip().lower()
            if wanted not in {document.area.strip().lower() for document in index.documents if document.area.strip()}:
                raise _unknown_area(area, index)
            namespaces = read_docs_config(root).namespaces
            if namespace is not None:
                require(namespaces, namespace)
            with remarks_lock(root):
                docs_root = _docs_root(index, namespaces, wanted, namespace)
                layout = directory_problem(root, docs_root, wanted) if area_directory(area) is not None else None
                remark = self._validated(
                    index, area, kind, targets, slug, body, anchors, tracked_by, valid_while, layout=layout
                )
                path = self._free_path(root, docs_root, remark.area, slug)
                remark = Remark(
                    id=path.rsplit("/", 1)[-1].removesuffix(SUFFIX),
                    area=remark.area,
                    kind=remark.kind,
                    targets=remark.targets,
                    anchors=remark.anchors,
                    renewals=0,
                    created_at=dt.datetime.now(dt.UTC).date().isoformat(),
                    valid_while=remark.valid_while,
                    tracked_by=remark.tracked_by,
                    body=remark.body,
                    path=path,
                    namespace=GLOBAL,
                )
                write_remark(root, path, render_remark(remark))
        return AddedRemark(remark.id, remark.area, path, list(index.problems))

    @staticmethod
    def _validated(
        index: DocumentIndex,
        area: str,
        kind: str,
        targets: Sequence[str],
        slug: str,
        body: str,
        anchors: Sequence[str],
        tracked_by: str | None,
        valid_while: str | None,
        *,
        layout: Failure | None = None,
    ) -> Remark:
        """A draft remark of the inputs (no ID or path yet); ``REMARK_INPUT_INVALID`` naming every failing input.
        ``layout`` is the target directory that may not hold the write and why (``directory_problem``)."""
        failures: list[Failure] = []
        directory = area_directory(area)
        if directory is None:
            failures.append(
                (area, "the lower-cased area is no single path segment of letters, digits, '-', '_' and '.'")
            )
        elif layout is not None:
            failures.append(layout)
        if kind not in KINDS:
            failures.append((f"--kind {kind}", f"not one of {', '.join(KINDS)}"))
        if not targets:
            failures.append(("--target", "at least one target is required"))
        for target in targets:
            if target_document(index, target) is None:
                failures.append((f"--target {target}", "resolves to no document or rule"))
        if tracked_by is not None and tracked_document(index, tracked_by) is None:
            failures.append((f"--tracked-by {tracked_by}", "resolves to no document"))
        if not is_slug(slug):
            failures.append((f"--slug {slug}", "not [a-z0-9]+(-[a-z0-9]+)*"))
        elif directory is not None and _slug_taken(index.root, directory, slug):
            failures.append((f"--slug {slug}", f"already held by a remark of the area directory {directory}"))
        if valid_while is not None and (has_line_break(valid_while) or not valid_while.strip()):
            failures.append(("--valid-while", "must be one non-empty line"))
        text = body.rstrip("\r\n")
        if not text.strip():
            failures.append(("--body", "is empty"))
        elif conflict_lines(text):
            failures.append(("--body", "holds merge-conflict marker lines"))
        stored: list[Anchor] = []
        for given in anchors:
            normalized, problem = check_anchor(index.root, given)
            data = anchor_bytes(index.root, normalized) if problem is None else None
            if problem is None and data is None:
                problem = "is unreadable"
            if problem is not None or data is None:
                failures.append((f"--anchor {given}", problem or "is unreadable"))
            elif all(anchor.path != normalized for anchor in stored):
                stored.append(Anchor(normalized, content_digest(data)))
        if failures:
            raise input_invalid(failures)
        return Remark(
            id="",
            area=directory or "",
            kind=kind,
            targets=tuple(targets),
            anchors=tuple(stored),
            renewals=0,
            created_at="",
            valid_while=valid_while,
            tracked_by=tracked_by,
            body=f"{text}\n",
            path="",
            namespace=GLOBAL,
        )

    @staticmethod
    def _free_path(root: Path, docs_root: str, directory: str, slug: str) -> str:
        while True:
            remark_id = new_remark_id(dt.datetime.now(dt.UTC), secrets.token_hex(4), slug)
            path = f"{docs_root}/{REMARKS_DIR}/{directory}/{remark_id}{SUFFIX}"
            if not (root / path).exists():
                return path


def _slug_taken(root: Path, directory: str, slug: str) -> bool:
    """Whether a remark file of the area ``directory`` in any docs root, valid or not, has a stem with ``slug``."""
    found = scan(root, docs_roots(root))
    stems = [remark.id for remark in found.remarks if remark.area.lower() == directory]
    stems += [item.stem for item in found.invalid if item.area is not None and item.area.lower() == directory]
    return any(remark_slug(stem) == slug for stem in stems)
