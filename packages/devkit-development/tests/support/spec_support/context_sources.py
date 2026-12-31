"""Reviewed guidance and obligations for the bounded development routing model.

The inventory is independent of discovery. One digest covers the full normalized
file, including text outside an anchor. Trigger anchors localize a stale mapping.
Review the mapping for every changed passage. Update only affected cases and
anchors. Refresh the affected hashes in context_spans.tsv. Run the source and
installed wheel checks even for wording changes. Never accept a new hash without review.

Rerun TLC only when a model input or modeled behavior changes. Update the model
first if the behavior changes. Inputs include the .tla and .cfg files, the covered
invariant rules and Subject, the manifest's model list and run entries, and the
checker's pinned version and SHA-256. Wording alone with unchanged inputs and
modeled behavior needs no TLC rerun.
"""

from __future__ import annotations

import hashlib
import json
import re
import tomllib
from pathlib import Path
from posixpath import dirname, join, normpath

from spec_support.bundle_text import BUNDLE, DOCS, flat, raw

ROOT = Path(__file__).resolve().parents[5]
ESSENTIAL = ROOT / "bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle"
MODEL = ROOT / "docs/direction/invariants/delivery/INV-development-context-verification/model"
# A static entry checks identity, links and installation. Its specific operation
# adds no transition to the finite actions. Review new triggers before classifying.
STATIC = "static"
DIRECTION = "Planning Again Design Scout Brief Outcome Choice First Reopen Settled Repair Handoff Loss Reuse Added Edited Removed Retired Uncertain Absent Empty Unsafe Blocked Unavailable"
HELPERS = "Function Write Read Skip Planner Implementer Bound Unbound"
METHOD = "Experiment Clear Known Local Research Evidence AdaptiveStart SddDelegation"
COORDINATOR = "Adaptive Study StudySkill Outcome Choice First Reopen Settled Read Skip Research Evidence Loss Added Removed Uncertain Empty Blocked AdaptiveStart"
ADAPTIVE_DESIGN = "Reopen Settled Handoff Loss Added Removed Uncertain Empty Blocked"
HANDOFF = "If the prompt names a role file, read it before any other action and follow it as the assignment contract."
OVERLAY = "After this file, read the extension overlays the brief lists, in order"
OUTCOME = "before defining success, framing options or choosing the first experiment"
SOURCES = {
    "CAP-HARN-agent-guidance": "behavior/capabilities/harness/CAP-HARN-agent-guidance.md",
    "CAP-DOCS-docs-bundle": "behavior/capabilities/documents/CAP-DOCS-docs-bundle.md",
    "CAP-DLV-adaptive-development": "behavior/capabilities/delivery/CAP-DLV-adaptive-development.md",
    "ADR-project-steering-reading": "direction/decisions/2026-12/20261226-project-steering-reading.md",
    "ADR-invariant-models": "direction/decisions/2026-12/20261226-invariant-models.md",
    "ADR-devkit-deterministic-checks": "direction/decisions/2026-12/20261227-devkit-deterministic-checks.md",
    "CAP-DOCS-invariant-models": "behavior/capabilities/documents/CAP-DOCS-invariant-models.md",
    "agent-autonomy": "direction/intents/delivery/agent-autonomy.md",
    "adaptive-evidence": "direction/intents/delivery/adaptive-evidence.md",
    "deterministic-checks": "direction/intents/governance/deterministic-checks.md",
}
# Exact cues in the modeled passages. They are reviewed interpretations, never
# a parser for obligations. The executable steps are in Delivery.tla.
CUES = {
    "development/AGENTS.md": (
        (
            "Before work, including direct skill and playbook execution and delegated roles",
            "Direct Skill Playbook Delegate Nested",
        ),
        ("Never switch approaches on a default change", "Repair Handoff"),
        ("before starting or delegating an optional experiment", METHOD),
        ("direct checks of current state", METHOD),
        ("only on explicit user request", METHOD + " Skill Plain Planning Handoff"),
        ("leaves a question open about an internal or external finding", METHOD + " Typo Scout Handoff"),
    ),
    "development/context/reference-first.md": (
        ("For reusable internal or external findings", METHOD),
        ("without keyword or embedding search, even on retry", METHOD),
    ),
    "development/roles/scout.md": (
        ("For early evidence, return now", "Scout"),
        ("For internal or authorized external findings", "Scout"),
    ),
    "docs/AGENTS.md": (
        ("For an open question about an internal or external finding", "Skill Plain"),
        ("only on explicit user request", "Skill Plain"),
    ),
    "docs/instructions/knowledge-usage.md": (
        ("Even on retry, use no keyword or embedding search", "Scout Resume Typo"),
        ("If the brief settles the question", METHOD),
        ("go directly to local evidence", "Local"),
        ("For an unresolved reusable finding", METHOD),
    ),
    "docs/instructions/knowledge-writing.md": (
        ("If access or write scope falls short", "Skill Plain Planning Handoff"),
        ("honor disabled learning", "Skill Plain"),
        ("automatically save and report verified nonconflicting additions", "Skill Plain Planning Handoff"),
    ),
    "contract/CAP-DOCS-docs-bundle": (
        ("an open question about an internal or external finding", "Skill Plain " + METHOD),
    ),
    "development/context/adaptive-dev.md": (
        (OUTCOME, "Outcome Choice First"),
        (
            "For an outcome or a specific action, repeat the check before framing any new or reopened design",
            ADAPTIVE_DESIGN,
        ),
        ("Routine fixes and implementing a settled design add no full read", "Settled Reopen"),
        ("you should read", "Read Skip Bound Unbound Planner Implementer"),
    ),
    "development/context/sdd.md": (
        ("At the start of each proposal Planning turn", "Planning Again"),
        ("before framing options for any new or reopened design", "Design Repair"),
        ("Before you plan or write code that adds a function", "Function Write"),
    ),
    "development/context/project-steering.md": (
        ("verify the current inventory and content revisions", DIRECTION),
        ("Never follow symlinks", "Unsafe"),
    ),
    "development/context/settled-decisions.md": (
        ("Before the edit, even on restart, read the original clause", "Resume Typo"),
    ),
    "development/skills/adaptive-dev/references/extensions.md": (
        ("Read every `entry.read` document it prints, in the printed order", COORDINATOR),
        ("Follow each `entry.routes` entry whose `when` condition the current work meets", COORDINATOR),
        ("Re-check the routes when the work changes kind", "Study StudySkill"),
        ("When you use a kernel role, include all its overlays", "Planner Implementer"),
    ),
    "development/skills/adaptive-dev/references/delegation.md": (
        (
            f"If you set direction, read project Steering in full at the outset of a delegated outcome {OUTCOME}",
            "Outcome Choice First",
        ),
        ("For any task, apply the read before framing a new or reopened design", ADAPTIVE_DESIGN),
        (
            "List the extension overlays whose `extends` names that role; the child reads them after the role file",
            "Planner Implementer",
        ),
    ),
    "development/skills/adaptive-dev/SKILL.md": (
        (OUTCOME, "Outcome Choice First"),
        ("read every `entry.read` document and follow matching `entry.routes`", COORDINATOR),
        ("before framing any new or reopened design, including after transfer or resume", ADAPTIVE_DESIGN),
    ),
    "development/adaptive/roles/planner.md": (
        (OVERLAY, "Planner"),
        ("If a task adds, moves or merges a helper", "Planner"),
    ),
    "development/adaptive/roles/implementer.md": (
        (OVERLAY, "Implementer"),
        ("If your task adds, moves or merges a helper", "Implementer"),
    ),
    "essential/subagents/implementer.md": ((HANDOFF, "Delegate Implementer"),),
    "essential/subagents/role-worker.md": ((HANDOFF, "Planner"),),
    "essential/subagents/reviewer.md": ((HANDOFF, "Nested NestedLoss"),),
    "essential/subagents/scout.md": (
        (HANDOFF, "Scout"),
        ("Respect any separate role file's read limits and early return", "Scout"),
    ),
    "essential/subagents/moonshot-designer.md": (("Read no repository content", "Brief"),),
    "contract/CAP-HARN-agent-guidance": (
        ("before the action it governs", "Skill Plain"),
        ("leaves a question open about an internal or external finding", METHOD + " Typo Scout Handoff"),
        ("before editing, including before an affected reproduction test", "Resume Typo"),
        (
            "before framing options. Early Scout evidence remains independent",
            "Planning Again Design Scout Brief Repair Reuse Edited Retired Absent Unsafe Unavailable",
        ),
    ),
    "contract/CAP-DLV-adaptive-development": (
        (OUTCOME, "Outcome Choice First"),
        ("WHEN a specific action first needs design judgment or reopens a design", "Reopen Settled"),
        ("the Host SHOULD read the shared code map", "Read Skip Planner Implementer Bound Unbound"),
        ("the coordinator MUST resolve the extensions", COORDINATOR),
        ("which the child reads after the kernel role file", "Planner Implementer"),
    ),
}


