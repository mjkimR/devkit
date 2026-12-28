"""Exercise shared-backlog in local clones. Host choices, authorizations and file moves are simulated.
Git publication, asset deployment, task resolution, checkpoint checks, lookup and readiness are real.
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import asdict
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner
from coresupport.git import git
from devkit_dist.cli import cli
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from devkit_dist.features.project import ResolveTaskApproach
from devkit_dist.features.search import SearchMode
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.services.dependencies import cycle_members
from devkit_docs.features.documents.services.workspace import dependency_ready, neutral_sections, workspace_of
from devkit_docs.features.documents.usecases.search import search_documents

from devkit_adaptive.features.context.models.headings import DEFAULT_PATH, KERNEL_HEADINGS
from devkit_adaptive.features.context.usecases.check import CheckContextUseCase

CONFIG = ".devkit/config.toml"
PROPOSALS = Path("docs/work/proposals")
ROADMAP = Path("docs/work/roadmap/MS-import.md")
SPECS = Path("specs/2026-12")
QUEUE = PROPOSALS / "PROP-cancel"
FIRST = SPECS / "20261222-cancel"
RETURN = PROPOSALS / "PROP-stop"
SECOND = SPECS / "20261223-stop"
INCOMING = Path("docs/work/proposals/PROP-release/proposal.md")
GATE = SPECS / "20261221-storage/spec.md"
FEEDBACK = "feedback/timeout.md"
OBSERVATION = (
    "---\nid: FB-timeout\nstatus: open\ntitle: Timeout\nsummary: Import timeout.\n---\n"
    "# [FB-timeout] Timeout\nSee [trace](../trace.txt).\n"
)
TRACE = "Batch 1 persisted. Batch 2 timed out.\n"
EXCEPTION = {"SPEC-storage": "User authorized testing cancellation before storage ships."}
IMMEDIATE = "Active: api, measure latency, probe, adaptive-dev, /adaptive-dev, assignment p1, rerun timer."
PAUSED = "Paused: api, persist batches, storage, adaptive-dev, /adaptive-dev, assignment s1, verify writes."
EXTENSION = "## Release train\nExercise offline imports.\n"
REQUEST = """---
id: PROP-cancel
title: Cancel import
summary: Allow slow imports to stop.
created_at: 2026-01-01
status: queued
approach: unassigned
namespace: api
aliases: [PROP-abort]
priority: low
depends_on: [SPEC-storage]
---
# [PROP-cancel] Cancel import

## Request
Stop a running import.
## Rationale
Long imports time out.
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text()
    assert text.count(old) == 1
    _write(path, text.replace(old, new))


def _head(root: Path) -> str:
    return git(root, "rev-parse", "--verify", "HEAD^{commit}").strip()


def _clone(remote: Path, name: str) -> Path:
    git(remote.parent, "clone", "-q", str(remote), name)
    root = remote.parent / name
    git(root, "config", "user.name", "Fixture")
    git(root, "config", "user.email", "fixture@example.org")
    git(root, "config", "commit.gpgsign", "false")
    return root


def _commit(root: Path, message: str) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-qm", message)
    return _head(root)


def _push(root: Path) -> None:
    git(root, "push", "origin", "HEAD:refs/heads/main")


def _docs(root: Path, *args: str) -> dict:
    result = CliRunner().invoke(cli, ["docs", *args, "-w", str(root), "--format", "json", "-n", "0"])
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)


def _view(root: Path, *, history: bool = False) -> dict[str, str]:
    flags = ["--history"] if history else []
    result = _docs(root, "list", "proposal", "spec", "--all-namespaces", *flags)
    return {row["id"]: row["status"] for row in result["documents"]}


def _check_edges(root: Path, owner: str, *, ready: bool = False) -> None:
    index = DocumentIndex.load(root)
    assert not index.problems and not cycle_members(index)
    assert index.resolve("PROP-release").frontmatter["depends_on"] == [owner]
    assert dependency_ready(index, owner) is ready
    anchor = index.resolve(owner)
    assert anchor.frontmatter["namespace"] == "api"
    assert [index.resolve(r.target).path for r in anchor.references if r.field == "depends_on"] == [str(GATE)]
    feedback = _docs(root, "list", "feedback", "--status", "open", "--all-namespaces")["documents"]
    assert [row["id"] for row in feedback] == ["FB-timeout"]
    path = root / feedback[0]["path"]
    assert path == (root / anchor.path).parent / FEEDBACK
    assert path.read_text() == OBSERVATION and (path.parent / "../trace.txt").read_text() == TRACE


