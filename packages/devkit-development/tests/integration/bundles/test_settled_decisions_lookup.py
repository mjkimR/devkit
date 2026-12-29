"""The lookup of the reference finds an answer that no feature adopts yet (SPEC-decision-review AC-09)."""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from devkit_dist.features.search.models.errors import ModelNotFoundError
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
    "docs/direction/decisions/2026-01/20260101-order-form.md": """---
id: ADR-order-form
title: Fields of the order form
summary: The form asks for an address.
status: accepted
---
# [ADR-order-form] Fields of the order form
""",
    # What a session writes for a lasting answer: the ADR and the record, without adoption lines in the feature.
    "docs/direction/decisions/2026-01/20260102-late-cancellation.md": """---
id: ADR-late-cancellation
title: Free late cancellation
summary: A customer may cancel an order late without a fee.
status: accepted
---
# [ADR-late-cancellation] Free late cancellation

## Decision

The owner allows late cancellation without a fee.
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
Choice: #situation
Basis: `ADR-late-cancellation` settles the priority.

## Situation

An order is cancelled after the deadline, except after dispatch.

## Priority

Trust comes before the fee.
""",
}


def _commands() -> list[str]:
    """The `devkit docs` commands of the lookup section, in reading order."""
    section = raw("context/settled-decisions.md").split("\n## Find what bears on the work\n", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"`uv run devkit (docs [^`]+)`", " ".join(section.split()))


def _run(root: Path, command: str) -> dict[str, Any]:
    values = {"<ID>": FEATURE}
    for placeholder, value in values.items():
        command = command.replace(placeholder, value)
    words = shlex.split(command)
    if "--format" in words:
        assert words.pop(words.index("--format") + 1) == "json"
        words.remove("--format")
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
    owner, decisions, everything = (
        next(command for command in _commands() if marker in command)
        for marker in ("choices --owner", "list decision", "choices --all-namespaces")
    )
    assert _owners(_run(shop, owner)) == {FEATURE}
    assert "ADR-late-cancellation" in [doc["id"] for doc in _run(shop, decisions)["documents"]]
    assert RECORD in _owners(_run(shop, everything))


def test_full_metadata_is_only_a_last_resort_and_not_a_text_dump() -> None:
    section = raw("context/settled-decisions.md")
    assert_rule(section, "leave a choice open", "docs list decision", "last resort", "gaps", "verifying absence")
    assert_rule(
        section,
        "before you ask the user",
        "only what it adopts",
        "skip only step 6",
        "always check originals and exceptions",
    )
    assert_rule(section, "choices --all-namespaces", "--offset", "only relevant sources", "`<root>/intent/<key>`")
    assert all("--limit 0" not in command and "--text" not in command for command in _commands())
    assert_rule(section, "another package", "--namespace <name>", "list and choice queries")
    assert section.index("docs list --file") < section.index("docs show") < section.index("docs list decision")


def test_optional_file_discovery_keeps_authority_and_source_checks_with_the_caller() -> None:
    guide = raw("context/settled-decisions.md")
    lookup = guide.split("## Find what bears on the work")[1].split("\n## ", 1)[0]
    combined = next(command for command in _commands() if "--path" in command)
    assert shlex.split(combined) == [
        "docs",
        "choices",
        "--owner",
        "<ID>",
        "--mode",
        "adaptive",
        "--path",
        "src/cart.py",
        "--path",
        "tests/test_cart.py",
    ]
    assert_rule(lookup, "you can use", combined, "per relevant mode", "neither grants authority or adoption")
    assert_rule(lookup, "without a mode", "package refinement", "choices --owner <ID> --mode adaptive")
    assert_rule(lookup, "originals", "exact project passage", "current links", "that mode", "within its grant")
    assert_rule(lookup, "planned link", "cannot support a current limit")
    assert_rule(lookup, "Situation", "Basis", "exclusions", "originals and exceptions")
    assert_rule(guide, "Host or current activity worker", "Scouts directly", "open question", "no intermediary")
    assert_rule(guide, "adaptive development", "recommendations", "except for", "Read project Steering")
    assert lookup.index("choices --subject") < lookup.index(combined) < lookup.index("graph paths")
    assert lookup.index("graph paths") < lookup.index("list decision")


