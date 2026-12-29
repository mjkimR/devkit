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


def test_choice_pages_and_graph_schema_are_independent_of_graphqlite(workspace: Path, write: Write) -> None:
    parents = {
        "cart": ("access", "price"),
        "access": ("common",),
        "price": ("common",),
        "common": ("d",),
        "d": ("e",),
        "e": ("f",),
        "f": (),
        "stock": (),
    }
    for name, targets in parents.items():
        paths = 'paths: ["src/**"]\n' if name in {"cart", "stock"} else ""
        links = "".join(f"Advances: global/intent/{target}\n" for target in targets)
        write(
            f"docs/direction/intents/sales/{name}.md",
            f"---\ntitle: {name}\nsummary: Sales\n{paths}---\n"
            f"Subject: {name}\nOwning area: none\nScope: all\nChoice: #priority\nBasis: Owner\n\n"
            f"## Situation\nCheckout\n\n## Priority\n{name}\n\n## Left open\nMeans\n\n"
            f"## Ask first\nExceptions\n\n## Examples\nCustomer\n\n## Purpose\n{links}",
        )
    script = """
import sys
if sys.argv[1] == "present":
    import graphqlite
else:
    sys.modules["graphqlite"] = None
from devkit_dist.cli import cli
for offset in ("0", "1"):
    cli.main(["docs", "choices", "--mode", "adaptive", "--path", "src/cart.py",
              "--limit", "1", "--offset", offset, "--format", "json"], standalone_mode=False)
cli.main(["docs", "graph", "schema", "--format", "json"], standalone_mode=False)
"""
    outputs = []
    for state in ("present", "absent"):
        result = subprocess.run(
            [sys.executable, "-c", script, state], cwd=workspace, text=True, capture_output=True, check=True
        )
        assert not result.stderr
        outputs.append(result.stdout)
    assert outputs[0] == outputs[1]
    cart, stock, schema = map(json.loads, outputs[0].splitlines())
    assert cart["total"] == 2 and cart["items"][0]["subject"] == "cart"
    assert not cart["consumers"] and not cart["notices"]
    assert [(edge["child"], edge["parent"]) for edge in cart["purposes"]] == sorted(
        (f"global/intent/{child}", f"global/intent/{parent}")
        for child, targets in parents.items()
        for parent in targets
    )
    assert stock["items"][0]["subject"] == "stock" and not stock["purposes"]
    assert schema["labels"] == ["Document", "Unresolved", "Interaction", "ContentItem", "Step"]
    assert "ADVANCES" not in schema["relationships"]


def test_choice_batch_strict_exits_and_distinct_causes(workspace: Path) -> None:
    missing = {"owner": "CAP-C-missing"}
    rows = [missing, {"area": "documents"}, missing, {"owner": "CAP-C-other"}]
    command = [sys.executable, "-m", "devkit_dist", "docs", "choices", "--batch", json.dumps(rows)]
    result = subprocess.run([*command, "--strict", "--format", "json"], cwd=workspace, capture_output=True, check=False)
    assert result.returncode == 1 and not result.stderr
    data = json.loads(result.stdout)
    assert [row["exit_code"] for row in data["results"]] == [1, 0, 1, 1]
    assert [notice["positions"] for notice in data["notices"]] == [[1, 3], [4]]
    assert all(notice["code"] == "DOCS_CHOICES_INCOMPLETE" for notice in data["notices"])
    text = subprocess.run(command, cwd=workspace, capture_output=True, check=True, text=True)
    assert text.stdout.count("[PAGE: total=0") == 4
    assert text.stderr.count("[WARN]") == 2 and "requests=1,3" in text.stderr
