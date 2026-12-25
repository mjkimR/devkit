"""The opt-in ``Entrypoints:`` line of a capability rule (``SPEC-rule-status-lookup`` AC-07)."""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from devkit_docs.features.documents.models.rules import rules_with_markers
from devkit_docs.features.evidence.services.entrypoints import RuleEntrypoints, rule_entrypoints

TEXT = textwrap.dedent(
    """\
    # X

    1. **Listed**: the rule.
       Entrypoints: `src/a.py`, `./src/a.py`, `src/b.py`
    2. **Bad**: the rule.
       Entrypoints: `src`, `missing.py`, `/abs.py`, `src/*.py`, src/a.py
    3. **Fenced**: the rule.

       ```text
       Entrypoints: `src/a.py`
       ```
    4. **Commented**: the rule.
       <!-- Entrypoints: `src/a.py` -->
    5. **Spanned**: the rule `Entrypoints:` `src/a.py`.
    6. **Without**: the rule.
    7. **Later**: the rule.
       more text

       Entrypoints: `src/b.py`
    """
)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.py").write_text("", encoding="utf-8")
    (tmp_path / "src/b.py").write_text("", encoding="utf-8")
    return tmp_path


def _of(root: Path, slug: str) -> RuleEntrypoints:
    (rule,) = (rule for rule in rules_with_markers(TEXT)[0] if rule.slug == slug)
    return rule_entrypoints(root, TEXT, rule, f"CAP-A-x#{slug}", "docs/behavior/capabilities/a/CAP-A-x.md")


@pytest.mark.contract("CAP-DOCS-contract-evidence#rule-entrypoints")
def test_existing_files_are_listed_normalized_once_in_written_order(root: Path) -> None:
    assert _of(root, "listed") == RuleEntrypoints(("src/a.py", "src/b.py"), ())
    assert _of(root, "later").paths == ("src/b.py",)


@pytest.mark.contract("CAP-DOCS-contract-evidence#rule-entrypoints")
def test_every_bad_item_is_left_out_with_a_warning(root: Path) -> None:
    found = _of(root, "bad")
    assert found.paths == ()
    assert [warning.code for warning in found.invalid] == ["RULE_ENTRYPOINT_INVALID"] * 5
    messages = [warning.message for warning in found.invalid]
    assert all(message.startswith("CAP-A-x#bad: entrypoint ") for message in messages)
    assert "names a directory" in messages[0]
    assert "does not exist" in messages[1]
    assert "not a literal workspace-relative path" in messages[2]
    assert "not a literal workspace-relative path" in messages[3]
    assert "not a code span" in messages[4]
    assert {tuple(warning.target_files) for warning in found.invalid} == {
        ("docs/behavior/capabilities/a/CAP-A-x.md:6",)
    }


@pytest.mark.parametrize("slug", ["fenced", "commented", "spanned", "without"])
@pytest.mark.contract("CAP-DOCS-contract-evidence#rule-entrypoints")
def test_lookalikes_and_rules_without_the_line_yield_nothing(root: Path, slug: str) -> None:
    assert _of(root, slug) == RuleEntrypoints()
