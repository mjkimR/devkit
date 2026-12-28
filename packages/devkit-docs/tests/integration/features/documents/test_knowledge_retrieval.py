"""Replay the Knowledge trial through the mounted CLI with actual source locations."""

from __future__ import annotations

import json
import shlex
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from devkit_dist.features.search import (
    ModelInvalidError,
    ModelNotFoundError,
    SearchError,
    SearchExtraMissingError,
    SearchIndex,
)
from docs_support.types import Write

from devkit_docs.features.documents.usecases import search

ANIMATION = "docs/reference/knowledge/animation"
TERMS = ANIMATION + "/glossary.md"
PAGE = ANIMATION + "/KN-trim-offset.md"
MACHINE = "docs/packages/shop/reference/knowledge/equipment/glossary.md"
EN = "feet shift after trimming transparent sprite margins"
KO = "여백을 자르면 발이 흔들림"
TRIM = f"""---
id: KN-trim-offset
title: Trim offset
type: method
summary: Restore original frame coordinates.
when:
  - Noise after rotation
  - {EN}
  - Frames jump after cropping
terms: [sprite displacement]
---
# [KN-trim-offset] Trim offset
Equivalent: 자르기 오프셋
Apply the stored offset before drawing.
Evidence: https://example.org/trim | Placement | 1 | 2026-12-28 | Unrotated frames with a top-left origin
"""
GLOSSARY = """---
id: KN-animation
aliases: [KN-old]
type: glossary
title: Animation
summary: Position a sprite.
when: [Draw sprites]
---
# [KN-animation] Animation
## Pivot {#pivot}
Definition: Character placement origin.
Terms: placement anchor
Equivalent: 기준점
When: Align feet across frames
Anchor the actor.
## Offset {#offset}
Definition: Distance from the original frame.
Terms: translation
Equivalent: 이동량
When: Calculate sprite displacement
Measure the gap.
"""
KN = ("--kind", "knowledge")
EXPLAIN = (*KN, "--explain")
MODEL = "devkit_dist.features.search.services.index.load_embedder"


@pytest.fixture
def trial(workspace: Path, write: Write) -> Path:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="shop"\npath="machine"\n')
    write(PAGE, TRIM)
    write(TERMS, GLOSSARY)
    write(
        MACHINE,
        """---
id: KN-equipment
title: Equipment
type: glossary
summary: Parts of a machine.
when: [Assembly]
---
# [KN-equipment] Equipment
## Pivot {#pivot}
Definition: Rotation center for machinery.
Terms: hinge
Equivalent: 회전축
When: Rotate a lever
Align the shaft.
""",
    )
    for key, title, summary, situations, body in [
        (
            "sampling",
            "Atlas sampling",
            "Prevent color leaks.",
            "Neighboring pixels bleed, Sprites have dark edges",
            "Pad each frame.",
        ),
        (
            "duration",
            "Frame duration",
            "Control playback rate.",
            "Character walks too fast, Slow motion playback",
            "Measure milliseconds.",
        ),
        ("bones", "Bone weights", "Blend skeletal controls.", "Mesh bends, Deformation near joints", "Bind vertices."),
        (
            "loop",
            "Playback loop",
            "Control repeating clips.",
            "Clip restarts, Cycle discontinuity",
            "Repeat a sequence.",
        ),
        (
            "camera",
            "Camera shake",
            "Control viewport movement.",
            "Screen jitters, Scene jumps",
            "Stabilize the camera.",
        ),
        ("bearing", "Bearing", "Guide a shaft.", "Wheel friction, Noise during rotation", "Inspect hardware."),
    ]:
        folder = MACHINE.rpartition("/")[0] if key == "bearing" else ANIMATION
        write(
            f"{folder}/KN-{key}.md",
            f"---\nid: KN-{key}\ntype: concept\ntitle: {title}\nsummary: {summary}\nwhen: [{situations}]\n---\n# [KN-{key}] {title}\n{body}\n",
        )
    return workspace


def invoke(root: Path, *args: str, code: int = 0) -> str:
    result = CliRunner().invoke(cli, ["docs", *args, "-w", str(root)])
    assert result.exit_code == code, (result.output, result.exception)
    return result.stdout


def ranked(root: Path, query: str, *args: str, mode: str = "lexical", code: int = 0) -> dict[str, Any]:
    return json.loads(invoke(root, "search", query, *args, "--mode", mode, "--format", "json", code=code))


@pytest.mark.parametrize("mode", ["lexical", "hybrid"])
def test_symptom_rewrite_finds_right_situation_and_limits(trial: Path, mode: str) -> None:
    args = (KO, *EXPLAIN, "--query", EN, "--topic", "animation", "--limit", "5")
    result = ranked(trial, *args, mode=mode)
    assert result["mode"] == mode and len(result["hits"]) <= 5
    (page,) = [hit for hit in result["hits"] if hit["address"] == "KN-trim-offset"]
    assert (page["section"], page["line"], page["path"], page["reason"]) == ("situation", 8, PAGE, "phrase")
    text = invoke(trial, "search", *args, "--mode", mode)
    assert f"path={PAGE}" in text and "section=situation line=8" in text
    shown = invoke(trial, "show", page["address"])
    assert "Placement" in shown and "Unrotated frames with a top-left origin" in shown
    assert "KN-duration" in [row["address"] for row in ranked(trial, "frame duration", *KN, mode=mode)["hits"][:5]]
    assert ranked(trial, "volcanic magma chemistry", *KN, mode=mode)["hits"] == []


