"""The manifest ``model.toml``: its form and its fit to the document and the files."""

from __future__ import annotations

import pytest

from devkit_docs.features.invariant_models.models.manifest import DEFAULT_TIMEOUT_SECONDS
from devkit_docs.features.invariant_models.services.validation import properties, read_manifest

from .conftest import HEAD, MANIFEST, RULES, SUBJECT, source

CAP = "CAP-DOCS-invariant-models"


def _problems(manifest: str = MANIFEST, rules: str = RULES, **files: str) -> list[str]:
    return read_manifest(source(HEAD + SUBJECT + rules, {"model.toml": manifest, **files}))[1]


@pytest.mark.contract(f"{CAP}#manifest")
def test_a_valid_manifest_keeps_the_order_of_its_entries() -> None:
    limited = MANIFEST + "timeout_seconds = 7\n"
    manifest, problems = read_manifest(source(files={"model.toml": limited}))
    assert problems == []
    assert manifest is not None
    assert [(run.config, run.expected, run.time_limit) for run in manifest.runs] == [
        ("Holds.cfg", "holds", DEFAULT_TIMEOUT_SECONDS),
        ("Stuck.cfg", "temporal", 7),
    ]


@pytest.mark.contract(f"{CAP}#invalid-manifest", f"{CAP}#manifest")
@pytest.mark.parametrize(
    ("manifest", "problem"),
    [
        ("", "model.toml is missing"),
        ("x = [", "model.toml is no valid TOML"),
        (f"extra = 1\n{MANIFEST}", "unknown key 'extra'"),
        (MANIFEST.replace("[rules]", "[rules]\nother = []"), "[rules]: unknown key 'other'"),
        (MANIFEST.replace("uncovered", "# uncovered"), "[rules] uncovered: expected a list"),
        (MANIFEST.replace('uncovered = ["INV-order-owner#named-owner"]', "uncovered = [1]"), "[rules] uncovered:"),
        (MANIFEST.split("[[run]]")[0], "[[run]]: expected one entry per .cfg file, found none"),
        (MANIFEST.replace("[[run]]", "[[runs]]"), "unknown key 'runs'"),
        (MANIFEST.replace('expect = "holds"', 'expect = "holds"\nworkers = 2'), "[[run]] Holds.cfg: unknown key"),
        (MANIFEST.replace('expect = "holds"', ""), "[[run]] Holds.cfg: expect is missing"),
        (MANIFEST.replace('"holds"', '"passes"'), "expect must be one of holds, invariant, temporal"),
        (MANIFEST.replace('"holds"', '"invariant"'), 'expect = "invariant" needs violates'),
        (MANIFEST.replace('"holds"', '"invariant"\nviolates = " "'), "violates must be the name of an invariant"),
        (MANIFEST.replace('"holds"', '"holds"\nviolates = "X"'), "violates is allowed only"),
        (MANIFEST.replace('"holds"', '"holds"\ntimeout_seconds = 0'), "timeout_seconds must be a positive integer"),
        (MANIFEST.replace('"holds"', '"holds"\ntimeout_seconds = true'), "timeout_seconds must be a positive integer"),
        (MANIFEST.replace("Holds.cfg", "../Holds.cfg"), "config must be the name"),
        (MANIFEST.replace("Holds.cfg", "-Holds.cfg"), "config must be the name"),
        (MANIFEST.replace("Holds.cfg", "Holds"), "config must be the name"),
        (MANIFEST.replace('"Orders"', '"sub/Orders"'), "module must be a module name"),
        (MANIFEST.replace('"Orders"', '"Orders.tla"'), "module must be a module name"),
        (MANIFEST.replace("Holds.cfg", "Gone.cfg"), "[[run]] Gone.cfg: no such file"),
        (MANIFEST.replace("Holds.cfg", "Gone.cfg"), "Holds.cfg: the configuration has no [[run]] entry"),
        (MANIFEST.replace("Holds.cfg", "Stuck.cfg"), "[[run]] Stuck.cfg: listed 2 times"),
        (MANIFEST.replace('"Orders"', '"Gone"'), "no module file Gone.tla"),
    ],
)
def test_a_broken_entry_is_named(manifest: str, problem: str) -> None:
    assert any(problem in found for found in _problems(manifest)), _problems(manifest)


