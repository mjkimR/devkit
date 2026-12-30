"""The ``orchestrate-codex`` bundle: its manifest and the clauses its shipped skill must state.

The skill ships as the Antigravity variant only. Its text resolves the global devkit tool, calls only ``devkit codex``,
grants the run its writable roots on launch and resume, relays every user decision verbatim, leaves the workspace to
the run, guards its host and cites no document of this repository.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

from devkit_dist.features.distribution.services.bundles import load_bundle
from distsupport.guidance import assert_rule, blocks

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_dispatch/bundles/orchestrate_codex/bundle"
SKILL_DIR = BUNDLE / "skills/orchestrate-codex"
SKILL = SKILL_DIR / "SKILL.md"
MAX_BYTES = 12288
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
FORBIDDEN = ("agentkit", "setup-scripts", "disable-model-invocation", ".devkit/")
USER_PATH = re.compile(r"/Users/|/home/|~/|\$HOME\b|%USERPROFILE%")
LINK = re.compile(r"\]\(([^)#:]+)\)")
CODE = re.compile(r"```.*?```|`[^`\n]+`", re.DOTALL)
# A devkit invocation in code: the executable (bare, a placeholder or a path, optionally quoted) and its subcommand.
INVOCATION = re.compile(r"(?:<devkit>|\bdevkit\"?)\s+([a-z][\w-]*)")


def _files() -> list[Path]:
    return sorted(path for path in SKILL_DIR.rglob("*") if path.is_file())


def _body() -> str:
    return SKILL.read_text().split("---\n", 2)[2]


def test_the_manifest_ships_one_user_invoked_antigravity_skill() -> None:
    bundle = load_bundle(BUNDLE)
    assert bundle.name == "orchestrate-codex"
    assert bundle.auto_select is False
    assert bundle.default_preset == "all"
    (asset,) = bundle.assets
    assert (asset.id, asset.kind) == ("orchestrate-codex", "skill")
    assert asset.sources == (("antigravity", "skills/orchestrate-codex"),)
    assert asset.invocation == "user"
    assert asset.context_prerequisite is False
    assert asset.global_eligible is True
    raw = tomllib.loads((BUNDLE / "bundle.toml").read_text())
    assert bundle.version == raw["version"]
    assert raw["schema"] == 1
    assert "auto_select" not in raw
    (entry,) = raw["assets"]
    assert "source" not in entry
    assert entry["variants"] == {"antigravity": "skills/orchestrate-codex"}


def test_every_file_is_small_and_free_of_repository_specifics() -> None:
    for path in _files():
        data = path.read_bytes()
        assert len(data) <= MAX_BYTES, path
        text = data.decode()
        for word in FORBIDDEN:
            assert word not in text, (path, word)
        assert not USER_PATH.search(text), path
        assert not DOC_ID.search(text), path


def test_every_reference_is_linked_relative_to_the_skill() -> None:
    linked = set(LINK.findall(SKILL.read_text()))
    references = {p.relative_to(SKILL_DIR).as_posix() for p in _files() if p.parent.name == "references"}
    assert references == {"references/continue.md"}
    assert references <= linked, references - linked
    for path in _files():
        for target in LINK.findall(path.read_text()):
            assert (path.parent / target).is_file(), (path, target)


def test_the_body_opens_with_the_antigravity_host_guard() -> None:
    body = _body()
    assert blocks(body)[1].startswith("host guard: this skill is for the antigravity lead only")
    assert_rule(body, "run it only when the user explicitly invokes this skill")
    assert_rule(
        body,
        "cannot run a background command, wait for its completion and resume it",
        "stop with a host-mismatch report",
        "dispatch nothing",
        "for example, `run_command`",
    )


def test_the_global_tool_is_resolved_once_and_serves_codex() -> None:
    body = _body()
    assert_rule(body, "resolve the global devkit tool once", '"$(uv tool dir --bin)/devkit"')
    assert_rule(body, "serves `codex`", '"<abs>/devkit" codex --help')
    assert_rule(body, "if the path is missing or the check fails, stop", "install the global devkit tool")
    install = " ".join(body.split("uv tool install", 1)[1].split("`", 1)[0].split())
    for member in ("devkit-dist", "devkit-agt", "devkit-essential", "devkit-dispatch"):
        assert f"'<{member} requirement>'" in install
    assert_rule(body, "literal absolute path in place of `<devkit>`", "every later `devkit codex` command")
    assert_rule(body, "call no devkit command other than `devkit codex`")


def test_every_devkit_invocation_is_devkit_codex() -> None:
    for path in _files():
        invoked = {match for code in CODE.findall(path.read_text()) for match in INVOCATION.findall(code)}
        assert invoked == {"codex"}, (path, invoked)


def test_launch_and_resume_grant_the_git_common_directory_and_the_uv_cache() -> None:
    body = _body()
    assert_rule(body, "every `workspace-write` launch and resume", "`--add-dir`")
    assert_rule(body, "git common directory of `--cd`", "rev-parse --path-format=absolute --git-common-dir")
    assert_rule(body, "uv cache directory", "`uv cache dir`")
    assert_rule(body, "every path the user granted earlier in this dispatch")
    assert_rule(body, "further path", "only after the user grants that path")
    assert_rule(body, "a `read-only` dispatch passes no `--add-dir`")
    commands = [block for block in blocks(body) if block.startswith("```bash")]
    assert [c.split()[2:4] for c in commands] == [["codex", "run"], ["codex", "resume"]]
    for command in commands:
        assert '--add-dir "/absolute/git-common-dir"' in command, command
        assert '--add-dir "/absolute/uv-cache-dir"' in command, command
        assert "--model" in command and "--effort" in command, command


def test_the_brief_carries_the_codex_run_clauses() -> None:
    body = _body()
    assert_rule(body, "start with `$kit-orchestrate`", "keep every clause below")
    assert_rule(body, "work under this repository's own agent instructions", "agents.md")
    assert_rule(body, "make only the commits those instructions or this request call for", "never push or publish")
    assert_rule(body, "where the repository's workflow offers execution modes, run in `direct` mode")
    assert_rule(body, "end your turn, instead of deciding", "belongs to the user", "with its options")
    assert_rule(body, "every operation your sandbox refuses", "name the operation, its target and the reason")
    assert_rule(body, "name the worktree and the head commit that hold your result")


def test_the_brief_keeps_the_review_sentence_and_drops_the_retired_defaults() -> None:
    body = _body()
    assert_rule(body, "independent read-only review of your result", "its own review stages")
    assert "do not commit" not in body.lower()


def test_user_decisions_are_relayed_and_resumed_verbatim() -> None:
    body = _body()
    assert_rule(body, "present it to the user verbatim with its options", "do not answer")
    assert_rule(body, "resume the run with the user's decision verbatim")
    assert_rule(body, "no path grant resolves", "network access, a push, a pull request", "blocker")
    assert_rule(body, "for a blocker, resume with the user's report of the outcome", "performed or declined")
    assert_rule(body, "never decides a question, approval or gate that belongs to the user")


def test_the_lead_leaves_the_workspace_to_the_run() -> None:
    body = _body()
    assert_rule(body, "never edits a file and never runs a git write", "dispatched workspace")
    assert_rule(body, "name the worktree and head the run reported")


def test_the_skill_never_passes_worktree() -> None:
    for path in _files():
        for block in blocks(path.read_text()):
            if "--worktree" in block:
                assert "never pass `--worktree`" in block, (path, block)
    assert_rule(_body(), "never pass `--worktree`")
