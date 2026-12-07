"""The collected index the contract plugin writes for ``--collect-only --contract-index PATH``."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, InvalidLink
from devkit_docs.features.evidence.repositories.collection import write_index
from devkit_docs.features.evidence.services.index import CollectedTest, build_index


class WriteEvidenceIndexUseCase(BaseUseCase):
    """WriteEvidenceIndex execution boundary: write the index of a completed collection of ``collected`` items to
    ``path``; ``tests`` are the collected marked tests with every mark that applies to them, ``invalid`` the invalid
    marker arguments of the collection."""

    def execute(
        self,
        path: Path,
        collected: int,
        tests: Sequence[CollectedTest],
        rules: Mapping[str, tuple[str, ...]],
        invalid: Sequence[InvalidLink] = (),
    ) -> EvidenceIndex:
        index = build_index(collected, tests, rules, invalid)
        write_index(path, index)
        return index