@pytest.mark.contract(f"{CAP}#listed-rules", f"{CAP}#manifest")
@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("#one-owner", "#gone", "[rules] INV-order-owner#gone: INV-order-owner has no such rule"),
        ("INV-order-owner#one-owner", "one-owner", "[rules] one-owner: no rule ID INV-order-owner#<slug>"),
        ("INV-order-owner#one-owner", "INV-order-holder#one-owner", "no rule ID INV-order-owner#<slug>"),
        ("#one-owner", "#named-owner", "INV-order-owner#named-owner: listed 2 times"),
        ("#one-owner", "#named-owner", "INV-order-owner#one-owner: the rule stands in neither"),
        ("#one-owner", "#named-owner", "INV-order-owner#named-owner: its slug occurs in no .tla file"),
    ],
)
def test_the_lists_fit_the_rules_of_the_document(old: str, new: str, problem: str) -> None:
    assert any(problem in found for found in _problems(MANIFEST.replace(old, new)))


@pytest.mark.contract(f"{CAP}#listed-rules")
@pytest.mark.parametrize(
    ("module", "found"),
    [
        ('{"one-owner"}', True),
        ("\\* one-owner, two", True),
        ('{"one-owner-only"}', False),
        ('{"no-one-owner"}', False),
        ("one_owner", False),
    ],
)
def test_a_slug_counts_as_a_whole_token(module: str, found: bool) -> None:
    assert (_problems(**{"Orders.tla": module}) == []) == found


@pytest.mark.contract(f"{CAP}#manifest")
def test_a_planned_rule_may_be_missing() -> None:
    assert _problems(rules=RULES + "3. **New**: [planned] A new rule.\n") == []
    for marker in ("", "[partial] "):
        (problem,) = _problems(rules=RULES + f"3. **New**: {marker}A new rule.\n")
        assert problem == "[rules] INV-order-owner#new: the rule stands in neither model nor uncovered"


@pytest.mark.contract(f"{CAP}#listed-rules")
def test_a_rule_a_modelled_planned_rule_replaces_stays_uncovered() -> None:
    rules = RULES + "3. **Known owner**: [planned] Replaces **Named owner**. An owner MUST be known.\n"
    manifest = MANIFEST.replace('#one-owner"]', '#one-owner", "INV-order-owner#known-owner"]')
    module = {"Orders.tla": '{"one-owner", "known-owner", "named-owner"}'}
    assert _problems(manifest, rules, **module) == []
    modelled = manifest.replace("uncovered =", "uncovered = []\n#").replace(
        '#known-owner"]', '#known-owner", "INV-order-owner#named-owner"]'
    )
    (problem,) = _problems(modelled, rules, **module)
    assert problem.startswith("[rules] INV-order-owner#named-owner: replaced by the planned rule")


@pytest.mark.contract(f"{CAP}#listed-rules")
def test_a_modelled_planned_rule_replaces_one_rule() -> None:
    rules = (
        RULES + "3. **Known owner**: [planned] Replaces **Named owner** and **One owner**. An owner MUST be known.\n"
    )
    manifest = MANIFEST.replace('#one-owner"]', '#one-owner", "INV-order-owner#known-owner"]')
    (problem,) = _problems(manifest, rules, **{"Orders.tla": '{"one-owner", "known-owner"}'})
    assert problem.startswith("[rules] INV-order-owner#known-owner: its first sentence must be exactly")


@pytest.mark.contract(f"{CAP}#listed-rules")
def test_rules_without_an_own_id_are_named() -> None:
    assert any("share this ID" in found for found in _problems(rules=RULES + "3. **One owner**: Again.\n"))
    assert any("has no valid rule ID" in found for found in _problems(rules=RULES + "3. **장비**: Again.\n"))


@pytest.mark.contract(f"{CAP}#invalid-manifest")
def test_a_missing_subject_and_a_link_are_named() -> None:
    (problem,) = read_manifest(source(HEAD + RULES))[1]
    assert problem.startswith("INV-order-owner has no section '## Subject'")
    manifest, problems = read_manifest(source(links=("Extra.cfg",)))
    assert manifest is None
    assert problems == ["Extra.cfg: a symbolic link; the files of a model are regular files"]


@pytest.mark.contract(f"{CAP}#expected-result")
@pytest.mark.parametrize("config", ["SPECIFICATION Spec\n", "PROPERTY A B\n", "PROPERTY A\nPROPERTIES B\n"])
def test_a_temporal_entry_needs_exactly_one_property(config: str) -> None:
    (problem,) = _problems(**{"Stuck.cfg": config})
    assert problem.startswith("[[run]] Stuck.cfg: expect = 'temporal' needs a configuration with exactly one property")


def test_properties_ignores_comments_and_other_sections() -> None:
    config = "\\* PROPERTY No\nPROPERTIES\n  Ends \\* why\n(* PROPERTY\nNo *)\nINVARIANT Safe\nCONSTANT A = 1\n"
    assert properties(config) == ["Ends"]