@pytest.fixture
def upstream(tmp_path: Path) -> Path:
    remote = tmp_path / "upstream.git"
    git(tmp_path, "init", "--bare", "-q", "-b", "main", str(remote))
    root = _clone(remote, "capture")
    _write(
        root / CONFIG,
        '[development]\napproach = "sdd"\n[[tool.docs.namespaces]]\nname = "api"\npath = "src/api"\n'
        '[tool.devkit-adaptive.current_context]\nheadings = ["Release train"]\n',
    )
    source = _commit(root, "Project policy")
    _write(root / GATE, "---\nid: SPEC-storage\ntitle: Persist batches\nstatus: paused\napproach: adaptive-dev\n---\n")
    context = f"# Imports\nSource: {source}\n" + "".join(f"## {heading}\n" for heading in KERNEL_HEADINGS)
    flights = f"## In flight\n{IMMEDIATE} Source {source}\n{PAUSED} Source {source}\n"
    _write(root / DEFAULT_PATH, context.replace("## In flight\n", flights) + EXTENSION)
    _write(
        root / ROADMAP,
        "---\nid: MS-import\ntitle: Import\nstatus: active\ncreated_at: 2026-01-01\n"
        "proposals: [PROP-cancel]\nsummary: Ship interruptible imports.\n---\n# [MS-import] Import\n## Exit condition\nImports stop safely.\n",
    )
    _write(root / QUEUE / "proposal.md", REQUEST)
    _write(root / QUEUE / FEEDBACK, OBSERVATION)
    _write(root / QUEUE / "trace.txt", TRACE)
    _write(
        root / INCOMING,
        "---\nid: PROP-release\ntitle: Release\nsummary: Ship imports.\ncreated_at: 2026-12-01\n"
        "approach: unassigned\nstatus: queued\ndepends_on: [PROP-cancel]\n---\n"
        "# [PROP-release] Release\n## Request\nDeploy.\n## Rationale\nUsers need imports.\n",
    )
    _commit(root, "Defer cancellation while the immediate probe is active")
    _push(root)
    root = _clone(remote, "review")
    assert _view(root) == {"PROP-cancel": "queued", "SPEC-storage": "paused", "PROP-release": "queued"}
    _edit(root / QUEUE / "proposal.md", "priority: low", "priority: high")
    _edit(root / CONFIG, '"sdd"', '"adaptive-dev"')
    _commit(root, "Reprioritize the old request and change the default before pickup")
    _push(root)
    return remote


def _pickup(root: Path, task_id: str, queue: Path = QUEUE, bundle: Path = FIRST) -> dict:
    """Simulated Host accepts the ordering exception and the one incoming edit."""
    source = _head(root)
    index = DocumentIndex.load(root)
    proposal = index.resolve(queue.name)
    assert workspace_of(index, proposal).kind == "neutral"
    assert {row["id"] for row in _docs(root, "refs", proposal.id, "--direction", "in")["items"]} == {
        "MS-import",
        "PROP-release",
    }
    task = ResolveTaskApproach().execute(root, {"mode": "new", "task_id": task_id}).task
    assert task.approach == "adaptive-dev"
    anchor = root / queue / "proposal.md"
    sections = neutral_sections(anchor.read_text())
    spec_id = proposal.id.replace("PROP-", "SPEC-")
    header = {
        "id": spec_id,
        "title": proposal.title,
        "approach": task.approach,
        "status": "active",
        "aliases": [alias.replace("PROP-", "SPEC-") for alias in proposal.aliases],
        "namespace": proposal.frontmatter["namespace"],
        "depends_on": proposal.frontmatter["depends_on"],
    }
    if "returned_from" in proposal.frontmatter:
        header["returned_from"] = proposal.frontmatter["returned_from"]
    record = {
        "proposal": proposal.id,
        "aliases": list(proposal.aliases),
        "source": source,
        "namespace": header["namespace"],
        "task": asdict(task),
        "project": "api",
        "goal": sections["Request"],
        "rationale": sections["Rationale"],
        "links": ["trace.txt"],
        "priority": proposal.frontmatter["priority"],
        "paths": {"proposal.md": "spec.md", FEEDBACK: FEEDBACK, "trace.txt": "trace.txt"},
        "ordering_exception": EXCEPTION,
    }
    destination = root / bundle
    destination.mkdir(parents=True)
    _write(destination / "spec.md", "---\n" + yaml.safe_dump(header) + "---\n")
    _write(destination / "pickup.yaml", yaml.safe_dump(record))
    for relative in ("trace.txt", "feedback"):
        (anchor.parent / relative).rename(destination / relative)
    _edit(root / INCOMING, proposal.id, spec_id)
    _edit(root / ROADMAP, f"proposals: [{proposal.id}]", "proposals: []")
    flight = f"Active: api, {record['goal']} {task_id}, adaptive-dev, {task.origin}, assignment c1, source {source}."
    _edit(root / DEFAULT_PATH, "## In flight\n", f"## In flight\n{flight}\n")
    anchor.unlink()
    _check_edges(root, spec_id)
    _commit(root, f"Claim {proposal.id} for {task_id}")
    return record


