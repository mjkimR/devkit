"""OS observations for synthetic process tables."""

import pytest
from devkit_agt.features.isolated_execution.repositories import runtime


@pytest.fixture
def absent_processes(monkeypatch):
    """The omitted processes and groups in these fixtures have exited."""

    def absent(pid, sig=0):
        assert sig == 0
        raise ProcessLookupError

    monkeypatch.setattr(runtime.os, "killpg", absent)
    monkeypatch.setattr(runtime.os, "getpgid", absent)
