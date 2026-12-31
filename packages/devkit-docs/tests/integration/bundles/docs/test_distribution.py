"""Independent document assets and real selection transactions."""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from importlib.metadata import entry_points
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
from click.testing import CliRunner
from devkit_dist.base.docs_layout import GUIDE_PATHS, render_guide
from devkit_dist.cli import cli
from devkit_dist.features.distribution.services.bundles import load_bundle
from distsupport.guidance import assert_rule

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_docs/bundles/docs/bundle"
RULES = {
    "document-reference",
    "knowledge-reference-change",
    "capability-rule-ids",
    "invariant-model",
    "decision-supersession",
    "id-convention",
    "spec-format",
    "traceability-link",
    "docs-entrypoint",
    "document-summary",
    "steering-documents",
    "ux-links",
    "ux-coverage",
    "code-entrypoints",
}


def invoke(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("DEVKIT_")}
    result = subprocess.run(
        [sys.executable, "-m", "devkit_dist", *args, "-w", str(root)],
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result


def test_inventory_and_guidance_have_independent_ownership() -> None:
    bundle = load_bundle(BUNDLE)
    assert bundle.auto_select and bundle.name == "docs" and bundle.default_preset == "core"
    assert {a.id for a in bundle.assets if a.kind == "rule"} == RULES
    assert len([a for a in bundle.assets if a.kind == "instruction"]) == 16
    assert "docs-skeleton" not in bundle.presets
    assert {"area-guides", "docs-entrypoint", "docs-skeleton"} <= set(bundle.select(["core"]))
    assert {f"docs/{path.relative_to(BUNDLE / 'guides')}" for path in (BUNDLE / "guides").rglob("*.md")} == set(
        GUIDE_PATHS
    )
    assert all(not (BUNDLE / "seed" / name).exists() for name in GUIDE_PATHS)
    assert {p.stem for p in (BUNDLE / "templates").glob("*.md")} == {
        "adaptive-spec",
        "queued-proposal",
        "capability",
        "invariant",
        "usecase",
        "ux",
        "decision",
        "intent",
        "milestone",
        "design",
        "domain",
        "operations",
        "reference",
        "knowledge",
        "knowledge-glossary",
    }
    assert next(iter(entry_points(group="devkit.bundles", name="docs"))).value == "devkit_docs.bundles.docs"
    for parent in ["instructions", "templates", "seed", "guides", "subagents", "roles", "skills"]:
        for source in (BUNDLE / parent).rglob("*.md"):
            body = source.read_text()
            for marker in [
                "`/spec",
                "requires prior ADR",
                "`spec-sync`",
                "explicit task instruction",
                "devkit spec proposal",
                "spec:docs-skeleton",
                "development:docs-skeleton",
                ".devkit/managed/development/",
            ]:
                assert marker not in body, (source, marker)


@pytest.mark.contract("CAP-HARN-agent-guidance#templates-by-path")
def test_selection_round_trip_and_project_owned_seed_bytes(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    invoke(tmp_path, "sync")
    source = BUNDLE / "seed"
    starters = {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}
    assert len(starters) == 13 and len(GUIDE_PATHS) == 6
    installed = {p.relative_to(tmp_path).as_posix() for p in (tmp_path / "docs").rglob("*") if p.is_file()}
    assert installed == starters | set(GUIDE_PATHS)
    for name in starters:
        assert (tmp_path / name).read_bytes() == (source / name).read_bytes()
    for name in GUIDE_PATHS:
        body = (BUNDLE / "guides" / name.removeprefix("docs/")).read_bytes()
        assert (tmp_path / name).read_bytes() == render_guide(name, body)
    assert (tmp_path / ".devkit/managed/docs/templates/decision.md").exists()
    design = tmp_path / ".devkit/managed/docs/templates/design.md"
    assert design.read_bytes() == (BUNDLE / "templates/design.md").read_bytes()
    assert design.read_text().startswith("---\n")
    reference = (tmp_path / ".devkit/managed/docs/templates/reference.md").read_text()
    assert not reference.startswith("---") and "| Code | Level | Condition | Fix |" in reference
    seed = tmp_path / "docs/README.md"
    guide = seed.read_text()
    assert "devkit docs list" in guide and "devkit docs refs <ID> --direction in" in guide
    materials = (seed.parent / "reference/materials/README.md").read_text()
    assert "git ls-files -- docs/reference/materials/" in materials
    assert "An unchanged pass needs no new entry" in materials
    guides = re.findall(r"`([^` ]+/README\.md)`", guide)
    assert guides
    for link in guides + re.findall(r"\]\(([^)]+)\)", guide):
        assert (seed.parent / link).is_file(), link
    templates = tmp_path / ".devkit/managed/docs/templates"
    for kind in ("capability", "usecase", "ux", "decision", "intent", "invariant", "design", "domain", "operations"):
        assert f"`{kind}.md`" in guide
        assert (templates / f"{kind}.md").is_file()
    assert not (seed.parent / "direction/steering/README.md").exists()
    seed.write_text(seed.read_text() + "\nProject-owned bytes.\n")
    expected = seed.read_bytes()
    invoke(tmp_path, "add", "development")
    assert (tmp_path / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert (tmp_path / ".agents/skills/spec/SKILL.md").exists()
    invoke(tmp_path, "remove", "development")
    assert not (tmp_path / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert not (tmp_path / ".devkit/managed/development").exists()
    assert not (tmp_path / ".agents/skills/spec/SKILL.md").exists()
    assert (tmp_path / ".devkit/managed/docs/AGENTS.md").exists()
    for asset in ("instructions/shared-backlog.md", "templates/queued-proposal.md", "templates/adaptive-spec.md"):
        assert (tmp_path / ".devkit/managed/docs" / asset).read_bytes() == (BUNDLE / asset).read_bytes()
    guidance = (tmp_path / "AGENTS.md").read_text()
    assert "get-context docs" in guidance and "Start work with `/spec" not in guidance
    invoke(tmp_path, "remove", "docs")
    assert seed.read_bytes() == expected
    invoke(tmp_path, "add", "docs")
    invoke(tmp_path, "add", "development")
    assert (tmp_path / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert seed.read_bytes() == expected
    assert (tmp_path / ".agents/skills/spec/SKILL.md").exists()
    docs_context = json.loads(invoke(tmp_path, "get-context", "docs").stdout)
    development_context = json.loads(invoke(tmp_path, "get-context", "development").stdout)
    assert len(docs_context["documents"]) == 1
    assert development_context["documents"] == []


def _h2_headings(path: Path) -> list[str]:
    return [line[3:].strip() for line in path.read_text().splitlines() if line.startswith("## ")]


@pytest.mark.contract("CAP-DOCS-documentation-ownership#independent-usefulness")
@pytest.mark.parametrize(
    ("template", "closing"),
    [
        ("design", ["Authority boundary", "Update triggers"]),
        ("domain", ["Update triggers"]),
        ("operations", ["Update triggers"]),
    ],
)
def test_formal_document_templates_end_with_their_closing_sections(template: str, closing: list[str]) -> None:
    headings = _h2_headings(BUNDLE / f"templates/{template}.md")
    assert headings[-len(closing) :] == closing
    # An optional Authority boundary may precede Update triggers; nothing else closes the document.
    assert headings.count("Authority boundary") <= 1 and headings.count("Update triggers") == 1
    if "Authority boundary" in headings:
        assert headings.index("Authority boundary") == len(headings) - 2
    assert not [heading for heading in headings if "question" in heading.lower()]


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True)


def _docs(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    result = CliRunner().invoke(cli, ["docs", *args, "--format", "json", "-w", str(root)])
    assert result.exit_code == code, result.output
    return json.loads(result.stdout)


@pytest.fixture
def atlas(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    invoke(tmp_path, "sync")
    assert not (tmp_path / ".devkit/managed/development").exists()
    docs = tmp_path / "docs/reference"
    materials = docs / "materials"
    assert (materials / "README.md").is_file()
    (materials / "atlas.md").write_text("""---
id: MAT-atlas
title: Atlas measurements
summary: Two placement trials on unrotated frames.
---
# [MAT-atlas] Atlas measurements

## Placement
Top-left origin, unrotated only. See [measurements](samples.txt) for both versions.
## Timing
Both versions express frame duration in milliseconds.
""")
    (materials / "samples.txt").write_text("v1 offset in pixels: 4. v2 offset in frame widths: 0.25 for width 16.\n")
    for topic, meaning in (("animation", "Character placement origin"), ("equipment", "Machine rotation center")):
        destination = docs / "knowledge" / topic
        destination.mkdir(parents=True)
        (destination / "glossary.md").write_text(f"""---
id: KN-{topic}
type: glossary
title: {topic.capitalize()}
summary: {meaning}.
when: [Describe {topic}]
---
# [KN-{topic}] {topic.capitalize()}
## Pivot {{#pivot}}
Definition: {meaning}.
When: Describe {topic}.
Evidence: https://example.org/{topic} | Pivot | 1 | 2026-12-28 | {topic} only
""")
    (docs / "knowledge/animation/KN-trim.md").write_text("""---
id: KN-trim
type: method
title: Trim offset
summary: Restore the original position.
when: [Feet shift after trimming transparent sprite margins, Character jumps between cropped frames]
---
# [KN-trim] Trim offset

Apply the stored offset to `KN-animation#pivot` in pixels.
Evidence: `MAT-atlas` | Placement | 1 | 2026-12-28 | Top-left, unrotated only

Duration uses milliseconds.
Evidence: `MAT-atlas` | Timing | 1 and 2 | 2026-12-28 | Both versions
""")
    _git(tmp_path, "add", "docs")
    _git(tmp_path, "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "Atlas v1")
    return tmp_path


@pytest.mark.contract("CAP-DOCS-docs-bundle#knowledge-cue")
@pytest.mark.contract("CAP-DOCS-docs-bundle#knowledge-lookup-guidance")
@pytest.mark.contract("CAP-DOCS-docs-bundle#sense-selection")
def test_installed_symptom_and_both_senses_before_topic(atlas: Path) -> None:
    context = json.loads(invoke(atlas, "get-context", "docs").stdout)
    instructions = {Path(item["path"]).stem: Path(item["path"]) for item in context["instructions"]}
    for name in ("knowledge-usage", "knowledge-writing"):
        assert name in context["constitution"] and instructions[name].is_file()
    assert_rule(
        context["constitution"],
        "create, supplement or correct Knowledge",
        "knowledge-writing",
        "only on explicit user request",
        "workflow explicitly enables automatic curation",
    )
    assert_rule(
        context["constitution"], "knowledge-usage", "before `rg`, grep or listing files", "--kind knowledge", "metadata"
    )
    assert_rule(context["constitution"], "prior observations or experiments", "this repository alone", "current state")
    usage = instructions["knowledge-usage"].read_text()
    assert_rule(usage, "even for an English report", "neutral English rewrite", "distinct English alternative")
    assert_rule(usage, "different terms", "same question", "omit the original report by default")
    assert_rule(
        usage, "only when exact wording helps", "disclosure is permitted", "original fragment", "another `--query`"
    )
    assert_rule(usage, "exact error", "proper name", "registered local term", "keep private details local")
    assert_rule(usage, "known Knowledge address", "docs show", "before `rg`, grep or listing files")
    assert_rule(usage, "direct check of current state", "installed version", "go directly to local evidence")
    assert_rule(usage, "repository-only assignment", "prior observations or experiments", "before scanning logs")
    assert_rule(usage, "unavailable or still empty", "gap", "permitted independent work")
    assert_rule(usage, "lookup read-only", "verify a correction", "write access", "knowledge-writing")
    example = dedent(usage.split("```sh\n")[1].split("```")[0]).replace("\\\n", " ")
    search, both = (shlex.split(line)[4:] for line in example.strip().splitlines())
    assert search == [
        "search",
        "character feet shift after trimming transparent sprite margins",
        "--query",
        "how to keep animation frames aligned when cropping sprites",
        "--kind",
        "knowledge",
        "--limit",
        "5",
        "--explain",
    ]
    cue = next(item for item in context["constitution"].split("`") if item.startswith("uv run devkit docs search"))
    rewrite, alternative = search[1], search[3]
    filled = cue.replace("<neutral English rewrite>", rewrite).replace("<distinct English alternative>", alternative)
    assert shlex.split(filled)[4:] == search
    fragment = shlex.split(next(item for item in usage.split("`") if item.startswith("--query ")))
    assert fragment == ["--query", "발 고정점"]
    default = _docs(atlas, *search)
    assert [row["query"] for row in default["queries"]] == [rewrite, alternative]
    assert [row["vote"] for row in default["queries"]] == [1, 2]
    extra = _docs(atlas, *search, *fragment)
    assert [row["query"] for row in extra["queries"]] == [rewrite, alternative, fragment[1]]
    assert [row["vote"] for row in extra["queries"]] == [1, 2, 3]
    assert both == ["terms", "pivot"]
    pages = [[row["address"] for row in _docs(atlas, *search)["hits"]] for _ in range(2)]
    assert pages[0] == pages[1] and len(pages[0]) == len(set(pages[0])) <= 5
    assert "KN-trim" in pages[0]
    meanings = {
        item["address"]: invoke(atlas, "docs", "show", item["address"]).stdout for item in _docs(atlas, *both)["terms"]
    }
    assert set(meanings) == {"KN-animation#pivot", "KN-equipment#pivot"}
    assert "Character placement origin" in meanings["KN-animation#pivot"]
    assert "Machine rotation center" in meanings["KN-equipment#pivot"]
    narrow = "uv run devkit docs terms pivot --topic animation"
    assert usage.index("open each accessible meaning") < usage.index(narrow)
    (selected,) = _docs(atlas, *shlex.split(narrow)[4:])["terms"]
    assert selected["address"] == "KN-animation#pivot"
    assert "Top-left, unrotated only" in invoke(atlas, "docs", "show", "KN-trim").stdout


@pytest.mark.contract("CAP-DOCS-docs-bundle#claim-refresh")
@pytest.mark.contract("CAP-DOCS-docs-bundle#reuse-check")
def test_corrected_claim_from_fresh_consumer_commit(atlas: Path) -> None:
    root = atlas / "docs/reference/knowledge/animation"
    page = root / "KN-trim.md"
    glossary = root / "glossary.md"
    original = page.read_text()
    previous = _git(atlas, "rev-parse", "HEAD").strip()
    glossary.write_text(
        glossary.read_text()
        .replace("## Pivot", "## Placement pivot")
        .replace("When: Describe animation.", "Terms: pivot\nWhen: Describe animation.")
    )
    assert {item["address"] for item in _docs(atlas, "terms", "pivot")["terms"]} == {
        "KN-animation#pivot",
        "KN-equipment#pivot",
    }
    page.write_text(
        original.replace("in pixels.", "in pixels for v1.").replace(
            "Duration uses",
            "For v2 multiply the offset by the frame width.\n"
            "Evidence: `MAT-atlas` | Placement | 2 | 2026-12-28 | Top-left, unrotated only\n\nDuration uses",
        )
    )
    _git(
        atlas, "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qam", "Separate atlas versions"
    )
    assert set(_git(atlas, "diff", "--name-only", previous).splitlines()) == {
        path.relative_to(atlas).as_posix() for path in (page, glossary)
    }
    assert page.read_text().split("Duration uses")[1] == original.split("Duration uses")[1]
    hits = _docs(atlas, "search", "Character jumps between cropped frames", "--kind", "knowledge")["hits"]
    assert "KN-trim" in {item["address"] for item in hits}
    shown = invoke(atlas, "docs", "show", "KN-trim").stdout
    assert "in pixels for v1" in shown and "For v2 multiply" in shown
    usage = (atlas / ".devkit/managed/docs/instructions/knowledge-usage.md").read_text()
    command = next(item for item in usage.split("`") if item.startswith("uv run devkit docs resolve"))
    assert shlex.split(command) == ["uv", "run", "devkit", "docs", "resolve", "<address>", "MAT-example"]
    assert "Evidence: `MAT-atlas` | Placement | 2" in shown
    args = shlex.split(command.replace("<address>", "KN-trim").replace("MAT-example", "MAT-atlas"))
    finding, report = _docs(atlas, *args[4:])["documents"]
    assert finding["path"] == page.relative_to(atlas).as_posix()
    assert report["path"] == "docs/reference/materials/atlas.md"
    assert _docs(atlas, "resolve", "MAT-atlas")["documents"] == [report]
    assert "samples.txt" in _git(atlas, "show", "HEAD:" + report["path"])
    samples = _git(atlas, "show", "HEAD:docs/reference/materials/samples.txt")
    assert "v1 offset in pixels: 4" in samples and "v2 offset in frame widths: 0.25 for width 16" in samples
    (incoming,) = _docs(atlas, "refs", "KN-animation#pivot", "--direction", "in")["items"]
    assert incoming["id"] == "KN-trim"
    assert _git(atlas, "diff", "HEAD", "--", "docs") == ""


def test_distinguish_empty_missing_and_duplicate_senses(atlas: Path) -> None:
    assert _docs(atlas, "terms", "unrelated")["terms"] == []
    missing = _docs(atlas, "resolve", "KN-animation#unknown", code=2)
    assert missing["errors"][0]["code"] == "DOCS_ENTRY_UNRESOLVED"
    path = atlas / "docs/reference/knowledge/animation/glossary.md"
    path.write_text(path.read_text() + "## Another {#pivot}\n")
    repeated = _docs(atlas, "resolve", "KN-animation#pivot", code=2)
    assert repeated["errors"][0]["code"] == "DOCS_ENTRY_DUPLICATE"


@pytest.mark.contract("CAP-DOCS-docs-bundle#source-applicability")
@pytest.mark.contract("CAP-DOCS-docs-bundle#evidence-gaps")
@pytest.mark.contract("CAP-DOCS-docs-bundle#knowledge-placement")
@pytest.mark.contract("CAP-DOCS-docs-bundle#effectiveness-claims")
@pytest.mark.contract("CAP-DOCS-docs-bundle#transfer-to-the-task")
def test_installed_citation_and_repair_limits(atlas: Path) -> None:
    folder = atlas / ".devkit/managed/docs/instructions"
    usage = (folder / "knowledge-usage.md").read_text()
    writing = (folder / "knowledge-writing.md").read_text()
    template = (folder.parent / "templates/knowledge.md").read_text()
    for prompt in (template, writing):
        assert_rule(prompt, "benefit", "harm", "comparative advantage", "beside the claim", "how strongly")
        assert_rule(prompt, "conditions", "comparison is missing")
    assert_rule(writing, "definition", "requirement", "feasibility", "improvement needs a comparison")
    assert_rule(writing, "alternative actually tested", "observed outcomes", "costs", "harms")
    assert_rule(writing, "unmeasured", "no difference", "contrary results", "evidence and limits", "disagreement")
    assert_rule(writing, "one passage", "support and limits match")
    assert_rule(usage, "intended outcome", "fixed constraints", "available alternative", "goal is unknown")
    assert_rule(usage, "workload", "duration", "baseline", "measures", "costs", "missing comparison")
    assert_rule(usage, "task response", "transfer", "observations", "predictions", "unchecked assumptions")
    assert_rule(usage, "smallest comparison", "no permission to run", "adoption", "project owner")
    assert_rule(usage, "delegation is required", "assignment size", "decisions lost", "context duplicated")
    assert_rule(usage, "internal and external findings", "read permissions")
    assert_rule(usage, "exact page or entry address", "same call", "parse memo writes even on errors")
    assert_rule(usage, "Material alone", "ordinary transient parse memo", "locations only", "read the cited passage")
    assert_rule(usage, "project choices", "owner metadata")
    assert_rule(writing, "without judging necessity or reuse", "internal or external findings", "team benchmark")
    assert_rule(writing, "verify each claim", "project adoption decisions with their owners")
    assert_rule(usage, "linked tooltips", "same link appears twice", "separate project question")
    assert_rule(usage, "passage", "supporting file", "exists only locally", "without citing or committing")
    assert_rule(usage, "revision", "assumptions and exceptions", "rotated frames unverified")
    assert_rule(usage, "missing, stale or conflicting", "disputed claim", "gap", "public terms")
    assert writing.index("topic and sense") < writing.index("matching sense in place")
    assert_rule(writing, "matching sense in place", "short definition", "knowledge-glossary.md", "earlier spellings")
    assert_rule(writing, "concept, method, pattern, standard or case", "knowledge.md")
    assert_rule(writing, "leave the tree unchanged", "source passage, version limits and gaps")
    assert_rule(writing, "promotion", "repair all current citations", "historical citations intact")
    assert_rule(writing, "only the verified claim", "preserve unrelated claims", "each applicable version")
    assert_rule(writing, "different wording", "revised passage", "without creating an index")
    assert_rule(writing, "independently of the task", "new support", "changed limit", "prediction of future reuse")
    assert_rule(writing, "mere lookup", "routine pass", "raw logs", "repeats", "unverified inference")
    assert_rule(writing, "honor disabled learning", "never start a retrospective")
    assert_rule(writing, "only on explicit user request", "workflow explicitly enables automatic curation")
    assert_rule(writing, "stop here", "without Knowledge edits or unsolicited candidates", "write access", "correction")
    assert writing.index("stop here") < writing.index("docs search")
    assert_rule(writing, "knowledge-usage", "docs search", "docs terms", "docs knowledge", "permitted topics")
    assert_rule(writing, "accessible to readers", "observations", "inferences", "demonstrated causes")
    assert_rule(writing, "complete edit", "citation repairs", "unsaved candidate", "disclosure limits")
    assert_rule(writing, "skip repeated evidence", "conflict", "automatically save and report", "another topic")
    assert_rule(writing, "simple supplement", "retaining every claim, limit and action", "without separate approval")
    assert_rule(writing, "conflicts", "changed judgments", "procedure changes", "authorized resolution")
    assert_rule(writing, "different wording", "docs resolve", "docs show", "incoming reference", "#<key>")
    assert writing.index("docs search") < writing.index("complete edit") < writing.index("automatically save")
    assert "skill-learning" not in usage + writing
    assert "deep-research" not in usage + writing


def test_promotion_moves_evidence_and_repairs_current_references(atlas: Path) -> None:
    root = atlas / "docs/reference/knowledge/animation"
    page = root / "KN-trim.md"
    glossary = root / "glossary.md"
    old = "KN-animation#pivot"
    (incoming,) = _docs(atlas, "refs", old, "--direction", "in")["items"]
    assert incoming["id"] == "KN-trim"
    body, explanation = glossary.read_text().split("## Pivot {#pivot}")
    glossary.write_text(
        body
        + """## Frame {#frame}
Definition: One image in the sequence.
When: Timing a frame.
Evidence: `MAT-atlas` | Timing | 1 | 2026-12-28 | Frame duration
"""
    )
    (root / "KN-origin.md").write_text(
        """---
id: KN-origin
title: Pivot
type: concept
summary: Character placement origin.
when: [Describe animation]
---
# [KN-origin] Pivot
"""
        + explanation
    )
    page.write_text(page.read_text().replace(old, "KN-origin"))
    (current,) = _docs(atlas, "refs", "KN-origin", "--direction", "in")["items"]
    assert current["id"] == incoming["id"]
    assert _docs(atlas, "resolve", old, code=2)["errors"][0]["code"] == "DOCS_ENTRY_UNRESOLVED"
    assert explanation in invoke(atlas, "docs", "show", "KN-origin").stdout
    assert old in _git(atlas, "show", "HEAD:" + page.relative_to(atlas).as_posix())


def test_default_starters_respect_renamed_project_chapters(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    architecture = tmp_path / "docs/system/architecture"
    architecture.mkdir(parents=True)
    original = "ARCH-01-introduction-and-goals"
    local = "ARCH-01-game-goals"
    source = BUNDLE / f"seed/docs/system/architecture/{original}.md"
    chapter = source.read_text().replace(original, local)
    (architecture / f"{local}.md").write_text(chapter)
    invoke(tmp_path, "sync")
    assert not (architecture / f"{original}.md").exists()
    assert (architecture / f"{local}.md").read_text() == chapter
    assert (architecture / "ARCH-03-context.md").is_file()
    for path in (tmp_path / "docs").rglob("*.md"):
        assert original not in path.read_text(), path
    invoke(tmp_path, "sync", "--check")