def _origin(root: Path, former: str) -> dict:
    records = [yaml.safe_load(path.read_text()) for path in (root / "specs").glob("*/*/pickup.yaml")]
    (match,) = [r for r in records if former in (r["proposal"], *r["aliases"])]
    return match


def test_review_keeps_stale_request_until_explicit_drop(upstream: Path) -> None:
    review = _clone(upstream, "drop")
    source = _head(review)
    assert _view(review)["PROP-cancel"] == "queued"
    assert git(review, "status", "--porcelain").strip() == ""
    _check_edges(review, "PROP-cancel")
    # Simulated decision to drop the request, waive the ordering edge and retain its timeout follow-up.
    _edit(review / INCOMING, "depends_on: [PROP-cancel]\n", "")
    destination = (review / INCOMING).parent
    (review / QUEUE / "feedback").rename(destination / "feedback")
    (review / QUEUE / "trace.txt").rename(destination / "trace.txt")
    _edit(review / ROADMAP, "proposals: [PROP-cancel]", "proposals: []")
    (review / QUEUE / "proposal.md").unlink()
    reason = "Drop PROP-cancel because batch imports replace the long job. Waive the edge and keep FB-timeout."
    _commit(review, reason)
    _push(review)
    fresh = _clone(upstream, "after-drop")
    assert "PROP-cancel" not in _view(fresh)
    assert git(fresh, "log", "-1", "--fixed-strings", "--grep=PROP-cancel", "--format=%s").strip() == reason
    assert "Long imports time out." in git(fresh, "show", f"{source}:{QUEUE}/proposal.md")
    assert "depends_on" not in DocumentIndex.load(fresh).resolve("PROP-release").frontmatter
    feedback = _docs(fresh, "list", "feedback", "--status", "open", "--all-namespaces")["documents"]
    assert [row["id"] for row in feedback] == ["FB-timeout"]
    assert _linked(fresh / feedback[0]["path"])[0].read_text() == TRACE
    assert DocumentIndex.load(fresh).resolve("MS-import").status == "active"


def test_competing_clones_and_lost_acknowledgment(upstream: Path) -> None:
    alice, bob = _clone(upstream, "alice"), _clone(upstream, "bob")
    winner, rival = _pickup(alice, "alice"), _pickup(bob, "bob")
    assert winner["source"] == rival["source"] == _head(upstream)
    _check_edges(_clone(upstream, "interrupted"), "PROP-cancel")
    _push(alice)  # Simulated lost acknowledgment. Recovery uses only the published checkout.
    with pytest.raises(subprocess.CalledProcessError) as rejected:
        _push(bob)
    assert rejected.value.returncode == 1
    published = _clone(upstream, "retry")
    assert _head(published) == _head(alice)
    assert git(published, "rev-parse", "HEAD^").strip() == winner["source"]
    assert _origin(published, "PROP-abort") == _origin(published, "PROP-cancel") == winner
    assert winner["task"] != rival["task"]
    index = DocumentIndex.load(published)
    assert index.resolve("SPEC-abort").id == "SPEC-cancel"
    assert not index.declares("PROP-cancel") and not index.declares("PROP-abort")
    assert not dependency_ready(index, "SPEC-storage")
    assert winner["ordering_exception"] == EXCEPTION
    for path, mapped in winner["paths"].items():
        original = git(published, "show", f"{winner['source']}:{QUEUE / path}")
        if path == "proposal.md":
            assert neutral_sections(original) == {"Request": winner["goal"], "Rationale": winner["rationale"]}
        else:
            assert (published / FIRST / mapped).read_text() == original
    _check_edges(published, "SPEC-cancel")
    assert git(published, "status", "--porcelain") == "" and _head(upstream) == _head(published)


