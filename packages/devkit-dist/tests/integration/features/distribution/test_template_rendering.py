"""Bundle templates render from the declared ``vars`` alone, canonically, with runtime evidence for personal values."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.errors import BundleError
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.bundles.templates import render_template
from devkit_dist.features.distribution.services.installation.inventory import desired_inventory
from devkit_dist.features.distribution.services.installation.local_render import LocalRenderStaleError
from devkit_dist.features.distribution.usecases.context import GetContext
from devkit_dist.features.distribution.usecases.status import get_project_status
from devkit_dist.features.distribution.usecases.sync import sync_project
from devkit_dist.features.project.repositories.receipt import parse_receipt
from distsupport.distribution import instruction, write_bundle


def setup(tmp_path: Path):
    item = write_bundle(
        tmp_path / "source",
        """schema=1
name="render"
version="0.1.0"
[variables.language]
type="string"
default="en"
[variables.title]
type="string"
default="Constitution"
[[assets]]
id="guide"
kind="instruction"
source="guide.md.jinja"
""",
        {
            "AGENTS.md.jinja": "{{ vars.title }}\n",
            "guide.md.jinja": instruction("guide", "Language {{ vars.language }}\n"),
        },
    )
    root = tmp_path / "project"
    (root / ".devkit").mkdir(parents=True)
    (root / ".devkit/config.toml").write_text('agents=[]\n[presets]\nrender="all"\n')
    return root, item


def test_canonical_render_context_status_and_idempotence(tmp_path: Path):
    root, item = setup(tmp_path)
    receipt = root / ".devkit/installation.json"
    sync_project(root, [item])
    canonical = receipt.read_bytes()
    assert "execution_environment" not in json.loads(canonical)
    assert GetContext().execute(root, "render").constitution == "Constitution\n"
    assert "Language en" in (root / ".devkit/managed/render/guide.md").read_text()
    assert get_project_status(root, [item]).ok
    assert not sync_project(root, [item]).actions
    sync_project(root, [item], locked=True)
    assert receipt.read_bytes() == canonical
    config = root / ".devkit/config.toml"
    config.write_text(config.read_text() + '[bundles.render.variables]\ntitle="Shared"\n')
    sync_project(root, [item])
    assert GetContext().execute(root, "render").constitution == "Shared\n"
    assert parse_receipt(receipt.read_bytes()) != parse_receipt(canonical)


def test_personal_evidence_guards_the_variables_digest(tmp_path: Path):
    root, item = setup(tmp_path)
    sync_project(root, [item])
    local = root / ".devkit/config.local.toml"
    local.write_text('[bundles.render.variables]\nlanguage="ko"\n')
    sync_project(root, [item])
    assert "Language ko" in (root / ".devkit/managed/render/guide.md").read_text()
    assert GetContext().execute(root, "render").constitution == "Constitution\n"
    local.write_text('[bundles.render.variables]\nlanguage="ja"\n')
    with pytest.raises(LocalRenderStaleError):
        GetContext().execute(root, "render")
    sync_project(root, [item])
    assert GetContext().execute(root, "render").constitution == "Constitution\n"
    assert "Language ja" in (root / ".devkit/managed/render/guide.md").read_text()


def test_execution_environment_is_an_undefined_input(tmp_path: Path):
    # SPEC-host-only-delivery-model AC-04: templates receive only the resolved ``vars`` mapping.
    undefined = r"template rendering failed: .*[Uu]ndefined"
    with pytest.raises(BundleError, match=undefined):
        render_template(b"{{ execution.environment }}", {"language": "en"}, "guide.md.jinja")
    with pytest.raises(BundleError, match="'execution' is undefined"):
        render_template(b"{{ execution }}", {"language": "en"}, "guide.md.jinja")
    assert render_template(b"{{ vars.language }}", {"language": "en"}, "guide.md.jinja") == b"en"
    root, item = setup(tmp_path)
    (item.bundle.root / "guide.md.jinja").write_text(instruction("guide", "{{ execution.environment }}\n"))
    with pytest.raises(BundleError, match=undefined):
        sync_project(root, [item])
    assert not (root / ".devkit/installation.json").exists()


def test_constitution_collision(tmp_path: Path):
    _root, item = setup(tmp_path)
    inv = desired_inventory([item], {"render": ["all"]}, [])
    assert inv.files[".devkit/managed/render/AGENTS.md"].data == b"Constitution\n"
    (item.bundle.root / "AGENTS.md").write_text("literal")
    with pytest.raises(BundleError, match="collide"):
        load_bundle(item.bundle.root)


@pytest.mark.parametrize("agents", [[], ["codex"], ["claude-code"], ["antigravity"]])
def test_common_subagent_template_validation_and_projection(tmp_path: Path, agents):
    from devkit_dist.features.distribution.usecases.override_commands import create_override

    contract = """---
