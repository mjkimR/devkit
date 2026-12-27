"""The ``essential`` bundle: registration, the default ``subagents`` preset and the orchestration stance document.

The stance document is deployed, never projected: it names no skill and needs no context load, so sync adds no
line for it to the root ``AGENTS.md`` block.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases.sync import sync_project

PACKAGE = Path(__file__).resolve().parents[4]
ROOT = PACKAGE.parents[1]
# The bundle manifests of every workspace member, following the root [tool.uv.workspace] members.
MEMBERS = {
    pattern: sorted(p.parent for p in ROOT.glob(f"{pattern}/pyproject.toml"))
    for pattern in tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"]["uv"]["workspace"]["members"]
}
assert all(MEMBERS.values()), f"a members pattern matches no member: {MEMBERS}"
MANIFESTS = sorted(m for members in MEMBERS.values() for member in members for m in member.glob("src/**/bundle.toml"))
assert MANIFESTS, "no bundle.toml under the workspace members"
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
DOCS_BUNDLE = ROOT / "packages/devkit-docs/src/devkit_docs/bundles/docs/bundle"
STANCE = BUNDLE / "orchestration.md"
PROJECT = tomllib.loads((PACKAGE / "pyproject.toml").read_text())["project"]
HOSTS = ("claude-code", "codex", "antigravity")
SUBAGENTS = ("role-worker", "scout", "reviewer", "implementer", "moonshot")
# Exactly the declared presets; `all` is the built-in selection, never declared.
PRESETS = {"subagents", "skills"}
PROJECTIONS = {
    "claude-code": ".claude/agents/{}.md",
    "codex": ".codex/agents/{}.toml",
    "antigravity": ".agents/agents/{}.md",
}
SKILL_ROOTS = (".claude/skills", ".agents/skills")
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
ESSENTIAL = "CAP-DIST-essential-bundle#essential-bundle"
PRESET = "CAP-DIST-essential-bundle#subagents-preset"
WORDING = "CAP-DIST-essential-bundle#orchestration-stance-wording"
SCOPE = "CAP-DIST-essential-bundle#orchestration-stance-scope"


@pytest.mark.contract(ESSENTIAL)
def test_the_wheel_registers_both_bundles_with_no_runtime_dependency() -> None:
    assert PROJECT["dependencies"] == []
    assert PROJECT["entry-points"]["devkit.bundles"] == {
        "essential": "devkit_essential.bundles.essential",
        "moonshot": "devkit_essential.bundles.moonshot",
    }
    bundle = load_bundle(BUNDLE)
    assert bundle.name == "essential"
    # A bundle advances only on its own change, so it may trail but never lead its wheel.
    assert tuple(map(int, bundle.version.split("."))) <= tuple(map(int, PROJECT["version"].split(".")))


@pytest.mark.contract(ESSENTIAL)
def test_the_bundle_is_auto_selected_with_the_subagents_default() -> None:
    bundle = load_bundle(BUNDLE)
    assert bundle.auto_select is True
    assert bundle.default_preset == "subagents"
    assert set(bundle.presets) == PRESETS


@pytest.mark.contract(PRESET)
def test_the_subagents_preset_holds_the_subagents_and_caller_documents() -> None:
    bundle = load_bundle(BUNDLE)
    documents = {"orchestration", "orchestration-patterns", "moonshot-guidance"}
    assert set(bundle.presets["subagents"]) == {*SUBAGENTS, *documents}
    kinds = {asset.id: asset.kind for asset in bundle.assets if asset.id in bundle.presets["subagents"]}
    assert kinds == {**dict.fromkeys(SUBAGENTS, "subagent"), **dict.fromkeys(documents, "document")}


@pytest.fixture(scope="module")
def synced(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A consumer with devkit-docs and devkit-essential installed and no ``essential`` selection."""
    target = tmp_path_factory.mktemp("consumer")
    update_config(target, presets={"docs": ["core"]}, agents=list(HOSTS))
    sync_project(
        target,
        [
            InstalledBundle("devkit-docs", "0.1.0", load_bundle(DOCS_BUNDLE)),
            InstalledBundle("devkit-essential", PROJECT["version"], load_bundle(BUNDLE)),
            InstalledBundle("devkit-essential", PROJECT["version"], load_bundle(BUNDLE.parents[1] / "moonshot/bundle")),
        ],
    )
    return target


@pytest.mark.contract(PRESET)
@pytest.mark.parametrize("host", HOSTS)
def test_the_default_selection_projects_every_subagent_at_its_native_path(synced: Path, host: str) -> None:
    for name in SUBAGENTS:
        assert (synced / f".devkit/managed/essential/subagents/{name}.md").is_file(), name
        projected = synced / PROJECTIONS[host].format(name)
        # Antigravity has no validated tool set without file reads, so `moonshot` gets no file there.
        assert projected.is_file() is not (host == "antigravity" and name == "moonshot"), (host, name)


@pytest.mark.contract(PRESET)
def test_default_selection_deploys_caller_documents_and_projects_no_essential_skill(synced: Path) -> None:
    assert (synced / ".devkit/managed/essential/orchestration.md").read_bytes() == STANCE.read_bytes()
    assert (synced / ".devkit/managed/essential/moonshot.md").read_bytes() == (BUNDLE / "moonshot.md").read_bytes()
    receipt = read_receipt(synced)
    assert receipt is not None
    assert not [a for a in receipt.assets("skill") if a.bundle in {"essential", "moonshot"}]
    assert not (synced / ".devkit/managed/essential/skills").exists()
    for root in SKILL_ROOTS:
        assert not (synced / root / "orchestration").exists(), root
        assert not (synced / root / "moonshot").exists(), root