def test_one_vector_per_sense_and_precise_definition_lines(trial: Path, write: Write) -> None:
    with patch.object(search, "SearchIndex", wraps=SearchIndex) as index:
        (hit,) = ranked(trial, "coordinates", *KN)["hits"]
    assert (hit["section"], hit["line"]) == ("summary", 5)
    docs = {row.id: row.metadata for row in index.call_args.args[0]}
    assert len(docs) == 10
    assert docs["KN-animation#offset"] == "Offset\nDistance from the original frame."
    assert (
        docs["KN-trim-offset"]
        == f"Restore original frame coordinates.\nNoise after rotation\n{EN}\nFrames jump after cropping"
    )
    (hit,) = ranked(trial, "distance", *KN)["hits"]
    assert (hit["section"], hit["line"]) == ("definition", 17)
    write(TERMS, GLOSSARY.replace("Definition: Distance", "\nDefinition: Separation"))
    write(PAGE, TRIM.replace(EN, "\n  - drift"))
    assert not ranked(trial, "distance", *KN)["hits"]
    assert ranked(trial, "separation", *KN)["hits"][0]["line"] == 18
    assert "Separation" in invoke(trial, "terms", "translation")
    assert ranked(trial, "drift", *KN)["hits"][0]["line"] == 9
    assert (
        ranked(
            trial,
            "coordinates",
            *KN,
            mode="dense",
        )["hits"][0]["section"]
        == "metadata"
    )


def test_scope_and_expansion_origins(trial: Path, write: Write) -> None:
    for query, options, expected, origin in [
        ("이동량", (), "이동량 Offset translation", "KN-animation#offset"),
        ("pivot", (), "pivot", None),
        ("pivot", ("--topic", "animation"), "pivot placement anchor 기준점", "KN-animation#pivot"),
    ]:
        args = (query, *EXPLAIN, *options)
        result = ranked(trial, *args)
        assert result["expanded"] == expected
        assert {item["origin"] for item in result["queries"][0]["additions"]} == ({origin} if origin else set())
        text = invoke(trial, "search", *args, "--mode", "lexical")
        assert "[QUERY:" in text and expected in text
        if origin:
            assert f"origin={origin}" in text and "hinge" not in text
        else:
            assert "[ADDITION:" not in text and {hit["topic"] for hit in result["hits"]} == {"animation", "equipment"}
    assert ranked(trial, "pivot", *KN, "--namespace", "global")["expanded"] == "pivot placement anchor 기준점"
    assert "KN-trim-offset" in invoke(trial, "terms", "sprite displacement")
    assert "KN-trim-offset" in invoke(trial, "terms", "자르기 오프셋")
    write(
        "docs/reference/background/glossary.yaml",
        "terms: [{primary: pivot, synonyms: [pivoting, translation]}, {primary: piVot, synonyms: [pin]}, {primary: pin, synonyms: [second]}, {primary: 스프라이트 변위, synonyms: [sprite displacement]}]\n",
    )
    write("docs/packages/shop/reference/background/glossary.yaml", "terms: invalid")
    args = (*EXPLAIN, "--namespace", "global")
    result = ranked(trial, "pivot", *args)
    assert result["expanded"] == "pivot pivoting translation pin"
    assert {item["origin"] for item in result["queries"][0]["additions"]} == {"project"}
    assert "KN-trim-offset" in [h["address"] for h in ranked(trial, "스프라이트 변위", *args)["hits"][:5]]
    assert ranked(trial, "pivot", *KN, "--all-namespaces", code=2)["error"]["code"] == "DOCS_GLOSSARY_INVALID"