@pytest.mark.parametrize("collision", [False, True], ids=["new-incoming-edge", "occupied-destination"])
def test_stale_pickup_keeps_source_when_revalidation_fails(upstream: Path, collision: bool) -> None:
    old, editor = _clone(upstream, "old"), _clone(upstream, "editor")
    _pickup(old, "stale")
    if collision:
        _write(editor / FIRST / "notes.md", "Another owner's notes.\n")
    else:
        _edit(editor / GATE, "status: paused", "status: paused\ndepends_on: [PROP-cancel]")
    tip = _commit(editor, "Concurrent change")
    _push(editor)
    with pytest.raises(subprocess.CalledProcessError):
        _push(old)
    retry = _clone(upstream, "recheck")
    assert _head(retry) == tip
    index = DocumentIndex.load(retry)
    assert workspace_of(index, index.resolve("PROP-cancel")).kind == "neutral"
    assert (retry / QUEUE / FEEDBACK).read_text() == OBSERVATION
    if collision:
        assert (retry / FIRST / "notes.md").read_text() == "Another owner's notes.\n"
    else:
        assert cycle_members(index) == {"SPEC-storage", "PROP-cancel"}
    assert not index.declares("SPEC-cancel")


@pytest.mark.parametrize("preset", ["core", "all"])
def test_removing_and_restoring_development_assets_preserves_queue_and_claim(upstream: Path, preset: str) -> None:
    root = _clone(upstream, "assets")
    _pickup(root, "assets")
    packages = Path(__file__).parents[4]
    sources = {
        "devkit-docs": packages / "devkit-docs/src/devkit_docs/bundles/docs/bundle",
        "devkit-development": packages / "devkit-development/src/devkit_spec/bundles/development/bundle",
    }
    installed = []
    for name, directory in sources.items():
        bundle = load_bundle(directory)
        installed.append(InstalledBundle(name, bundle.version, bundle))
    presets = {"development": [preset]}
    update_config(root, agents=["codex"])
    for enabled in (True, False, True):
        if enabled:
            update_config(root, presets=presets)
        else:
            update_config(root, opt_out=list(presets))
        sync_project(root, installed)
        assert (root / ".agents/skills/adaptive-dev/SKILL.md").exists() is enabled
        assert (root / ".agents/skills/spec/SKILL.md").exists() is enabled
        assert (root / ".devkit/managed/docs/instructions/shared-backlog.md").is_file()
        assert git(root, "diff", "HEAD", "--", "docs", "specs", DEFAULT_PATH) == ""
        _check_edges(root, "SPEC-cancel")
    result = CliRunner().invoke(cli, ["rules", "check", "-w", str(root)])
    assert result.exit_code == 0, result.output


def _linked(path: Path) -> list[Path]:
    return [(path.parent / link).resolve(strict=True) for link in re.findall(r"\]\(([^)]+)\)", path.read_text())]


def _rotate(root: Path, source: str, link: Path) -> None:
    """Simulated Host verifies the proposed link before rotating any inline facts."""
    checkpoint = root / DEFAULT_PATH
    target = (checkpoint.parent / link).resolve(strict=True)
    assert target.read_text().strip()
    _edit(checkpoint, checkpoint.read_text().splitlines()[1], f"Source: {source}")
    _edit(checkpoint, "## Documents", f"## Documents\n[Decisions]({link})")


