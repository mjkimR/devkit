"""The docs bundle's model-invocable ``orchestration`` skill.

A ``docs:core`` skill that states the orchestrator stance; it needs none of the bundle's document context, so sync
projects it without the context prerequisite and the root block gains no line naming it.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_docs/bundles/docs/bundle"
PACKAGES = BUNDLE.parents[5]
SPEC_BUNDLE = PACKAGES / "devkit-spec/src/devkit_spec/bundles/spec/bundle"
ADAPTIVE_BUNDLE = PACKAGES / "devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle"
SOURCE = BUNDLE / "skills/orchestration/SKILL.md"
HOSTS = ("claude-code", "codex", "antigravity")
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
SKILL = "CAP-DOCS-document-model#orchestration-skill"
WORDING = "CAP-DOCS-document-model#orchestration-skill-wording"
SCOPE = "CAP-DOCS-document-model#orchestration-skill-scope"
COPIES = (
    ".devkit/managed/docs/skills/orchestration/SKILL.md",
    ".claude/skills/orchestration/SKILL.md",
    ".agents/skills/orchestration/SKILL.md",
)


# The projection holds with or without the `spec` or `adaptive-dev` bundle beside `docs`.
COMPANIONS: dict[str, tuple[str, str, Path] | None] = {
    "docs-only": None,
    "with-spec": ("spec", "devkit-spec", SPEC_BUNDLE),
    "with-adaptive-dev": ("adaptive-dev", "devkit-adaptive", ADAPTIVE_BUNDLE),
}


def _sync(target: Path, companion: str) -> Path:
    presets = {"docs": ["core"]}
    installed = [InstalledBundle("devkit-docs", "0.1.0", load_bundle(BUNDLE))]
    if (extra := COMPANIONS[companion]) is not None:
        name, distribution, root = extra
        bundle = load_bundle(root)
        presets[name] = [bundle.default_preset or "core"]
        installed.append(InstalledBundle(distribution, "0.1.0", bundle))
    update_config(target, presets=presets, agents=list(HOSTS))
    sync_project(target, installed)
    return target


@pytest.fixture(scope="module", params=list(COMPANIONS))
def synced(request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory) -> Path:
    return _sync(tmp_path_factory.mktemp("consumer"), request.param)


def _body() -> str:
    return SOURCE.read_text().split("---\n", 2)[2]


def _description() -> str:
    head = SOURCE.read_text().split("---\n", 2)[1]
    return next(line for line in head.splitlines() if line.startswith("description:"))


def _context_line(synced: Path) -> str:
    return next(line for line in (synced / "AGENTS.md").read_text().splitlines() if "devkit get-context" in line)


@pytest.mark.contract(SKILL)
def test_core_registers_an_auto_skill_without_a_context_prerequisite() -> None:
    bundle = load_bundle(BUNDLE)
    asset = next(a for a in bundle.assets if a.id == "orchestration")
    assert asset.kind == "skill" and asset.invocation == "auto" and asset.context_prerequisite is False
    assert "orchestration" in bundle.select(["core"])
    assert not (BUNDLE / "skills/orchestration/agents/openai.yaml").exists()


@pytest.mark.contract(SKILL)
def test_managed_copy_and_projections_carry_no_prerequisite_or_explicit_only_setting(synced: Path) -> None:
    for copy in COPIES:
        data = (synced / copy).read_bytes()
        assert data == SOURCE.read_bytes(), copy
        assert b"DEVKIT:CONTEXT" not in data and b"disable-model-invocation" not in data, copy
    assert not (synced / ".agents/skills/orchestration/agents/openai.yaml").exists()


@pytest.mark.contract(SKILL)
def test_the_root_block_names_no_skill_and_keeps_docs_in_its_context_line(synced: Path) -> None:
    agents = (synced / "AGENTS.md").read_text()
    assert "orchestration" not in agents
    line = _context_line(synced)
    assert "`docs`" in line
    assert line.endswith("A skill without a context prerequisite needs no load.")


@pytest.mark.contract(SKILL)
def test_other_docs_assets_keep_their_context_requirement() -> None:
    bundle = load_bundle(BUNDLE)
    assert [a.id for a in bundle.assets if a.kind == "skill" and not a.context_prerequisite] == ["orchestration"]


@pytest.mark.contract(WORDING)
def test_the_description_names_its_triggers() -> None:
    assert_rule(_description(), "large or multi-part work", "the user asks to orchestrate")


@pytest.mark.contract(WORDING)
def test_the_stance_keeps_every_anchor_phrase() -> None:
    body = _body()
    stance = body[body.index("## Stance") :].lower()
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


def _workspace_skill_ids() -> set[str]:
    ids: set[str] = set()
    for manifest in PACKAGES.glob("*/src/**/bundle.toml"):
        ids |= {a.id for a in load_bundle(manifest.parent).assets if a.kind == "skill"}
    return ids


@pytest.mark.contract(WORDING)
def test_the_body_names_no_other_skill_spec_term_or_document_id() -> None:
    text = SOURCE.read_text()
    others = _workspace_skill_ids() - {"orchestration"}
    assert {"spec", "spec-orchestrate", "review"} <= others
    for skill in others:
        # A hyphenated id is unambiguous anywhere; a one-word id (such as `review`) is a skill name only in a
        # reference form, since the stance uses the ordinary word.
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
    body = _body()
    scope_at, stance_at = body.index("## Who orchestrates"), body.index("## Stance")
    assert scope_at < stance_at
    scope = body[scope_at:stance_at]
    for phrase in [
        "If another agent started you",
        "follow your assignment and contract",
        "make you split and dispatch work",
        "their limits bind over this stance",
    ]:
        assert phrase in scope, phrase
