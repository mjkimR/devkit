"""Rules of invariant documents in ``devkit docs evidence``, ``devkit docs show`` and the area rollup, and the followed
documents a capability names (``SPEC-invariant-documents`` AC-04 and AC-05), with a stubbed pytest collection.

INV-order-owner (area ``shop``) has the rules ``one-owner`` (unmarked, with ``Entrypoints:``, citing ADR-a) and
``release`` (``[planned]``); CAP-SHOP-orders (area ``shop``) has ``refusal-code`` and follows it and the missing
INV-gone; INV-old is retired. One counted test names ``INV-order-owner#one-owner``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import Result
from docs_support.active_work import install, item, returning
from docs_support.contract import write_file
from docs_support.sources import docs, record_runs, source_entry, source_runs

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.usecases.area import AreaRollup, AreaRollupUseCase

INV_PATH = "docs/direction/invariants/shop/INV-order-owner.md"
CAP_PATH = "docs/behavior/capabilities/shop/CAP-SHOP-orders.md"
ONE_OWNER = "INV-order-owner#one-owner"
RELEASE = "INV-order-owner#release"
REFUSAL = "CAP-SHOP-orders#refusal-code"
OWNER_TEXT = "1. **One owner**: An order has at most one owner (`ADR-a`).\n   Entrypoints: `src/owner.py`"
INV = f"""---
id: INV-order-owner
title: Ownership
summary: S.
status: active
area: shop
entrypoints: [src/shared.py]
---
# [INV-order-owner] Ownership

{OWNER_TEXT}
2. **Release**: [planned] A closed order returns to the queue.
"""
CAP = """---
id: CAP-SHOP-orders
title: Orders
summary: S.
status: active
area: shop
aliases: [CAP-SHOP-old]
entrypoints: [src/shared.py]
invariants: [INV-order-owner, INV-gone, INV-order-owner]
---
# [CAP-SHOP-orders] Orders

1. **Refusal code**: A refused order exits `2`.
"""
FILES = {
    INV_PATH: INV,
    CAP_PATH: CAP,
    "docs/direction/invariants/shop/INV-old.md": INV.replace("INV-order-owner", "INV-old").replace("active", "retired"),
    "docs/direction/decisions/ADR-a.md": "---\nid: ADR-a\nstatus: accepted\n---\n# [ADR-a] A\n",
    "src/owner.py": "",
    "src/shared.py": "",
}
FOLLOWED = [
    f"[INVARIANT_SHOW: CAP-SHOP-orders document=INV-order-owner status=active rules=2 path={INV_PATH}]",
    "[INVARIANT_SHOW: CAP-SHOP-orders document=INV-gone status=unresolved rules=- path=-]",
]
SCOPED = 'capabilities = ["CAP-SHOP-orders"]'
SOURCE = f"""\
import json, os, pathlib, sys

name, mode = sys.argv[2], sys.argv[1]
with open("runs.jsonl", "a") as runs:
    runs.write(json.dumps({{"name": name}}) + "\\n")
if mode == "unavailable":
    sys.exit(69)
