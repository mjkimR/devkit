"""Built-wheel consumer has no development package or lifecycle asset."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from distsupport.wheels import wheel_cache, workspace_wheels

ROOT = Path(__file__).resolve().parents[6]
DOCS_RULES = ROOT / "packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules"
DOCS_INSTRUCTIONS = DOCS_RULES.with_name("instructions")
# devkit-docs pins the CLI, devkit-agt and devkit-essential; workspace_wheels adds that runtime closure.
PACKAGES = ("packages/devkit-docs",)

__all__ = ["wheel_cache"]  # The session wheel cache fixture, shared by every xdist worker of the run.


def test_document_only_built_wheels(tmp_path: Path, wheel_cache: Path) -> None:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("DEVKIT_", "PYTHONPATH", "VIRTUAL_ENV"))}

    def run(*args: str, cwd: Path = tmp_path) -> str:
        result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, check=False)
        assert result.returncode == 0, result.stdout + result.stderr
        return result.stdout

    wheels = workspace_wheels(ROOT, PACKAGES, tmp_path / "wheels", cache=wheel_cache, env=env)
    venv = tmp_path / "venv"
    run("uv", "venv", str(venv))
    python = str(venv / "bin/python")
    run("uv", "pip", "install", "--python", python, *map(str, wheels))
    run(
        python,
        "-c",
        "from importlib.metadata import distributions; assert 'devkit-development' not in {d.metadata['Name'] for d in distributions()}",
    )
    consumer = tmp_path / "consumer"
    consumer.mkdir()
    run("git", "init", "-q", str(consumer))

    def cli(*args: str) -> str:
        return run(python, "-m", "devkit_dist", *args, "-w", str(consumer), cwd=consumer)

    cli("sync")
    guides = list((consumer / "docs").glob("*/*/README.md"))
    assert len(guides) == 6 and all("LOCAL.md" in guide.read_text() for guide in guides)
    assert not list((consumer / "docs").rglob("LOCAL.md"))
    starters = [path for path in (consumer / "docs").rglob("*") if path.is_file() and path not in guides]
    assert len(starters) == 13
    starter = consumer / "docs/README.md"
    assert starter in starters
    starter.write_text("# 프로젝트 문서\n")
    cli("sync")
    assert starter.read_text() == "# 프로젝트 문서\n"
    context = json.loads(cli("get-context", "docs"))
    shipped = {path.name for path in DOCS_INSTRUCTIONS.glob("*.md")}
    assert "living-spec-writing.md" in shipped
    assert {Path(item["path"]).name for item in context["instructions"]} == shipped
    assert not (consumer / ".devkit/managed/development").exists()
    assert not (consumer / ".agents/skills/spec").exists()
    assert not (consumer / ".agents/skills/adaptive-dev").exists()
    assert not (consumer / ".devkit/managed/docs/workflows").exists()
    # The generic development subagents arrive through the pinned essential bundle, without the development bundle.
    for name in ("role-worker", "scout", "reviewer", "implementer", "moonshot-designer"):
        assert (consumer / f".devkit/managed/essential/subagents/{name}.md").is_file(), name
    assert (consumer / ".devkit/managed/essential/orchestration.md").is_file()
    assert (consumer / ".devkit/managed/essential/moonshot.md").is_file()
    assert not (consumer / ".agents/skills/kit-moonshot").exists()
    assert not (consumer / ".devkit/managed/docs/subagents").exists()
    assert (consumer / ".devkit/managed/docs/roles/doc-writer.md").is_file()
    shipped_rules = {path.parent.name for path in DOCS_RULES.glob("*/rule.py")}
    assert {path.parent.name for path in (consumer / ".devkit/managed/docs/rules").glob("*/rule.py")} == shipped_rules
    receipt = json.loads((consumer / ".devkit/installation.json").read_text())
    assert '"spec"' not in json.dumps(receipt)
    assert '"development"' not in json.dumps(receipt)
    for kind, path, prefix in [
        ("design", "system/designs/core/DESIGN-sample/design.md", "DESIGN"),
        ("domain", "system/domain/core/DOMAIN-sample.md", "DOMAIN"),
        ("operations", "reference/operations/OPS-sample.md", "OPS"),
    ]:
        template = consumer / f".devkit/managed/docs/templates/{kind}.md"
        authored = (
            template.read_text()
            .replace("<slug>", "sample")
            .replace("<area>", "core")
            .replace("<word-led-lowercase-kebab-slug>", "sample")
            .replace("<Title>", "Sample")
            .replace("<English sentence stating the subject and boundary.>", "Sample formal role content.")
        )
        # Template body prompts are author guidance; keep frontmatter and H1, then one focused current explanation.
        heading = f"# [{prefix}-sample] Sample\n"
        assert heading in authored, authored
        authored = authored.split(heading, 1)[0] + heading + "\nCurrent example content.\n"
        frontmatter, body = authored.split("\n---\n", 1)
        values = [line.split(" #", 1)[0] for line in frontmatter.splitlines() if not line.startswith("#")]
        assert not [value for value in values if "<" in value], values
        assert "<" not in body, body
        target = consumer / "docs" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(authored)
        assert f"kind={kind}" in cli("docs", "resolve", f"{prefix}-sample")
        assert f"{prefix}-sample" in cli("docs", "list", kind)
        assert f"{prefix}-sample" in cli("docs", "search", "Sample", "--kind", kind, "--mode", "lexical")
    for args in [
        ("docs", "list"),
        ("docs", "resolve", "ARCH-01-introduction-and-goals"),
        ("docs", "refs", "ARCH-01-introduction-and-goals"),
        ("docs", "search", "architecture"),
        ("rules", "check"),
        ("sync", "--check"),
    ]:
        cli(*args)
    explain = cli("rules", "explain", "RULE-document-reference")
    assert "docs:living-spec-writing" in explain and ".devkit/managed/docs/instructions/" in explain

    assert json.loads(cli("config", "show"))["configuration"]["development"]["approach"] == "sdd"
    config = consumer / ".devkit/config.toml"
    config.write_text('schema = 1\n[development]\napproach = "adaptive-dev"\n')
    inspected = json.loads(cli("config", "show"))
    assert inspected["configuration"]["development"]["approach"] == "adaptive-dev"
    assert inspected["sources"]["development.approach"] == ".devkit/config.toml"
    cli("rules", "check")
    run("git", "config", "user.email", "test@example.com", cwd=consumer)
    run("git", "config", "user.name", "Test", cwd=consumer)
    run("git", "branch", "-M", "main", cwd=consumer)
    run("git", "add", ".", cwd=consumer)
    run("git", "commit", "-qm", "configure document-only adaptive-dev", cwd=consumer)
    started = json.loads(cli("worktree", "start", "dev-demo", "--format", "json"))
    # The retained CLI's result exposes the worktree path; it is a real installed consumer without a readiness provider.
    worktree = consumer.parent / "consumer-wt-dev-demo"
    assert worktree.is_dir(), started
    (worktree / "app.py").write_text("value = 1\n")
    run("git", "add", "app.py", cwd=worktree)
    run("git", "commit", "-qm", "implement adaptive-dev flow", cwd=worktree)
    prepared = json.loads(
        cli(
            "integration",
            "prepare",
            "dev-demo",
            "--format",
            "json",
        )
    )
    assert prepared["status"] == "prepared"
    assert prepared["verification"] == "not_started" and prepared["landed_sha"] is None
