"""``[tool.shared]``: what the table may hold and which paths a task sees."""

from __future__ import annotations

import tomllib

import pytest
from devkit_agt.features.shared import SharedConfigError, SharedPath, shared_config

VALID = '[tool.shared]\ntopics = ["files", "git"]\n[[tool.shared.paths]]\npath = "libs/core"\n'


def test_the_table_lists_topics_and_paths() -> None:
    config = shared_config(tomllib.loads(VALID + '[[tool.shared.paths]]\npath = "web/ui"\nfor = "web"\n'))
    assert config is not None
    assert config.topics == ("files", "git")
    assert config.paths == (SharedPath("libs/core"), SharedPath("web/ui", "web"))
    assert config.holding("web/ui/a.ts") == (SharedPath("web/ui", "web"),)
    assert config.holding("libs/core2/a.py") == ()


def test_no_table_is_no_configuration() -> None:
    assert shared_config({}) is None
    assert shared_config({"tool": {"docs": {}}}) is None


@pytest.mark.parametrize(
    ("directory", "seen"), [("web", True), ("web/pages/new", True), ("website", False), (".", False), ("api", False)]
)
def test_a_path_with_for_is_seen_below_that_directory_only(directory: str, seen: bool) -> None:
    assert SharedPath("web/ui", "web").visible_to(directory) is seen
    assert SharedPath("web/ui").visible_to(directory)


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("tool = 1", "expected a table"),
        ("[tool]\nshared = 1", "expected a table"),
        ("[tool.shared]\ntopics = []", "non-empty"),
        (VALID.replace('"git"', '"Git"'), "lowercase"),
        (VALID.replace('"git"', '"files"'), "repeats"),
        ('[tool.shared]\ntopics = ["files"]', "at least one"),
        (VALID.replace("topics", "limit = 1\ntopics"), "unknown keys"),
        (VALID + 'kind = "x"\n', "unknown keys"),
        (VALID.replace("libs/core", "../core"), "inside the workspace"),
        (VALID.replace("libs/core", "libs//core"), "inside the workspace"),
        (VALID.replace("path =", "for ="), "path must be"),
    ],
)
def test_a_malformed_table_is_refused(text: str, message: str) -> None:
    with pytest.raises(SharedConfigError, match=message):
        shared_config(tomllib.loads(text))
