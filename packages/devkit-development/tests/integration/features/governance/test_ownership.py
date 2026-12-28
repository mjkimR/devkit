"""Use Git trees for both phases, including the staged check's command-scoped settings."""

import pytest
from devkit_agt.features.rules import RuleContext, git_snapshot
from spec_support.scope import git, write

from devkit_spec.features.governance.usecases.spec_lifecycle import SpecLifecycleRule

PROP = "docs/work/proposals/PROP-api"
SPEC = "specs/2026-12/20261218-api"
ANCHOR = PROP + "/proposal.md"
OTHER = "docs/work/proposals/PROP-other"
MOVE = "specs/2026-12/feedback/20261218-latency.md"
FEEDBACK = "---\nid: FB-latency\ntitle: Latency\nstatus: open\ncreated_at: 2026-10-01\n---\n"
GATE = "/decisions/01-gate-plan-accept.yaml"


def _proposal(repo, name="api", status="draft", extra=""):
    return write(
        repo,
        f"docs/work/proposals/PROP-{name}/proposal.md",
        f'---\nid: PROP-{name}\nstatus: {status}\n"workflow": sdd-proposal\n{extra}---\n',
    )


def _commit(repo, trailer=""):
    git(repo, "add", "-A")
    git(
        repo,
        "commit",
        "-qm",
        "user decides to retire this direction",
        *(["-m", f"Devkit-Retirement: {trailer}"] if trailer else []),
    )
    return git(repo, "rev-parse", "HEAD")


def _check(repo, base="", declaration=""):
    with pytest.MonkeyPatch.context() as patch:
        if declaration:
            patch.setenv("GIT_CONFIG_COUNT", "1")
            patch.setenv("GIT_CONFIG_KEY_0", "devkit.retirement")
            patch.setenv("GIT_CONFIG_VALUE_0", declaration)
        git(repo, "add", "-A")
        snapshot = git_snapshot(repo, staged=not base, base=base)
        context = RuleContext(repo, list(snapshot.changed), snapshot=snapshot)
        rule = SpecLifecycleRule()
        assert rule.omission(context) is None
        return [v.file for v in rule.check(context)]


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    write(tmp_path, ".devkit/config.toml", '[development]\napproach="adaptive-dev"\n')
    _commit(tmp_path)
    return tmp_path


@pytest.mark.parametrize("strip_binding", [False, True])
def test_grouped_move_retains_the_same_formal_owner(repo, strip_binding):
    prior = repo / "docs/proposals/PROP-api"
    prior.parent.mkdir(parents=True)
    _proposal(repo).parent.rename(prior)
    base = _commit(repo)
    destination = repo / "docs/work/proposals/PROP-api"
    prior.rename(destination)
    if strip_binding:
        write(repo, "docs/work/proposals/PROP-api/proposal.md", "---\nid: PROP-api\nstatus: draft\n---\n")
    expected = ["docs/proposals/PROP-api/proposal.md"] if strip_binding else []
    assert _check(repo) == expected
    _commit(repo)
    assert _check(repo, base) == expected


def _decision(workflow, note):
    return (
        "request: gate:plan-accept\nkind: approve\naction: accept\nstage: direction-handoff\nby: user\n"
        f"workflow: {workflow}\nnote: '{note}'\nat: '2026-12-18T01:00:04.820054Z'\n"
    )


