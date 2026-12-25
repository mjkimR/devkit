"""Actual derivation and explicit CLI selection use the delivered core kind policy."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from devkit_docs.features.documents import DocumentIndex

from devkit_spec.features.entrypoints import derive, load_bundle


@pytest.mark.parametrize("docs_root", ["docs", "docs/packages/api"])
@pytest.mark.contract(
    "CAP-TRACE-code-entrypoints#entrypoint-bearing-paths",
    "CAP-TRACE-code-entrypoints#reconcile-document-side",
)
def test_design_alias_selection_apply_body_and_ineligible_targets(tmp_path: Path, docs_root: str) -> None:
    def write(path: str, text: str) -> Path:
        result = tmp_path / path
        result.parent.mkdir(parents=True, exist_ok=True)
        result.write_text(text)
        return result

    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="api"\npath="packages/api"\n')
    body = "# [DESIGN-mechanism] Mechanism\n\nRetained body with two spaces.  \n"
    path = write(
        f"{docs_root}/system/designs/core/DESIGN-mechanism/design.md",
        '---\nid: DESIGN-mechanism\ntitle: Mechanism\nsummary: "Local mechanism."\nstatus: active\narea: core\n'
        "aliases: [DESIGN-former]\n---\n" + body,
    )
    write("src/mechanism/model.py", "MODE = 1\n")
    write("src/unrelated.py", "UNRELATED = True\n")
    metadata = write(
        f"{docs_root}/system/designs/core/DESIGN-wording/design.md",
        '---\nid: DESIGN-wording\ntitle: Wording\nsummary: "Existing wording only."\nstatus: active\narea: core\n---\n'
        "# [DESIGN-wording] Wording\nRetained metadata-only body.\n",
    )
    metadata_before = metadata.read_bytes()
    targets = [path.relative_to(tmp_path).as_posix(), metadata.relative_to(tmp_path).as_posix()]
    for document, name in [
        ("system/domain/core/DOMAIN-concept.md", "DOMAIN-concept"),
        ("reference/operations/OPS-diagnosis.md", "OPS-diagnosis"),
    ]:
        targets.append(write(f"{docs_root}/{document}", f"---\nid: {name}\n---\n").relative_to(tmp_path).as_posix())
    ineligible = {
        "system/designs/README.md": "# Designs\n",
        "system/designs/core/DESIGN-mechanism/README.md": "# Mechanism bundle\n",
        "system/designs/core/DESIGN-mechanism/example.md": "# Example\nDESIGN-mechanism\n",
        "system/designs/core/DESIGN-mechanism/examples/nested.md": "# Nested example\nDESIGN-mechanism\n",
        "system/designs/core/DESIGN-mechanism/data.csv": "a,b\n",
        "system/domain/core/DOMAIN-concept/artifacts/example.md": "# Example\nDOMAIN-concept\n",
    }
    for relative, text in ineligible.items():
        targets.append(write(f"{docs_root}/{relative}", text).relative_to(tmp_path).as_posix())
    bundle = "specs/2026-11/20261116-formal"
    write(f"{bundle}/spec.md", "---\nid: SPEC-formal\nstatus: in-progress\n---\n")
    write(f"{bundle}/tasks.md", "- [x] **Task 1**: mechanism\n  - **_Boundary**: `src/`\n  - _Requirements: AC-01_\n")
    write(
        f"{bundle}/reconcile.md",
        "---\nreconcile_id: REC-formal\nstatus: pending\ntargets:\n"
        + "".join(f"  - file: {target}\n    resolution: modified\n" for target in targets)
        + "---\n",
    )
    documents = {d.path: d for d in DocumentIndex.load(tmp_path).documents}
    pairs, skipped = derive(tmp_path, load_bundle(tmp_path, bundle), documents)
    assert {(p.doc, p.code) for p in pairs} == {("DESIGN-mechanism", "src"), ("DESIGN-wording", "src")}
    assert {s.value for s in skipped if str(s.reason) == "not-entrypoint-bearing"} == set(targets[2:])
    args = [
        "spec",
        "entrypoints",
        "derive",
        "--spec",
        bundle,
        "--apply",
        "--target",
        "DESIGN-former",
        "--code",
        "src/mechanism/model.py",
        "--format",
        "json",
        "-w",
        str(tmp_path),
    ]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["summary"]["applied"] == 1
    assert path.read_text().split("---\n", 2)[2] == body
    assert "  - src/mechanism/model.py\n" in path.read_text()
    before = path.read_bytes()
    rerun = CliRunner().invoke(cli, args)
    assert rerun.exit_code == 0 and json.loads(rerun.stdout)["summary"]["applied"] == 0
    assert path.read_bytes() == before
    bad_args = args.copy()
    bad_args[bad_args.index("src/mechanism/model.py")] = "elsewhere/missing.py"
    bad = CliRunner().invoke(cli, bad_args)
    assert bad.exit_code == 2 and json.loads(bad.stdout)["error"]["code"] == "SPEC_ENTRYPOINTS_CODE_UNMATCHED"
    assert path.read_bytes() == before

    assert metadata.read_bytes() == metadata_before and "entrypoints" not in metadata.read_text()
    directory_args = args.copy()
    directory_args[directory_args.index("src/mechanism/model.py")] = "src/mechanism/"
    chosen = CliRunner().invoke(cli, directory_args)
    assert chosen.exit_code == 0 and json.loads(chosen.stdout)["summary"]["applied"] == 1
    assert "  - src/mechanism/\n" in path.read_text() and "src/unrelated.py" not in path.read_text()
    assert path.read_text().split("---\n", 2)[2] == body and metadata.read_bytes() == metadata_before
    after_directory = path.read_bytes()
    again = CliRunner().invoke(cli, directory_args)
    assert again.exit_code == 0 and json.loads(again.stdout)["summary"]["applied"] == 0
    assert path.read_bytes() == after_directory and metadata.read_bytes() == metadata_before
    unsafe = args.copy()
    unsafe[unsafe.index("src/mechanism/model.py")] = "src/../escape"
    rejected = CliRunner().invoke(cli, unsafe)
    assert rejected.exit_code == 2 and json.loads(rejected.stdout)["error"]["code"] == "DOCS_ENTRYPOINTS_PATH_INVALID"
    assert path.read_bytes() == after_directory and metadata.read_bytes() == metadata_before
