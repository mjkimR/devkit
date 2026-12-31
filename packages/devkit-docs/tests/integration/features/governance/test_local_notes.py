"""Only the six fixed guides have ID-free sibling notes with checked references."""

from pathlib import Path

from devkit_agt.features.rules.services.testing import check, write_files
from devkit_dist.base.docs_layout import GUIDE_PATHS

from devkit_docs.features.documents import DocumentIndex, is_document_path
from devkit_docs.features.governance.usecases.document_reference import DocumentReferenceRule
from devkit_docs.features.governance.usecases.id_convention import IdConventionRule
from devkit_docs.features.governance.usecases.spec_format import SpecFormatRule

NOTES = {Path(guide).with_name("LOCAL.md").as_posix() for guide in GUIDE_PATHS}


def test_local_notes_are_quick_references_outside_the_index(tmp_path: Path) -> None:
    assert len(NOTES) == 6
    write_files(tmp_path, {path: "# Project notes\n\nSee `CAP-X-missing`.\n" for path in NOTES})
    assert not any(map(is_document_path, NOTES))
    index = DocumentIndex.load(tmp_path)
    assert not index.documents and not index.problems
    assert check(IdConventionRule(), tmp_path) == []
    assert check(SpecFormatRule(), tmp_path) == []
    assert {v.file for v in check(DocumentReferenceRule(), tmp_path) if "CAP-X-missing" in v.message} == NOTES


def test_local_name_elsewhere_keeps_document_requirements(tmp_path: Path) -> None:
    path = "docs/system/architecture/sub/LOCAL.md"
    write_files(tmp_path, {path: "# Missing metadata\n"})
    assert is_document_path(path)
    assert {v.file for v in check(IdConventionRule(), tmp_path)} == {path}
    assert {v.file for v in check(SpecFormatRule(), tmp_path)} == {path}