test = {{"node": f"web/{{name}}.test.ts::a", "counted": True, "reason": None, "conditional": False}}
index = {{"version": 1, "collected": 1, "rules": {{"{ONE_OWNER}": [test]}}}}
pathlib.Path(os.environ["DEVKIT_CONTRACT_INDEX"]).write_text(json.dumps(index))
"""


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "project"
    for path, text in {**FILES, ".devkit/config.toml": "", "tools/source.py": SOURCE}.items():
        write_file(root, path, text)
    record_runs(monkeypatch, EvidenceIndex(1, {ONE_OWNER: (EvidenceTest("tests/t.py::a", True, None, False),)}))
    return root


def _data(result: Result) -> dict[str, Any]:
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)


def _evidence(project: Path, *args: str) -> list[tuple[str, str | None]]:
    data = _data(docs(project, "evidence", *args, "--limit", "0", "--format", "json"))
    return [(rule["id"], rule["status"]) for rule in data["rules"]]


def _lines(result: Result, name: str) -> list[str]:
    assert result.exit_code == 0, result.output
    return [line for line in result.stdout.splitlines() if line.startswith(f"[{name}:")]


def _rollup(project: Path, with_evidence: bool = False) -> AreaRollup:
    return AreaRollupUseCase().execute(project, "shop", all_namespaces=True, with_evidence=with_evidence)


@pytest.mark.contract("CAP-DOCS-contract-evidence#selection", "CAP-DOCS-contract-evidence#computed-status")
def test_evidence_selects_rules_of_both_kinds(project: Path) -> None:
    owned = [(ONE_OWNER, "linked"), (RELEASE, "planned")]
    assert _evidence(project, "INV-order-owner") == owned
    assert _evidence(project, RELEASE, ONE_OWNER) == owned
    # Without an ID: both kinds by document ID, the retired INV-old left out.
    assert _evidence(project) == [(REFUSAL, "unlinked"), *owned]
    assert _evidence(project, "--area", "sho") == [(REFUSAL, "unlinked"), *owned]
    named = docs(project, "evidence", ONE_OWNER)
    assert _lines(named, "EVIDENCE_TEST") == [
        f"[EVIDENCE_TEST: tests/t.py::a rule={ONE_OWNER} counted=yes reason=- conditional=no source=pytest]"
    ]
    assert _lines(docs(project, "evidence"), "EVIDENCE_AREA") == [
        "[EVIDENCE_AREA: shop rules=3 linked=1 unlinked=1 planned=1 partial=0]"
    ]


@pytest.mark.contract("CAP-DOCS-contract-evidence#selection")
def test_a_kind_without_rules_is_refused(project: Path) -> None:
    refused = docs(project, "evidence", "ADR-a")
    assert refused.exit_code == 2 and "(ARGUMENT_INVALID) ADR-a is a decision document" in refused.stderr
    assert "a rule ID <document ID>#<slug>" in refused.stderr


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#followed-invariants-in-the-lookup",
    "CAP-DOCS-contract-evidence#rule-text-as-written",
)
@pytest.mark.parametrize(
    "args",
    [["CAP-SHOP-orders"], [REFUSAL], ["CAP-SHOP-old#refusal-code"], [REFUSAL, "CAP-SHOP-orders", "CAP-SHOP-old"]],
)
def test_show_points_to_each_followed_document_once_per_capability(project: Path, args: list[str]) -> None:
    result = docs(project, "show", *args)
    assert _lines(result, "INVARIANT_SHOW") == FOLLOWED
    assert "at most one owner" not in result.stdout and "INV-order-owner#" not in result.stdout
    data = _data(docs(project, "show", *args, "--format", "json"))
    assert data["invariants"] == [
        {
            "capability": "CAP-SHOP-orders",
            "document": "INV-order-owner",
            "status": "active",
            "rules": 2,
            "path": INV_PATH,
        },
        {"capability": "CAP-SHOP-orders", "document": "INV-gone", "status": "unresolved", "rules": None, "path": None},
    ]
    assert "at most one owner" not in json.dumps(data)


@pytest.mark.contract("CAP-DOCS-contract-evidence#followed-invariants-in-the-lookup")
def test_an_id_of_another_kind_is_unresolved_and_each_capability_lists_its_own(project: Path) -> None:
    other = CAP.replace("CAP-SHOP-orders", "CAP-SHOP-b").replace("CAP-SHOP-old", "CAP-SHOP-b-old")
    write_file(project, CAP_PATH.replace("orders", "b"), other.replace("INV-gone", "ADR-a"))
    lines = _lines(docs(project, "show", "CAP-SHOP-b", REFUSAL), "INVARIANT_SHOW")
    assert lines == [
        FOLLOWED[0].replace("CAP-SHOP-orders", "CAP-SHOP-b"),
        "[INVARIANT_SHOW: CAP-SHOP-b document=ADR-a status=unresolved rules=- path=-]",
        *FOLLOWED,
    ]


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#entrypoints-of-an-invariant-rule",
    "CAP-DOCS-contract-evidence#rule-text-as-written",
    "CAP-DOCS-contract-evidence#decisions-cited-in-the-rule",
)
def test_show_of_an_invariant_rule_lists_its_own_entrypoints_and_text(project: Path) -> None:
    result = docs(project, "show", ONE_OWNER, RELEASE, REFUSAL)
    assert _lines(result, "RULE_ENTRYPOINT") == [
        f"[RULE_ENTRYPOINT: {ONE_OWNER} path=src/owner.py source=rule]",
        f"[RULE_ENTRYPOINT: {REFUSAL} path=src/shared.py source=document]",
    ]
    assert _lines(result, "RULE_DECISION") == [
        f"[RULE_DECISION: {ONE_OWNER} decision=ADR-a status=accepted path=docs/direction/decisions/ADR-a.md]"
    ]
    assert f"[RULE_TEXT: {ONE_OWNER} lines=2]\n{OWNER_TEXT}\n" in result.stdout
    alone = _data(docs(project, "show", ONE_OWNER, "--format", "json"))
    assert alone["invariants"] == [] and alone["rules"][0]["status"] == "linked"


@pytest.mark.contract("CAP-DOCS-contract-evidence#document-lookup", "CAP-DOCS-contract-evidence#rule-arguments-only")
def test_show_takes_an_invariant_document_and_the_active_work_of_a_rule_s_document(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    install(monkeypatch, spec=returning(item("SPEC-b", "spec", "in-progress", "dev-b", (INV_PATH, "targets"))))
    lines = docs(project, "show", "INV-order-owner").stdout.splitlines()
    work = "[ACTIVE_WORK: INV-order-owner work=SPEC-b kind=spec status=in-progress ref=dev-b via=targets]"
    assert lines[:2] == [
        f"[DOCUMENT_SHOW: INV-order-owner kind=invariant status=active path={INV_PATH} title=Ownership]",
        work,
    ]
    assert _lines(docs(project, "show", ONE_OWNER, RELEASE), "ACTIVE_WORK") == [work]
    # The work of a followed document is not the capability's.
    assert _lines(docs(project, "show", "CAP-SHOP-orders"), "ACTIVE_WORK") == []


@pytest.mark.contract("CAP-DOCS-contract-evidence#planned-capability")
def test_a_planned_invariant_document_makes_every_rule_planned(project: Path) -> None:
    write_file(project, INV_PATH, INV.replace("status: active", "status: planned"))
    assert _evidence(project, "INV-order-owner") == [(ONE_OWNER, "planned"), (RELEASE, "planned")]
    [shown] = _data(docs(project, "show", ONE_OWNER, "--format", "json"))["rules"]
    assert (shown["status"], shown["marker"], shown["counted"]) == ("planned", None, 1)
    [row] = _rollup(project).invariants
    assert (row.rules, row.planned) == (2, 2)


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-run", "CAP-DOCS-contract-evidence#source-scope-enforcement")
def test_a_scoped_source_neither_runs_for_nor_links_an_invariant_rule(project: Path) -> None:
    config = source_entry("ok", name="scoped", extra=SCOPED) + source_entry("ok", name="any")
    write_file(project, ".devkit/config.toml", config)
    only = docs(project, "evidence", ONE_OWNER)
    assert source_runs(project) == ["any"] and "EVIDENCE_MARKER_INVALID" not in only.stderr
    # pytest and the source without the list link the rule.
    assert [line.rsplit(" ", 1)[1] for line in _lines(only, "EVIDENCE_TEST")] == ["source=pytest]", "source=any]"]
    data = _data(docs(project, "evidence", "--limit", "0", "--format", "json"))
    assert source_runs(project) == ["any", "scoped", "any"]
    [rule] = [rule for rule in data["rules"] if rule["id"] == ONE_OWNER]
    assert [test["source"] for test in rule["tests"]] == ["pytest", "any"]
    [notice] = [notice for notice in data["notices"] if notice["code"] == "EVIDENCE_MARKER_INVALID"]
    assert "source scoped" in notice["message"] and "EVIDENCE_SOURCE_OUT_OF_SCOPE" in notice["message"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#status-without-a-source")
@pytest.mark.parametrize(("extra", "status"), [(SCOPED, "unlinked"), ("", None)], ids=["scoped", "unscoped"])
def test_only_an_unscoped_unavailable_source_leaves_an_invariant_rule_uncollected(
    project: Path, extra: str, status: str | None
) -> None:
    write_file(project, INV_PATH, INV.replace("[planned] ", ""))
    write_file(project, ".devkit/config.toml", source_entry("unavailable", extra=extra))
    assert _evidence(project) == [(REFUSAL, None), (ONE_OWNER, "linked"), (RELEASE, status)]
    shown = _data(docs(project, "show", REFUSAL, RELEASE, "--format", "json"))["rules"]
    assert [rule["status"] for rule in shown] == [None, status]
    [row] = _rollup(project, with_evidence=True).invariants
    assert (row.linked, row.unlinked) == (1, 1 if status else 0)


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-validation")
def test_a_source_capabilities_list_refuses_an_invariant_document(project: Path) -> None:
    write_file(project, ".devkit/config.toml", source_entry("ok", extra='capabilities = ["INV-order-owner"]'))
    refused = docs(project, "evidence")
    assert refused.exit_code == 2 and "(DOCS_CONFIG_INVALID)" in refused.stderr
    assert "invariant document, not a capability" in refused.stderr


def test_the_area_rollup_lists_invariant_documents_after_capabilities(project: Path) -> None:
    plain = _rollup(project).to_dict()
    assert list(plain)[2:5] == ["capabilities", "invariants", "documents"]
    row: dict[str, object] = {
        "id": "INV-order-owner",
        "status": "active",
        "path": INV_PATH,
        "rules": 2,
        "planned": 1,
        "partial": 0,
        "linked": None,
        "unlinked": None,
        "active_work": None,
    }
    assert plain["invariants"] == [row]
    # The keys from before keep their meaning: ``rules`` counts capabilities, ``documents`` every other document.
    assert plain["documents"] == [
        {"id": "INV-order-owner", "kind": "invariant", "status": "active", "path": INV_PATH, "active_work": None}
    ]
    summary = _rollup(project).summary
    assert (summary["caps"], summary["rules"], summary["planned_rules"], summary["docs"]) == (1, 1, 0, 1)
    assert (summary["invariants"], summary["invariant_rules"]) == (1, 2)
    assert (summary["planned_invariant_rules"], summary["partial_invariant_rules"]) == (1, 0)
    counted = _rollup(project, with_evidence=True)
    assert [item.to_dict() for item in counted.invariants] == [{**row, "linked": 1, "unlinked": 0}]
    (project / CAP_PATH).unlink()
    alone = _rollup(project, with_evidence=True)
    assert alone.capabilities == [] and [item.linked for item in alone.invariants] == [1]
