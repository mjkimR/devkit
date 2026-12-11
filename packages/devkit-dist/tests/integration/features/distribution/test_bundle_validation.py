"""Load-time validation: ``bundle validate`` and discovery reject what a sync for any agent would reject."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import yaml
from devkit_dist.features.distribution.models.errors import BundleError
from devkit_dist.features.distribution.services.bundles import Bundle, load_bundle
from devkit_dist.features.distribution.services.bundles.manifest import RESERVED_SKILL_IDS
from devkit_dist.features.distribution.services.bundles.subagents import read_contract, render_projection
from devkit_dist.features.distribution.services.installation import playbook_skill, workflow_skill

HEADER = 'schema = 1\nname = "team"\nversion = "0.1.0"\n'
INSTRUCTION = "---\nname: guide\ndescription: Read first.\n---\nBody.\n"
PLAYBOOK = "---\nname: recover\ndescription: Recover a replica.\n---\nSteps.\n"
CONTRACT = """---
role: {role}
title: Reviewer
description: Reviews a change.
hosts:
  claude-code: native
  codex: native
  antigravity: native
---
Prompt.
"""


def write(root: Path, manifest: str, files: dict[str, str]) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    (root / "bundle.toml").write_text(HEADER + manifest)
    return root


def load(root: Path, manifest: str, files: dict[str, str]) -> Bundle:
    return load_bundle(write(root, manifest, files))


SUBAGENT_VARIANT = '[[assets]]\nid = "rev"\nkind = "subagent"\n[assets.variants]\n'


@pytest.mark.parametrize(
    ("variant", "files"),
    [
        ('codex = "native/rev.md"', {"native/rev.md": "x\n"}),
        ('claude-code = "native/rev.toml"', {"native/rev.toml": "x = 1\n"}),
        ('codex = "native/d"', {"native/d/a.toml": "x = 1\n", "native/d/b.toml": "y = 1\n"}),
    ],
)
def test_subagent_variant_must_be_one_native_file(tmp_path: Path, variant: str, files: dict[str, str]) -> None:
    with pytest.raises(BundleError, match=r"rev/native/\S+: the \S+ subagent variant must be one \.(toml|md) file"):
        load(tmp_path / "b", SUBAGENT_VARIANT + variant + "\n", files)


def test_native_subagent_variants_load(tmp_path: Path) -> None:
    bundle = load(
        tmp_path / "b",
        SUBAGENT_VARIANT + 'codex = "native/rev.toml"\nclaude-code = "native/rev.md"\n',
        {"native/rev.toml": "x = 1\n", "native/rev.md": "---\nname: rev\n---\nPrompt.\n"},
    )
    assert bundle.assets[0].sources == (("claude-code", "native/rev.md"), ("codex", "native/rev.toml"))


@pytest.mark.parametrize("manifest_key", ['source = "skills/s"', '[assets.variants]\nclaude-code = "skills/s"'])
def test_skill_frontmatter_is_checked_against_its_source(tmp_path: Path, manifest_key: str) -> None:
    # The context prerequisite goes after the frontmatter; an unclosed block fails here, naming the source.
    with pytest.raises(BundleError, match=r"^s/skills/s/SKILL\.md: .*never closed"):
        load(
            tmp_path / "b",
            f'[[assets]]\nid = "s"\nkind = "skill"\n{manifest_key}\n',
            {"skills/s/SKILL.md": "---\nname: s\n"},
        )


@pytest.mark.parametrize("skill_id", sorted(RESERVED_SKILL_IDS))
def test_generated_entry_skill_ids_are_reserved(tmp_path: Path, skill_id: str) -> None:
    assert {playbook_skill.NAME, workflow_skill.NAME} == RESERVED_SKILL_IDS
    with pytest.raises(BundleError, match=f"{skill_id}: skill id is reserved"):
        load(
            tmp_path / "b",
            f'[[assets]]\nid = "{skill_id}"\nkind = "skill"\nsource = "skills/p"\n'
            '[[assets]]\nid = "pb"\nkind = "playbook"\nsource = "pb.md"\n',
            {"skills/p/SKILL.md": "# P\n", "pb.md": PLAYBOOK},
        )


def test_contract_must_name_every_agent(tmp_path: Path) -> None:
    contract = CONTRACT.format(role="rev").replace("  antigravity: native\n", "")
    with pytest.raises(BundleError, match=r"rev/c\.md: hosts must name every agent; missing \['antigravity'\]") as info:
        load(tmp_path / "b", '[[assets]]\nid = "rev"\nkind = "subagent"\nsource = "c.md"\n', {"c.md": contract})
    assert info.value.fix is not None and "status: unsupported" in info.value.fix


def test_shared_skill_directory_variants_must_be_identical(tmp_path: Path) -> None:
    manifest = '[[assets]]\nid = "s"\nkind = "skill"\n[assets.variants]\ncodex = "a"\nantigravity = "b"\n'
    with pytest.raises(BundleError, match=r"codex and antigravity skill variants .* must be identical"):
        load(tmp_path / "differ", manifest, {"a/SKILL.md": "# A\n", "b/SKILL.md": "# B\n"})
    with pytest.raises(BundleError, match="must be identical"):
        load(tmp_path / "extra", manifest, {"a/SKILL.md": "# A\n", "b/SKILL.md": "# A\n", "b/x.sh": "x\n"})
    root = write(tmp_path / "mode", manifest, {"a/SKILL.md": "# A\n", "b/SKILL.md": "# A\n"})
    (root / "b/SKILL.md").chmod(0o755)
    with pytest.raises(BundleError, match="must be identical"):
        load_bundle(root)
    same = load(tmp_path / "same", manifest, {"a/SKILL.md": "# A\n", "b/SKILL.md": "# A\n"})
    assert dict(same.assets[0].sources) == {"antigravity": "b", "codex": "a"}


@pytest.mark.parametrize(
    ("kind", "files"),
    [
        ("instruction", {"a.md": INSTRUCTION, "b.md": INSTRUCTION}),
        ("playbook", {"a.md": PLAYBOOK, "b.md": PLAYBOOK}),
        ("rule", {"a.md": "A = 1\n", "b.md": "B = 1\n"}),
        ("workflow", {"a.md": "---\nid: a\nstages: [x]\n---\n", "b.md": "---\nid: b\nstages: [x]\n---\n"}),
        ("document", {"a.md": "a\n", "b.md": "b\n"}),
    ],
)
def test_variants_are_only_for_projected_kinds(tmp_path: Path, kind: str, files: dict[str, str]) -> None:
    with pytest.raises(BundleError, match=f"only skill and subagent assets declare variants; a {kind} asset"):
        load(
            tmp_path / "b",
            f'[[assets]]\nid = "x"\nkind = "{kind}"\n[assets.variants]\ncodex = "a.md"\nclaude-code = "b.md"\n',
            files,
        )


@pytest.mark.parametrize("target", ["vendor/x/.git/hooks/post-checkout", "vendor/.GIT/config", ".Git/x"])
def test_seeded_target_never_enters_a_git_directory(tmp_path: Path, target: str) -> None:
    with pytest.raises(BundleError, match="target may not be under devkit, Git"):
        load(
            tmp_path / "b",
            f'[[assets]]\nid = "h"\nkind = "document"\nseeded = true\nsource = "hook"\ntarget = "{target}"\n',
            {"hook": "#!/bin/sh\n"},
        )


def test_workflow_ids_are_unique_within_a_bundle(tmp_path: Path) -> None:
    flow = "---\nid: same\nstages: [a]\n---\n"
    with pytest.raises(BundleError, match="wb: workflow id 'same' is already declared by asset wa"):
        load(
            tmp_path / "b",
            '[[assets]]\nid = "wa"\nkind = "workflow"\nsource = "w/a.md"\n'
            '[[assets]]\nid = "wb"\nkind = "workflow"\nsource = "w/b.md"\n',
            {"w/a.md": flow, "w/b.md": flow},
        )


def test_deeply_nested_manifest_is_invalid(tmp_path: Path) -> None:
    root = tmp_path / "b"
    root.mkdir()
    (root / "bundle.toml").write_text("x = " + "[" * 5000 + "]" * 5000 + "\n")
    with pytest.raises(BundleError, match=r"cannot read bundle\.toml"):
        load_bundle(root)


@pytest.mark.skipif(os.geteuid() == 0, reason="root reads unreadable files")
def test_unreadable_source_is_invalid_and_names_the_bundle(tmp_path: Path) -> None:
    root = write(
        tmp_path / "b",
        '[[assets]]\nid = "guide"\nkind = "instruction"\nsource = "guide.md"\n',
        {"guide.md": INSTRUCTION},
    )
    (root / "guide.md").chmod(0)
    try:
        with pytest.raises(BundleError, match=r"guide: cannot read source guide\.md") as info:
            load_bundle(root)
    finally:
        (root / "guide.md").chmod(0o644)
    assert info.value.target_files == (str(root.resolve()),)


def test_bundle_errors_name_the_bundle_directory(tmp_path: Path) -> None:
    root = write(tmp_path / "b", '[[assets]]\nid = "x"\nkind = "document"\nsource = "missing.md"\n', {})
    with pytest.raises(BundleError, match=r"source missing or nonregular: missing\.md") as info:
        load_bundle(root)
    assert info.value.target_files == (str(root.resolve()),)
    # The manifest instead of its directory: say what a source is.
    with pytest.raises(BundleError, match=r"bundle source must be a directory containing bundle\.toml") as info:
        load_bundle(root / "bundle.toml")
    assert info.value.target_files == (str((root / "bundle.toml").resolve()),)


@pytest.mark.parametrize("role", ["null", "true", "no"])
def test_projected_name_is_a_yaml_string(role: str) -> None:
    contract = read_contract(CONTRACT.format(role=f'"{role}"').encode(), "x", role)
    for agent in ("claude-code", "antigravity"):
        rendered = render_projection(agent, contract, "p")
        assert rendered is not None
        assert yaml.safe_load(rendered.decode().split("---\n")[1])["name"] == role


@pytest.mark.parametrize("kind", ["rule", "gate"])
def test_plugin_assets_must_be_package_directories(tmp_path: Path, kind: str) -> None:
    manifest = f'[[assets]]\nid = "p"\nkind = "{kind}"\nsource = "plugins/p.py"\n'
    with pytest.raises(BundleError, match=f"a {kind} asset's source must be a plugin package directory") as info:
        load(tmp_path / "file", manifest, {"plugins/p.py": "X = 1\n"})
    assert info.value.fix is not None and "plugins/p/" in info.value.fix

    package = f'[[assets]]\nid = "p"\nkind = "{kind}"\nsource = "plugins/p"\n'
    bundle = load(
        tmp_path / "dir",
        package,
        {"plugins/p/main.py": "from .helpers import X\n", "plugins/p/helpers.py": "X = 1\n", "plugins/p/p.md": "# P\n"},
    )
    assert dict(bundle.assets[0].sources) == {"common": "plugins/p"}


@pytest.mark.parametrize(
    ("files", "problem"),
    [
        ({"p/guide.md": "# only a guide\n", "p/tests/test_x.py": ""}, "contains no Python module"),
        ({"p/my-helper.py": ""}, "not an importable module name"),
        ({"p/a.py": "", "p/a/__init__.py": ""}, "both define module a"),
        ({"p/a.py": "", "p/a/b.py": ""}, "both define module a"),
    ],
)
def test_plugin_package_modules_must_be_importable(tmp_path: Path, files: dict[str, str], problem: str) -> None:
    with pytest.raises(BundleError, match=problem):
        load(tmp_path / "b", '[[assets]]\nid = "p"\nkind = "rule"\nsource = "p"\n', files)


def test_global_eligible_is_declared_by_skills_and_subagents(tmp_path: Path) -> None:
    bundle = load(
        tmp_path / "b",
        '[[assets]]\nid = "s"\nkind = "skill"\nsource = "skills/s"\nglobal_eligible = true\n'
        '[[assets]]\nid = "rev"\nkind = "subagent"\nsource = "c.md"\nglobal_eligible = true\n'
        '[[assets]]\nid = "plain"\nkind = "skill"\nsource = "skills/plain"\n',
        {"skills/s/SKILL.md": "# S\n", "skills/plain/SKILL.md": "# P\n", "c.md": CONTRACT.format(role="rev")},
    )
    assert {asset.id: asset.global_eligible for asset in bundle.assets} == {"s": True, "rev": True, "plain": False}


@pytest.mark.parametrize(
    ("kind", "files"),
    [("instruction", {"a.md": INSTRUCTION}), ("document", {"a.md": "a\n"})],
)
def test_global_eligible_is_only_for_skills_and_subagents(tmp_path: Path, kind: str, files: dict[str, str]) -> None:
    with pytest.raises(BundleError, match="x: only skill and subagent assets declare global_eligible") as info:
        load(tmp_path / "b", f'[[assets]]\nid = "x"\nkind = "{kind}"\nsource = "a.md"\nglobal_eligible = true\n', files)
    assert info.value.code == "BUNDLE_INVALID"


def test_global_eligible_must_be_a_boolean(tmp_path: Path) -> None:
    with pytest.raises(BundleError, match="s: global_eligible must be a boolean") as info:
        load(
            tmp_path / "b",
            '[[assets]]\nid = "s"\nkind = "skill"\nsource = "skills/s"\nglobal_eligible = "yes"\n',
            {"skills/s/SKILL.md": "# S\n"},
        )
    assert info.value.code == "BUNDLE_INVALID"


def test_bundle_validate_reports_a_misplaced_global_eligible(tmp_path: Path) -> None:
    from click.testing import CliRunner
    from distsupport.distribution import cli

    root = write(
        tmp_path / "b",
        '[[assets]]\nid = "x"\nkind = "document"\nsource = "a.md"\nglobal_eligible = true\n',
        {"a.md": "a\n"},
    )
    result = CliRunner().invoke(cli, ["bundle", "validate", str(root)])
    assert result.exit_code == 2, result.output
    assert (
        "BUNDLE_INVALID" in result.output and "only skill and subagent assets declare global_eligible" in result.output
    )
