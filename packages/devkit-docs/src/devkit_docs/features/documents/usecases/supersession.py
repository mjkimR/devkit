"""Read one direction of a decision's supersession, paged, without changing the reference graph
(``devkit docs refs ID --supersedes``)."""

from collections.abc import Sequence
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.documents import Document
from devkit_docs.features.documents.models.ids import split_citation, split_entry
from devkit_docs.features.documents.models.supersession import replacement_texts, supersedes_ids
from devkit_docs.features.documents.usecases.browse import load_for_lookup
from devkit_docs.utils.paging import check_page, page

_NOT_A_DECISION = "--supersedes requires an ADR or PADR ID"
_DECISION_FIX = "Pass an ADR or PADR ID or alias"


class SupersessionDocumentsUseCase(BaseUseCase):
    """``out``: the decisions ``written`` supersedes (its ``supersedes`` entries); ``in``: the ADRs whose
    ``supersedes`` names it. Returns the canonical ID, the total pair count, the page's records (``id``, ``path``,
    ``status``, ``scope``, ``line``, ``text``) in canonical ID order and the index problems."""

    def execute(
        self, root: Path, written: str, direction: str, limit: int, offset: int
    ) -> tuple[str, int, list[dict[str, object]], Sequence[AdvisoryError]]:
        check_page(limit, offset)
        if split_citation(written) is not None or split_entry(written) is not None:
            raise ArgumentError(_NOT_A_DECISION, target_files=[written], fix=_DECISION_FIX)
        index = load_for_lookup(root, (written,))
        with index.problems_on_refusal():
            document = index.resolve(written)
            if not document.id.startswith(("ADR-", "PADR-")):
                raise ArgumentError(_NOT_A_DECISION, target_files=[written], fix=_DECISION_FIX)

        def record(
            named: str, earlier: Document | None, later: Document | None, other: Document | None
        ) -> dict[str, object]:
            statement = (
                next(
                    (
                        item
                        for item in replacement_texts((root / later.path).read_text(encoding="utf-8"))
                        if not item.pointer and index.canonical_id(item.id) == (earlier.id if earlier else named)
                    ),
                    None,
                )
                if later
                else None
            )
            whole = (
                earlier is not None
                and later is not None
                and earlier.status == "superseded"
                and index.canonical_id(str(earlier.frontmatter.get("superseded_by", ""))) == later.id
            )
            return {
                "id": other.id if other else named,
                "path": other.path if other else None,
                "status": other.status if other else None,
                "scope": "whole" if whole else "partial",
                "line": statement.line if statement else None,
                "text": statement.text if statement else None,
            }

        if direction == "out":
            records = []
            for entry in supersedes_ids(document.frontmatter.get("supersedes")):
                canonical = index.canonical(entry)
                earlier = canonical[0] if canonical else None
                records.append(record(entry, earlier, document, earlier))
        else:
            records = [
                record(document.id, document, later, later)
                for later in index.documents
                if later.id.startswith("ADR-")
                and document.id
                in {index.canonical_id(item) for item in supersedes_ids(later.frontmatter.get("supersedes"))}
            ]
        records.sort(key=lambda item: str(item["id"]))
        return document.id, len(records), page(records, offset, limit), index.problems
