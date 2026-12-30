"""Exercise both supervisor scans against controlled PID lifetimes."""

import json

import pytest
from devkit_agt.features.isolated_execution.repositories import runtime


def row(pid, group, birth, parent=1):
    return {"pid": pid, "pgid": group, "ppid": parent, "birth": birth, "argv": "fixture"}


ROOT = row(100, 100, "root")
LEADER = row(200, 200, "old", 100)


def supervise(tmp_path, monkeypatch, scans, *, reap, cancel=None, hidden=None, denied=None):
    manifest = dict(run_id="run", checkout=str(tmp_path), base=str(tmp_path), sha="b" * 40, setup=None, argv=["native"])
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    phase = None
    index = -1
    signals = []

    class Child:
        def __init__(self, argv, **kwargs):
            nonlocal phase
            self.pid = 100 if argv == ["native"] else 50
            self.returncode = None
            phase = self.pid

        def poll(self):
            if phase == 50 or index >= reap:
                self.returncode = 0
            return self.returncode

    def snapshot():
        nonlocal index
        if phase != 100:
            return {}
        index += 1
        if index == cancel:
            (tmp_path / "cancel").touch()
        return {p["pid"]: p for p in scans[index]}

    def probe(target):
        if phase == 100 and target in (denied or {}).get(index, ()):
            raise PermissionError("probe denied")
        if phase != 100 or target not in (hidden or {}).get(index, ()):
            raise ProcessLookupError
        return 100

    def killpg(group, sig):
        assert sig == 0
        probe(-group)

    monkeypatch.setattr(runtime.subprocess, "Popen", Child)
    monkeypatch.setattr(runtime, "processes", snapshot)
    monkeypatch.setattr(runtime.signal, "signal", lambda *args: None)
    monkeypatch.setattr(runtime.os, "killpg", killpg)
    monkeypatch.setattr(runtime.os, "getpgid", probe)
    monkeypatch.setattr(runtime.os, "kill", lambda pid, sig: signals.append((index, pid)) if sig else probe(pid))
    monkeypatch.setattr(runtime.time, "sleep", lambda duration: None)
    runtime.supervise(tmp_path)
    state = json.loads((tmp_path / "state.json").read_text())
    result = tmp_path / "result.json"
    if state["outcome"] == "unknown":
        assert not result.exists() and not runtime.confirmed_quiescence(state)
    else:
        assert json.loads(result.read_text()) == state and runtime.confirmed_quiescence(state)
    return state, signals


@pytest.mark.parametrize("group", [100, 200])
@pytest.mark.parametrize("post_poll", [False, True])
def test_recycled_stranger_is_ignored(tmp_path, monkeypatch, group, post_poll):
    old = row(200, group, "old", 100)
    stranger = row(200, 777, "stranger")
    scans = [[ROOT, old], [ROOT], [ROOT]]
    scans += [[stranger]] if post_poll else [[ROOT, stranger], [stranger]]
    state, signals = supervise(
        tmp_path, monkeypatch, scans, reap=2 if post_poll else 3, cancel=None if post_poll else 3
    )
    assert state["outcome"] == ("passed" if post_poll else "cancelled")
    assert [p["birth"] for p in state["managed"] if p["pid"] == 200] == ["old"]
    assert signals == ([] if post_poll else [(3, 100)])


@pytest.mark.parametrize("group", [100, 200])
def test_new_descendant_can_reuse_pid(tmp_path, monkeypatch, group):
    scans = [[ROOT, row(200, group, "old", 100)], [ROOT], [ROOT, row(200, 300, "new", 100)], []]
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=2, cancel=2)
    assert state["outcome"] == "cancelled"
    assert [p["birth"] for p in state["managed"] if p["pid"] == 200] == ["old", "new"]
    assert (2, 200) in signals


def test_secondary_orphan_survives_multiple_gaps_across_reap(tmp_path, monkeypatch):
    orphan = row(201, 200, "orphan")
    scans = [[ROOT, LEADER], [ROOT], [], [], [orphan], [orphan], []]
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=1, cancel=5, hidden={i: [-200] for i in (1, 2, 3)})
    assert state["outcome"] == "cancelled"
    assert orphan in state["managed"]
    assert signals == [(5, 201)]


@pytest.mark.parametrize("post_poll", [False, True])
def test_unretired_leader_change_stays_unknown(tmp_path, monkeypatch, post_poll):
    scans = [[ROOT, LEADER], [row(200, 200, "unrelated")]]
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=0 if post_poll else 1, cancel=1)
    assert state["outcome"] == "unknown"
    assert not signals


@pytest.mark.parametrize("target", [-200, 201])
def test_transient_denial_across_reap_waits_for_absence(tmp_path, monkeypatch, target):
    scans = [[ROOT, LEADER, row(201, 200, "member")], [], [], [], []]
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=1, denied={1: [target], 2: [target]})
    assert state["outcome"] == "passed"
    assert not signals


def test_denied_group_keeps_orphan_for_cancellation(tmp_path, monkeypatch):
    orphan = row(201, 200, "orphan")
    scans = [[ROOT, LEADER], [], [], [orphan], [orphan], []]
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=0, cancel=2, denied={1: [-200], 2: [-200]})
    assert state["outcome"] == "cancelled"
    assert orphan in state["managed"]
    assert signals == [(4, 201)]


def test_successful_probe_resets_only_its_target(tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "_DENIED_SCAN_LIMIT", 3)
    scans = [[ROOT, LEADER, row(201, 200, "member")]] + [[]] * 7
    denied = {1: [-200], 2: [-200], 3: [201], 4: [-200], 5: [-200]}
    hidden = {1: [201], 2: [201], 3: [-200]}
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=0, denied=denied, hidden=hidden)
    assert state["outcome"] == "passed"
    assert not signals


@pytest.mark.parametrize(("target", "label"), [(-200, "group 200"), (201, "pid 201")])
def test_probe_denial_cannot_confirm_exit(tmp_path, monkeypatch, target, label):
    monkeypatch.setattr(runtime, "_DENIED_SCAN_LIMIT", 3)
    scans = [[ROOT, LEADER, row(201, 200, "member")]] + [[]] * 3
    denied = {i: [target] for i in range(1, len(scans))}
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=0, denied=denied)
    assert state["outcome"] == "unknown"
    assert (tmp_path / "output.log").read_text().strip() == f"persistent permission denial probing {label}"
    assert not signals


def test_reused_member_first_seen_after_poll_survives_later_gap(tmp_path, monkeypatch):
    old = row(201, 100, "old", 100)
    new = row(201, 100, "new")
    # No intervening snapshot of the exit. The new birth and membership
    # establish a different child. A later partial scan misses that child.
    scans = [[ROOT, old], [new], [], [new], [new], []]
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=0, cancel=4, hidden={2: [-100, 201]})
    assert state["outcome"] == "cancelled"
    assert state["managed"] == [ROOT, old, new]
    assert signals == [(4, 201)]


def test_replacement_forms_new_group_before_leaving_an_orphan(tmp_path, monkeypatch):
    old = row(201, 100, "old", 100)
    new = row(201, 100, "new")
    leader = row(201, 201, "new")
    orphan = row(202, 201, "orphan")
    scans = [[ROOT, old], [new], [leader], [orphan], [orphan], []]
    state, signals = supervise(tmp_path, monkeypatch, scans, reap=0, cancel=4)
    assert state["outcome"] == "cancelled"
    assert state["managed"] == [ROOT, old, new, orphan]
    assert signals == [(4, 202)]