@pytest.mark.parametrize(
    "fault",
    [
        "",
        "status",
        "kind",
        "namespace",
        "id",
        "workflow",
        "missing",
        "duplicate",
        "old",
        "decision",
        "by",
        "note",
        "stage",
        "return",
        "other",
        "stripped",
        "remaining",
        "later",
    ],
)
def test_transfer_checks_deletion_parent_and_final_successor(repo, fault):
    _proposal(repo)
    _proposal(repo, "other")
    base = _commit(repo)
    _proposal(repo, status="draft" if fault == "status" else "accepted", extra="namespace: local\ntask_kind: bugfix\n")
    if fault != "decision":
        write(repo, PROP + GATE, _decision("sdd-proposal", "agreed"))
    if fault == "return":
        write(
            repo,
            PROP + "/decisions/02-return-revisit.yaml",
            "request: return:revisit\nworkflow: sdd-proposal\naction: accept\n",
        )
    if fault == "old":
        write(repo, SPEC + "/spec.md", "# pre-existing\n")
    _commit(repo)
    git(repo, "rm", "-qr", PROP)
    if fault == "remaining":
        write(repo, PROP + "/notes.md", "retained\n")
    name = "wrong" if fault == "id" else "api"
    namespace = "global" if fault == "namespace" else "local"
    workflow = {"kind": "sdd-spec-feature", "workflow": "custom"}.get(fault, "sdd-spec-bugfix")
    spec = f"---\nid: SPEC-{name}\nnamespace: {namespace}\nworkflow: {workflow}\n---\n"
    if fault != "missing":
        write(repo, SPEC + "/spec.md", spec)
    if fault == "duplicate":
        write(repo, "specs/2026-12/20261219-api/spec.md", spec)
    carried = _decision(workflow, "PROP-api: agreed")
    if fault == "by":
        carried = carried.replace("user", "policy")
    if fault == "note":
        carried = carried.replace("agreed", "changed")
    if fault == "stage":
        carried = carried.replace("direction-handoff", "other")
    write(repo, SPEC + GATE, carried)
    if fault == "other":
        git(repo, "rm", "-qr", OTHER)
    if fault == "stripped":
        write(repo, OTHER + "/proposal.md", "---\nworkflow: custom\n---\n")
    expected = {"": [], "other": [OTHER + "/proposal.md"], "stripped": [OTHER + "/proposal.md"], "later": []}.get(
        fault, [ANCHOR]
    )
    assert _check(repo) == expected
    _commit(repo)
    if fault == "later":
        write(repo, SPEC + "/spec.md", spec.replace(workflow, "custom"))
        _commit(repo)
        expected = [ANCHOR]
    assert _check(repo, base) == expected


@pytest.mark.parametrize(
    ("status", "action"),
    [
        ("draft", "delete"),
        ("draft", "session"),
        ("draft", "reject"),
        ("rejected", "reject"),
        ("draft", "decompose"),
        ("accepted", "abandon"),
        ("accepted", "supersede"),
    ],
)
def test_disposition_requires_matching_evidence_in_each_snapshot(repo, status, action):
    _proposal(repo, status=status)
    write(repo, PROP + "/feedback/latency.md", FEEDBACK)
    base = _commit(repo)
    git(repo, "rm", "-qr", PROP)
    declaration = f"{action} PROP-api"
    assert _check(repo, declaration=declaration) == [ANCHOR]
    write(repo, MOVE, FEEDBACK)
    if action in ("decompose", "supersede", "abandon"):
        assert _check(repo, declaration=declaration) == [ANCHOR]
    if action == "decompose":
        _proposal(repo, "one", extra="decomposed_from: PROP-api\n")
        assert _check(repo, declaration=declaration) == [ANCHOR]
        _proposal(repo, "two", extra="decomposed_from: PROP-api\n")
    if action == "supersede":
        _proposal(repo, "next", extra="supersedes: PROP-api\n")
    if action == "abandon":
        write(
            repo,
            "docs/direction/decisions/2026-12/20261218-reject.md",
            "---\nid: ADR-reject\nstatus: accepted\n---\nReject ~~PROP-api~~\n",
        )
    assert _check(repo) == [ANCHOR]
    assert _check(repo, declaration=declaration + "-other") == [ANCHOR]
    assert _check(repo, declaration=declaration) == []
    _commit(repo, declaration)
    assert _check(repo, base) == []


