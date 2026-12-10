from pathlib import Path

import pytest
from devkit_dist.base.errors import ConfigError
from devkit_dist.features.project.repositories.local_config import (
    LOCAL_CONFIG_PATH,
    merge_config,
    read_effective_config,
)
from devkit_dist.features.project.repositories.project import read_project_config
from devkit_dist.features.project.repositories.receipt import CONFIG_PATH


def project(tmp_path: Path, local: str = "", shared: str = "") -> Path:
    (tmp_path / ".devkit").mkdir(parents=True)
    (tmp_path / ".devkit/config.toml").write_text(shared)
    if local:
        (tmp_path / LOCAL_CONFIG_PATH).write_text(local)
    return tmp_path


def test_effective_provenance(tmp_path: Path) -> None:
    base = project(tmp_path, '[presentation]\nlanguage="ko"\n', '[presentation]\nlanguage="en"\n')
    config = read_effective_config(base)
    assert config.values["presentation"]["language"] == "ko"
    assert "mcp" not in config.values  # SPEC-remove-mcp AC-04: no runtime table of that name
    # SPEC-host-only-delivery-model AC-04: no execution table, not even a default.
    assert "execution" not in config.values and not any(key.startswith("execution.") for key in config.sources)
    assert config.sources["presentation.language"] == LOCAL_CONFIG_PATH
    assert read_project_config(base)["presentation"]["language"] == "en"
    (base / LOCAL_CONFIG_PATH).unlink()
    assert read_effective_config(base).sources["presentation.language"] == CONFIG_PATH
    assert read_effective_config(project(tmp_path / "plain")).sources["presentation.language"] == "default"


def test_no_shared_runtime_table_and_deprecated_tables_are_never_read(tmp_path: Path) -> None:
    """SPEC-cli-prune-dist AC-03, AC-04: no default ``shared.adapter``; a leftover table of any shape is left out."""
    plain = read_effective_config(project(tmp_path / "plain"))
    assert "shared" not in plain.values and not any(key.startswith("shared.") for key in plain.sources)
    base = project(
        tmp_path / "leftover",
        local='shared = "anything"\n',
        shared='maintenance = ["x"]\n[shared]\nadapter = 7\nnested = { a = 1 }\n',
    )
    config = read_effective_config(base)
    assert not {"maintenance", "shared"} & config.values.keys()
    assert not any(key.split(".")[0] in {"maintenance", "shared"} for key in config.sources)


@pytest.mark.parametrize(
    "text,code",
    [
        ("[rules]\nx=false", "CONFIG_LOCAL_KEY_FORBIDDEN"),
        ("[workflow]\nx=false", "CONFIG_LOCAL_KEY_FORBIDDEN"),
        ("agents=[]", "CONFIG_LOCAL_KEY_FORBIDDEN"),
        ('[subagents]\ndefault_level="deep"', "CONFIG_LOCAL_KEY_FORBIDDEN"),
        ('[bundles.style]\npreset="all"', "CONFIG_LOCAL_KEY_FORBIDDEN"),
        ("schema=2", "CONFIG_INVALID"),
        ("schema=true", "CONFIG_INVALID"),
        ('[execution]\nenvironment="local"', "CONFIG_LOCAL_KEY_FORBIDDEN"),  # SPEC-host-only-delivery-model AC-03
        ("[maintenance]\nbranch='x'", "CONFIG_LOCAL_KEY_FORBIDDEN"),  # SPEC-cli-prune-dist: shared alone passes
        ("[mcp]\nregister=false", "CONFIG_LOCAL_KEY_FORBIDDEN"),  # SPEC-remove-mcp AC-04
        ("[playbooks]\nlimit=true", "CONFIG_INVALID"),
        ("[playbooks]\nmin_score=true", "CONFIG_INVALID"),
        ("[playbooks]\nmin_similarity=2", "CONFIG_INVALID"),
        ("[bundles.style.variables]\nlanguage=[]", "CONFIG_INVALID"),
        ("[[", "CONFIG_INVALID"),
    ],
)
def test_validate_every_local_field(tmp_path: Path, text: str, code: str) -> None:
    root = project(tmp_path, text)
    with pytest.raises(ConfigError) as caught:
        read_effective_config(root)
    assert caught.value.code == code
    assert LOCAL_CONFIG_PATH in caught.value.target_files


@pytest.mark.parametrize("kind", ["directory", "symlink"])
def test_nonregular_local_input(tmp_path: Path, kind: str) -> None:
    root = project(tmp_path)
    path = root / LOCAL_CONFIG_PATH
    if kind == "directory":
        path.mkdir()
    else:
        path.symlink_to(root / ".devkit/config.toml")
    with pytest.raises(ConfigError):
        read_effective_config(root)


def test_recursive_merge_whole_array_replacement_and_type_refusal(tmp_path: Path) -> None:
    shared = {"a": {"x": 1, "y": ["a", "b"]}}
    assert merge_config(shared, {"a": {"y": ["c"]}}, path=tmp_path) == {"a": {"x": 1, "y": ["c"]}}
    assert shared["a"]["y"] == ["a", "b"]
    with pytest.raises(ConfigError):
        merge_config(shared, {"a": {"x": True}}, path=tmp_path)
