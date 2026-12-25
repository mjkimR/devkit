"""An archived document keeps its identity at its physical path (``SPEC-unified-docs-root-archive`` AC-02): the index
walks the archive, so ``resolve``, capability rule lookup and ``RULE-document-reference`` need no archive logic."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner, Result
from devkit_agt.features.rules.services.testing import check
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.governance.usecases.document_reference import DocumentReferenceRule

ARCHIVED = "docs/_archive/behavior/capabilities/a/CAP-A-old.md"
NAMESPACED = "docs/packages/api/_archive/behavior/capabilities/a/CAP-A-gone.md"
CONFIG = '[[tool.docs.namespaces]]\nname = "api"\npath = "services/api"\n'


def _doc(document_id: str, body: str = "", **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {document_id}\n{header}---\n{body}"


def _files() -> dict[str, str]:
    rules = "## 3. Rules\n1. **Old**: an archived rule.\n"
    return {
        ".devkit/config.toml": CONFIG,
        ARCHIVED: _doc(
            "CAP-A-old", f"# [CAP-A-old] Old\n\n{rules}", status="retired", area="a", aliases="[CAP-A-older]"
        ),
        NAMESPACED: _doc("CAP-A-gone", f"# [CAP-A-gone] Gone\n\n{rules}", status="retired", area="a"),
        "docs/behavior/usecases/a/UC-a.md": _doc(
            "UC-a", "Cites `CAP-A-old#old` and `CAP-A-gone#old`.\n", status="active"
        ),
    }


def _docs(workspace: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(workspace)])


def test_archived_documents_resolve_at_their_physical_path(workspace: Path, write: Write) -> None:
    for path, text in _files().items():
        write(path, text)
    result = _docs(workspace, "resolve", "CAP-A-old", "CAP-A-gone", "CAP-A-old#old")
    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    assert lines[0] == f"[DOCUMENT: CAP-A-old kind=capability status=retired path={ARCHIVED}]"
    assert lines[1] == f"[DOCUMENT: CAP-A-gone kind=capability status=retired path={NAMESPACED}]"
    assert lines[2].startswith("[CAP_RULE: CAP-A-old#old document=CAP-A-old document_status=retired")
    assert f"path={ARCHIVED}" in lines[2]

    index = DocumentIndex.load(workspace)
    assert [document.path for document in index.by_id["CAP-A-old"]] == [ARCHIVED]
    assert [document.path for document in index.by_alias["CAP-A-older"]] == [ARCHIVED]


def test_citations_of_archived_rules_pass_the_reference_rule(tmp_path: Path) -> None:
    assert [v for v in check(DocumentReferenceRule(), tmp_path, _files()) if not v.fixed] == []