def cases() -> dict[str, set[str]]:
    rows = re.findall(r'^    Case\("(\w+)", "([sa])"', (MODEL / "Cases.tla").read_text(), re.MULTILINE)
    return {mode: {key for key, value in rows if mode == value} for mode in "sa"}


def discover() -> dict[str, str]:
    """Enumerate the shipping text independently, including rendered templates."""
    documents = {f"contract/{name}": (ROOT / "docs" / path).read_text() for name, path in SOURCES.items()}
    for bundle, root in (("development", BUNDLE), ("docs", DOCS), ("essential", ESSENTIAL)):
        for path in sorted(root.rglob("*.md*")):
            relative = path.relative_to(root).as_posix().removesuffix(".jinja")
            if not relative.endswith(".md"):
                continue
            if bundle == "docs" and not relative.startswith(("AGENTS.md", "instructions/", "roles/", "guidance/")):
                continue
            if bundle == "essential" and relative.startswith("skills/"):
                continue  # Optional skills are outside the subagent handoff.
            name = f"{bundle}/{relative}"
            assert name not in documents, f"ambiguous source: {name}"
            documents[name] = raw(path)
    return documents


def digest(text: str) -> str:
    return hashlib.sha256(flat(text).encode()).hexdigest()


def inventory() -> dict[str, tuple[str, str]]:
    entries: dict[str, tuple[str, str]] = {}
    for line in Path(__file__).with_name("context_spans.tsv").read_text().splitlines():
        path, scope, checksum = line.split("\t")
        assert path not in entries, f"conflicting coverage: {path}"
        entries[path] = scope, checksum
    return entries