@pytest.mark.parametrize(
    "fault",
    [
        "date",
        "status",
        "listed-status",
        "id",
        "depends",
        "body",
        "padr",
        "wrong-status",
        "duplicate",
        "stale",
        "alias",
        "branch-status",
    ],
)
def test_missing_or_inconsistent_retirement_evidence(repo, fault):
    _proposal(repo, status="accepted" if fault == "wrong-status" else "draft", extra="aliases: [PROP-earlier]\n")
    source = FEEDBACK.replace("status: open", "status: [open]") if fault == "listed-status" else FEEDBACK
    write(repo, PROP + "/feedback/latency.md", source)
    if fault == "padr":
        write(repo, PROP + "/decisions/PADR-demo.md", "planned\n")
    if fault == "depends":
        _proposal(repo, "other", extra="depends_on: [PROP-api]\n")
    if fault == "alias":
        _proposal(repo, "other", extra="depends_on: [PROP-earlier]\n")
    if fault == "body":
        write(repo, "docs/guide.md", "Use `PROP-api` here.\n")
    base = _commit(repo)
    git(repo, "rm", "-qr", PROP)
    replacement = {"status": ("open", "resolved"), "date": ("10-01", "12-01"), "id": ("FB-latency", "FB-other")}
    write(repo, MOVE, FEEDBACK.replace(*replacement.get(fault, ("same", "same"))))
    declaration = "session PROP-api"
    if fault == "duplicate":
        declaration = "reject PROP-api FB-latency=open FB-latency=resolved"
    if fault == "branch-status":
        declaration = "reject PROP-api FB-latency=missing"
    if fault != "stale":
        assert _check(repo, declaration=declaration) == [ANCHOR]
    _commit(repo, "" if fault == "stale" else declaration)
    write(repo, "note", "later")
    _commit(repo, declaration)
    assert _check(repo, base) == [ANCHOR]


@pytest.mark.parametrize("trailer", ["", "reject PROP-api", "reject PROP-api FB-latency=resolved"])
def test_branch_settled_evidence_survives_without_branch_and_before_creation_base(repo, trailer):
    base = git(repo, "rev-parse", "HEAD")
    _proposal(repo)
    write(repo, PROP + "/feedback/latency.md", FEEDBACK)
    _commit(repo)
    git(repo, "rm", "-qr", PROP)
    expected = [] if trailer.endswith("=resolved") else [ANCHOR]
    assert _check(repo, declaration=trailer) == expected
    _commit(repo, trailer)
    assert _check(repo, base) == expected


def test_completed_dependencies_and_struck_history_remain(repo):
    _proposal(repo)
    write(
        repo,
        "specs/2026-12/20261216-past/spec.md",
        "---\nid: SPEC-past\nstatus: completed\ndepends_on: [PROP-api]\n---\n",
    )
    write(repo, "docs/guide.md", "See ~~PROP-api~~ in the earlier revision.\n")
    base = _commit(repo)
    git(repo, "rm", "-qr", PROP)
    assert _check(repo, declaration="delete PROP-api") == []
    _commit(repo, "delete PROP-api")
    assert _check(repo, base) == []


@pytest.mark.parametrize("default", ["sdd", "adaptive-dev"])
@pytest.mark.parametrize("workflow", ["", "workflow: sdd-spec-feature\n"])
def test_a_lightweight_header_cannot_replace_retained_formal_work(repo, default, workflow):
    write(repo, ".devkit/config.toml", f'[development]\napproach="{default}"\n')
    anchor = SPEC + "/spec.md"
    write(repo, anchor, f"---\nid: SPEC-api\ntitle: API\nstatus: planned\n{workflow}---\n")
    base = _commit(repo)
    write(repo, anchor, "---\nid: SPEC-api\ntitle: API\napproach: adaptive-dev\nstatus: completed\n---\n")
    rule = SpecLifecycleRule()
    findings = rule.check(RuleContext(repo))
    assert any("ownership" in v.message for v in findings)
    assert any("has no reconcile.md" in v.message for v in findings)
    assert _check(repo) == [anchor, anchor]
    _commit(repo)
    assert _check(repo, base) == [anchor, anchor]


@pytest.mark.parametrize("default", ["sdd", "adaptive-dev"])
def test_stripped_binding_does_not_authorize_status_fix(repo, default):
    write(repo, ".devkit/config.toml", f'[development]\napproach="{default}"\n')
    anchor = SPEC + "/spec.md"
    header = "---\nid: SPEC-api\nstatus: planned\n---\n"
    write(repo, anchor, header.replace("status:", "workflow: sdd-spec-feature\nstatus:"))
    _commit(repo)
    write(repo, anchor, header)
    write(repo, SPEC + "/tasks.md", "- [x] Done\n")
    write(repo, SPEC + "/reconcile.md", "---\nstatus: resolved\n---\n")
    assert SpecLifecycleRule().fix(RuleContext(repo, fix=True)) == []
    assert (repo / anchor).read_text() == header
    assert _check(repo) == [anchor, anchor]