def test_address_pins_survive_heading_edits(trial: Path, write: Write) -> None:
    for name in ("Pivot", "Anchor"):
        write(TERMS, GLOSSARY.replace("## Pivot", f"## {name}"))
        args = (
            "frame",
            "--query",
            "frame",
            "--query",
            "KN-old#pivot",
            "--query",
            "KN-animation",
            "--query",
            "translation",
            *EXPLAIN,
        )
        hits = ranked(trial, *args, "--limit", "0")["hits"]
        keys = [h["address"] for h in hits]
        assert len(keys) == len(set(keys))
        assert keys[:2] == ["KN-animation#pivot", "KN-animation"] and "KN-animation#offset" in keys
        assert hits[0]["pins"] == [{"ordinal": 3, "reason": "alias"}]
        assert hits[1]["contributions"] == [] and hits[1]["score"] is None
        assert hits[1]["pins"] == [{"ordinal": 4, "reason": "id"}]
        assert {c["ordinal"] for h in hits for c in h["contributions"]}.issubset({1, 3, 4, 5})
        assert ranked(trial, *args, "--limit", "2")["hits"] == hits[:2]
        assert name in invoke(trial, "resolve", keys[0])
        assert "Character placement" in invoke(trial, "show", keys[0])
        assert "Distance" in invoke(trial, "show", "KN-animation#offset")
    for missing in ("KN-animation#Pivot", "KN-animation#absent", "KN-equipment#pivot"):
        assert not any(h["pinned"] for h in ranked(trial, missing, *KN, "--topic", "animation")["hits"])
    assert not ranked(trial, "nothing", *KN, "--topic", "empty")["hits"]
    for kinds in ((), (*KN, "--kind", "spec")):
        assert ranked(trial, "pivot", *kinds, "--topic", "animation", code=2)["error"]["code"] == "ARGUMENT_INVALID"
        hits = ranked(trial, "pivot", *kinds)["hits"]
        assert len(hits) == 2 and all("address" not in h for h in hits)
    assert ranked(trial, "pivot", *KN, "--topic", "BAD", code=2)["error"]["code"] == "ARGUMENT_INVALID"
    write(TERMS, GLOSSARY + "## Ambiguous {#pivot}\n")
    assert ranked(trial, "pivot", *KN, code=2)["error"]["code"] == "DOCS_ENTRY_DUPLICATE"
    write(MACHINE, GLOSSARY)
    assert ranked(trial, "pivot", *KN, "--namespace", "global", code=2)["error"]["code"] == "DOCS_ID_DUPLICATE"


@pytest.mark.parametrize("problem", [SearchExtraMissingError, ModelNotFoundError, ModelInvalidError])
def test_model_diagnostics_and_fallback(trial: Path, problem: type[SearchError]) -> None:
    with patch(MODEL, side_effect=problem("fixture")):
        if problem is ModelInvalidError:
            assert ranked(trial, "pivot", *KN, mode="auto", code=2)["error"]["code"] == "SEARCH_MODEL_INVALID"
        else:
            assert ranked(trial, "pivot", *KN, mode="auto")["mode"] == "lexical"
        for mode in ("dense", "hybrid"):
            assert ranked(trial, "pivot", *KN, mode=mode, code=2)["error"]["code"] == problem.code


def test_inline_code_survives_projection(trial: Path, write: Write) -> None:
    meaning = "Anchor with `pivotSize` before drawing."
    write(TERMS, GLOSSARY.replace("Character placement origin.", meaning))
    assert meaning in invoke(trial, "terms", "pivot")
    assert ranked(trial, "pivotSize", *KN)["hits"][0]["section"] == "definition"


def test_merged_metadata_retains_positions(trial: Path, write: Write) -> None:
    write(TERMS, GLOSSARY.replace("id: KN-animation", "<<: {id: KN-animation}"))
    assert ranked(trial, "KN-animation", *KN)["hits"][0]["line"] == 2
    write(
        PAGE,
        TRIM.replace("terms: [sprite displacement]", "<<:\n  terms: [trajectory]\n  when: [Shadow]\n  summary: Wrong"),
    )
    assert ranked(trial, "trajectory", *KN)["hits"][0]["line"] == 11
    assert not ranked(trial, "shadow", *KN)["hits"]
    assert ranked(trial, "coordinates", *KN)["hits"][0]["line"] == 5
    write(
        PAGE,
        TRIM.replace("when:\n  - Noise after rotation", "<<: {when: [Stagger]}\nunused:\n  - Noise after rotation"),
    )
    assert ranked(trial, "stagger", *KN)["hits"][0]["line"] == 6


def test_spelling_additions_in_source_order(trial: Path, write: Write) -> None:
    write(
        TERMS,
        GLOSSARY.replace("Terms: placement anchor\nEquivalent: 기준점", "Equivalent: 기준점\nTerms: placement anchor"),
    )
    result = ranked(trial, "pivot", *EXPLAIN, "--topic", "animation")
    assert result["expanded"] == "pivot 기준점 placement anchor"
    assert [row["term"] for row in result["queries"][0]["additions"]] == ["기준점", "placement anchor"]


def test_leading_dash_continuation(trial: Path) -> None:
    output = CliRunner().invoke(cli, ["docs", "terms", "-w", str(trial), "--limit", "1", "--", "--pivot"])
    assert output.exit_code == 0
    command = shlex.split(output.stdout.splitlines()[-1].removeprefix("[NEXT_CMD: ").removesuffix("]"))
    page = CliRunner().invoke(cli, command[3:])
    assert page.exit_code == 0
    assert "KN-equipment#pivot" in page.stdout and "offset=1" in page.stdout


def test_page_additions_preserve_header_order_and_display_title(trial: Path, write: Write) -> None:
    write(
        PAGE,
        TRIM.replace("terms: [sprite displacement]\n", "").replace(
            "title: Trim offset", "terms: [sprite displacement]\ntitle: Trim offset"
        ),
    )
    result = ranked(trial, "자르기 오프셋", *EXPLAIN)
    assert result["expanded"] == "자르기 오프셋 sprite displacement Trim offset"
    assert [row["term"] for row in result["queries"][0]["additions"]] == ["sprite displacement", "Trim offset"]
    assert 'name="Trim offset"' in invoke(trial, "terms", "sprite displacement")
