"""The lookup of the reference finds an answer that no feature adopts yet (SPEC-decision-review AC-09)."""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

FEATURE = "CAP-SHOP-orders"
RECORD = "global/intent/late-cancellation"
FILES = {
    # The feature declares another subject, and its rule cites another decision.
    f"docs/behavior/capabilities/shop/{FEATURE}.md": f"""---
id: {FEATURE}
title: Orders
summary: Orders of the shop.
area: shop
status: active
---
# [{FEATURE}] Orders

1. **Order form**: The form MUST ask for an address (`ADR-order-form`).

Subject: order-form
Scope: all
Choice: #order-form
Basis: `ADR-order-form` names the fields.
""",
    "docs/decisions/records/2026-01/20260101-order-form.md": """---
id: ADR-order-form
title: Fields of the order form
summary: The form asks for an address.
status: accepted
---
# [ADR-order-form] Fields of the order form
""",
    # What a session writes for a lasting answer: the ADR and the record, without adoption lines in the feature.
    "docs/decisions/records/2026-01/20260102-late-cancellation.md": """---
id: ADR-late-cancellation
title: Free late cancellation
summary: A customer may cancel an order late without a fee.
status: accepted
---
# [ADR-late-cancellation] Free late cancellation
""",
    "docs/direction/intents/shop/late-cancellation.md": """---
title: Free late cancellation
summary: Read before charging for a cancellation.
---
# Free late cancellation

Subject: cancellation
Owning area: shop
Scope: all
Choice: #priority
Basis: `ADR-late-cancellation` settles the priority.

## Priority

Trust comes before the fee.
""",
}


def _commands() -> list[str]:
    """The `devkit docs` commands of the lookup section, in reading order."""
    section = raw("context/settled-decisions.md").split("\n## Find what bears on the work\n", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"`uv run devkit (docs [^`]+)`", " ".join(section.split()))


def _run(root: Path, command: str) -> dict[str, Any]:
    values = {"<ID>": FEATURE, "<topic>": "cancellation fee"}
    for placeholder, value in values.items():
        command = command.replace(placeholder, value)
    words = [word for word in shlex.split(command) if word != "--text"]
    result = CliRunner().invoke(cli, [*words, "--format", "json", "-w", str(root)])
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)


@pytest.fixture
def shop(tmp_path: Path) -> Path:
    for name, body in FILES.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
    (tmp_path / ".devkit").mkdir()
    (tmp_path / ".devkit/config.toml").write_text("")
    return tmp_path


def _owners(result: dict[str, Any]) -> set[str]:
    return {item["owner"].split("#")[0] for item in result["items"]}


@pytest.mark.contract("CAP-HARN-agent-guidance#decisions-before-choices")
def test_the_commands_reach_a_record_that_no_feature_adopts(shop: Path) -> None:
    owner, search, everything = (
        next(command for command in _commands() if marker in command)
        for marker in ("choices --owner", "docs search", "choices --all-namespaces")
    )
    assert _owners(_run(shop, owner)) == {FEATURE}
    assert "ADR-late-cancellation" in [hit["id"] for hit in _run(shop, search)["hits"]]
    assert RECORD in _owners(_run(shop, everything))


def test_the_steps_go_on_while_the_choice_is_open_and_list_everything_only_before_a_question() -> None:
    section = raw("context/settled-decisions.md")
    assert_rule(section, "leave a choice open", "docs search", "also if you found decisions on other questions")
    assert_rule(
        section,
        "an owner lists only what it adopts",
        "before you ask the user about the choice",
        "docs choices --all-namespaces --limit 0",
        "`<root>/intent/<key>`",
    )
