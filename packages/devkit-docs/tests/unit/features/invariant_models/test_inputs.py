"""The digests of a model run's inputs: what changes them and what does not."""

from __future__ import annotations

import pytest

from devkit_docs.features.invariant_models.models.manifest import parse_manifest
from devkit_docs.features.invariant_models.models.pin import CheckerPin
from devkit_docs.features.invariant_models.services.inputs import changed_inputs, joint_digest, run_inputs, subject_text

from .conftest import FILES, HEAD, MANIFEST, RULES, SUBJECT, source

PIN = CheckerPin("tools/a.jar", "1.7.4", "a" * 64)
INPUTS = "CAP-DOCS-invariant-models#inputs"
ONE = "1. **One owner**: An order MUST have at most one owner.\n"


def _inputs(rule: str = ONE, subject: str = SUBJECT, manifest: str = MANIFEST, **files: str) -> dict[str, str]:
    text = HEAD + subject + RULES.replace(ONE, rule)
    model = source(text, {"model.toml": manifest, **files})
    return run_inputs(model, parse_manifest(model.files["model.toml"]), PIN)


@pytest.mark.contract(INPUTS)
def test_the_inputs_have_one_digest_each() -> None:
    assert sorted(_inputs()) == [
        "checker",
        "file:Holds.cfg",
        "file:Orders.tla",
        "file:Stuck.cfg",
        "manifest",
        "rule:one-owner",
        "subject",
    ]


@pytest.mark.contract(INPUTS)
@pytest.mark.parametrize(
    ("rule", "same"),
    [
        ("1. **One owner**: An order  MUST have at\n   most one\n\n   owner.\n", True),
        ("7. **One owner**: An order MUST have at most one owner.\n", True),
        ("1. **One owner**: [planned] An order MUST have at most one owner.\n", True),
        ("1. **One owner**: [partial] An order MUST have at most one owner.\n", True),
        ("1. **One owner**: [planned: PROP-x] An order MUST have at most one owner.\n", True),
        ("1. **One owner**: [planned] Replaces **Single\n   owner**. An order MUST have at most one owner.\n", True),
        ("1. **One owner**: Replaces **Single owner**. An order MUST have at most one owner.\n", True),
        ("1. **One owner**: An order MUST have at most two owners.\n", False),
        ("1. **One owner**: An order MUST have at most one owner. Replaces **Single owner**.\n", False),
        ("1. **One owner**: An order [planned] MUST have at most one owner.\n", False),
        ("1. **One owner**: An order MUST have at most one owner.\n   - Except a draft.\n", False),
        ("1. **ONE owner**: An order MUST have at most one owner.\n", False),
    ],
)
def test_the_digest_of_a_rule_follows_its_statement(rule: str, same: bool) -> None:
    assert changed_inputs(_inputs(), _inputs(rule)) == ([] if same else ["rule:one-owner"])


@pytest.mark.contract(INPUTS)
@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("Replaces **Single owner** for paid orders, which MUST NOT have **two owners**.", "which MAY have"),
        ("Replaces **Single owner** and **Named owner**. An order MUST have one owner.", "An order MAY have"),
        ("An order, see **owner**: Replaces **A**, MUST wait **long**.", "MAY go"),
    ],
)
def test_only_an_exact_leading_sentence_is_left_out(before: str, after: str) -> None:
    changed = (
        before.replace("which MUST NOT have", after).replace("An order MUST have", after).replace("MUST wait", after)
    )
    assert changed != before
    one, two = (_inputs(f"1. **One owner**: {text}\n") for text in (before, changed))
    assert changed_inputs(one, two) == ["rule:one-owner"]


@pytest.mark.contract(INPUTS)
def test_a_marker_after_an_explicit_id_is_ignored() -> None:
    delivered = "1. **장비** {#one-owner}: An order MUST have one owner.\n"
    planned = "1. **장비** {#one-owner}: [planned] An order MUST have one owner.\n"
    assert changed_inputs(_inputs(planned), _inputs(delivered)) == []


