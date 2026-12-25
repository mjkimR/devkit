"""devkit-development's ``devkit.docs.blockers`` provider over real Git repositories (``SPEC-area-blockers-overlay`` AC-04).
Fixture work and document IDs (PROP-q, SPEC-unlanded, FB-y-blocked, ...) are test data."""

from __future__ import annotations

from importlib.metadata import entry_points
from pathlib import Path

import pytest
from devkit_core.core import GitError
from devkit_docs.features.documents import DocumentIndex
from spec_support.scope import git, write

from devkit_spec.features.scope.repositories.source import TreeReader
from devkit_spec.features.scope.services import blockers as module

X = "docs/behavior/capabilities/a/CAP-A-x.md"
Y = "docs/behavior/capabilities/a/CAP-A-y.md"
UNIT = "docs/work/proposals/PROP-q"
HEAD = "6bbf88f55d836b675600389f2784041d35232535"


def _doc(identifier: str) -> str:
    return f"---\nid: {identifier}\ntitle: T\nsummary: S.\nstatus: active\n---\n# [{identifier}] T\n"


def _feedback(identifier: str, severity: str, target: str, status: str = "open") -> str:
    return (
        f"---\nid: {identifier}\ntitle: Blocked on {identifier}\nscope: repo\nkind: friction\ncategory: bug\n"
        f"target: {target}\norigin: agent\nseverity: {severity}\nrecurring: false\nstatus: {status}\n"
        f"created_at: 2026-12-09\n---\n# [{identifier}] Blocked on {identifier}\n"
    )


def _proposal(slug: str, status: str, depends_on: tuple[str, ...] = ()) -> str:
    deps = "depends_on:\n" + "".join(f"  - {entry}\n" for entry in depends_on) if depends_on else ""
    return f"---\nid: PROP-{slug}\ntitle: P\nstatus: {status}\n{deps}---\n# [PROP-{slug}] P\n"


def _targets(*files: str) -> str:
    return "---\nid: T-x\ntargets:\n" + "".join(f"  - file: {file}\n" for file in files) + "---\n"


def _worker(body: str, status: str) -> str:
    return (
        f"kind: worker\nstage: plan\nworkflow: sdd-proposal\nsegment: 0\ncreated_at: '2026-12-09T00:00:00Z'\n"
        f"status: {status}\nsummary: Worker report.\nfindings: []\nchecks: {{}}\n"
        f"diff_scope:\n  base: {HEAD}\n  head: {HEAD}\n{body}activity_effort: medium\n"
    )


QUESTION = _worker(
    "questions:\n- id: q1\n  title: Which source to read\n  prompt: Which one?\n  context: Two candidates.\n"
    "  options:\n  - id: a\n    description: The first.\n    recommended: true\n"
    "  - id: b\n    description: The second.\n    recommended: false\n  allow_note: true\n",
    "needs_input",
)
PROBLEM = _worker(
    "problem:\n  cause: The suite fails on the fixture.\n  attempts:\n  - 'just test: 1 failed'\n"
    "  recovery: Fix the fixture.\n",
    "failed",
)


def _commit(root: Path, message: str) -> None:
    git(root, "add", "-A")
    git(root, "commit", "-qm", message)


def _branch(root: Path, name: str, files: dict[str, str], *, new: bool = True) -> None:
    git(root, "checkout", "-q", *(("-b", name, "main") if new else (name,)))
    for path, text in files.items():
        write(root, path, text)
    _commit(root, name)
    git(root, "checkout", "-q", "main")


def _q_files(**envelopes: str) -> dict[str, str]:
    return {
        f"{UNIT}/proposal.md": _proposal("q", "reviewing", ("SPEC-unlanded",)),
        f"{UNIT}/target-docs.md": _targets(X),
        **{f"{UNIT}/envelopes/{name}.yaml": text for name, text in envelopes.items()},
    }


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    write(root, ".devkit/config.toml", "")
    write(root, X, _doc("CAP-A-x"))
    write(root, Y, _doc("CAP-A-y"))
    write(root, "docs/feedback/y-blocked.md", _feedback("FB-y-blocked", "blocked", "CAP-A-y#rule"))
    write(root, "docs/feedback/y-workaround.md", _feedback("FB-y-workaround", "workaround", "CAP-A-y"))
    _commit(root, "base")
    _branch(root, "plan-q", _q_files(**{"worker-01": QUESTION, "worker-02": PROBLEM}))
    return root


