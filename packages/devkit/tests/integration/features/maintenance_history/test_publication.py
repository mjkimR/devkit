from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path

import pytest
from devkit_agt.features.maintenance_history.models.errors import (
    AuthorityMissing,
    BranchForeign,
    BranchMissing,
    Deferred,
    EvidenceChanged,
    PublishFailed,
    PublishUnknown,
    RecordCollision,
    RunMissing,
)
from devkit_agt.features.maintenance_history.models.records import ROOT_COMMIT, git_sha, run_path
from devkit_agt.features.maintenance_history.repositories.github import Response
from devkit_agt.features.maintenance_history.repositories.local import read_record, write_record
from devkit_agt.features.maintenance_history.services.publication import GitHubHistory, publish, update
from devkit_agt.features.maintenance_history.services.runs import finish, start
from testsupport.history import FakeGitHub


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    for args in (("init", "-q"), ("config", "user.name", "Test"), ("config", "user.email", "test@example.invalid")):
        subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)
    (root / "tracked").write_text("initial")
    subprocess.run(["git", "-C", str(root), "add", "tracked"], check=True)
    subprocess.run(["git", "-C", str(root), "commit", "-qm", "initial"], check=True)
    return root


def ready(
    repo: Path, tmp_path: Path, name: str = "one", *, year: str | None = None, supersedes: tuple[str, ...] = ()
) -> Path:
    report = tmp_path / (name + ".md")
    result = start(
        repo,
        repository="owner/repo",
        playbook="weekly-report",
        scope=name,
        into=tmp_path / "runs",
        report=report,
        zone="UTC",
        supersedes=supersedes,
        prior_runs=(),
    )
    run = Path(result.data["path"])
    if year:
        record = read_record(run)
        identifier = record["run_id"].replace("-2026", "-" + year)
        renamed = run.with_name(identifier)
        run.rename(renamed)
        record["run_id"] = identifier
        write_record(renamed, record)
        run = renamed
    report.write_text("safe report " + name)
    finish(run, outcome="completed", result="no findings", report=None, applied_commits=(), follow_ups=())
    return run


def history(fake: FakeGitHub) -> GitHubHistory:
    return GitHubHistory("owner/repo", "maintenance-history", fake)


@pytest.mark.contract("CAP-DLV-maintenance-history#authority", "CAP-DLV-maintenance-history#dedicated-root")
def test_initialize_validate_foreign_and_authority() -> None:
    fake = FakeGitHub()
    with pytest.raises(AuthorityMissing):
        history(fake).initialize("")
    assert not fake.calls
    result = history(fake).initialize("simulated test authority")
    assert result.data["head_sha"] == ROOT_COMMIT
    count = sum(call[0] == "POST" for call in fake.calls)
    history(fake).initialize("simulated test authority")
    assert count == sum(call[0] == "POST" for call in fake.calls)
    fake.head = "a" * 40
    with pytest.raises(BranchForeign):
        history(fake).initialize("simulated test authority")


@pytest.mark.contract(
    "CAP-DLV-maintenance-history#atomic-publication", "CAP-DLV-maintenance-history#local-git-preservation"
)
def test_atomic_publish_duplicate_get_list_and_immutable_record(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)
    refs = subprocess.check_output(["git", "-C", str(repo), "for-each-ref"])
    index = (repo / ".git/index").read_bytes()
    frozen = read_record(run)
    result = publish(history(fake), run, "simulated", (), "owner/repo")
    assert len(fake.indexes()) == 1
    assert fake.indexes()[0]["result"] == "no findings"
    posts = sum(call[0] in ("POST", "PATCH") for call in fake.calls)
    assert publish(history(fake), run, "simulated", (), "owner/repo").data == result.data
    assert posts == sum(call[0] in ("POST", "PATCH") for call in fake.calls)
    path = run_path(run.name) + "/record.json"
    published = json.loads(fake.files()[path])
    assert "publication" not in published and "attempts" not in published
    assert published["report"] == frozen["report"]
    fetched = history(fake).get(run.name, "report.md")
    assert base64.b64decode(fetched.data["content"]) == Path(frozen["report"]["path"]).read_bytes()
    assert history(fake).listing("weekly-report", None, None, False, 20).data["count"] == 1
    assert index == (repo / ".git/index").read_bytes()
    assert refs == subprocess.check_output(["git", "-C", str(repo), "for-each-ref"])