def _pause_and_resume(upstream: Path) -> Path:
    worker = _clone(upstream, "worker")
    first = _pickup(worker, "trial")
    _push(worker)
    _write(worker / FIRST / "premise.md", "Assume durable batches. See [evidence](trace.txt).\n")
    _write(
        worker / FIRST / "decisions.md",
        "User chose batch stops over rollback to retain rows. Revisit on data loss. [Basis](premise.md)\n"
        "Assume retry beats restart to save time. Revisit on duplicates. [Basis](premise.md)\n",
    )
    _edit(worker / FIRST / "spec.md", "status: active", "status: paused")
    _edit(worker / CONFIG, '"adaptive-dev"', '"sdd"')
    _edit(worker / DEFAULT_PATH, "Active: api, Stop", "Paused: api, Stop")
    source = _commit(worker, "Pause and change the default after pickup")
    checkpoint = worker / DEFAULT_PATH
    before = checkpoint.read_bytes()
    with pytest.raises(FileNotFoundError):
        _rotate(worker, source, Path("..") / FIRST / "missing.md")
    assert checkpoint.read_bytes() == before
    _rotate(worker, source, Path("..") / FIRST / "decisions.md")
    _commit(worker, "Rotate current context")
    _push(worker)

    fresh = _clone(upstream, "resume")
    check = CheckContextUseCase().execute(fresh)
    assert check.result == "pass" and check.source == source and check.stale is False
    assert "Release train" in check.headings
    previous = (fresh / DEFAULT_PATH).read_text()
    assert IMMEDIATE in previous and PAUSED in previous and EXTENSION in previous
    assert f"trial, adaptive-dev, .devkit/config.toml, assignment c1, source {first['source']}" in previous
    resolver = ResolveTaskApproach()
    evidence = _origin(fresh, "PROP-abort")
    resumed = resolver.execute(
        fresh, {"mode": "continue", "task_id": "trial", "state": "active", "evidence": [evidence["task"]]}
    )
    assert resumed.project.approach == "sdd" and asdict(resumed.task) == first["task"]
    assert resolver.execute(fresh, {"mode": "new", "task_id": "other"}).task.approach == "sdd"
    assert _view(fresh)["SPEC-cancel"] == "paused"
    assert evidence["priority"] == "high" and "milestone" not in evidence
    assert "proposals: [PROP-cancel]" in git(fresh, "show", f"{evidence['source']}:{ROADMAP}")
    assert DocumentIndex.load(fresh).resolve("MS-import").frontmatter["proposals"] == []
    _check_edges(fresh, "SPEC-cancel")
    (decisions,) = _linked(fresh / DEFAULT_PATH)
    first_basis, second_basis = _linked(decisions)
    assert first_basis == second_basis
    assert _linked(first_basis)[0].read_text() == TRACE
    _edit(fresh / FIRST / "spec.md", "status: paused", "status: active")
    _edit(fresh / DEFAULT_PATH, "Paused: api, Stop", "Active: api, Stop")
    _commit(fresh, "Resume the original Adaptive task under the new default")
    _push(fresh)
    return fresh


