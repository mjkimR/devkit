"""The installed docs rule resolves material relocations without teaching the engine the docs model."""

from pathlib import Path

import pytest
from devkit_agt.features.rules import RuleContext, Snapshot, evaluate_rules
from devkit_agt.features.rules.services.builtins.markdown_link import MarkdownLinkRule
from devkit_agt.features.rules.services.testing import write_files

from devkit_docs.features.governance.usecases.document_reference import DocumentReferenceRule

BUNDLE = "specs/2026-12/20261225-demo"
EVIDENCE = "docs/decisions/materials/2026-12/20261225-demo/example.md"
SOURCE = f"{BUNDLE}/target-docs.md"
LINK = "[evidence](../../../docs/materials/2026-12/20261225-demo/example.md#part)"


def _files(status: str = "completed") -> dict[str, str]:
    return {
        f"{BUNDLE}/spec.md": f"---\nid: SPEC-demo\nstatus: {status}\n---\n",
        SOURCE: LINK,
        EVIDENCE: "## Part",
    }


def test_only_the_exact_historical_destination_resolves(tmp_path: Path) -> None:
    write_files(tmp_path, _files())
    assert len(MarkdownLinkRule().check(RuleContext(tmp_path))) == 1
    result = evaluate_rules(RuleContext(tmp_path, fix=True), [MarkdownLinkRule(), DocumentReferenceRule()])
    assert result.ok
    assert (tmp_path / SOURCE).read_text() == LINK


@pytest.mark.parametrize("case", ["live", "other", "alias", "deleted"])
def test_no_redirect_when_history_or_destination_is_missing(tmp_path: Path, case: str) -> None:
    files = _files("in-progress" if case == "live" else "completed")
    snapshot = None
    if case != "live":
        files["docs/other/example.md"] = files.pop(EVIDENCE)
    write_files(tmp_path, files)
    if case == "alias":
        path = tmp_path / EVIDENCE
        path.parent.mkdir(parents=True)
        path.symlink_to(tmp_path / "docs/other/example.md")
    if case == "deleted":
        snapshot = Snapshot(tmp_path, "staged", "tree", "base", (), (EVIDENCE,), ())
    result = evaluate_rules(RuleContext(tmp_path, snapshot=snapshot), [MarkdownLinkRule(), DocumentReferenceRule()])
    assert not result.errors
    [broken] = [v for v in result.violations if v.rule_id == "RULE-markdown-link"]
    assert broken.file == SOURCE
    assert broken.fixable == (case == "live")
