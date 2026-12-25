"""devkit-development's ``devkit.docs.active_work`` provider over real Git repositories (``SPEC-active-work-cli-overlay``
AC-07 to AC-10). Fixture work IDs (PROP-a, SPEC-c, ...) are test data."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from devkit_docs.features.documents import DocumentIndex
from spec_support.scope import git, write

from devkit_spec.features.scope.models.deadline import Deadline
from devkit_spec.features.scope.services import active_work as module

X = "docs/behavior/capabilities/a/CAP-A-x.md"
Y = "docs/behavior/capabilities/a/CAP-A-y.md"


def _doc(identifier: str) -> str:
    return f"---\nid: {identifier}\ntitle: T\nsummary: S.\nstatus: active\n---\n# [{identifier}] T\n"


def _proposal(slug: str, status: str, owns: tuple[str, ...] = ()) -> str:
    boundaries = "boundaries:\n  owns:\n" + "".join(f"    - {entry}\n" for entry in owns) if owns else ""
    return f"---\nid: PROP-{slug}\ntitle: P\nstatus: {status}\n{boundaries}---\n# [PROP-{slug}] P\n"


def _targets(*files: str, waived: tuple[str, ...] = ()) -> str:
    lines = "".join(f"  - file: {file}\n" for file in files)
    lines += "".join(f"  - file: {file}\n    resolution: waived\n" for file in waived)
    return f"---\nid: T-x\ntargets:\n{lines}---\n"


def _spec(slug: str, status: str = "planned", day: str = "20261207") -> tuple[str, str]:
    return f"specs/2026-12/{day}-{slug}/spec.md", f"---\nid: SPEC-{slug}\ntitle: S\nstatus: {status}\n---\n# S\n"


def _commit(root: Path, message: str) -> None:
    git(root, "add", "-A")
    git(root, "commit", "-qm", message)


def _branch(root: Path, name: str, files: dict[str, str], base: str = "main") -> None:
    git(root, "checkout", "-qb", name, base)
    for path, text in files.items():
        write(root, path, text)
    _commit(root, name)
    git(root, "checkout", "-q", base)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    write(root, ".devkit/config.toml", "")
    write(root, X, _doc("CAP-A-x"))
    write(root, Y, _doc("CAP-A-y"))
    write(root, "docs/decisions/ADR-w.md", "---\nid: ADR-w\ntitle: W\nstatus: accepted\n---\n# W\n")
    write(root, "src/code.py", "")
    write(
        root,
        "docs/work/proposals/PROP-a/proposal.md",
        _proposal("a", "accepted", (Y, "docs/behavior/capabilities/", "src/code.py")),
    )
    write(root, "docs/work/proposals/PROP-a/target-docs.md", _targets(X, waived=("docs/decisions/ADR-w.md",)))
    write(root, "docs/work/proposals/PROP-d/proposal.md", _proposal("d", "draft"))
    _commit(root, "base")
    _branch(
        root,
        "plan-d",
        {
            "docs/work/proposals/PROP-d/proposal.md": _proposal("d", "reviewing"),
            "docs/work/proposals/PROP-d/target-docs.md": _targets(Y),
        },
    )
    spec_c, text_c = _spec("c")
    _branch(root, "dev-c", {spec_c: text_c, spec_c.replace("spec.md", "reconcile.md"): _targets(X)})
    spec_g, text_g = _spec("g")
    _branch(root, "dev-g", {spec_g: text_g, spec_g.replace("spec.md", "target-docs.md"): _targets(Y)})
    _branch(
        root,
        "plan-r",
        {
            "docs/work/proposals/PROP-r/proposal.md": _proposal("r", "reviewing"),
            "docs/work/proposals/PROP-r/target-docs.md": _targets(X),
        },
    )
    git(root, "update-ref", "refs/remotes/origin/plan-r", "plan-r")
    git(root, "branch", "-qD", "plan-r")
    return root


def _run(root: Path) -> dict[str, list[dict[str, object]]]:
    return module.active_work(root, DocumentIndex.load(root).documents)


def test_pinned_grouped_proposal_uses_its_own_capability_area(repo: Path) -> None:
    git(repo, "checkout", "-qb", "plan-grouped")
    path = "docs/work/proposals/PROP-grouped/proposal.md"
    write(repo, path, _proposal("grouped", "reviewing", ("a/CAP-A-x.md",)))
    _commit(repo, "group by purpose")
    git(repo, "checkout", "-q", "main")
    result = _run(repo)
    assert result["skipped"] == []
    assert ("PROP-grouped", "reviewing", "plan-grouped", (("docs/behavior/capabilities/a/CAP-A-x.md", "owns"),)) in (
        _summary(result)
    )


def _summary(result: dict[str, list[dict[str, object]]]) -> list[tuple[object, ...]]:
    return [
        (item["id"], item["status"], item["ref"], tuple((p["path"], p["via"]) for p in item["paths"]))  # type: ignore[index, union-attr]
        for item in result["items"]
    ]


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#active-work-sources",
    "CAP-DLV-proposal-planning#active-proposals",
    "CAP-DLV-spec-bundles#active-spec-units",
)
def test_sources_are_the_checkout_and_local_activity_branches(repo: Path) -> None:
    result = _run(repo)
    assert _summary(result) == [
        ("PROP-a", "accepted", None, ((X, "targets"), (Y, "owns"))),
        ("PROP-d", "reviewing", "plan-d", ((Y, "targets"),)),
        ("SPEC-c", "planned", "dev-c", ((X, "reconcile"),)),
        ("SPEC-g", "planned", "dev-g", ((Y, "targets"),)),
    ]
    assert result["skipped"] == []


@pytest.mark.contract("CAP-DLV-proposal-planning#active-proposals")
def test_owns_entries_resolve_like_proposal_boundaries(repo: Path) -> None:
    """Owns entries resolve as ``RULE-proposal-boundaries`` does: repository root, the namespace docs root, ``docs/``,
    then a capability area; the first existing candidate maps when it is a file under ``docs/``."""
    w, z = "docs/behavior/capabilities/a/CAP-A-w.md", "docs/packages/pkg/behavior/capabilities/b/CAP-B-z.md"
    write(repo, ".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n')
    write(repo, "packages/pkg/README.md", "")
    write(repo, w, _doc("CAP-A-w"))
    write(repo, z, _doc("CAP-B-z"))
    write(repo, "docs/behavior/capabilities/b/CAP-B-z.md", _doc("CAP-B-zz"))
    owns = (
        "behavior/capabilities/a/CAP-A-y.md",  # docs-root-relative
        "a/CAP-A-w.md",  # capability area
        "docs/behavior/capabilities/a/CAP-A-y.md",  # the same file, repository-relative
        "a/CAP-A-x.md",  # also a target: stays via=targets
        "behavior/capabilities/a",  # a directory without a trailing slash
        "behavior/capabilities/a/",
        "src/code.py",  # outside docs/
        "behavior/capabilities/a/CAP-A-missing.md",
        "docs/behavior/capabilities/a/CAP-A-missing.md",  # no existing path, even with the docs/ prefix
    )
    write(repo, "docs/work/proposals/PROP-o/proposal.md", _proposal("o", "accepted", owns))
    write(repo, "docs/work/proposals/PROP-o/target-docs.md", _targets(X))
    _commit(repo, "owns")
    namespaced = _proposal(
        "n", "reviewing", ("behavior/capabilities/b/CAP-B-z.md", "behavior/capabilities/a/CAP-A-new.md")
    )
    _branch(
        repo,
        "plan-n",
        {
            "docs/work/proposals/PROP-n/proposal.md": namespaced.replace("status:", "namespace: pkg\nstatus:"),
            "docs/behavior/capabilities/a/CAP-A-new.md": _doc("CAP-A-new"),  # exists only at the branch tip
        },
    )
    items = {row[0]: row[3] for row in _summary(_run(repo))}
    assert items["PROP-o"] == ((X, "targets"), (Y, "owns"), (w, "owns"))
    assert items["PROP-n"] == ((z, "owns"), ("docs/behavior/capabilities/a/CAP-A-new.md", "owns"))


@pytest.mark.contract("CAP-DLV-proposal-planning#one-item-per-work")
def test_each_work_is_read_once_from_its_slug_s_first_source(repo: Path) -> None:
    _branch(repo, "plan-e", {"docs/work/proposals/PROP-e/proposal.md": _proposal("e", "accepted")})
    spec_e, text_e = _spec("e")
    _branch(repo, "dev-e", {spec_e: text_e})
    spec_f, text_f = _spec("f", "completed", "20261201")
    write(repo, spec_f, text_f)
    _commit(repo, "completed f")
    _branch(repo, "plan-f", {"docs/work/proposals/PROP-f/proposal.md": _proposal("f", "accepted")})
    git(repo, "checkout", "-q", "dev-c")
    write(repo, "specs/2026-12/20261207-c/reconcile.md", _targets(Y))  # uncommitted, in the checkout itself
    ids = {(item["id"], item["ref"]): item for item in _run(repo)["items"]}
    assert ("SPEC-e", "dev-e") in ids and not any(work == "PROP-e" for work, _ in ids)
    assert not any(work == "PROP-f" for work, _ in ids)
    assert [ref for work, ref in ids if work == "SPEC-c"] == [None]
    assert ids[("SPEC-c", None)]["paths"] == [{"path": Y, "via": "reconcile"}]


@pytest.mark.contract("CAP-DLV-proposal-planning#active-work-sources")
def test_a_reused_checkout_slug_reports_its_active_unit_or_is_skipped(repo: Path) -> None:
    old, text_old = _spec("k", "completed", "20261001")
    new, text_new = _spec("k", "in-progress", "20261207")
    write(repo, old, text_old.replace("SPEC-k", "SPEC-k-old"))
    write(repo, new, text_new)
    write(repo, new.replace("spec.md", "reconcile.md"), _targets(X))
    ids = {item["id"]: item for item in _run(repo)["items"]}
    assert ids["SPEC-k"]["paths"] == [{"path": X, "via": "reconcile"}]
    write(repo, old, text_old.replace("completed", "planned"))
    result = _run(repo)
    assert "SPEC-k" not in {item["id"] for item in result["items"]}
    [(source, reason)] = [(entry["source"], entry["reason"]) for entry in result["skipped"]]
    assert source == "checkout" and str(reason).startswith("ambiguous: the slug k names 2 active spec units")


@pytest.mark.parametrize("state", ["active", "paused", "returned", "completed"])
def test_adaptive_anchors_stay_out_of_formal_sources(repo: Path, state: str) -> None:
    path, text = _spec("light", state)
    adaptive = text.replace("title: S", "title: S\napproach: adaptive-dev")
    _branch(repo, "dev-light", {path: adaptive})
    write(repo, path, text)
    # The branch's explicit ownership also suppresses stale formal declarations in the checkout.
    write(repo, path.replace("spec.md", "reconcile.md"), _targets(Y))
    assert "SPEC-light" not in {item["id"] for item in _run(repo)["items"]}
    path, text = _spec("other", state)
    write(repo, path, text.replace("title: S", "title: S\napproach: adaptive-dev"))
    result = _run(repo)
    assert "SPEC-other" not in {item["id"] for item in result["items"]}
    assert not result["skipped"]


class _Spent(Deadline):
    """A budget that runs out once ``spent`` is set."""

    spent = False

    def __init__(self, seconds: float) -> None:
        super().__init__(60)

    def expired(self) -> bool:
        return _Spent.spent


@pytest.mark.contract("CAP-DLV-proposal-planning#bounded-discovery")
def test_discovery_is_bounded_and_reports_skipped_branches(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    spec_h1, text_h = _spec("h", day="20261201")
    spec_h2, _ = _spec("h", day="20261202")
    _branch(repo, "dev-h", {spec_h1: text_h, spec_h2: text_h})
    _branch(repo, "dev-z", {"src/z.py": ""})
    skipped = {entry["source"]: entry["reason"] for entry in _run(repo)["skipped"]}
    assert list(skipped) == ["dev-h"] and str(skipped["dev-h"]).startswith("ambiguous:")
    read = module._branch

    def first_only(*args: object) -> object:
        source = read(*args)  # type: ignore[arg-type]
        _Spent.spent = True
        return source

    monkeypatch.setattr(module, "Deadline", _Spent)
    monkeypatch.setattr(module, "_branch", first_only)
    monkeypatch.setattr(_Spent, "spent", False)
    result = _run(repo)
    sources = [entry["source"] for entry in result["skipped"]]
    assert sources == ["dev-g", "dev-h", "dev-z", "plan-d"]  # dev-c read first; the rest after the budget
    assert all("budget" in str(entry["reason"]) for entry in result["skipped"])
    assert {item["id"] for item in result["items"]} == {"PROP-a", "SPEC-c"}
    monkeypatch.setattr(module, "Deadline", Deadline)
    monkeypatch.setattr(module, "_branch", read)
    outside = tmp_path / "plain"
    write(outside, ".devkit/config.toml", "")
    write(outside, X, _doc("CAP-A-x"))
    write(outside, "docs/work/proposals/PROP-a/proposal.md", _proposal("a", "accepted"))
    write(outside, "docs/work/proposals/PROP-a/target-docs.md", _targets(X))
    alone = _run(outside)
    assert _summary(alone) == [("PROP-a", "accepted", None, ((X, "targets"),))] and alone["skipped"] == []


@pytest.mark.contract("CAP-DOCS-document-lookup#active-work-is-read-only")
def test_lookups_through_the_entry_point_are_read_only(repo: Path) -> None:
    before = (
        git(repo, "for-each-ref"),
        git(repo, "status", "--porcelain"),
        sorted(p for p in repo.rglob("*") if ".git" not in p.parts),
    )
    runner = CliRunner()
    show = runner.invoke(cli, ["docs", "show", "CAP-A-x", "-w", str(repo), "--format", "json"])
    assert show.exit_code == 0, show.output
    assert [work["id"] for work in json.loads(show.stdout)["active_work"]["CAP-A-x"]] == ["PROP-a", "SPEC-c"]
    listed = runner.invoke(cli, ["docs", "list", "--active-work", "-w", str(repo)])
    assert listed.exit_code == 0 and "active_work=PROP-a,SPEC-c" in listed.stdout
    after = (
        git(repo, "for-each-ref"),
        git(repo, "status", "--porcelain"),
        sorted(p for p in repo.rglob("*") if ".git" not in p.parts),
    )
    assert after == before
