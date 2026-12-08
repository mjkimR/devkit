from __future__ import annotations

from pathlib import Path

import pytest
from coresupport.git import isolated_git as isolated_git
from coresupport.git import isolated_git_session as isolated_git_session
from viewer_fixtures import MakeRepo, repo_factory


@pytest.fixture
def make_repo(tmp_path: Path) -> MakeRepo:
    return repo_factory(tmp_path)