@pytest.mark.contract("CAP-DLV-maintenance-history#concurrent-writers")
def test_interleaved_writers_rebuild_index_without_losing_either(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    first, second = ready(repo, tmp_path, "first"), ready(repo, tmp_path, "second")

    def interleave(method: str, path: str, payload: dict | None) -> Response | None:
        if method == "PATCH":
            fake.hook = None
            publish(history(fake), second, "simulated", (), "owner/repo")
        return None

    fake.hook = interleave
    publish(history(fake), first, "simulated", (), "owner/repo")
    assert {line["run_id"] for line in fake.indexes()} == {first.name, second.name}
    assert run_path(first.name) + "/record.json" in fake.files()
    assert run_path(second.name) + "/record.json" in fake.files()


@pytest.mark.contract("CAP-DLV-maintenance-history#inspected-retries")
def test_lost_ref_response_then_retry_inspects_without_republishing(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)

    def lost(method: str, path: str, payload: dict | None) -> Response | None:
        if method == "PATCH":
            assert payload
            fake.head = payload["sha"]
            fake.hook = None
            raise subprocess.TimeoutExpired("gh", 30)
        return None

    fake.hook = lost
    with pytest.raises(PublishUnknown):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert read_record(run)["publication"] == "unknown"
    mutations = sum(call[0] in ("POST", "PATCH") for call in fake.calls)
    publish(history(fake), run, "simulated", (), "owner/repo")
    assert read_record(run)["publication"] == "published"
    assert mutations == sum(call[0] in ("POST", "PATCH") for call in fake.calls)


def test_large_files_without_inline_content_are_read_through_blobs(repo: Path, tmp_path: Path) -> None:
    # The contents API omits content (encoding "none") for files over 1 MB.
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)
    result = publish(history(fake), run, "simulated", (), "owner/repo")

    def large(method: str, path: str, payload: dict | None) -> Response | None:
        files = {git_sha("blob", data): data for data in fake.files().values()}
        name = path.removeprefix("contents/")
        if method == "GET" and path.startswith("contents/") and name in fake.files():
            data = fake.files()[name]
            return Response(200, {}, {"content": "", "encoding": "none", "sha": git_sha("blob", data)})
        if method == "GET" and path.startswith("git/blobs/"):
            data = files[path.rsplit("/", 1)[-1]]
            return Response(200, {}, {"content": base64.b64encode(data).decode(), "encoding": "base64"})
        return None

    fake.hook = large
    mutations = sum(call[0] in ("POST", "PATCH") for call in fake.calls)
    assert publish(history(fake), run, "simulated", (), "owner/repo").data == result.data
    assert mutations == sum(call[0] in ("POST", "PATCH") for call in fake.calls)
    fetched = history(fake).get(run.name, "report.md")
    assert base64.b64decode(fetched.data["content"]) == Path(read_record(run)["report"]["path"]).read_bytes()
    assert history(fake).listing("weekly-report", None, None, False, 20).data["count"] == 1


@pytest.mark.parametrize(
    ("method", "target", "status", "headers"),
    [
        ("GET", "", 403, {"x-ratelimit-remaining": "0"}),
        ("POST", "git/blobs", 502, {}),
        ("GET", "", 429, {"retry-after": "120"}),
    ],
)
def test_rate_limit_and_object_failures_defer(
    repo: Path, tmp_path: Path, method: str, target: str, status: int, headers: dict[str, str]
) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)
    fake.hook = lambda current, path, payload: (
        Response(status, headers, {}) if current == method and path == target else None
    )
    with pytest.raises(Deferred):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert read_record(run)["publication"] == "pending"
    assert fake.head == ROOT_COMMIT


