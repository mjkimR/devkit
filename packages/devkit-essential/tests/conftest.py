"""Root fixtures for the devkit-essential tests: ``isolated_git`` strips inherited ``GIT_*`` variables."""

from __future__ import annotations

from coresupport.git import isolated_git as isolated_git
from coresupport.git import isolated_git_session as isolated_git_session
