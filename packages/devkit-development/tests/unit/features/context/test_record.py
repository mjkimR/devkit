"""Parsing of the current-context record's title, Source: line and H2 headings."""

from __future__ import annotations

import pytest

from devkit_adaptive.features.context.models.headings import KERNEL_HEADINGS
from devkit_adaptive.features.context.services.record import is_commit_id, missing_headings, parse_record


def test_kernel_headings_are_the_template_order():
    assert KERNEL_HEADINGS == (
        "Goal and intended usage",
        "Retained decisions and current choices",
        "Documents",
        "Run and verify",
        "In flight",
        "Open questions and limitations",
        "Next useful action",
    )


def test_title_source_and_headings():
    record = parse_record("\n# Current context\n\nSource: abc123\n\n## Documents ##\n### Deeper\n##  In flight  \n")
    assert record.title == "Current context"
    assert record.source == "abc123"
    assert record.headings == ("Documents", "In flight")


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
@pytest.mark.parametrize(
    "text",
    [
        "# Title\n\nSome text\nSource: abc\n",
        "# Title\nSource:\n",
        "Source: abc\n# Title\n",
        "# Title\n```\nSource: abc\n```\n",
    ],
)
def test_source_must_be_first_non_blank_line_after_title(text):
    assert parse_record(text).source is None


def test_without_title():
    record = parse_record("## Documents\n")
    assert record.title is None
    assert record.source is None
    assert record.headings == ("Documents",)


def test_fenced_headings_do_not_count():
    record = parse_record("# T\nSource: x\n\n```md\n## Documents\n```\n~~~\n## In flight\n~~~\n## Run and verify\n")
    assert record.headings == ("Run and verify",)


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
def test_missing_headings_ignore_order_and_keep_required_order():
    record = parse_record("# T\nSource: x\n## In flight\n## Documents\n")
    assert missing_headings(record, ("Documents", "Goal", "In flight", "Next")) == ("Goal", "Next")


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("abc1234", True),
        ("ABC1234def", True),
        ("0" * 40, True),
        ("a" * 64, True),
        ("abc123", False),
        ("a" * 65, False),
        ("HEAD", False),
        ("main", False),
        ("HEAD~1", False),
        ("abc1234~1", False),
        ("origin/main", False),
    ],
)
def test_source_must_be_a_hexadecimal_commit_id(source, expected):
    assert is_commit_id(source) is expected
