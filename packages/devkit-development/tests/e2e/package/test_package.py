"""The package wiring: the ``development`` bundle and the ``devkit spec`` command group, as devkit sees them."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tomllib
from importlib.metadata import entry_points
from pathlib import Path

from click.testing import CliRunner
from devkit_dist.cli import COMMANDS
from devkit_dist.cli import cli as devkit_cli
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_docs.features.documents import DocumentIndex
from spec_support import bundle_text

ROOT = Path(__file__).resolve().parents[3]
BUNDLE = ROOT / "src/devkit_spec/bundles/development/bundle"
RULES = (
    "RULE-document-reference",
    "RULE-id-convention",
    "RULE-spec-format",
    "RULE-traceability-link",
    "RULE-task-coverage",
    "RULE-spec-lifecycle",
    "RULE-reconcile-contract",
    "RULE-code-entrypoints",
    "RULE-proposal-boundaries",
    "RULE-document-summary",
)
# The instructions holding each rule's judgment (``related``); the other rules declare none.
RELATED = {
    "RULE-document-reference": ("docs:living-spec-writing",),
    "RULE-id-convention": ("docs:living-spec-writing",),
    "RULE-traceability-link": ("docs:living-spec-writing",),
    "RULE-spec-lifecycle": ("docs:living-spec-writing",),
    "RULE-task-coverage": ("docs:contract-authoring",),
}
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def test_the_bundle_loads_with_a_version_never_exceeding_the_package_version() -> None:
    """A bundle advances only on its own change, so it may trail but never lead its wheel."""
    bundle = load_bundle(BUNDLE)  # load_bundle enforces X.Y.Z
    assert bundle.name == "development" and not bundle.auto_select and bundle.default_preset == "core"
    assert bundle.preset_names == ["all", "core"]
    assert bundle.select(["core"]) == bundle.select(["all"])
    assert {"spec", "adaptive-dev", "steer", "roles", "adaptive-roles"} <= bundle.select(["core"])
    package_version = PYPROJECT["project"]["version"]
    assert tuple(map(int, bundle.version.split("."))) <= tuple(map(int, package_version.split(".")))


def test_the_entry_points_are_installed() -> None:
    for group, entries in PYPROJECT["project"]["entry-points"].items():
        for name, target in entries.items():
            (installed,) = entry_points(group=group, name=name)
            assert installed.dist and installed.dist.name == "devkit-development"
            assert installed.value == target
    (bundle,) = entry_points(group="devkit.bundles", name="development")
    assert not entry_points(group="devkit.bundles", name="spec")
    assert not entry_points(group="devkit.bundles", name="adaptive-dev")
    (adaptive,) = entry_points(group="devkit.commands", name="adaptive")
    assert adaptive.value == "devkit_adaptive.cli:cli"
    (command,) = entry_points(group="devkit.commands", name="spec")
    (template,) = entry_points(group="devkit.config_template", name="spec")
    assert not entry_points(group="devkit.integration.readiness", name="spec")
    (post_finish,) = entry_points(group="devkit.post_finish", name="spec")
    assert (bundle.value, command.value, template.value, post_finish.value) == (
        "devkit_spec.bundles.development",
        "devkit_spec.cli:cli",
        "devkit_spec.features.policy.services.config:template",
        "devkit_spec.features.delivery.usecases.cleanup:after_finish",
    )


def test_spec_is_not_a_built_in_devkit_command() -> None:
    assert "spec" not in COMMANDS  # a built-in name would shadow the plugin


def test_devkit_mounts_the_spec_group() -> None:
    result = CliRunner().invoke(devkit_cli, ["spec", "--version"])
    assert (result.exit_code, result.output) == (0, f"[VERSION: devkit-spec {PYPROJECT['project']['version']}]\n")


def _devkit(*args: str) -> subprocess.CompletedProcess[str]:
    env = {key: value for key, value in os.environ.items() if not key.startswith("DEVKIT_")}
    return subprocess.run(
        [sys.executable, "-m", "devkit_dist", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def test_devkit_add_deploys_the_pair_and_its_rules_run(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    result = _devkit("sync", "-w", str(tmp_path))
    assert result.returncode == 0, result.stderr
    assert (tmp_path / ".devkit/managed/docs/instructions/contract-authoring.md").is_file()
    deployed = tmp_path / ".devkit/managed/development"
    assert not deployed.exists()
    result = _devkit("add", "development", "-w", str(tmp_path))
    assert result.returncode == 0, result.stderr
    for entry in ("spec", "adaptive-dev", "steer"):
        assert (deployed / "skills" / entry / "SKILL.md").is_file()
    doc = tmp_path / "docs/behavior/capabilities/core/CAP-CORE-a.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("---\nid: CAP-CORE-a\nstatus: active\n---\nSee `UC-missing`.\n", encoding="utf-8")
    check = _devkit("rules", "check", "-w", str(tmp_path))
    assert check.returncode == 1, check.stderr
    assert "RULE-document-reference" in check.stdout and "no document has the ID UC-missing" in check.stdout
    for rule in RULES:
        explain = _devkit("rules", "explain", rule, "-w", str(tmp_path))
        assert explain.returncode == 0 and f"# [{rule}] " in explain.stdout, explain.stderr
        refs = RELATED.get(rule, ())
        for ref in refs:
            name = ref.split(":", 1)[1]
            line = f"[RELATED: {ref} kind=instruction path=.devkit/managed/docs/instructions/{name}.md]"
            assert line in explain.stdout, explain.stdout
        assert explain.stdout.count("[RELATED: ") == len(refs), explain.stdout


def test_devkit_config_template_writes_the_spec_tables(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    result = _devkit("config", "template", "-w", str(tmp_path))
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["notices"] == []
    assert {"tool.spec", "tool.docs.namespaces", "tool.spec.scope"} <= set(payload["added"])
    text = (tmp_path / ".devkit/config.toml").read_text(encoding="utf-8")
    assert (
        '# [tool.spec]\n#   worktree = "auto"  # "auto" | "required";' in text and "# [[tool.docs.namespaces]]" in text
    )
    assert tomllib.loads(text) == {"schema": 1}  # every line it wrote is a comment


def test_the_docs_skeleton_is_opt_in_and_passes_the_rules(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    assert _devkit("sync", "-w", str(tmp_path)).returncode == 0
    assert not (tmp_path / "docs").exists()
    added = _devkit("add", "docs:docs-skeleton", "-w", str(tmp_path))
    assert added.returncode == 0, added.stderr
    assert (tmp_path / "docs/system/architecture/ARCH-01-introduction-and-goals.md").is_file()
    assert (tmp_path / "docs/reference/background/glossary.yaml").is_file()
    assert (
        "| Term | Definition | Owner | Avoid | Code identifiers |"
        in (tmp_path / "docs/reference/background/glossary.md").read_text()
    )
    index = DocumentIndex.load(tmp_path)
    assert not index.problems, index.problems
    for source in (bundle_text.DOCS / "seed/docs/system/architecture").glob("ARCH-*.md"):
        assert index.resolve(source.stem).path == f"docs/system/architecture/{source.name}"
    existing = tmp_path / "docs/system/architecture/ARCH-01-introduction-and-goals.md"
    customized = existing.read_text(encoding="utf-8") + "\nProject-owned content.\n"
    existing.write_text(customized, encoding="utf-8")
    synced = _devkit("sync", "-w", str(tmp_path))
    assert synced.returncode == 0, synced.stderr
    assert existing.read_text(encoding="utf-8") == customized
    check = _devkit("rules", "check", "-w", str(tmp_path))
    assert check.returncode == 0, check.stdout


def test_roadmap_template_and_guidance_are_packaged() -> None:
    # The docs bundle's milestone template is tested in devkit-docs; the roadmap catalog ships in the development bundle only.
    backlog = bundle_text.text("skills/spec/references/backlog.md")
    selection = bundle_text.text("skills/spec-next/references/next-work.md")
    assert "--decomposed-from" in backlog and "[milestone completion](milestone-completion.md)" in backlog
    assert "all namespaces and history" in selection
    assert "complete milestone set" in selection and "_archive/work/roadmap/" in selection
    assert "ls-tree -r --name-only <sha>" in selection and "show <sha>:<path>" in selection
    assert not (bundle_text.DOCS / "skills/spec/references/roadmap-catalog.md").exists()
