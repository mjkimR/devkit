"""Model family aliases and effort levels against the Codex models cache (AC-05, AC-06, AC-07)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from devkit.advisory import ArgumentError
from devkit_dispatch.features.codex.models.errors import CodexModelInvalidError
from devkit_dispatch.features.codex.repositories.models_cache import read_models
from devkit_dispatch.features.codex.services import models_cache
from devkit_dispatch.features.codex.services.models_cache import family_of


def resolve_model(model: str, effort: str, cache_path: Path) -> str:
    """Resolve ``model`` against the cache file as a run does: read the entries, then resolve."""
    return models_cache.resolve_model(model, effort, read_models(cache_path), cache_path)


@pytest.fixture
def cache(tmp_path: Path) -> Path:
    models = [
        {"slug": "gpt-8-astra", "visibility": "hide"},
        {"slug": "gpt-7-astra-preview", "visibility": "list"},
        {"slug": "gpt-6-astra", "visibility": "list", "priority": 1},
        {
            "slug": "gpt-6.2-astra",
            "visibility": "list",
            "priority": 5,
            "supported_reasoning_levels": [{"effort": "low"}, {"effort": "medium"}, {"effort": "high"}],
        },
        {"slug": "gpt-5.6-luna", "visibility": "list", "supported_reasoning_levels": ["ultra"]},
        {"slug": "gpt-6-luna", "visibility": "list", "supported_reasoning_levels": ["low", "medium", "high"]},
        {"slug": "gpt-6.10-terra", "visibility": "list"},
        {"slug": "gpt-6.9-terra", "visibility": "list"},
        {"slug": "gpt-6-sol", "visibility": "list"},
    ]
    path = tmp_path / "models_cache.json"
    path.write_text(json.dumps({"models": models}), encoding="utf-8")
    return path


def _write(tmp_path: Path, payload: object) -> Path:
    path = tmp_path / "models_cache.json"
    path.write_text(payload if isinstance(payload, str) else json.dumps(payload), encoding="utf-8")
    return path


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        ("astra", "gpt-6.2-astra"),
        ("ASTRA-LATEST", "gpt-6.2-astra"),
        ("Luna", "gpt-6-luna"),
        ("LUNA", "gpt-6-luna"),
        ("luna-latest", "gpt-6-luna"),
        ("terra", "gpt-6.10-terra"),
        ("sol", "gpt-6-sol"),
        ("gpt-6-astra", "gpt-6-astra"),
        ("gpt-8-astra", "gpt-8-astra"),
    ],
)
def test_an_alias_resolves_to_the_newest_listed_model_and_a_slug_stays(cache: Path, model: str, expected: str) -> None:
    assert resolve_model(model, "medium" if "luna" not in expected else "high", cache) == expected


@pytest.mark.parametrize(("alias", "concrete"), [("astra", "gpt-6-astra"), ("luna-latest", "gpt-6-luna")])
def test_a_cache_slug_named_like_an_alias_still_resolves_to_a_concrete_model(
    tmp_path: Path, alias: str, concrete: str
) -> None:
    cache = _write(
        tmp_path, {"models": [{"slug": alias, "visibility": "list"}, {"slug": concrete, "visibility": "list"}]}
    )
    for spelling in (alias, alias.upper()):
        assert resolve_model(spelling, "medium", cache) == concrete


def test_equal_versions_pick_the_lowest_priority_then_the_first_slug(tmp_path: Path) -> None:
    entries = [
        {"slug": "gpt-006-astra", "visibility": "list", "priority": 10},
        {"slug": "gpt-6-astra", "visibility": "list", "priority": 2},
        {"slug": "gpt-06-astra", "visibility": "list", "priority": 2},
    ]
    for order in (entries, entries[::-1]):
        assert resolve_model("astra", "high", _write(tmp_path, {"models": order})) == "gpt-06-astra"


def test_an_effort_outside_the_listed_levels_is_an_argument_error(cache: Path) -> None:
    with pytest.raises(ArgumentError) as caught:
        resolve_model("gpt-6-luna", "ultra", cache)
    assert caught.value.code == "ARGUMENT_INVALID"
    assert "low, medium, high" in " ".join(caught.value.details)
    # The alias is checked against the model it selects, not another member of its family.
    with pytest.raises(ArgumentError, match="gpt-6-luna"):
        resolve_model("luna", "ultra", cache)


def test_an_unlisted_slug_is_a_model_error_naming_the_available_models(cache: Path) -> None:
    with pytest.raises(CodexModelInvalidError) as caught:
        resolve_model("gpt-9-nonexistent", "high", cache)
    assert caught.value.code == "CODEX_MODEL_INVALID"
    assert "gpt-6-sol" in " ".join(caught.value.details)


def test_an_unavailable_family_reports_only_listed_models(tmp_path: Path) -> None:
    cache = _write(
        tmp_path,
        {
            "models": [
                {"slug": "luna", "visibility": "list"},
                {"slug": "gpt-6-luna", "visibility": "hide"},
                {"slug": "gpt-8-luna"},
                {"slug": "gpt-6-astra", "visibility": "list"},
                {"slug": "custom-model", "visibility": "list"},
            ]
        },
    )
    with pytest.raises(CodexModelInvalidError) as caught:
        resolve_model("luna", "medium", cache)
    listed = " ".join(caught.value.details)
    assert "gpt-6-astra" in listed and "custom-model" in listed
    assert "gpt-6-luna" not in listed and "gpt-8-luna" not in listed


@pytest.mark.parametrize("alias", ["astra", "luna-latest"])
def test_an_alias_without_a_cache_is_a_model_error(tmp_path: Path, alias: str) -> None:
    with pytest.raises(CodexModelInvalidError) as caught:
        resolve_model(alias, "medium", tmp_path / "missing.json")
    assert alias in caught.value.message and "concrete model slug" in (caught.value.fix or "")


def test_a_concrete_slug_without_a_cache_is_passed_as_given(tmp_path: Path) -> None:
    assert resolve_model("any-model", "high", tmp_path / "missing.json") == "any-model"


@pytest.mark.parametrize(
    "payload",
    ["{not json", "[]", '{"models": {"slug": "gpt-6-luna"}}', '{"other": []}', "null", '"text"'],
    ids=["unparseable", "array", "models-not-a-list", "no-models", "null", "string"],
)
@pytest.mark.parametrize("model", ["astra", "gpt-6-luna"])
def test_a_cache_that_is_not_a_models_list_is_a_model_error(tmp_path: Path, payload: str, model: str) -> None:
    with pytest.raises(CodexModelInvalidError):
        resolve_model(model, "high", _write(tmp_path, payload))


def test_an_empty_models_list_passes_a_slug_and_refuses_an_alias(tmp_path: Path) -> None:
    cache = _write(tmp_path, {"models": [{"no": "slug"}, "junk"]})
    assert resolve_model("gpt-6-luna", "high", cache) == "gpt-6-luna"
    with pytest.raises(CodexModelInvalidError):
        resolve_model("luna", "high", cache)


def test_family_of_reads_any_case_and_the_latest_suffix() -> None:
    assert [family_of(name) for name in ("Sol-Latest", "terra", "gpt-6-luna", "latest")] == ["sol", "terra", None, None]