@pytest.mark.parametrize("default", ["sdd", "adaptive-dev"])
def test_retained_proposal_cannot_be_relabelled_as_queued(repo, default):
    write(repo, ".devkit/config.toml", f'[development]\napproach="{default}"\n')
    _proposal(repo)
    base = _commit(repo)
    write(
        repo,
        ANCHOR,
        "---\nid: PROP-api\ntitle: API\nsummary: Shared API\ncreated_at: 2026-12-18\n"
        "status: queued\napproach: unassigned\n---\n## Request\nAPI\n## Rationale\nReuse\n",
    )
    assert _check(repo) == [ANCHOR]
    _commit(repo)
    assert _check(repo, base) == [ANCHOR]


@pytest.mark.parametrize("case", ["history", "feedback", "invalid"])
def test_retirement_keeps_only_valid_returned_history_inactive(repo, case):
    _proposal(repo)
    write(repo, SPEC + "/spec.md", "---\nid: SPEC-api\ntitle: API\napproach: adaptive-dev\nstatus: returned\n---\n")
    write(repo, SPEC + "/notes.md", "See `PROP-api`\n")
    if case == "feedback":
        write(repo, SPEC + "/feedback/latency.md", FEEDBACK + "See `PROP-api`\n")
    if case == "invalid":
        write(repo, SPEC + "/plan.md", "# Formal plan\n")
    base = _commit(repo)
    git(repo, "rm", "-qr", PROP)
    expected = [] if case == "history" else [ANCHOR]
    assert _check(repo, declaration="delete PROP-api") == expected
    _commit(repo, "delete PROP-api")
    assert _check(repo, base) == expected


@pytest.mark.parametrize("side", ["proposal", "spec"])
@pytest.mark.parametrize(
    "fault", ["zero", "value", "unknown", "stage", "keys", "timestamp", "range", "kind", "author", "note"]
)
def test_invalid_approval_cannot_transfer_ownership(repo, side, fault):
    def gate(bundle, workflow, note):
        broken = bundle == (PROP if side == "proposal" else SPEC)
        name = GATE.replace("01-", "00-") if broken and fault == "zero" else GATE
        text = _decision(workflow, note)
        if broken:
            if fault in ("value", "unknown"):
                text += f"{fault}: unexpected\n"
            if fault == "stage":
                text = text.replace("direction-handoff", "not a stage")
            if fault == "timestamp":
                text = text.replace("at: ", "at: []\n# ")
            if fault == "keys":
                text += "1: unexpected\nfoo: unexpected\n"
            if fault == "range":
                text = text.replace("at: ", "at: 0001-01-01T00:00:00+05:00\n# ")
            if fault == "kind":
                text = text.replace("kind: approve", "kind: choose")
            if fault == "author":  # The engine reads any author.
                text = text.replace("by: user", "by: agent")
            if fault == "note":  # The engine turns a note into text.
                text = text.replace(f"note: '{note}'", "note: 1")
        write(repo, bundle + name, text)

    _proposal(repo, status="accepted")
    gate(PROP, "sdd-proposal", "agreed")
    base = _commit(repo)
    git(repo, "rm", "-qr", PROP)
    write(repo, SPEC + "/spec.md", "---\nid: SPEC-api\nworkflow: sdd-spec-feature\n---\n")
    gate(SPEC, "sdd-spec-feature", "PROP-api: agreed")
    staged = _check(repo)
    _commit(repo)
    assert (staged, _check(repo, base)) == ([ANCHOR], [ANCHOR])


@pytest.mark.parametrize(
    "folder", ["docs/reference/materials", "docs/work/proposals/PROP-other/materials", "docs/guide"]
)
def test_retirement_ignores_only_free_form_material_prose(repo, folder):
    _proposal(repo)
    write(repo, f"{folder}/evidence.md", "See `PROP-api`.\n")
    base = _commit(repo)
    git(repo, "rm", "-qr", PROP)
    staged = _check(repo, declaration="reject PROP-api")
    _commit(repo, "reject PROP-api")
    expected = [ANCHOR] if folder == "docs/guide" else []
    assert (staged, _check(repo, base)) == (expected, expected)
