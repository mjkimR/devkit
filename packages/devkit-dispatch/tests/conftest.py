"""Root fixtures of the devkit-dispatch tests.

``isolated_git`` strips inherited ``GIT_*`` variables; ``codex_stub`` installs a stub Codex executable, a models cache
and a state directory under the test's temporary directory and points ``devkit codex`` at them.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from coresupport.git import isolated_git as isolated_git
from coresupport.git import isolated_git_session as isolated_git_session
from dispatchsupport.codex import CodexStub


@pytest.fixture
def codex_stub(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CodexStub:
    return CodexStub.install(tmp_path, monkeypatch)
