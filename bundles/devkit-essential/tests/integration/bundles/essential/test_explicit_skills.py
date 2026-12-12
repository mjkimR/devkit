"""The five skills of ``essential:skills`` are self-contained, and the explicit-only ones say so.

Each skill resolves its references and roles relative to its own ``SKILL.md``, runs in a repository without
``.devkit/`` (every devkit path or command it names is conditional) and names only subagents the bundle ships.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from distsupport.guidance import assert_rule, blocks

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
SKILLS = ("orchestrate", "decision-brief", "code-sweep", "review-triage", "polish-skill")
EXPLICIT = ("decision-brief", "review-triage", "polish-skill")
SUBAGENTS = {"role-worker", "scout", "reviewer", "implementer", "moonshot"}
MAX_BYTES = 12288
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
FORBIDDEN = ("agentkit", "setup-scripts", "disable-model-invocation", "polish-doc")
USER_PATH = re.compile(r"/Users/|/home/|~/|\$HOME\b|%USERPROFILE%")
LINK = re.compile(r"\]\(([^)#:]+)\)")
DEVKIT_MENTION = re.compile(r"\.devkit/|`devkit ")
# A condition that names devkit itself: the clause after if/when/where/unless reaches `.devkit/` or `devkit`.
DEVKIT_CONDITION = re.compile(r"\b(if|when|where|unless)\b[^.;:]*?(\.devkit/|\bdevkit\b)")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
# Sections whose heading states the devkit condition for every block under it: a bundle is installed only by devkit.
CONDITIONAL_HEADINGS = {
    "code-sweep/references/docs-drift.md": "## 3. checks where the docs or spec bundles are installed"
}
SELF_CONTAINED = "CAP-DIST-essential-bundle#self-contained-skills"
DECISION_BRIEF = "CAP-DIST-essential-bundle#decision-brief"
REVIEW_TRIAGE = "CAP-DIST-essential-bundle#review-triage"
POLISH_SKILL = "CAP-DIST-essential-bundle#polish-skill"


def _files(skill: str) -> list[Path]:
    return sorted(path for path in (BUNDLE / "skills" / skill).rglob("*") if path.is_file())


def _skill(skill: str) -> str:
    return (BUNDLE / "skills" / skill / "SKILL.md").read_text()


def _sections(text: str) -> list[tuple[str, str]]:
    """``(heading, body)`` pairs, split at every Markdown heading outside fenced code."""
    parts: list[tuple[str, list[str]]] = [("", [])]
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        if not fenced and re.match(r"#{1,6} ", line):
            parts.append((line.lower(), []))
        else:
            parts[-1][1].append(line)
    return [(heading, "\n".join(body)) for heading, body in parts]


def _workspace_skill_ids() -> set[str]:
    ids: set[str] = set()
    for manifest in MANIFESTS:
        ids |= {a.id for a in load_bundle(manifest.parent).assets if a.kind == "skill"}
    return ids


@pytest.mark.contract(SELF_CONTAINED)
@pytest.mark.parametrize("skill", SKILLS)
def test_every_file_is_small_and_free_of_repository_specifics(skill: str) -> None:
    for path in _files(skill):
        data = path.read_bytes()
        assert len(data) <= MAX_BYTES, path
        text = data.decode()
        for word in FORBIDDEN:
            assert word not in text, (path, word)
        assert not USER_PATH.search(text), path
        assert not DOC_ID.search(text), path


@pytest.mark.contract(SELF_CONTAINED)
@pytest.mark.parametrize("skill", SKILLS)
def test_every_reference_and_role_is_linked_relative_to_the_skill(skill: str) -> None:
    root = BUNDLE / "skills" / skill
    linked = set(LINK.findall(_skill(skill)))
    local = {p.relative_to(root).as_posix() for p in _files(skill) if p.parent.name in ("references", "roles")}
    assert local <= linked, local - linked
    for path in _files(skill):
        for target in LINK.findall(path.read_text()):
            assert (path.parent / target).is_file(), (path, target)


@pytest.mark.contract(SELF_CONTAINED)
@pytest.mark.parametrize("skill", SKILLS)
def test_every_devkit_path_or_command_is_conditional(skill: str) -> None:
    root = BUNDLE / "skills"
    for path in _files(skill):
        pinned = CONDITIONAL_HEADINGS.get(path.relative_to(root).as_posix())
        sections = _sections(path.read_text())
        if pinned:
            assert pinned in {heading for heading, _ in sections}, (path, pinned)
        for heading, body in sections:
            if heading == pinned:
                continue
            for block in blocks(body):
                _assert_devkit_sentences_are_conditional(path, block)


def _assert_devkit_sentences_are_conditional(path: Path, block: str) -> None:
    """Each sentence naming a devkit path or command states a devkit condition or is the ``otherwise`` of one."""
    conditioned = False
    for sentence in SENTENCE_END.split(block):
        conditioned = conditioned or bool(DEVKIT_CONDITION.search(sentence))
        if DEVKIT_MENTION.search(sentence):
            otherwise = conditioned and sentence.startswith("otherwise")
            assert DEVKIT_CONDITION.search(sentence) or otherwise, (path, sentence)


@pytest.mark.contract(SELF_CONTAINED)
@pytest.mark.parametrize("skill", SKILLS)
def test_only_bundled_subagents_and_no_other_skill_are_named(skill: str) -> None:
    others = _workspace_skill_ids() - set(SKILLS)
    assert {"spec", "spec-orchestrate", "discovery"} <= others
    for path in _files(skill):
        text = path.read_text()
        assert set(re.findall(r"`([\w-]+)` subagent", text)) <= SUBAGENTS, path
        for other in others:
            # A hyphenated id is unambiguous anywhere; a one-word id is a skill name only in a reference form.
            forms = [rf"`{re.escape(other)}`", rf"[/$]{re.escape(other)}\b", rf"skills/{re.escape(other)}\b"]
            if "-" in other:
                forms.append(rf"(?<![\w-]){re.escape(other)}(?![\w-])")
            for form in forms:
                assert not re.search(form, text), (path, other, form)


@pytest.mark.contract(DECISION_BRIEF, REVIEW_TRIAGE, POLISH_SKILL)
@pytest.mark.parametrize("skill", EXPLICIT)
def test_each_explicit_skill_runs_only_on_explicit_invocation(skill: str) -> None:
    text = _skill(skill)
    head, body = text.split("---\n", 2)[1:]
    description = " ".join(head.split())
    assert "Use only when the user explicitly invokes" in description, skill
    assert_rule(body, "run only when the user explicitly invokes this skill")


@pytest.mark.contract(DECISION_BRIEF)
def test_decision_brief_ships_a_skill_local_challenger_role() -> None:
    assert (BUNDLE / "skills/decision-brief/roles/challenger.md").is_file()
    assert_rule(_skill("decision-brief"), "`role-worker`", "[roles/challenger.md](roles/challenger.md)", "role file")


@pytest.mark.contract(POLISH_SKILL)
def test_polish_skill_creates_its_scratch_directory_with_mktemp() -> None:
    assert_rule(_skill("polish-skill"), "`<scratch>`", "`mktemp -d`", "create it once per run")


@pytest.mark.contract(POLISH_SKILL)
def test_polish_skill_applies_the_authoring_rules_only_when_that_bundle_is_installed() -> None:
    assert_rule(
        _skill("polish-skill"),
        "if the repository holding the skill has the `authoring` bundle installed",
        "agent-asset-writing.md",
        "otherwise use [review-checklist.md](references/review-checklist.md) alone",
    )


@pytest.mark.contract(POLISH_SKILL)
def test_polish_skill_edits_no_managed_or_projected_copy() -> None:
    assert_rule(
        _skill("polish-skill"),
        "if the repository has `.devkit/`",
        "`.devkit/managed/`",
        "projected skill root",
        "`.claude/skills/`",
        "`.agents/skills/`",
        "edit nothing",
        "source bundle or `devkit override`",
    )