@pytest.mark.contract("CAP-DLV-maintenance-history#inspected-retries", "CAP-DLV-maintenance-history#empty-history")
def test_permission_missing_branch_collision_and_changed_evidence(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    run = ready(repo, tmp_path)
    with pytest.raises(BranchMissing):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert history(fake).listing("weekly-report", None, None, False, 20).data["count"] == 0
    with pytest.raises(RunMissing):
        history(fake).get(run.name, "record.json")
    history(fake).initialize("simulated")
    fake.hook = lambda method, path, payload: Response(404, {}, {}) if path == "" else None
    with pytest.raises(PublishFailed):
        publish(history(fake), run, "simulated", (), "owner/repo")
    fake.hook = None
    publish(history(fake), run, "simulated", (), "owner/repo")
    path = run_path(run.name) + "/record.json"
    fake.files()[path] = b"different"
    with pytest.raises(RecordCollision):
        publish(history(fake), run, "simulated", (), "owner/repo")
    Path(read_record(run)["report"]["path"]).write_text("changed")
    calls = len(fake.calls)
    with pytest.raises(EvidenceChanged):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert len(fake.calls) == calls


@pytest.mark.contract("CAP-DLV-maintenance-history#amendments")
def test_amendment_unknown_retry_and_two_in_one_second(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)
    publish(history(fake), run, "simulated", (), "owner/repo")
    original = fake.files()[run_path(run.name) + "/record.json"]

    def lost(method: str, path: str, payload: dict | None) -> Response | None:
        if method == "PATCH":
            assert payload
            fake.head = payload["sha"]
            fake.hook = None
            raise subprocess.TimeoutExpired("gh", 30)
        return None

    fake.hook = lost
    with pytest.raises(PublishUnknown):
        update(history(fake), run, "simulated", "integrated", ("a" * 40,))
    fixed = read_record(run)["updates"][0]["file"]
    update(history(fake), run, "simulated", "integrated", ("a" * 40,))
    assert read_record(run)["updates"][0]["file"] == fixed
    update(history(fake), run, "simulated", "stopped", ())
    changes = read_record(run)["updates"]
    assert len(changes) == 2 and changes[0]["file"] != changes[1]["file"]
    assert fake.files()[run_path(run.name) + "/record.json"] == original
    assert (
        history(fake).listing("weekly-report", None, None, False, 20).data["runs"][0]["integration_state"] == "stopped"
    )


def test_list_two_year_shards_and_supersession(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    renamed = ready(repo, tmp_path, "one", year="2025")
    two = ready(repo, tmp_path, "two", supersedes=(renamed.name,))
    publish(history(fake), renamed, "simulated", (), "owner/repo")
    publish(history(fake), two, "simulated", (), "owner/repo")
    assert len(history(fake).listing("weekly-report", None, None, True, 20).data["runs"]) == 2
    result = history(fake).listing("weekly-report", None, None, False, 20)
    assert [item["run_id"] for item in result.data["runs"]] == [two.name]
    assert history(fake).listing("weekly-report", "missing", None, False, 20).data["count"] == 0


def test_empty_repository_and_read_timeout(repo: Path, tmp_path: Path) -> None:
    from devkit_agt.features.maintenance_history.models.errors import RepositoryEmpty

    fake = FakeGitHub()
    fake.hook = lambda method, path, payload: (
        Response(409, {}, {}) if method == "POST" and path == "git/trees" else None
    )
    with pytest.raises(RepositoryEmpty):
        history(fake).initialize("simulated")
    fake.hook = None
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)

    def timeout(method: str, path: str, payload: dict | None) -> Response | None:
        if method == "GET":
            raise subprocess.TimeoutExpired("gh", 30)
        return None

    fake.hook = timeout
    with pytest.raises(Deferred):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert read_record(run)["publication"] == "pending"


@pytest.mark.contract("CAP-DLV-maintenance-history#concurrent-writers")
def test_three_races_defer_without_losing_other_writers(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)

    def race(method: str, path: str, payload: dict | None) -> Response | None:
        if method == "PATCH":
            assert fake.head
            current = fake.commits[fake.head]
            other = str(len(fake.calls)).zfill(40)
            fake.commits[other] = current | {"parents": [fake.head]}
            fake.head = other
            return Response(422, {}, {})
        return None

    fake.hook = race
    with pytest.raises(Deferred):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert len([call for call in fake.calls if call[0] == "PATCH"]) == 3
    assert read_record(run)["publication"] == "pending"


def test_frozen_extra_selection_and_unregistered_file_refused_before_network(repo: Path, tmp_path: Path) -> None:
    from devkit_agt.features.maintenance_history.models.errors import InputError

    fake = FakeGitHub()
    history(fake).initialize("simulated")
    report = tmp_path / "report.md"
    extra = tmp_path / "extra.txt"
    report.write_text("safe")
    extra.write_text("safe evidence")
    started = start(
        repo,
        repository="owner/repo",
        playbook="weekly-report",
        scope="extra",
        into=tmp_path / "runs",
        report=report,
        zone="UTC",
        supersedes=(),
        prior_runs=(),
    )
    run = Path(started.data["path"])
    finish(run, outcome="interrupted", result=None, report=None, applied_commits=(), follow_ups=(), files=(extra,))
    unknown = tmp_path / "unknown.txt"
    unknown.write_text("safe")
    count = len(fake.calls)
    with pytest.raises(InputError):
        publish(history(fake), run, "simulated", (unknown,), "owner/repo")
    assert count == len(fake.calls)
    publish(history(fake), run, "simulated", (extra,), "owner/repo")
    assert fake.files()[run_path(run.name) + "/extra.txt"] == b"safe evidence"
    assert fake.indexes()[0]["outcome"] == "interrupted"


def test_changed_finished_record_is_refused_before_first_publication(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)
    record = read_record(run)
    record["result"] = "accidentally edited after finish"
    write_record(run, record)
    count = len(fake.calls)
    with pytest.raises(EvidenceChanged):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert len(fake.calls) == count
    assert fake.head == ROOT_COMMIT


@pytest.mark.contract("CAP-DLV-maintenance-history#inspected-retries")
def test_headerless_transport_failure_persists_unknown_and_retry_inspects(repo: Path, tmp_path: Path) -> None:
    from devkit_agt.features.maintenance_history.models.errors import TransportFailure

    fake = FakeGitHub()
    history(fake).initialize("simulated")
    run = ready(repo, tmp_path)

    def lost(method: str, path: str, payload: dict | None) -> Response | None:
        if method == "PATCH":
            assert payload
            fake.head = payload["sha"]
            fake.hook = None
            raise TransportFailure("Authenticated gh returned no response")
        return None

    fake.hook = lost
    with pytest.raises(PublishUnknown):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert read_record(run)["publication"] == "unknown"
    count = sum(call[0] in ("POST", "PATCH") for call in fake.calls)
    publish(history(fake), run, "simulated", (), "owner/repo")
    assert read_record(run)["publication"] == "published"
    assert sum(call[0] in ("POST", "PATCH") for call in fake.calls) == count


def test_repository_probe_uses_canonical_endpoint_without_trailing_slash() -> None:
    calls: list[str] = []

    def runner(method: str, endpoint: str, payload: dict | None, timeout: float) -> Response:
        calls.append(endpoint)
        return Response(200 if endpoint == "repos/owner/repo" else 404, {}, {})

    GitHubHistory("owner/repo", "maintenance-history", runner).repository()
    assert calls == ["repos/owner/repo"]


@pytest.mark.contract("CAP-DLV-maintenance-history#outcome-separation")
def test_run_outcome_and_publication_state_are_independent(repo: Path, tmp_path: Path) -> None:
    fake = FakeGitHub()
    history(fake).initialize("simulated")
    report = tmp_path / "failed.md"
    report.write_text("safe report")
    started = start(
        repo,
        repository="owner/repo",
        playbook="weekly-report",
        scope="failed",
        into=tmp_path / "runs",
        report=report,
        zone="UTC",
        supersedes=(),
        prior_runs=(),
    )
    run = Path(started.data["path"])
    finished = finish(run, outcome="failed", result=None, report=None, applied_commits=(), follow_ups=())
    assert (finished.data["record"]["outcome"], finished.data["record"]["publication"]) == ("failed", "pending")
    fake.hook = lambda method, path, payload: Response(404, {}, {}) if path == "" else None
    with pytest.raises(PublishFailed):
        publish(history(fake), run, "simulated", (), "owner/repo")
    assert (read_record(run)["outcome"], read_record(run)["publication"]) == ("failed", "failed")
    fake.hook = None
    published = publish(history(fake), run, "simulated", (), "owner/repo")
    assert published.kind == "HISTORY_PUBLISHED" and published.data["publication"] == "published"
    assert "outcome" not in published.data
    assert (read_record(run)["outcome"], read_record(run)["publication"]) == ("failed", "published")
    # Publication state is local: the published record and index carry the outcome only.
    record = json.loads(fake.files()[run_path(run.name) + "/record.json"])
    assert record["outcome"] == "failed" and "publication" not in record
    assert [(entry["outcome"], "publication" in entry) for entry in fake.indexes()] == [("failed", False)]
    # A completed run whose publication is deferred stays completed.
    completed = ready(repo, tmp_path, "completed")
    fake.hook = lambda method, path, payload: Response(429, {"retry-after": "120"}, {}) if method == "GET" else None
    with pytest.raises(Deferred):
        publish(history(fake), completed, "simulated", (), "owner/repo")
    assert (read_record(completed)["outcome"], read_record(completed)["publication"]) == ("completed", "pending")