@pytest.mark.contract(PRESET)
def test_each_stance_route_deploys_a_standalone_pattern(synced: Path) -> None:
    root = synced / ".devkit/managed/essential"
    names = {"parallel-lanes", "builder-verifier", "best-of-n", "council", "review-lenses"}
    routes = set(re.findall(r"\]\((orchestration/[^)]+)\)", (root / "orchestration.md").read_text()))
    assert routes == {f"orchestration/{name}.md" for name in names}
    for route in routes:
        deployed = root / route
        assert deployed.read_bytes() == (BUNDLE / route).read_bytes()
        text = deployed.read_text()
        assert not any(Path(other).name in text for other in routes - {route}), route


@pytest.mark.contract(PRESET)
def test_the_root_block_names_no_essential_load_or_asset(synced: Path) -> None:
    agents = (synced / "AGENTS.md").read_text()
    assert "essential" not in agents
    assert "orchestration" not in agents
    assert "moonshot" not in agents


@pytest.mark.contract(PRESET)
def test_the_docs_bundle_deploys_no_subagent_or_orchestration_skill_and_keeps_doc_writer(synced: Path) -> None:
    receipt = read_receipt(synced)
    assert receipt is not None
    assert not [a for a in receipt.assets("subagent") if a.bundle == "docs"]
    assert "orchestration" not in {a.id for a in receipt.assets("skill") if a.bundle == "docs"}
    assert not (synced / ".devkit/managed/docs/subagents").exists()
    assert not (synced / ".devkit/managed/docs/skills/orchestration").exists()
    assert (synced / ".devkit/managed/docs/roles/doc-writer.md").is_file()


def _workspace_skill_ids() -> set[str]:
    ids: set[str] = set()
    for manifest in MANIFESTS:
        ids |= {a.id for a in load_bundle(manifest.parent).assets if a.kind == "skill"}
    return ids


@pytest.mark.contract(WORDING)
def test_the_stance_keeps_every_anchor_phrase() -> None:
    text = STANCE.read_text()
    stance = text[text.index("## Stance") :].lower()
    for phrase in [
        "keep the plan and decisions",
        "delegate exploration, edits, tests, research and review to subagents",
        "launch independent tasks together",
        "conclusions, not file dumps",
        "as finely as disjoint write scopes allow",
        "never share a file to modify",
        "wait for its result",
    ]:
        assert phrase in stance, phrase


@pytest.mark.contract(WORDING)
def test_the_stance_names_no_skill_spec_term_or_document_id() -> None:
    text = STANCE.read_text()
    skills = _workspace_skill_ids()
    assert {"spec", "spec-orchestrate", "discovery"} <= skills
    for skill in skills:
        # A hyphenated id is unambiguous anywhere; a one-word id (such as `spec`) is a skill name only in a
        # reference form, since the stance may use the ordinary word.
        forms = [rf"`{re.escape(skill)}`", rf"[/$]{re.escape(skill)}\b", rf"skills/{re.escape(skill)}\b"]
        if "-" in skill:
            forms.append(rf"(?<![\w-]){re.escape(skill)}(?![\w-])")
        for form in forms:
            assert not re.search(form, text), (skill, form)
    for term in ["unit", "wave", "envelope"]:
        assert not re.search(rf"\b{term}s?\b", text, re.IGNORECASE), term
    assert not DOC_ID.search(text)


@pytest.mark.contract(SCOPE)
def test_who_orchestrates_precedes_the_stance_and_bounds_it() -> None:
    text = STANCE.read_text()
    scope_at, stance_at = text.index("## Who orchestrates"), text.index("## Stance")
    assert scope_at < stance_at
    scope = text[scope_at:stance_at]
    for phrase in [
        "If another agent started you",
        "follow your assignment and contract",
        "make you split and dispatch work",
        "their limits bind over this stance",
        "If you work with the user directly, orchestrate the current task",
    ]:
        assert phrase in scope, phrase


@pytest.mark.contract("CAP-DIST-essential-bundle#direct-replies")
@pytest.mark.contract("CAP-DIST-essential-bundle#reply-content")
@pytest.mark.contract("CAP-DIST-essential-bundle#ordinary-layout")
@pytest.mark.contract("CAP-DIST-essential-bundle#language-scope")
def test_deployed_reply_guidance_is_limited_to_direct_user_work(synced: Path) -> None:
    stance = (synced / ".devkit/managed/essential/orchestration.md").read_text()
    # Check the entire section so an extra layout or conversation-language directive fails too.
    assert stance.count("## Replies to the user") == 1
    assert (
        stance[stance.index("## Replies to the user") :]
        == """## Replies to the user

Apply this section only when working directly with the user. Follow explicit user instructions and required
formats first. Return a requested artifact alone when asked. For deliverables, follow task and repository
language requirements.

Lead with the result or what is still unknown. Keep necessary facts, conditions and risks. Match the
requested depth. Cut repetition without reducing the work or verification. Avoid long blocks of prose.
Plain sentences work for a short answer. For several distinct points, prefer short bullets.
An arrow such as `→` is optional.

In work reports, distinguish finished and remaining work, state checks and limits, and end with any
decision the user needs to make.
"""
    )
