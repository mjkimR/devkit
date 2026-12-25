"""The installed command keeps warnings inside JSON under strict mode."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from docs_support.types import Write


def test_choices_module(workspace: Path, write: Write) -> None:
    write(
        "docs/behavior/capabilities/core/CAP-C-x.md",
        "---\nid: CAP-C-x\n---\nSubject: test\nOwning area: none\nScope: mode\nChoice: #keep\n"
        "Basis: Local discretion\nApplies: CAP-C-missing\n\n1. **Keep**: Work stays local.\n",
    )
    result = subprocess.run(
        [sys.executable, "-m", "devkit_dist", "docs", "choices", "--owner", "CAP-C-x", "--format", "json", "--strict"],
        cwd=workspace,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 1 and not result.stderr, result
    payload = json.loads(result.stdout)
    assert payload["items"][0]["owner"] == "CAP-C-x#keep"
    assert payload["notices"][0]["code"] == "DOCS_CHOICES_INCOMPLETE"
