"""Refusal and manual recovery in project and package roots."""

from pathlib import Path

import pytest
from devkit_agt.features.rules import RuleContext
from devkit_dist.base.errors import ConfigError

from devkit_docs.features.documents import DocumentIndex, is_document_path
from devkit_docs.features.governance.usecases.document_reference import DocumentReferenceRule
from devkit_docs.features.governance.usecases.spec_format import SpecFormatRule


@pytest.mark.parametrize("root", ["docs", "docs/packages/web"])
@pytest.mark.parametrize("mixed", [False, True])
def test_old_files_never_own_documents_or_allow_fixes(tmp_path: Path, root: str, mixed: bool) -> None:
    config = tmp_path / ".devkit/config.toml"
    config.parent.mkdir()
    config.write_text('[[tool.docs.namespaces]]\nname = "web"\npath = "packages/web"\n')
    old = tmp_path / root / "roadmap/MS-old.md"
    old.parent.mkdir(parents=True)
    old.write_text("---\nid: MS-old\nstatus: active\n---\n")
    current = tmp_path / root / "work/roadmap/MS-next.md"
    if mixed:
        current.parent.mkdir(parents=True)
        current.write_text("# Next\n")
    assert not is_document_path(old.relative_to(tmp_path).as_posix())
    assert not DocumentIndex.load(tmp_path).declares("MS-old")
    before = {file: file.read_bytes() for file in (tmp_path / "docs").rglob("*") if file.is_file()}
    with pytest.raises(ConfigError, match=r"roadmap/MS-old\.md") as failure:
        SpecFormatRule().fix(RuleContext(tmp_path, fix=True))
    assert "manually" in (failure.value.fix or "")
    assert before == {file: file.read_bytes() for file in (tmp_path / "docs").rglob("*") if file.is_file()}
    old.unlink()
    current.parent.mkdir(parents=True, exist_ok=True)
    if not mixed:
        current.write_text("# Next\n")
    SpecFormatRule().fix(RuleContext(tmp_path, fix=True))
    assert DocumentIndex.load(tmp_path).resolve("MS-next").path == current.relative_to(tmp_path).as_posix()


@pytest.mark.parametrize("target", ["docs", "docs/packages/web"])
def test_targeted_fix_ignores_old_files_in_another_root(tmp_path: Path, target: str) -> None:
    other = "docs" if target != "docs" else "docs/packages/web"
    config = tmp_path / ".devkit/config.toml"
    config.parent.mkdir()
    config.write_text('[[tool.docs.namespaces]]\nname = "web"\npath = "packages/web"\n')
    old = tmp_path / other / "steering/notes.md"
    old.parent.mkdir(parents=True)
    old.write_text("previous")
    path = f"{target}/work/roadmap/MS-next.md"
    (tmp_path / path).parent.mkdir(parents=True)
    (tmp_path / path).write_text("# Next\n")
    SpecFormatRule().fix(RuleContext(tmp_path, changed_files=[path], fix=True))
    assert DocumentIndex.load(tmp_path).resolve("MS-next").path == path
    assert old.read_text() == "previous"


@pytest.mark.parametrize("targeted", [False, True])
def test_fix_checks_unregistered_package_before_any_rewrite(tmp_path: Path, targeted: bool) -> None:
    package = tmp_path / "docs/packages/api"
    old = package / "roadmap/MS-old.md"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"old")
    current = package / "behavior/capabilities/a/CAP-A-x.md"
    current.parent.mkdir(parents=True)
    current.write_text("---\nid: CAP-A-x\nstatus: active\n---\nSee [UC-new].\n")
    global_doc = tmp_path / "docs/behavior/usecases/a/UC-new.md"
    global_doc.parent.mkdir(parents=True)
    global_doc.write_text("---\nid: UC-new\nstatus: active\n---\nSee [CAP-A-x].\n")
    before = {path: path.read_bytes() for path in (old, current, global_doc)}
    targets = [current.relative_to(tmp_path).as_posix()] if targeted else []
    with pytest.raises(ConfigError, match=r"roadmap/MS-old\.md"):
        DocumentReferenceRule().fix(RuleContext(tmp_path, changed_files=targets, fix=True))
    assert before == {path: path.read_bytes() for path in before}
    old.rename(tmp_path / "saved")
    DocumentReferenceRule().fix(RuleContext(tmp_path, changed_files=targets, fix=True))
    assert "See `UC-new`" in current.read_text()