def check_spans(documents: dict[str, str]) -> None:
    entries = inventory()
    assert documents.keys() == entries.keys(), (
        f"unclassified: {sorted(documents.keys() - entries.keys())}, missing: {sorted(entries.keys() - documents.keys())}"
    )
    domain = cases()
    groups = {"sdd": domain["s"], "adaptive": domain["a"], "all": domain["s"] | domain["a"]}
    failures: list[str] = []
    for name, (scope, checksum) in entries.items():
        body = flat(documents[name])
        keys = groups.get(scope, set(scope.split()))
        if scope != STATIC:
            assert keys and keys <= groups["all"], (name, scope)
        changes = []
        for cue, affected in CUES.get(name, ()):
            consumers = set(affected.split())
            assert consumers and consumers <= keys, (name, cue, consumers - keys)
            if cue not in body:
                changes.append(f"{cue!r} ({affected})")
        if changes or digest(body) != checksum:
            owner = "Expected.tla" if name.startswith("contract/") else "Delivery.tla"
            detail = ", ".join(changes) or f"unclassified passage or edit in full span ({digest(body)})"
            # A changed cue gives the precise consumers. Keep full-file coverage
            # visible too, since unrelated text can change in the same edit.
            failures.append(f"{name}: {detail}. Review {owner}. Full span: {sorted(keys)}")
    assert not failures, "\n".join(failures)


def check_links(documents: dict[str, str]) -> None:
    for source, body in documents.items():
        if source.startswith("contract/"):
            continue
        for link in re.findall(r"\]\(([^()\s]+\.md)(?:#[^)]*)?\)", body):
            if "://" not in link:
                target = normpath(join(dirname(source), link))
                assert target in documents, f"{source}: missing reference {target}"


def installed(root: Path, common: dict[str, str]) -> dict[str, str]:
    """Resolve receipt members before comparing with the reviewed source."""
    receipt = json.loads((root / ".devkit/installation.json").read_text())
    members = {p for asset in receipt["assets"] for p in asset["paths"]}
    documents = discover()
    for key in documents:
        bundle, rel = key.split("/", 1)
        if bundle == "contract":
            continue
        if rel == "AGENTS.md":
            documents[key] = common[bundle]
            continue
        path = f".devkit/managed/{key}"
        assert path in members and path in receipt["files"] and (root / path).is_file(), f"missing projection: {path}"
        text = (root / path).read_text()
        if rel.startswith("skills/"):
            projected = f".agents/{rel}"
            assert projected in members and projected in receipt["files"], projected
            assert text == (root / projected).read_text(), f"projection drift: {projected}"
            if rel.endswith("/SKILL.md"):
                assert (
                    "Required first, once per agent context and again after compaction: `uv run devkit get-context development`"
                    in text
                )
                text = re.sub(r"<!-- DEVKIT:CONTEXT -->.*?<!-- /DEVKIT:CONTEXT -->", "", text, flags=re.S)
        if rel.startswith("subagents/"):
            role = f".codex/agents/{Path(rel).stem}.toml"
            assert role in members and role in receipt["files"], role
            instructions = tomllib.loads((root / role).read_text())["developer_instructions"]
            assert path in instructions and flat(text.split("---", 2)[2]) in flat(instructions), role
        if rel.startswith("guidance/"):
            assert flat(text) in flat((root / "AGENTS.md").read_text()), path
        documents[key] = text
    check_links(documents)
    check_spans(documents)
    return documents
