"""``devkit docs remarks renew``: digests refreshed, renewals counted, handed-off proposals mapped in targets and
``tracked_by`` only, the body kept byte-identical, and refusals writing nothing (``SPEC-volatile-remarks-store``
AC-07, AC-08)."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import Result
from devkit_core.core.frontmatter import parse
from docs_support.types import Write

CONTRACT = "CAP-DOCS-volatile-remarks"
NAMESPACE_CONFIG = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'
R1 = "20261201T000000Z-0000000a-one"
R2 = "20261202T000000Z-0000000b-two"
BODY = "Still names `PROP-old`.\r\nSecond line.\n"


@pytest.fixture
def handed(project: Path, write: Write, doc: Callable[..., str]) -> Path:
    write("specs/2026-12/20261201-old/spec.md", doc("SPEC-old", status="in-progress"))
    return project


@pytest.mark.contract(f"{CONTRACT}#renew", f"{CONTRACT}#handed-off-proposal-ids", f"{CONTRACT}#anchor-digests")
def test_renew_refreshes_digests_and_maps_handed_off_proposals(
    handed: Path,
    docs: Callable[..., Result],
    remark: Callable[..., Path],
    digest: Callable[[str], str],
    write: Write,
) -> None:
    path = remark(
        f"docs/remarks/alpha/{R1}.md",
        targets=("PROP-old", "CAP-X-alpha"),
        anchors=(("src/a.py", digest("old\n")),),
        renewals=1,
        extra="tracked_by: PROP-old\nowner: someone\n",
        body=BODY,
    )
    original_body = path.read_bytes().split(b"---\n", 2)[2]
    assert "drifted" in docs("list").stdout
    result = docs("renew", R1)
    assert result.exit_code == 0, result.output
    assert result.stdout.strip() == f"[REMARK_RENEWED: {R1} renewals=2 path=docs/remarks/alpha/{R1}.md]"
    text = path.read_text(encoding="utf-8")
    parsed = parse(text)
    assert parsed.data is not None
    assert parsed.data["targets"] == ["SPEC-old", "CAP-X-alpha"] and parsed.data["tracked_by"] == "SPEC-old"
    assert parsed.data["anchors"] == [{"path": "src/a.py", "digest": digest("print('a')\n")}]
    assert parsed.data["renewals"] == 2 and parsed.data["owner"] == "someone"
    assert list(parsed.data) == ["kind", "targets", "anchors", "tracked_by", "renewals", "created_at", "owner"]
    assert path.read_bytes().split(b"---\n", 2)[2] == original_body
    listed = docs("list")
    assert "signals=-" in listed.stdout, listed.output


@pytest.mark.contract(f"{CONTRACT}#renew")
def test_renew_dry_run_and_json_write_nothing(
    project: Path,
    docs: Callable[..., Result],
    remark: Callable[..., Path],
    digest: Callable[[str], str],
    snapshot: Callable[[], dict[str, tuple[bytes, int]]],
) -> None:
    remark(f"docs/remarks/alpha/{R1}.md", anchors=(("src/a.py", digest("old\n")),))
    remark(f"docs/remarks/alpha/{R2}.md")
    before = snapshot()
    result = docs("renew", R2, R1, "--dry-run")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        f"[REMARK_RENEWED: {R2} renewals=1 path=docs/remarks/alpha/{R2}.md dry_run=yes]",
        f"[REMARK_RENEWED: {R1} renewals=1 path=docs/remarks/alpha/{R1}.md dry_run=yes]",
    ]
    data = json.loads(docs("renew", R1, "--dry-run", "--format", "json").stdout)
    assert data == {
        "remarks": [{"id": R1, "renewals": 1, "path": f"docs/remarks/alpha/{R1}.md", "dry_run": True}],
        "notices": [],
    }
    assert snapshot() == before
    assert json.loads(docs("renew", R2, "--format", "json").stdout)["remarks"][0]["dry_run"] is False


@pytest.mark.contract(f"{CONTRACT}#renew", f"{CONTRACT}#remark-docs-root")
def test_renew_finds_remarks_under_any_docs_root(
    project: Path, docs: Callable[..., Result], remark: Callable[..., Path]
) -> None:
    (project / ".devkit/config.toml").write_text(NAMESPACE_CONFIG, encoding="utf-8")
    remark(f"docs/packages/pkg/remarks/beta/{R1}.md")
    remark(f"docs/remarks/gamma/{R2}.md")
    result = docs("renew", R1, R2)
    assert result.exit_code == 0, result.output
    assert f"path=docs/packages/pkg/remarks/beta/{R1}.md" in result.stdout
    assert f"path=docs/remarks/gamma/{R2}.md" in result.stdout


@pytest.mark.contract(f"{CONTRACT}#renew", f"{CONTRACT}#write-validation")
def test_renew_refuses_and_writes_nothing(
    project: Path,
    docs: Callable[..., Result],
    remark: Callable[..., Path],
    digest: Callable[[str], str],
    snapshot: Callable[[], dict[str, tuple[bytes, int]]],
) -> None:
    remark(f"docs/remarks/alpha/{R1}.md")
    missing_anchor = "20261203T000000Z-0000000c-anchor"
    remark(f"docs/remarks/alpha/{missing_anchor}.md", anchors=(("src/gone.py", digest("x")),))
    env_anchor = "20261203T000000Z-0000000e-env"
    (project / ".env").write_text("SECRET=1\n", encoding="utf-8")
    remark(f"docs/remarks/alpha/{env_anchor}.md", anchors=((".env", digest("SECRET=1\n")),))
    unresolved = "20261204T000000Z-0000000d-target"
    remark(f"docs/remarks/alpha/{unresolved}.md", targets=("CAP-X-missing",))
    broken = "20261205T000000Z-0000000f-broken"
    remark(f"docs/remarks/alpha/{broken}.md", "---\nkind: caveat\n---\nB.\n")
    nowhere = "20261206T000000Z-00000010-nowhere"
    before = snapshot()
    result = docs("renew", R1, missing_anchor, env_anchor, unresolved, broken, nowhere, "--format", "json")
    assert result.exit_code == 2, result.output
    error = json.loads(result.stdout)
    error = error.get("error", error)
    assert error["code"] == "REMARK_INPUT_INVALID"
    assert error["advisory"]["target_files"] == [missing_anchor, env_anchor, unresolved, broken, nowhere]
    for named in ("src/gone.py", ".env", "CAP-X-missing", "no remark file"):
        assert named in error["message"]
    assert snapshot() == before


@pytest.mark.contract(f"{CONTRACT}#renew")
def test_renew_refuses_an_id_several_files_hold(
    project: Path,
    docs: Callable[..., Result],
    remark: Callable[..., Path],
    snapshot: Callable[[], dict[str, tuple[bytes, int]]],
) -> None:
    (project / ".devkit/config.toml").write_text(NAMESPACE_CONFIG, encoding="utf-8")
    remark(f"docs/remarks/alpha/{R1}.md")
    remark(f"docs/packages/pkg/remarks/alpha/{R1}.md")
    before = snapshot()
    result = docs("renew", R1)
    assert result.exit_code == 2 and "REMARK_INPUT_INVALID" in result.output
    assert "held by 2 remark files" in result.output
    assert snapshot() == before
