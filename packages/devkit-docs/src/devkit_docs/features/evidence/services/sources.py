"""Evidence sources: their declared entries, the validation of the rule IDs a source writes, and the merge of every
index into one (``CAP-DOCS-contract-evidence`` section 3.7).

``parse_sources`` checks each ``[[tool.docs.evidence.sources]]`` entry (the table's shape is checked by the
``[tool.docs]`` reader) and resolves its ``capabilities``; ``source_keys`` canonicalizes a source's ``rules`` keys
through the shared rule resolution and turns every key that is invalid, unresolved or outside the source's scope into a
dropped link (``ADR-warning-source-keys``); ``merge`` lists the pytest tests first in collection order, then each
source's sorted by node, sums ``collected`` and keeps every dropped link, the pytest run's first.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path, PurePosixPath

from devkit.advisory import AdvisoryError
from devkit_core.core import is_safe_relpath

from devkit_docs.base.errors import DocsConfigError
from devkit_docs.features.documents import DocumentIndex, Kind
from devkit_docs.features.documents.models.ids import split_citation
from devkit_docs.features.evidence.models.errors import SOURCE_OUT_OF_SCOPE, ContractMarkerInvalidError
from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest, InvalidLink
from devkit_docs.features.evidence.models.source import PYTEST, EvidenceSource

SOURCE_NAME = re.compile(r"^[a-z0-9-]+$")
REQUIRED = {"name", "command"}
ALLOWED = REQUIRED | {"cwd", "setup", "capabilities"}


def parse_sources(
    root: Path, entries: Sequence[Mapping[str, object]], documents: Callable[[], DocumentIndex]
) -> tuple[EvidenceSource, ...]:
    """The sources ``entries`` declare, in order; ``DOCS_CONFIG_INVALID`` naming the first malformed value.
    ``documents`` yields the project's document index, read only when an entry declares ``capabilities``."""
    found: list[EvidenceSource] = []
    for position, entry in enumerate(entries):
        where = f"config tool.docs.evidence.sources[{position}]"
        keys = set(entry)
        if not keys >= REQUIRED or not keys <= ALLOWED:
            raise DocsConfigError(
                f"{where}: expected the keys name and command, optionally cwd, setup and capabilities, got "
                f"{', '.join(sorted(keys))}"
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
        capabilities = _capabilities(where, entry["capabilities"], documents()) if "capabilities" in entry else None
        found.append(EvidenceSource(name, tuple(command), cwd, setup, capabilities))  # type: ignore[arg-type]
    return tuple(found)


def _capabilities(where: str, value: object, index: DocumentIndex) -> tuple[str, ...]:
    """The canonical IDs of a ``capabilities`` value, in written order; ``DOCS_CONFIG_INVALID`` naming the value
    otherwise."""
    if not isinstance(value, list) or not value or not all(isinstance(item, str) and item for item in value):
        raise DocsConfigError(f"{where}: capabilities must be a non-empty array of capability IDs, got {value!r}")
    canonical: list[str] = []
    for written in value:
        try:
            document = index.resolve(written)
        except AdvisoryError as error:
            raise DocsConfigError(
                f"{where}: capabilities: {written} does not resolve ({error.code}): {error.message}"
            ) from error
        if document.kind is not Kind.CAPABILITY:
            raise DocsConfigError(f"{where}: capabilities: {written} is a {document.kind} document, not a capability")
        if document.id in canonical:
            raise DocsConfigError(f"{where}: capabilities: {written} repeats {document.id}")
        canonical.append(document.id)
    return tuple(canonical)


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


def source_keys(
    index: DocumentIndex, source: EvidenceSource, rules: Mapping[str, Sequence[EvidenceTest]]
) -> tuple[dict[str, str], list[InvalidLink]]:
    """The canonical rule ID of every valid key ``source`` wrote in ``rules``, and a dropped link for every other key,
    in key order: one that is not a rule ID (``CONTRACT_MARKER_INVALID``), does not resolve (the resolution's code)
    or names a rule outside the source's ``capabilities`` (``EVIDENCE_SOURCE_OUT_OF_SCOPE``), with the first node under
    it."""
    canonical: dict[str, str] = {}
    dropped: list[InvalidLink] = []
    for key, tests in rules.items():
        node = tests[0].node if tests else "-"
        if split_citation(key) is None:
            reason = "names a document without a rule fragment" if "#" not in key else "is not a rule ID"
            error = ContractMarkerInvalidError(f"{key} {reason}; expected <CAP ID>#<slug>")
            dropped.append(InvalidLink(node, key, error.code, error.message, source.name))
            continue
        try:
            document, rule, _ = index.lookup_rule(key)
        except AdvisoryError as error:
            dropped.append(InvalidLink(node, key, error.code, error.message, source.name))
            continue
        if not source.covers(document.id):
            scope = ", ".join(source.capabilities or ())
            message = f"{key} names a rule of {document.id}, outside the source's capabilities ({scope})"
            dropped.append(InvalidLink(node, key, SOURCE_OUT_OF_SCOPE, message, source.name))
            continue
        canonical[key] = DocumentIndex.rule_id(document, rule)
    return canonical, dropped


def source_tests(name: str, written: EvidenceIndex, canonical: Mapping[str, str]) -> dict[str, list[EvidenceTest]]:
    """The tests of a source's index under canonical rule IDs, each named with the source, sorted by node, and listed
    once per rule however many keys of it name the test."""
    listed: dict[str, dict[str, EvidenceTest]] = {}
    for key, tests in written.rules.items():
        rule = canonical.get(key)
        if rule is None:
            continue
        for test in tests:
            listed.setdefault(rule, {}).setdefault(test.node, replace(test, source=name))
    return {rule: [tests[node] for node in sorted(tests)] for rule, tests in listed.items()}


SourceTests = tuple[int, Mapping[str, Sequence[EvidenceTest]], Sequence[InvalidLink]]
"""What one source contributes: its ``collected`` count, its tests per canonical rule ID and its dropped links."""


def merge(pytest: EvidenceIndex, sources: Sequence[SourceTests]) -> EvidenceIndex:
    """One index: the pytest tests of each rule first, then each source's in the order given; ``collected`` is the sum
    of the pytest items and each source's ``collected``; ``invalid`` lists the pytest run's dropped links, then each
    source's in the order given."""
    rules: dict[str, list[EvidenceTest]] = {rule: list(tests) for rule, tests in pytest.rules.items()}
    collected = pytest.collected
    invalid = list(pytest.invalid)
    for count, tests_by_rule, dropped in sources:
        collected += count
        invalid.extend(dropped)
        for rule, tests in tests_by_rule.items():
            rules.setdefault(rule, []).extend(tests)
    return EvidenceIndex(collected, {rule: tuple(tests) for rule, tests in rules.items()}, tuple(invalid))
