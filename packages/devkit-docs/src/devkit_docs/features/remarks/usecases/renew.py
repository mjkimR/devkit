"""``devkit docs remarks renew``: record the re-verification of remarks (``CAP-DOCS-volatile-remarks#renew``).

Each named remark ID is found in every docs root, whatever its area. All are validated first: an ID no remark file
has, an ID several remark files hold, an invalid remark file, a stored anchor that is missing or invalid, or a target
or ``tracked_by`` that resolves to nothing refuses the whole call with one ``REMARK_INPUT_INVALID`` and nothing is
written. Then each remark gets its anchors' current digests, ``renewals`` plus one, and a handed-off ``PROP-<slug>`` in ``targets`` and ``tracked_by``
rewritten to its ``SPEC-<slug>``; the body stays byte-identical. ``dry_run`` writes nothing.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.remarks.models.remark import Anchor, Remark, render_remark
from devkit_docs.features.remarks.repositories.store import (
    anchor_bytes,
    check_anchor,
    docs_roots,
    remarks_lock,
    scan,
    write_remark,
)
from devkit_docs.features.remarks.services.digest import content_digest
from devkit_docs.features.remarks.services.references import renewed_id, target_document, tracked_document
from devkit_docs.features.remarks.usecases.add import Failure, input_invalid


@dataclass(frozen=True)
class RenewedRemark:
    """One renewed remark: its ``id``, new ``renewals``, ``path`` and whether the call was a dry run."""

    id: str
    renewals: int
    path: str
    dry_run: bool

    def to_dict(self) -> dict[str, object]:
        return {"id": self.id, "renewals": self.renewals, "path": self.path, "dry_run": self.dry_run}


@dataclass(frozen=True)
class RenewReport:
    """The renewed remarks in the order named, and the index's ``notices``."""

    remarks: list[RenewedRemark] = field(default_factory=list)
    notices: list[AdvisoryError] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "remarks": [remark.to_dict() for remark in self.remarks],
            "notices": [notice.to_dict() for notice in self.notices],
        }


class RenewRemarksUseCase(BaseUseCase):
    """RenewRemarks execution boundary: validate every named remark, then rewrite each under the remark write lock
    (nothing written when ``dry_run``)."""

    def execute(self, root: Path, remark_ids: Sequence[str], *, dry_run: bool = False) -> RenewReport:
        index = DocumentIndex.load(root)
        root = index.root
        named = list(dict.fromkeys(remark_ids))
        with index.problems_on_refusal(), remarks_lock(root):
            renewed = self._validated(index, named)
            if not dry_run:
                for remark in renewed:
                    write_remark(root, remark.path, render_remark(remark))
        return RenewReport(
            [RenewedRemark(remark.id, remark.renewals, remark.path, dry_run) for remark in renewed],
            list(index.problems),
        )

    @staticmethod
    def _validated(index: DocumentIndex, named: Sequence[str]) -> list[Remark]:
        """The renewed form of each named remark; ``REMARK_INPUT_INVALID`` naming every failing input."""
        root = index.root
        found = scan(root, docs_roots(root))
        failures: list[Failure] = []
        renewed: list[Remark] = []
        for remark_id in named:
            invalid = [item for item in found.invalid if item.stem == remark_id]
            remarks = [remark for remark in found.remarks if remark.id == remark_id]
            if invalid:
                failures.extend((remark_id, f"{item.path} is invalid: {item.reason}") for item in invalid)
                continue
            if not remarks:
                failures.append((remark_id, "no remark file has this ID"))
                continue
            if len(remarks) > 1:
                paths = ", ".join(remark.path for remark in remarks)
                failures.append((remark_id, f"the ID is held by {len(remarks)} remark files: {paths}"))
                continue
            remark = remarks[0]
            problems: list[str] = []
            anchors: list[Anchor] = []
            for anchor in remark.anchors:
                _, problem = check_anchor(root, anchor.path)
                data = anchor_bytes(root, anchor.path) if problem is None else None
                if problem is not None or data is None:
                    problems.append(f"anchor {anchor.path} {problem or 'is unreadable'}")
                else:
                    anchors.append(Anchor(anchor.path, content_digest(data)))
            problems.extend(
                f"target {target} resolves to no document or rule"
                for target in remark.targets
                if target_document(index, target) is None
            )
            if remark.tracked_by is not None and tracked_document(index, remark.tracked_by) is None:
                problems.append(f"tracked_by {remark.tracked_by} resolves to no document")
            if problems:
                failures.extend((remark_id, f"{remark.path}: {problem}") for problem in problems)
                continue
            renewed.append(
                replace(
                    remark,
                    anchors=tuple(anchors),
                    renewals=remark.renewals + 1,
                    targets=tuple(renewed_id(index, target) for target in remark.targets),
                    tracked_by=renewed_id(index, remark.tracked_by) if remark.tracked_by is not None else None,
                )
            )
        if failures:
            raise input_invalid(failures)
        return renewed