role: reviewer
title: Reviewer
description: Checks changes.
hosts:
  codex:
    status: emulated
    sandbox_mode: read-only
  claude-code:
    status: native
    tools: [Read]
  antigravity: unsupported
---
Review {{ vars.subject }}.
"""
    item = write_bundle(
        tmp_path / "source",
        """schema=1
name="roles"
version="0.1.0"
[variables.subject]
type="string"
default="changes"
[[assets]]
id="reviewer"
kind="subagent"
source="reviewer.md.jinja"
""",
        {"reviewer.md.jinja": contract},
    )
    root = tmp_path / "project"
    (root / ".devkit").mkdir(parents=True)
    (root / ".devkit/config.toml").write_text(f'agents={json.dumps(agents)}\n[presets]\nroles="all"\n')
    sync_project(root, [item])
    output = root / ".devkit/managed/roles/reviewer.md"
    assert "Review changes." in output.read_text()
    create_override(root, [item], "roles:reviewer")
    raw = root / ".devkit/overrides/roles/reviewer.md.jinja"
    assert "{{ vars.subject }}" in raw.read_text()
    raw.write_text(contract.replace("Review", "Inspect"))
    sync_project(root, [item])
    assert "Inspect changes." in output.read_text()
    before = output.read_bytes()
    raw.write_text(contract.replace("role: reviewer", "role: wrong"))
    with pytest.raises(BundleError):
        sync_project(root, [item])
    assert output.read_bytes() == before


def test_constitution_personal_variables_remain_forbidden(tmp_path: Path):
    from devkit_dist.features.distribution.services.installation.local_render import LocalRenderForbiddenError

    root, item = setup(tmp_path)
    (item.bundle.root / "AGENTS.md.jinja").write_text("{{ vars.title }} {{ vars.language }}")
    sync_project(root, [item])
    (root / ".devkit/config.local.toml").write_text('[bundles.render.variables]\nlanguage="ko"\n')
    with pytest.raises(LocalRenderForbiddenError):
        sync_project(root, [item])


@pytest.mark.parametrize("directory", [False, True])
def test_seed_templates_render_once(tmp_path: Path, directory: bool):
    source = "seed" if directory else "seed.md.jinja"
    target = "docs" if directory else "docs/guide.md"
    item = write_bundle(
        tmp_path / "source",
        f'''schema=1
name="seeds"
version="0.1.0"
[variables.language]
type="string"
default="en"
[[assets]]
id="seed"
kind="document"
source="{source}"
seeded=true
target="{target}"
''',
        {"seed/guide.md.jinja" if directory else source: "{{ vars.language }}\n"},
    )
    root = tmp_path / "project"
    (root / ".devkit").mkdir(parents=True)
    config = root / ".devkit/config.toml"
    config.write_text('agents=[]\n[presets]\nseeds="all"\n')
    sync_project(root, [item])
    assert (root / "docs/guide.md").read_text() == "en\n"
    config.write_text(config.read_text() + '[bundles.seeds.variables]\nlanguage="ko"\n')
    sync_project(root, [item])
    assert (root / "docs/guide.md").read_text() == "en\n"  # Seed ownership stays with the user.


def test_copied_source_preserves_constitution_template(tmp_path: Path):
    import shutil

    from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle

    _root, item = setup(tmp_path)
    unpacked = tmp_path / "unpacked"
    shutil.copytree(item.bundle.root, unpacked)
    assert (unpacked / "AGENTS.md.jinja").is_file()
    assert not (unpacked / "AGENTS.md").exists()
    restored = InstalledBundle("content", "0.1.0", load_bundle(unpacked))
    for title in ("Constitution", "Charter"):
        inventory = desired_inventory([restored], {"render": ["all"]}, [], variables={"render": {"title": title}})
        assert inventory.files[".devkit/managed/render/AGENTS.md"].data == f"{title}\n".encode()