@pytest.mark.contract("CAP-HARN-agent-guidance#supplementary-search")
@pytest.mark.parametrize("asset", ["context/settled-decisions.md", "skills/spec-plan/SKILL.md", "roles/scout.md"])
@pytest.mark.parametrize("available", [False, True])
def test_decision_lookup_never_searches_or_loads_a_model(shop: Path, asset: str, available: bool) -> None:
    guide = raw(asset)
    assert_rule(guide, "keyword or embedding search", "even on retry")
    assert "docs search" not in guide and "`rg`" not in guide
    missing = None if available else ModelNotFoundError("absent")
    with (
        patch("devkit_dist.features.search.services.index.load_embedder", side_effect=missing) as loader,
        patch("devkit_docs.features.documents.usecases.search.SearchIndex") as index,
    ):
        # 환불 at checkout has no word overlap with the decision. A missing owner prompts paged metadata.
        by_file, decisions = (
            next(command for command in _commands() if marker in command) for marker in ("list --file", "list decision")
        )
        assert not _run(shop, by_file.replace("<path>", "src/checkout.py"))["documents"]
        pages = [_run(shop, decisions + f" --history --limit 1 --offset {offset}") for offset in range(2)]
        assert [page["total"] for page in pages] == [2, 2]
        assert {page["documents"][0]["id"] for page in pages} == {"ADR-order-form", "ADR-late-cancellation"}
        assert all("summary" in page["documents"][0] for page in pages)
        # Retry after discovering the owner. Its choices leave tooltip focus open.
        lookup = next(command for command in _commands() if "choices --owner" in command)
        assert _owners(_run(shop, lookup)) == {FEATURE}
        assert not _run(shop, "docs choices --subject tooltip-focus")["items"]
        index.assert_not_called()
        loader.assert_not_called()


@pytest.mark.parametrize("skill", ["spec-specify", "spec-sync"])
def test_living_spec_overlap_and_impact_follow_exact_links(skill: str) -> None:
    guide = raw(f"skills/{skill}/SKILL.md")
    assert "docs list --file" in guide and "docs refs <ID> --direction in" in guide
    assert "docs search" not in guide


@pytest.mark.parametrize("area", ["shop", "none"])
def test_a_miss_before_a_brief_reaches_an_unknown_subject_without_listing_everything(shop: Path, area: str) -> None:
    record = shop / "docs/direction/intents/shop/late-cancellation.md"
    record.write_text(record.read_text().replace("Owning area: shop", f"Owning area: {area}"))
    owner, by_area = (
        next(command for command in _commands() if marker in command)
        for marker in ("choices --owner", "choices --area")
    )
    assert {item["subject"] for item in _run(shop, owner)["items"]} == {"order-form"}
    assert (RECORD in _owners(_run(shop, by_area.replace("<area>", "shop")))) == (area == "shop")
    # The summary, situation and basis identify the decision without a subject key or an adoption line.
    (candidate,) = (shop / "docs/direction/intents").rglob("*.md")
    assert candidate == record
    _, metadata, body = candidate.read_text().split("---", 2)
    assert "summary: Read before charging for a cancellation." in metadata
    assert "after the deadline, except after dispatch" in body.split("## Situation")[1]
    basis = body.split("Basis: `ADR-")[1].split("`")[0]
    (source,) = (shop / "docs/direction/decisions").rglob(f"*-{basis}.md")
    assert "late cancellation without a fee" in source.read_text()
    assert_rule(
        raw("context/settled-decisions.md"),
        "before briefing",
        "without a pending question",
        "choices --area",
        "direction/intents/",
        "area-free",
        "Situation",
        "Basis",
    )


