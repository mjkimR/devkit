from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest


@pytest.mark.skipif(sqlite3.sqlite_version_info < (3, 45), reason="GraphQLite requires SQLite 3.45+")
def test_graph_extra_loads_in_sqlite() -> None:
    import graphqlite

    with closing(sqlite3.connect(":memory:")) as db:
        graphqlite.load(db)
        (result,) = db.execute("SELECT cypher(?)", ("RETURN 1 AS x",)).fetchone()
        assert json.loads(result) == [{"x": 1}]


def test_ordinary_lookup_does_not_import_graphqlite(workspace: Path) -> None:
    # Start with a clean module cache even when the engine tests ran first.
    script = """
import sys
from devkit_docs.cli import cli

cli.main(["list", "-w", sys.argv[1]], standalone_mode=False)
assert "graphqlite" not in sys.modules
"""
    subprocess.run([sys.executable, "-c", script, str(workspace)], check=True)
