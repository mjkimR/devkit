"""Evidence sources: their declared entries, the validation of the rule IDs a source writes, and the merge of every
index into one (``CAP-DOCS-contract-evidence`` section 3.7).

``parse_sources`` checks each ``[[tool.docs.evidence.sources]]`` entry (the table's shape is checked by the
``[tool.docs]`` reader); ``source_keys`` canonicalizes a source's ``rules`` keys through the shared rule resolution and
reports every failing key; ``merge`` lists the pytest tests first in collection order, then each source's sorted by
node, and sums ``collected``.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath

from devkit.advisory import AdvisoryError
from devkit_core.core import is_safe_relpath

from devkit_docs.base.errors import DocsConfigError
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.models.ids import split_citation
from devkit_docs.features.evidence.models.errors import ContractMarkerInvalidError
from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.models.source import PYTEST, EvidenceSource

SOURCE_NAME = re.compile(r"^[a-z0-9-]+$")
REQUIRED = {"name", "command"}
ALLOWED = REQUIRED | {"cwd", "setup"}


def parse_sources(root: Path, entries: Sequence[Mapping[str, object]]) -> tuple[EvidenceSource, ...]:
    """The sources ``entries`` declare, in order; ``DOCS_CONFIG_INVALID`` naming the first malformed value."""
    found: list[EvidenceSource] = []
    for position, entry in enumerate(entries):
        where = f"config tool.docs.evidence.sources[{position}]"
        keys = set(entry)
        if not keys >= REQUIRED or not keys <= ALLOWED:
            raise DocsConfigError(
                f"{where}: expected the keys name and command, optionally cwd and setup, got {', '.join(sorted(keys))}"
            )
        name, command, cwd, setup = (entry.get(key) for key in ("name", "command", "cwd", "setup"))
        if not isinstance(name, str) or not SOURCE_NAME.match(name) or name == PYTEST:
            raise DocsConfigError(
                f"{where}: name must be lower-case letters, digits and - and not {PYTEST!r}, got {name!r}"
            )
        if any(other.name == name for other in found):
            raise DocsConfigError(f"{where}: name {name!r} is already declared")
        if not isinstance(command, list) or not command or not all(isinstance(item, str) and item for item in command):
            raise DocsConfigError(f"{where}: command must be a non-empty array of non-empty strings, got {command!r}")
        if cwd is not None:
            _check_cwd(root, where, cwd)
        if setup is not None and (not isinstance(setup, str) or not setup.strip() or "\n" in setup):
            raise DocsConfigError(f"{where}: setup must be one non-empty line, got {setup!r}")
        found.append(EvidenceSource(name, tuple(command), cwd, setup))  # type: ignore[arg-type]
    return tuple(found)


def _check_cwd(root: Path, where: str, cwd: object) -> None:
    if not isinstance(cwd, str) or not is_safe_relpath(cwd):
        raise DocsConfigError(f"{where}: cwd must be a workspace-relative directory, got {cwd!r}")
    if not is_safe_relpath(cwd, canonical=True):
        raise DocsConfigError(
            f"{where}: cwd must be in canonical form (no ./, //, or trailing /), got {cwd!r}",
            fix=f"Write cwd = {PurePosixPath(cwd).as_posix()!r} in [[tool.docs.evidence.sources]] of .devkit/config.toml",
        )
    if not (root / cwd).is_dir():
        raise DocsConfigError(f"{where}: cwd {cwd!r} is not an existing directory of the workspace")


@dataclass(frozen=True)
class KeyProblem:
    """A ``rules`` key of a source's index that is not a rule ID or does not resolve, with the first node under it."""

    key: str
    node: str
    error: AdvisoryError


def source_keys(
    index: DocumentIndex, rules: Mapping[str, Sequence[EvidenceTest]]
) -> tuple[dict[str, str], list[KeyProblem]]:
    """The canonical rule ID of every valid key of ``rules`` and a problem for every other key, in key order."""
    canonical: dict[str, str] = {}
    problems: list[KeyProblem] = []
    for key, tests in rules.items():
        node = tests[0].node if tests else "-"
        if split_citation(key) is None:
            reason = "names a document without a rule fragment" if "#" not in key else "is not a rule ID"
            problems.append(
                KeyProblem(key, node, ContractMarkerInvalidError(f"{key} {reason}; expected <CAP ID>#<slug>"))
            )
            continue
        try:
            document, rule, _ = index.lookup_rule(key)
        except AdvisoryError as error:
            problems.append(KeyProblem(key, node, error))
            continue
        canonical[key] = DocumentIndex.rule_id(document, rule)
    return canonical, problems


def source_tests(name: str, written: EvidenceIndex, canonical: Mapping[str, str]) -> dict[str, list[EvidenceTest]]:
    """The tests of a source's index under canonical rule IDs, each named with the source, sorted by node, and listed
    once per rule however many keys of it name the test."""
    listed: dict[str, dict[str, EvidenceTest]] = {}
    for key, tests in written.rules.items():
        rule = canonical[key]
        for test in tests:
            listed.setdefault(rule, {}).setdefault(test.node, replace(test, source=name))
    return {rule: [tests[node] for node in sorted(tests)] for rule, tests in listed.items()}


def merge(pytest: EvidenceIndex, sources: Sequence[tuple[int, Mapping[str, Sequence[EvidenceTest]]]]) -> EvidenceIndex:
    """One index: the pytest tests of each rule first, then each source's in the order given; ``collected`` is the sum
    of the pytest items and each source's ``collected``; ``invalid`` is the pytest run's (a source's is not read)."""
    rules: dict[str, list[EvidenceTest]] = {rule: list(tests) for rule, tests in pytest.rules.items()}
    collected = pytest.collected
    for count, tests_by_rule in sources:
        collected += count
        for rule, tests in tests_by_rule.items():
            rules.setdefault(rule, []).extend(tests)
    return EvidenceIndex(collected, {rule: tuple(tests) for rule, tests in rules.items()}, pytest.invalid)