def test_return_recovery_and_verified_delivery(upstream: Path) -> None:
    fresh = _pause_and_resume(upstream)
    first = _origin(fresh, "PROP-cancel")
    previous = (fresh / DEFAULT_PATH).read_text()
    assert _view(fresh)["SPEC-cancel"] == "active"

    # Simulated user return. Keep the attempt's notes and trace, move open feedback exactly once.
    _edit(fresh / FIRST / "spec.md", "status: active", "status: returned")
    _write(fresh / FIRST / "pickup.yaml", yaml.safe_dump(first | {"returned_to": RETURN.name}))
    remaining = REQUEST.replace("PROP-cancel", RETURN.name).replace("priority: low", "priority: high")
    remaining = remaining.replace("aliases: [PROP-abort]", "returned_from: SPEC-cancel")
    _write(fresh / RETURN / "proposal.md", remaining.replace("Stop a running import.", "Stop between batches."))
    _write(fresh / RETURN / "trace.txt", (fresh / FIRST / "trace.txt").read_text())
    (fresh / FIRST / "feedback").rename(fresh / RETURN / "feedback")
    _edit(fresh / INCOMING, "SPEC-cancel", RETURN.name)
    _edit(fresh / ROADMAP, "proposals: []", f"proposals: [{RETURN.name}]")
    flight = next(line for line in previous.splitlines() if "assignment c1" in line)
    _edit(fresh / DEFAULT_PATH, flight + "\n", "")
    _check_edges(fresh, RETURN.name)
    assert not dependency_ready(DocumentIndex.load(fresh), "SPEC-storage")
    returned = _commit(fresh, "Return SPEC-cancel to PROP-stop")
    _push(fresh)

    next_worker = _clone(upstream, "next")
    index = DocumentIndex.load(next_worker)
    successor = index.resolve(_origin(next_worker, "PROP-cancel")["returned_to"])
    assert successor.frontmatter["returned_from"] == "SPEC-cancel"
    assert "milestone" not in successor.frontmatter
    assert index.resolve("MS-import").frontmatter["proposals"] == [successor.id]
    assert not dependency_ready(index, "SPEC-cancel")
    assert "SPEC-cancel" not in _view(next_worker)
    assert _view(next_worker, history=True)["SPEC-cancel"] == "returned"
    storage = {"task_id": "storage", "approach": "adaptive-dev", "origin": "/adaptive-dev"}
    request = {"mode": "continue", "task_id": "storage", "state": "active", "evidence": [storage]}
    assert asdict(ResolveTaskApproach().execute(next_worker, request).task) == storage
    initial = git(next_worker, "rev-list", "--max-parents=0", "HEAD").strip()
    assert f"{PAUSED} Source {initial}" in (next_worker / DEFAULT_PATH).read_text()
    _edit(next_worker / GATE, "status: paused", "status: completed")
    _edit(next_worker / CONFIG, '"sdd"', '"adaptive-dev"')
    _edit(next_worker / DEFAULT_PATH, next(line for line in previous.splitlines() if PAUSED in line) + "\n", "")
    _commit(next_worker, "Verify storage writes and restore Adaptive default")
    _push(next_worker)
    index = DocumentIndex.load(next_worker)
    assert [
        key
        for key in _view(next_worker)
        if all(dependency_ready(index, dep) for dep in index.resolve(key).frontmatter["depends_on"])
    ] == [RETURN.name]
    second = _pickup(next_worker, "finish", RETURN, SECOND)
    _push(next_worker)
    assert second["task"] != first["task"]
    assert "milestone" not in second
    assert DocumentIndex.load(next_worker).resolve("MS-import").frontmatter["proposals"] == []
    assert "milestone" not in DocumentIndex.load(next_worker).resolve("SPEC-stop").frontmatter
    _edit(next_worker / SECOND / "spec.md", "status: active", "status: completed")
    second.update(outcome="Import stops after batch one.", verification="checks/import.md")
    _write(next_worker / SECOND / "pickup.yaml", yaml.safe_dump(second))
    _check_edges(next_worker, "SPEC-stop")
    _check_edges(_clone(upstream, "unfinished"), "SPEC-stop")
    _write(next_worker / SECOND / "checks/import.md", "Cancel after batch one of two. Only batch one persisted.\n")
    checkpoint = next_worker / DEFAULT_PATH
    active = next(line for line in checkpoint.read_text().splitlines() if "assignment c1" in line)
    _edit(checkpoint, active + "\n", "")
    delivery = _commit(next_worker, "Complete cancellation with verification")
    _edit(checkpoint, checkpoint.read_text().splitlines()[1], f"Source: {delivery}")
    _commit(next_worker, "Refresh current context after delivery")
    _push(next_worker)

    history = _clone(upstream, "history")
    _check_edges(history, "SPEC-stop", ready=True)
    assert _view(history) == {"PROP-release": "queued"}
    assert _view(history, history=True)["SPEC-stop"] == "completed"
    index = DocumentIndex.load(history)
    for key in ("SPEC-cancel", "SPEC-stop"):
        assert key not in {hit.document.id for hit in search_documents(index, key, mode=SearchMode.LEXICAL).hits}
        assert search_documents(index, key, history=True, mode=SearchMode.LEXICAL).hits[0].document.id == key
    outcome = _origin(history, _origin(history, "PROP-abort")["returned_to"])
    assert outcome == second
    assert "Only batch one persisted." in (history / SECOND / outcome["verification"]).read_text()
    assert git(history, "diff", returned, "HEAD", "--", str(FIRST)) == ""
    check = CheckContextUseCase().execute(history)
    assert check.result == "pass" and check.source == delivery and check.stale is False
    assert f"{IMMEDIATE} Source {initial}" in (history / DEFAULT_PATH).read_text()
    assert EXTENSION in (history / DEFAULT_PATH).read_text()
