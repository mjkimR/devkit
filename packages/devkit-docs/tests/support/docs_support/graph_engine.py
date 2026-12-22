"""The skip condition of tests that run the optional graph engine."""

from __future__ import annotations

import sqlite3

import pytest

# Only an old SQLite skips: the workspace installs the ``graph`` extra, so a missing GraphQLite is a failure.
ENGINE_SUPPORTED = sqlite3.sqlite_version_info >= (3, 45)
needs_engine = pytest.mark.skipif(not ENGINE_SUPPORTED, reason="GraphQLite requires SQLite 3.45+")
