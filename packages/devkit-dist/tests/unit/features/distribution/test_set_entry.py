"""Positional key insertion into ``.devkit/config.toml`` through tomlkit's public API only."""

import tomllib

import pytest
import tomlkit
from devkit_dist.features.distribution.services.installation.config_template import set_entry, set_table_entry


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("", "new = [1, 2]\n"),
        ("a = 1\n", "a = 1\nnew = [1, 2]\n"),
        ("a = 1", "a = 1\nnew = [1, 2]\n"),
        (
            "# c\na = 1  # t\n\n# [tool.x]\n# y = 2\n\n[t]\nb = 2\n",
            "# c\na = 1  # t\nnew = [1, 2]\n\n# [tool.x]\n# y = 2\n\n[t]\nb = 2\n",
        ),
        ("x = 1\n\n\n# trailing\n", "x = 1\nnew = [1, 2]\n\n\n# trailing\n"),
        ("# only comment\n", "new = [1, 2]\n# only comment\n"),
        ("[t]\nx = 1\n", "new = [1, 2]\n[t]\nx = 1\n"),
        ("a = 1\n[[aot]]\nx = 1\n[[aot]]\nx = 2\n", "a = 1\nnew = [1, 2]\n[[aot]]\nx = 1\n[[aot]]\nx = 2\n"),
        ("a.b = 1\nc = 2\n[t]\n", "a.b = 1\nc = 2\nnew = [1, 2]\n[t]\n"),
        ("[a]\nx=1\n[b]\ny=1\n[a.c]\nz=1\n", "new = [1, 2]\n[a]\nx=1\n[b]\ny=1\n[a.c]\nz=1\n"),
    ],
    ids=[
        "empty",
        "keys",
        "no-final-newline",
        "commented-table-after-keys",
        "trailing-comment",
        "only-comment",
        "only-tables",
        "array-of-tables",
        "dotted-key",
        "out-of-order-tables",
    ],
)
def test_a_new_top_level_key_goes_after_the_last_key_and_before_tables(before: str, after: str) -> None:
    doc = set_entry(tomlkit.parse(before), "new", [1, 2])

    assert tomlkit.dumps(doc) == after
    assert tomllib.loads(after) == doc.unwrap()


def test_an_existing_key_is_replaced_in_place() -> None:
    doc = tomlkit.parse("a = 1  # keep\nb = 2\n[t]\n")

    assert set_entry(doc, "a", 3) is doc
    assert tomlkit.dumps(doc) == "a = 3  # keep\nb = 2\n[t]\n"


@pytest.mark.parametrize(
    ("before", "after"),
    [
        (
            '[presets]\nfoo = "x"\n# [presets.c]\n\n[other]\n',
            '[presets]\nfoo = "x"\nnew = false\nn2 = "y"\n# [presets.c]\n\n[other]\n',
        ),
        ("[presets]\n", '[presets]\nnew = false\nn2 = "y"\n'),
        (
            "[presets]\n\n# c\n[presets.sub]\nx=1\n",
            '[presets]\nnew = false\nn2 = "y"\n\n# c\n[presets.sub]\nx=1\n',
        ),
        ("[presets.sub]\nx=1\n", '[presets]\nnew = false\nn2 = "y"\n[presets.sub]\nx=1\n'),
        (
            "[ presets ]  # hdr\nfoo = 1\n\n[other]\n",
            '[ presets ]  # hdr\nfoo = 1\nnew = false\nn2 = "y"\n\n[other]\n',
        ),
        (
            'presets.a = ["x"]\n[other]\n',
            'presets.a = ["x"]\npresets.new = false\npresets.n2 = "y"\n[other]\n',
        ),
        ("presets = {a = 1}\n", 'presets = {a = 1,new = false,n2 = "y"}\n'),
    ],
    ids=["keys", "empty-table", "sub-tables-after-comment", "only-sub-tables", "header-format", "dotted", "inline"],
)
def test_a_new_table_key_goes_after_the_last_key_and_keeps_every_other_line(before: str, after: str) -> None:
    doc = tomlkit.parse(before)
    for name, value in (("new", False), ("n2", "y")):
        doc = set_table_entry(doc, "presets", name, value)

    assert tomlkit.dumps(doc) == after
    assert tomllib.loads(after) == doc.unwrap()
