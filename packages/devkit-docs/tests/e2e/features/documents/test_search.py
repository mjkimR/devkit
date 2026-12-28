"""AC-04. Replay the exact ID fixture through the installed docs command."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from docs_support.types import Write


@pytest.mark.contract("CAP-DOCS-document-search#pinning")
@pytest.mark.parametrize("output_format", ["text", "json"])
def test_independent_id_pins_the_trim_guide(workspace: Path, write: Write, output_format: str) -> None:
    symptom = "feet shift between frames"
    for identifier, title in (("CAP-DEMO-jitter", symptom), ("CAP-DEMO-trim", "sprite trim offset")):
        write(
            f"docs/behavior/capabilities/demo/{identifier}.md",
            f"---\nid: {identifier}\ntitle: {title}\nstatus: active\n---\n",
        )

    def search(*args: str) -> str:
        command = [sys.executable, "-m", "devkit_dist", "docs", "search", *args, "--mode", "lexical"]
        result = subprocess.run(
            [*command, "--format", output_format], cwd=workspace, capture_output=True, text=True, check=False
        )
        assert result.returncode == 0 and not result.stderr, result
        return result.stdout

    original = search(symptom, "--limit", "5")
    joined = search(symptom, "CAP-DEMO-trim", "--limit", "5")
    independent = search(symptom, "--query", "CAP-DEMO-trim", "--limit", "1", "--explain")

    if output_format == "json":
        assert [hit["id"] for hit in json.loads(original)["hits"]] == ["CAP-DEMO-jitter"]
        ranked = json.loads(joined)["hits"]
        assert [hit["id"] for hit in ranked] == ["CAP-DEMO-jitter", "CAP-DEMO-trim"]
        assert all(not hit["pinned"] for hit in ranked)
        payload = json.loads(independent)
        assert payload["mode"] == "lexical" and not payload["notices"]
        assert payload["queries"] == [
            {"query": symptom, "expanded": symptom, "vote": 1},
            {"query": "CAP-DEMO-trim", "expanded": "CAP-DEMO-trim", "vote": 2},
        ]
        (trim,) = payload["hits"]
        assert trim["id"] == "CAP-DEMO-trim" and trim["pinned"] is True and trim["score"] is None
        assert trim["pins"] == [{"ordinal": 2, "reason": "id"}]
        assert trim["contributions"] == [{"ordinal": 2, "rank": 1}]
    else:
        _, jitter = original.splitlines()
        assert jitter.startswith("[HIT: CAP-DEMO-jitter score=") and " pinned=no " in jitter
        _, first, second = joined.splitlines()
        assert first.startswith("[HIT: CAP-DEMO-jitter score=3.0323 pinned=no ")
        assert second.startswith("[HIT: CAP-DEMO-trim score=1.3930 pinned=no ")
        header, one, two, hit, *evidence = independent.splitlines()
        assert header == f'[SEARCH: query="{symptom}" mode=lexical count=1]'
        assert one == f'[QUERY: ordinal=1 query="{symptom}" expanded="{symptom}" vote=1]'
        assert two == "[QUERY: ordinal=2 query=CAP-DEMO-trim expanded=CAP-DEMO-trim vote=2]"
        assert hit.startswith("[HIT: CAP-DEMO-trim score=- pinned=yes ")
        assert sorted(evidence) == ["[CONTRIBUTION: ordinal=2 rank=1]", "[PIN: ordinal=2 reason=id]"]