@pytest.mark.contract(INPUTS)
@pytest.mark.parametrize(
    ("before", "after", "same"),
    [
        ("`DOMAIN-order`", "`DOMAIN-purchase`", True),
        ("[DOMAIN-order]", "[DOMAIN-purchase]", True),
        ("`CAP-A-x#limit`", "`CAP-B-y#limit`", True),
        ("[CAP-A-x#limit]", "[CAP-B-y#limit]", True),
        ("`CAP-A-x#limit`", "`CAP-A-x#other`", False),
        ("`CAP-A-x#limit`", "`CAP-A-x`", False),
        ("`INV-order-owner#named-owner`", "`INV-other#named-owner`", False),
        ("`INV-order-holder#named-owner`", "`INV-other#named-owner`", False),
        ("DOMAIN-order", "DOMAIN-purchase", False),
    ],
)
def test_only_the_document_part_of_a_reference_to_another_document_is_ignored(
    before: str, after: str, same: bool
) -> None:
    rule = "1. **One owner**: An order follows {}.\n"
    changed = changed_inputs(_inputs(rule.format(before)), _inputs(rule.format(after)))
    assert changed == ([] if same else ["rule:one-owner"])
    section = "## Subject\nSee {}.\n\n"
    changed = changed_inputs(_inputs(subject=section.format(before)), _inputs(subject=section.format(after)))
    assert changed == ([] if same else ["subject"])


@pytest.mark.contract(INPUTS)
def test_the_subject_reaches_to_the_next_section() -> None:
    model = source()
    text = subject_text(model.document, model.text)
    assert text == "An order is open or owned, see `<document>`. ### States Two states."
    renumbered = SUBJECT.replace("## 1. Subject", "## Subject")
    assert changed_inputs(_inputs(), _inputs(subject=renumbered)) == []
    assert changed_inputs(_inputs(), _inputs(subject=SUBJECT.replace("Two", "Three"))) == ["subject"]
    for other in ("### Subject\n\n", "## Subjects\n\n", "```\n## Subject\n```\n\n"):
        model = source(HEAD + other + RULES)
        assert subject_text(model.document, model.text) is None


@pytest.mark.contract(INPUTS)
def test_files_the_manifest_and_the_checker_are_inputs() -> None:
    base = _inputs()
    changed = {"Orders.tla": FILES["Orders.tla"] + " ", "Holds.cfg": FILES["Holds.cfg"] + "\n"}
    assert changed_inputs(base, _inputs(**changed)) == ["file:Holds.cfg", "file:Orders.tla"]
    assert changed_inputs(base, _inputs(**{"notes.txt": "x", "record.json": "{}"})) == []
    assert changed_inputs(base, _inputs(manifest=MANIFEST.replace('"holds"', '"holds"\ntimeout_seconds = 5'))) == [
        "manifest"
    ]
    model = source()
    manifest = parse_manifest(model.files["model.toml"])
    for pin in (CheckerPin("tools/a.jar", "1.8.0", "a" * 64), CheckerPin("tools/a.jar", "1.7.4", "b" * 64)):
        assert changed_inputs(base, run_inputs(model, manifest, pin)) == ["checker"]
    assert run_inputs(model, manifest, CheckerPin("~/b.jar", "1.7.4", "a" * 64)) == base


@pytest.mark.contract(INPUTS)
def test_the_uncovered_list_is_no_input() -> None:
    manifest = MANIFEST.replace("#named-owner", "#other").replace("[rules]", "# a comment\n[rules]")
    assert changed_inputs(_inputs(), _inputs(manifest=manifest)) == []
    both = MANIFEST.replace('#one-owner"]', '#one-owner", "INV-order-owner#named-owner"]')
    assert changed_inputs(_inputs(), _inputs(manifest=both)) == ["manifest", "rule:named-owner"]


def test_the_joint_digest_covers_names_and_digests() -> None:
    assert joint_digest({"a": "1", "b": "2"}) == joint_digest({"b": "2", "a": "1"})
    assert joint_digest({"a": "1", "b": "2"}) != joint_digest({"a": "2", "b": "1"})
