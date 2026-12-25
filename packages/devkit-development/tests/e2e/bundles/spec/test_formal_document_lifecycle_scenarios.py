"""Scripted formal-document maintenance using actual CLI, Git snapshots and source comparisons.

These scenarios execute author procedures; they do not claim autonomous semantic judgment.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest
from docs_support.formal_lifecycle import (
    ROLES,
    SDD,
    Exercise,
    canonical,
    composed_formal_maintenance,
    formal_exercise,
    formal_template,
)


@pytest.fixture(scope="session")
def sdd_template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return formal_template(tmp_path_factory, SDD)


def _exercise(template: Path, root: Path) -> Exercise:
    return formal_exercise(template, root, SDD)


def test_installed_guide_covers_formal_maintenance(sdd_template: Path) -> None:
    """SPEC-adaptive-docs-followups AC-04: the spec suite, not the docs harness, pins the spec guide."""
    guide = (sdd_template / ".devkit/managed/development/skills/spec-sync/references/formal-documents.md").read_text()
    assert "Reclassify" in guide and "obsolete DESIGN" in guide and "`living-spec-writing`" in guide


@pytest.mark.parametrize("docs_root", ["docs", "docs/packages/api"])
@pytest.mark.parametrize(("directory", "prefix", "kind"), ROLES)
def test_composed_formal_maintenance(
    tmp_path: Path, sdd_template: Path, docs_root: str, directory: str, prefix: str, kind: str
) -> None:
    composed_formal_maintenance(_exercise(sdd_template, tmp_path / "consumer"), docs_root, directory, prefix, kind)


@pytest.mark.parametrize("multi_role", [False, True])
@pytest.mark.contract("CAP-DLV-proposal-planning#formal-responsibility-impact")
def test_source_bound_sdd_impact_plan_review_and_reconcile(
    tmp_path: Path, sdd_template: Path, multi_role: bool
) -> None:
    e = _exercise(sdd_template, tmp_path / "impact")
    e.write("app.py", 'import json\nprint(json.dumps(["ready"]))\n')
    capability = "docs/behavior/capabilities/app/CAP-APP-state.md"

    def contract(values: list[str]) -> str:
        return f'---\nid: CAP-APP-state\ntitle: State sequence\nsummary: "Returns the retained state sequence."\narea: app\nstatus: active\nusecases: []\n---\n# [CAP-APP-state] State sequence\n\n## 1. Summary\nLocal observed state output.\n\n## 2. Scope & Boundary\nLocal JSON output only.\n\n## 3. Business Rules & Policies\nThe app MUST output {values} as JSON.\n\n## 4. Interfaces & Data Contracts\nRun python app.py.\n'

    e.write(capability, contract(["ready"]))
    capability_before = (e.root / capability).read_bytes()
    documents = {
        "DOMAIN-state": ("domain", "Ready names the retained state."),
        "DESIGN-state-list": ("designs", "A list literal supplies the returned state sequence."),
        "OPS-state-observation": (
            "operations",
            "Observe ready as the normal state; execution authority stays with its existing owner.",
        ),
    }
    for identifier, (directory, statement) in documents.items():
        e.doc(canonical("docs", directory, identifier), identifier, statement)
    before = {
        identifier: (e.root / canonical("docs", directory, identifier)).read_bytes()
        for identifier, (directory, _) in documents.items()
    }
    old_source = hashlib.sha256((e.root / "app.py").read_bytes()).hexdigest()
    new_app = (
        'import json\nprint(json.dumps(["ready", "expired"]))\n'
        if multi_role
        else 'import json\nprint(json.dumps(list(("ready",))))\n'
    )
    e.write("app.py", new_app)
    observed = json.loads(e.run(sys.executable, "app.py").stdout)
    assert observed == (["ready", "expired"] if multi_role else ["ready"])
    source = hashlib.sha256((e.root / "app.py").read_bytes()).hexdigest()
    assert source != old_source
    e.cli(
        "spec", "proposal", "new", "impact", "--with-target-docs", "--summary", "Assess retained formal source impact."
    )
    blueprint = e.root / "docs/work/proposals/PROP-impact/target-docs.md"
    assert "Formal Responsibility Impact and Maintenance" in blueprint.read_text()
    affected = list(documents) if multi_role else ["DESIGN-state-list"]
    assessment = "\n".join(
        f"{identifier}: source {source}; sole statement owner {identifier}; update and verify observed states {observed}."
        if identifier in affected
        else f"{identifier}: unaffected, output remains ready and conceptual/operational meaning unchanged."
        for identifier in documents
    )
    blueprint.write_text(blueprint.read_text() + "\n## Selected impact\n" + assessment + "\n")
    bundle = "specs/2026-11/20261116-impact"
    e.write(f"{bundle}/plan.md", "# Source-bound plan\n" + assessment + "\n")
    targets = []
    for identifier in affected:
        directory, statement = documents[identifier]
        path = canonical("docs", directory, identifier)
        if identifier == "DESIGN-state-list":
            statement = (
                "Two literal state entries supply JSON output."
                if multi_role
                else "A tuple is materialized to a list for JSON output."
            )
        elif identifier == "DOMAIN-state":
            statement = "Ready and expired are distinct retained state names."
        elif identifier == "OPS-state-observation":
            statement = "Observe ready and expired through app.py; action authority remains with CAP-APP-state."
        e.doc(path, identifier, f"{statement} Current observed state sequence: {observed}. Source SHA256: {source}.")
        targets.append(path)
    for identifier in set(documents) - set(affected):
        directory, _ = documents[identifier]
        assert (e.root / canonical("docs", directory, identifier)).read_bytes() == before[identifier]
    if multi_role:
        e.write(capability, contract(observed))
        targets.append(capability)
    else:
        assert (e.root / capability).read_bytes() == capability_before
    e.write(
        f"{bundle}/review.md",
        f"# Scripted comparison\nSource {source}; executed app.py returned {observed}.\n" + assessment + "\n",
    )
    e.write(
        f"{bundle}/reconcile.md",
        "---\nreconcile_id: REC-impact\nstatus: pending\ntargets:\n"
        + "".join(f"  - file: {path}\n    resolution: modified\n" for path in targets)
        + "---\n# Source comparison\n"
        + assessment
        + "\n",
    )
    e.rules()


def test_brownfield_formal_destination_preserves_current_content_and_history(
    tmp_path: Path, sdd_template: Path
) -> None:
    e = _exercise(sdd_template, tmp_path / "brownfield")
    e.cli("playbook", "get", "development/brownfield-adoption")
    migration = (
        e.root / ".devkit/managed/development/playbooks/brownfield-adoption/references/migration.md"
    ).read_text()
    assert "Formal DESIGN" in migration and "Formal DOMAIN" in migration and "Formal OPS" in migration
    current = e.doc(canonical("docs", "domain", "DOMAIN-retained"), "DOMAIN-retained", "Retained conceptual meaning.")
    current_bytes = current.read_bytes()
    legacy = e.write(
        "docs/decisions/materials/_legacy/mechanism.md",
        "# Local mechanism\nMODE is the retained implementation constant.\n",
    )
    history = e.write(
        "docs/decisions/materials/_legacy/experiment.txt", "Historical discarded experiment; not current design.\n"
    )
    history_bytes = history.read_bytes()
    source = hashlib.sha256((e.root / "src/mechanism.py").read_bytes()).hexdigest()
    destination = canonical("docs", "designs", "DESIGN-retained-mechanism")
    e.doc(
        destination,
        "DESIGN-retained-mechanism",
        legacy.read_text().split("\n", 1)[1] + f"Source SHA256: {source}.",
    )
    legacy.unlink()
    e.rules()
    assert e.resolve("DESIGN-retained-mechanism")["path"] == destination
    assert current.read_bytes() == current_bytes and history.read_bytes() == history_bytes
    assert e.history.read_bytes() == e.history_bytes and not legacy.exists()
