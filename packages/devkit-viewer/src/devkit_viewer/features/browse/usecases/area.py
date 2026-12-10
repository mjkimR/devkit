"""The area status of a served repository (``CAP-VIEW-repository-viewer`` section 4.6).

The only viewer module importing ``devkit_docs``, and only inside the use cases, so the base wheel and every other
endpoint run without the optional extra ``devkit-viewer[docs]``. Each request reads every namespace with the default
layer only (no evidence, active work or blockers) over a read-only index load: no Git, no subprocess, no file write.
"""

from collections.abc import Callable

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_viewer.features.browse.models.errors import (
    area_extra_missing,
    area_invalid,
    area_unavailable,
    area_unknown,
)
from devkit_viewer.features.browse.models.repository import Repository

UNKNOWN = "DOCS_AREA_UNKNOWN"


def _answer[T](compute: Callable[[], T]) -> T:
    """``compute()`` with its refusals mapped: a failed import or any refusal other than ``DOCS_AREA_UNKNOWN`` is
    ``500 VIEWER_AREA_UNAVAILABLE``."""
    try:
        return compute()
    except ImportError as cause:
        raise area_extra_missing(cause) from cause
    except AdvisoryError as refusal:
        if refusal.code == UNKNOWN:
            raise area_unknown(refusal.code, refusal.message) from refusal
        raise area_unavailable(refusal.message, refusal.code) from refusal


class ListAreasUseCase(BaseUseCase):
    def execute(self, repo: Repository) -> dict[str, object]:
        """``{"areas": [...]}``: the areas the ``DOCS_AREA_UNKNOWN`` fix lists for every namespace of ``repo``."""

        def compute() -> list[str]:
            from devkit_docs.features.evidence.usecases.area import AreaListUseCase

            return AreaListUseCase().execute(repo.root, all_namespaces=True, read_only=True)

        return {"areas": _answer(compute)}


class ReadAreaUseCase(BaseUseCase):
    def execute(self, repo: Repository, name: str | None) -> dict[str, object]:
        """The object ``AreaRollupUseCase().execute(repo.root, name, all_namespaces=True, read_only=True).to_dict()``
        returns; a missing or blank ``name`` is ``400 VIEWER_AREA_INVALID`` before anything is imported."""
        if name is None or not name.strip():
            raise area_invalid()
        area = name

        def compute() -> dict[str, object]:
            from devkit_docs.features.evidence.usecases.area import AreaRollupUseCase

            return AreaRollupUseCase().execute(repo.root, area, all_namespaces=True, read_only=True).to_dict()

        return _answer(compute)
