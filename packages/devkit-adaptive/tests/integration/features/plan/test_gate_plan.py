"""AC-09: the gate plan lists the gate's roles and matching checks; an undeclared gate is an input error."""

from __future__ import annotations

import pytest

from .conftest import FIXTURE, invoke, plan_dir


@pytest.fixture
def outside(tmp_path, monkeypatch):
    directory = tmp_path / "outside"
    directory.mkdir()
    monkeypatch.chdir(directory)
    return directory


@pytest.mark.contract("CAP-DLV-adaptive-kernel#resolved-plan", "CAP-DLV-adaptive-kernel#unsynced-bundle-input")
def test_gate_lists_its_roles_and_matching_checks(outside):
    bundle = ("--bundle", str(FIXTURE))

    scenes = invoke("--tier", "gate:playtest", "--paths", "scenes/level1.tscn", *bundle).document
    source = invoke("--tier", "gate:playtest", "--paths", "src/engine/physics.gd", *bundle).document
    milestone = invoke("--tier", "gate:milestone", "--paths", "src/engine/physics.gd", *bundle).document

    assert [(role["id"], role["source"], role["base"]) for role in scenes["roles"]] == [
        ("play-critic", "fixture-domain", "play-critic")
    ]
    assert scenes["roles"][0]["overlays"] == []
    assert [(check["id"], check["tier"]) for check in scenes["checks"]] == [("play-probe", "gate:playtest")]
    assert scenes["checks"][0]["argv"] == ["python3", f"{FIXTURE}/scripts/play_probe.py"]
    # play-probe is scoped to scenes/: a source change leaves the gate's roles but no check.
    assert source["checks"] == []
    assert [role["id"] for role in source["roles"]] == ["play-critic"]
    assert [role["id"] for role in milestone["roles"]] == ["build-critic"]
    assert milestone["roles"][0]["file"] == f"{FIXTURE}/roles/build-critic.md"
    assert milestone["checks"] == []
    for document in (scenes, source, milestone):
        assert "documents" not in document
        assert document["notices"] == []


@pytest.mark.contract("CAP-DLV-adaptive-kernel#resolved-plan")
def test_gate_text_output(outside):
    lines = invoke(
        "--tier", "gate:playtest", "--paths", "scenes/a.tscn", "--bundle", str(FIXTURE), text=True
    ).stdout.splitlines()
    assert lines[0].startswith("[CHECK: play-probe tier=gate:playtest source=fixture-domain paths=scenes ")
    assert lines[1] == "[ROLE: play-critic source=fixture-domain base=play-critic extends=- file=-]"
    assert lines[2] == (
        "[PLAN: tier=gate:playtest input=paths task=- base=- head=- changed=1 changed_file=- checks=1 roles=1]"
    )


def test_gate_naming_a_kernel_role_lists_its_overlays(repo, run):
    document = run("--tier", "gate:release", "--paths", "CHANGELOG.md").document
    assert [check["id"] for check in document["checks"]] == ["release-notes"]
    (reviewer,) = document["roles"]
    assert reviewer["id"] == "reviewer"
    assert [overlay["id"] for overlay in reviewer["overlays"]] == ["project-reviewer"]


@pytest.mark.parametrize("tier", ["gate:nightly", "gate:release-candidate"])
def test_undeclared_gate_exits_two(repo, run, tier):
    outcome = run("--tier", tier, "--base", "HEAD", expected=2)
    assert outcome.codes() == ["ARGUMENT_INVALID"]
    assert "release" in outcome.document["error"]["message"]
    # Refused before any changed-path file is written.
    assert not plan_dir(repo).exists()


def test_undeclared_gate_of_a_bundle_exits_two(outside):
    outcome = invoke("--tier", "gate:release", "--paths", "x", "--bundle", str(FIXTURE), expected=2)
    assert outcome.codes() == ["ARGUMENT_INVALID"]
    assert "playtest, milestone" in outcome.document["error"]["message"]
