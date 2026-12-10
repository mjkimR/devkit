"""Reconcile closure, low-effort reconcile and deferred-work citation follow ``SPEC-lighter-spec-pipeline``.

A closing ``reconcile-check`` repeats only findings still open or waived, the Unit-path ``low`` reconcile is a
``reconcile-check`` envelope, and a deferred-work destination is cited by an ID confirmed with ``devkit docs resolve``.
"""

from __future__ import annotations

import re

import pytest
import yaml
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw, text

LOOP = "skills/spec/references/review-loop.md"
COMPLETION = "skills/spec/references/completion.md"
EFFORT = "skills/spec/references/effort.md"


def _closure_section() -> str:
    return raw(LOOP).split("### Reconcile finding closure", 1)[1].split("## 2.", 1)[0]


def _deferred_work() -> str:
    return raw(COMPLETION).split("## Deferred Work", 1)[1].split("\n## ", 1)[0]


# AC-03
@pytest.mark.contract("CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor")
def test_closing_reconcile_check_repeats_only_open_or_waived_findings() -> None:
    section = _closure_section()
    flat_section = " ".join(section.split())
    assert "verify the whole reflection again" in flat_section
    assert "Name the earlier reconcile-check in the summary" in flat_section
    assert "repeat each earlier finding still open or waived, a waived one with its `waiver` reason" in flat_section
    assert "Cite a finding this check resolved by the earlier record instead of repeating it" in flat_section
    assert "The latest `reconcile-check` decides" in flat_section
    assert "repeat each earlier finding with its outcome" not in flat_section
    sample = section.split("<<'YAML'\n", 1)[1].split("\nYAML", 1)[0]
    findings = yaml.safe_load(sample)
    assert findings and all(item.get("resolution", "open") in {"open", "waived"} for item in findings)
    assert all(item["waiver"].strip() for item in findings if item.get("resolution") == "waived")
    assert "resolution: resolved" not in section
    assert re.search(r"--summary \"[^\"]*closes reconcile-check-01;[^\"]*cited by reconcile-check-01", section)


# AC-03
@pytest.mark.contract("CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor")
def test_completion_closes_reconcile_findings_by_the_same_rule() -> None:
    completion = text(COMPLETION)
    assert_rule(
        completion,
        "new `reconcile-check` that re-verifies the whole reflection",
        "names the earlier reconcile-check in its summary",
        "repeats each earlier finding still open or waived",
        "waived one with its waiver reason",
        "cite a resolved finding by the earlier record",
        "The latest `reconcile-check` decides",
    )


# AC-04
def test_low_effort_unit_reconcile_is_recorded_as_a_reconcile_check_envelope() -> None:
    match = re.search(r"^\| Development \(Unit path\) \|.*$", raw(EFFORT), re.MULTILINE)
    assert match
    low = match.group(0).split("|")[2]
    assert "self-checked reconcile, recorded as a `reconcile-check` envelope" in low


# AC-09
def test_deferred_work_cites_a_destination_confirmed_by_docs_resolve() -> None:
    section = _deferred_work()
    flat_section = " ".join(section.split())
    assert "by full ID in `reconcile.md` (a session: its final report), confirmed with `devkit docs resolve <ID>`" in (
        flat_section
    )
    steps = re.findall(r"^(\d+)\. ", section, re.MULTILINE)
    assert steps == ["1", "2", "3"]
    assert "Confirm the destination exists" not in section
    assert "`devkit docs list feedback`" not in section
    assert "`devkit docs list proposal`" not in section