def test_a_later_page_and_a_missing_basis_cannot_be_ignored(shop: Path) -> None:
    command = next(cmd for cmd in _commands() if "choices --area" in cmd).replace("<area>", "shop")
    first = _run(shop, command + " --limit 1")
    assert first["total"] > len(first["items"]) == 1
    assert first["items"][0]["owner"] == f"{RECORD}#priority"
    later = _run(shop, command + " --offset 1")
    situation = next(item for item in later["items"] if item["owner"] == f"{RECORD}#situation")
    assert "except after dispatch" in (shop / situation["path"]).read_text().split("## Situation")[1]
    source = shop / "docs/direction/decisions/2026-01/20260102-late-cancellation.md"
    source.rename(shop / "missing.md")
    assert "ADR-late-cancellation" in str(_run(shop, command)["notices"])
    guide = raw("context/settled-decisions.md")
    assert_rule(
        guide,
        "finish relevant pages",
        "hidden history",
        "stale citations",
        "read the source directly",
        "owner, source, replacement or page",
        "preserve the commitment",
        "verified scope",
        "sources checked",
    )
    assert_rule(guide, "original clause", "--supersedes --direction in", "outside a partial replacement")


def test_the_brief_distinguishes_entry_exceptions_and_scopes_a_negative() -> None:
    guide = raw("context/settled-decisions.md")
    assert "context/settled-decisions.md" in raw("skills/spec-plan/SKILL.md")
    assert_rule(guide, "each actor", "entry", "docs list capability", "docs list --file")
    assert_rule(guide, "each consumer", "assigned role", "docs choices --subject")
    assert_rule(guide, "graph paths", "--direction in", "--direction out", "graph detail", "fresh handle")
    assert_rule(guide, "full ID and section", "verified absence", "scope and sources checked", "flag gaps")
    assert_rule(guide, "`moonshot-designer`", "references/planning.md")
    assert_rule(guide, "less uniform runs", "no tighter limit", "extra time and tokens", "single trivial action")


@pytest.mark.contract("CAP-HARN-agent-guidance#discovery-by-effect")
def test_an_open_checkout_question_reaches_the_surviving_dispatch_exception(shop: Path) -> None:
    owner = shop / f"docs/behavior/capabilities/shop/{FEATURE}.md"
    owner.write_text(
        owner.read_text().replace("status: active", "status: active\nentrypoints: [src/checkout.py]")
        + f"\nScope: all\nApplies: {RECORD}\n"
    )
    original = shop / "docs/direction/decisions/2026-01/20260102-late-cancellation.md"
    original.write_text(
        original.read_text()
        + "After dispatch the fee still applies. Requests must be made by phone.\n"
        + "Superseded in part by `ADR-online-cancellation`: the phone requirement.\n"
    )
    original.with_name("20260103-online-cancellation.md").write_text("""---
id: ADR-online-cancellation
title: Online cancellation
summary: Accept requests at checkout.
status: accepted
supersedes: [ADR-late-cancellation]
---
# [ADR-online-cancellation] Online cancellation

## 4. Decision Outcome

Supersedes in part `ADR-late-cancellation`: the phone requirement.

Customers can cancel online.
""")
    by_file, owner_choices, subject, replacements = (
        next(command for command in _commands() if marker in command)
        for marker in ("list --file", "choices --owner", "choices --subject", "refs <ID> --supersedes")
    )
    assert not _run(shop, by_file.replace("<path>", "generated/checkout.py"))["documents"]
    (feature,) = _run(shop, by_file.replace("<path>", "src/checkout.py"))["documents"]
    assert feature["id"] == FEATURE
    adopted = _run(shop, owner_choices.replace("<ID>", feature["id"]))
    key = next(item["subject"] for item in adopted["items"] if item["owner"].startswith(RECORD))
    choices = _run(shop, subject.replace("<key>", key))
    assert all("text" not in item for item in choices["items"])
    situation = next(item for item in choices["items"] if item["owner"].endswith("#situation"))
    record = (shop / situation["path"]).read_text()
    assert "except after dispatch" in record
    basis = record.split("Basis: `")[1].split("`")[0]
    (change,) = _run(shop, replacements.replace("<ID>", basis))["items"]
    assert change["scope"] == "partial" and change["text"] == "the phone requirement."
    assert "Customers can cancel online" in (shop / change["path"]).read_text()
    assert "After dispatch the fee still applies" in original.read_text()