def _run(root: Path) -> dict[str, list[dict[str, object]]]:
    return module.blockers(root, DocumentIndex.load(root).documents)


def _state(root: Path) -> tuple[str, str, list[Path]]:
    return (
        git(root, "for-each-ref", "--format=%(refname) %(objectname)"),
        git(root, "status", "--porcelain", "--untracked-files=all"),
        sorted(p for p in root.rglob("*") if ".git" not in p.parts),
    )


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#blocker-sources",
    "CAP-DLV-proposal-planning#pending-questions-as-blockers",
    "CAP-DLV-proposal-planning#held-units-as-blockers",
    "CAP-DLV-proposal-planning#unfinished-dependencies",
    "CAP-DLV-proposal-planning#blocking-feedback",
    "CAP-DOCS-document-lookup#blockers-are-read-only",
)
def test_the_provider_reports_branch_envelopes_dependencies_and_blocking_feedback(repo: Path) -> None:
    before = _state(repo)
    result = _run(repo)
    assert result == {
        "items": [
            {
                "id": "FB-y-blocked",
                "kind": "feedback",
                "summary": "Blocked on FB-y-blocked",
                "source": "docs/feedback/y-blocked.md",
                "paths": [Y],
            },
            {
                "id": "PROP-q:depends_on:SPEC-unlanded",
                "kind": "dependency",
                "summary": "depends on SPEC-unlanded (not indexed)",
                "source": f"plan-q:{UNIT}/proposal.md",
                "paths": [X],
            },
            {
                "id": "PROP-q:worker-01.yaml#q1",
                "kind": "question",
                "summary": "Which source to read",
                "source": f"plan-q:{UNIT}/envelopes/worker-01.yaml",
                "paths": [X],
            },
            {
                "id": "PROP-q:worker-02.yaml",
                "kind": "problem",
                "summary": "The suite fails on the fixture.",
                "source": f"plan-q:{UNIT}/envelopes/worker-02.yaml",
                "paths": [X],
            },
        ],
        "skipped": [],
    }
    assert _state(repo) == before


@pytest.mark.contract("CAP-DLV-proposal-planning#held-units-as-blockers")
def test_a_malformed_worker_envelope_is_a_problem(repo: Path) -> None:
    _branch(repo, "plan-q", {f"{UNIT}/envelopes/worker-03.yaml": "kind: worker\nstatus: [\n"}, new=False)
    items = {item["id"]: item for item in _run(repo)["items"]}
    malformed = items["PROP-q:worker-03.yaml"]
    assert malformed["kind"] == "problem"
    assert str(malformed["summary"]).startswith("malformed worker envelope: ")
    assert malformed["source"] == f"plan-q:{UNIT}/envelopes/worker-03.yaml" and malformed["paths"] == [X]


@pytest.mark.contract("CAP-DLV-proposal-planning#held-units-as-blockers")
def test_unreadable_unit_envelopes_are_a_skipped_source(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    read = TreeReader.read

    def failing(self: TreeReader, path: str) -> str:
        if "/envelopes/" in path:
            raise GitError("git show failed", returncode=128)
        return read(self, path)

    monkeypatch.setattr(TreeReader, "read", failing)
    result = _run(repo)
    assert [item["id"] for item in result["items"]] == ["FB-y-blocked", "PROP-q:depends_on:SPEC-unlanded"]
    assert result["skipped"] == [{"source": f"plan-q:{UNIT}", "reason": "unreadable: git show failed"}]


@pytest.mark.contract("CAP-DLV-proposal-planning#unfinished-dependencies")
def test_a_completed_spec_of_the_checkout_resolves_a_dependency(repo: Path) -> None:
    write(repo, "specs/2026-12/20261201-unlanded/spec.md", "---\nid: SPEC-unlanded\ntitle: S\nstatus: completed\n---\n")
    ids = [item["id"] for item in _run(repo)["items"]]
    assert "PROP-q:depends_on:SPEC-unlanded" not in ids
    write(repo, "specs/2026-12/20261201-unlanded/spec.md", "---\nid: SPEC-unlanded\ntitle: S\nstatus: planned\n---\n")
    items = {item["id"]: item for item in _run(repo)["items"]}
    assert items["PROP-q:depends_on:SPEC-unlanded"]["summary"] == "depends on SPEC-unlanded (planned)"


@pytest.mark.contract("CAP-DLV-proposal-planning#blocker-sources")
def test_checkout_held_unit_envelopes_are_read_from_the_working_tree(repo: Path) -> None:
    git(repo, "checkout", "-q", "plan-q")
    write(repo, f"{UNIT}/envelopes/worker-02.yaml", PROBLEM.replace("fails on the fixture", "fails in the tree"))
    write(repo, f"{UNIT}/envelopes/answer-01.yaml.tmp", "not an envelope")
    result = _run(repo)
    items = {item["id"]: item for item in result["items"]}
    assert set(items) == {
        "FB-y-blocked",
        "PROP-q:depends_on:SPEC-unlanded",
        "PROP-q:worker-01.yaml#q1",
        "PROP-q:worker-02.yaml",
    }
    assert items["PROP-q:worker-02.yaml"]["summary"] == "The suite fails in the tree."
    assert items["PROP-q:worker-02.yaml"]["source"] == f"{UNIT}/envelopes/worker-02.yaml"
    assert items["PROP-q:depends_on:SPEC-unlanded"]["source"] == f"{UNIT}/proposal.md"
    assert result["skipped"] == []


def test_only_unambiguous_verified_completion_releases_a_branch_dependency(repo: Path) -> None:
    unit = "specs/2026-12/20261201-unlanded"
    text = "---\nid: SPEC-unlanded\ntitle: Done\napproach: adaptive-dev\nstatus: completed\n---\n"

    def dependencies() -> list[dict[str, object]]:
        return [item for item in _run(repo)["items"] if item["kind"] == "dependency"]

    write(repo, f"{unit}/spec.md", text)
    assert dependencies() == []
    evidence = write(repo, f"{unit}/pickup.yaml", "proposal: PROP-unlanded\n")
    assert dependencies() == [
        {
            "id": "PROP-q:depends_on:SPEC-unlanded",
            "kind": "dependency",
            "summary": "depends on SPEC-unlanded (completion unverified)",
            "source": f"plan-q:{UNIT}/proposal.md",
            "paths": [X],
        }
    ]
    evidence.unlink()
    for state in ("paused", "returned"):
        write(repo, f"{unit}/spec.md", text.replace("completed", state))
        assert len(dependencies()) == 1
    write(repo, f"{unit}/spec.md", text)
    write(repo, "specs/2026-12/20261202-unlanded/spec.md", text.replace("approach: adaptive-dev\n", ""))
    assert dependencies()[0]["summary"] == "depends on SPEC-unlanded (ambiguous)"


def test_nonformal_specs_never_supply_pending_sdd_records(repo: Path) -> None:
    anchor = "---\nid: SPEC-new\ntitle: Test\napproach: adaptive-dev\nstatus: active\ndepends_on: [SPEC-absent]\n---\n"
    unit = "specs/2026-12/20261210-new"
    _branch(repo, "dev-new", {f"{unit}/spec.md": anchor})
    assert not any(str(item["id"]).startswith("SPEC-new:") for item in _run(repo)["items"])
    _branch(repo, "dev-new", {f"{unit}/envelopes/worker-01.yaml": QUESTION}, new=False)
    result = _run(repo)
    assert not any(str(item["id"]).startswith("SPEC-new:") for item in result["items"])
    assert result["skipped"] == [
        {"source": "dev-new", "reason": f"{unit}/spec.md: conflicting formal artifact envelopes/worker-01.yaml"}
    ]


def test_drafts_report_no_unit_blocker(repo: Path) -> None:
    _branch(repo, "plan-q", {f"{UNIT}/proposal.md": _proposal("q", "draft", ("SPEC-unlanded",))}, new=False)
    assert [item["id"] for item in _run(repo)["items"]] == ["FB-y-blocked"]


def test_the_entry_point_loads_the_provider() -> None:
    [entry] = [entry for entry in entry_points(group="devkit.docs.blockers") if entry.name == "spec"]
    assert entry.load() is module.blockers


@pytest.mark.contract("CAP-DLV-proposal-planning#blocking-feedback")
def test_untitled_blocking_feedback_falls_back_to_its_id(repo: Path) -> None:
    text = _feedback("FB-y-untitled", "critical", "CAP-A-y")
    write(
        repo,
        "docs/feedback/y-untitled.md",
        "\n".join(line for line in text.split("\n") if not line.startswith("title:")),
    )
    items = {item["id"]: item for item in _run(repo)["items"]}
    assert items["FB-y-untitled"]["summary"] == "FB-y-untitled"
    assert "PROP-q:worker-01.yaml#q1" in items
