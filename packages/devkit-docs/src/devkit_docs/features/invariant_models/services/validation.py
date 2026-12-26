"""The checks of a parsed manifest against its document and the files of its directory
(``CAP-DOCS-invariant-models#manifest``, ``#listed-rules``, ``#expected-result``)."""

from __future__ import annotations

import re
from collections import Counter

from devkit_docs.features.documents import PLANNED, Document, Rule
from devkit_docs.features.documents.models.ids import rule_id, rule_slug, split_citation
from devkit_docs.features.invariant_models.models.manifest import (
    TEMPORAL,
    Manifest,
    ManifestFormatError,
    parse_manifest,
)
from devkit_docs.features.invariant_models.models.source import CONFIG_SUFFIX, MANIFEST, MODULE_SUFFIX, ModelSource
from devkit_docs.features.invariant_models.services.inputs import names_no_single_rule, replaced_name, subject_text

# A TLC configuration is a sequence of sections, each opened by one of these words.
_SECTIONS = frozenset(
    [
        "CONSTANT",
        "CONSTANTS",
        "CONSTRAINT",
        "CONSTRAINTS",
        "ACTION_CONSTRAINT",
        "ACTION_CONSTRAINTS",
        "INVARIANT",
        "INVARIANTS",
        "INIT",
        "NEXT",
        "VIEW",
        "SYMMETRY",
        "SPECIFICATION",
        "PROPERTY",
        "PROPERTIES",
        "ALIAS",
        "POSTCONDITION",
        "PERIODIC",
        "_RL_REWARD",
        "CHECK_DEADLOCK",
        "TYPE",
        "TYPE_CONSTRAINT",
    ]
)
_PROPERTIES = ("PROPERTY", "PROPERTIES")
_COMMENT = re.compile(r"\(\*.*?\*\)|\\\*[^\n]*", re.DOTALL)


def read_manifest(source: ModelSource) -> tuple[Manifest | None, list[str]]:
    """The manifest of ``source`` and every problem of it: ``None`` when its form is broken, an empty list when the
    model can run."""
    if source.links:
        names = ", ".join(sorted(source.links))
        return None, [f"{names}: a symbolic link; the files of a model are regular files"]
    try:
        manifest = parse_manifest(source.files.get(MANIFEST))
    except ManifestFormatError as exc:
        return None, list(exc.problems)
    problems = [*_run_problems(source, manifest), *_rule_problems(source, manifest)]
    if subject_text(source.document, source.text) is None:
        problems.append(f"{source.document.id} has no section '## Subject', which is an input of every run")
    return manifest, problems


def _run_problems(source: ModelSource, manifest: Manifest) -> list[str]:
    problems: list[str] = []
    counts = Counter(run.config for run in manifest.runs)
    problems += [f"[[run]] {config}: listed {count} times" for config, count in counts.items() if count > 1]
    for run in manifest.runs:
        content = source.files.get(run.config)
        if content is None:
            problems.append(f"[[run]] {run.config}: no such file in {source.directory}/")
        elif run.expect == TEMPORAL and (listed := len(properties(content.decode("utf-8", errors="replace")))) != 1:
            problems.append(
                f"[[run]] {run.config}: expect = {TEMPORAL!r} needs a configuration with exactly one property, "
                f"found {listed}"
            )
        if f"{run.module}{MODULE_SUFFIX}" not in source.files:
            problems.append(f"[[run]] {run.config}: no module file {run.module}{MODULE_SUFFIX} in {source.directory}/")
    configs = sorted(name for name in source.files if name.endswith(CONFIG_SUFFIX))
    problems += [f"{name}: the configuration has no [[run]] entry" for name in configs if name not in counts]
    return problems


def properties(config: str) -> list[str]:
    """The temporal properties the TLC configuration text ``config`` lists."""
    found: list[str] = []
    section = ""
    for word in _COMMENT.sub(" ", config).split():
        if word in _SECTIONS:
            section = word
        elif section in _PROPERTIES:
            found.append(word)
    return found


def _rule_problems(source: ModelSource, manifest: Manifest) -> list[str]:
    document = source.document
    rules: dict[str, list[Rule]] = {}
    problems: list[str] = []
    for rule in document.rules:
        if rule.slug:
            rules.setdefault(rule_id(document.id, rule.slug), []).append(rule)
        else:
            problems.append(f"the rule {rule.name!r} at {document.path}:{rule.line} has no valid rule ID to list")
    counts = Counter([*manifest.model, *manifest.uncovered])
    for written, count in counts.items():
        if count > 1:
            problems.append(f"[rules] {written}: listed {count} times; a rule stands once in one of the two lists")
        if written not in rules:
            problems.append(f"[rules] {written}: {_unknown(document, written)}")
        elif len(rules[written]) > 1:
            problems.append(f"[rules] {written}: {len(rules[written])} rules of the document share this ID")
    modules = [
        content.decode("utf-8", errors="replace")
        for name, content in source.model_files.items()
        if name.endswith(MODULE_SUFFIX)
    ]
    uncovered = set(manifest.uncovered)
    for written in dict.fromkeys(manifest.model):
        for rule in rules.get(written, [])[:1]:
            if not any(_occurs(rule.slug, module) for module in modules):
                problems.append(f"[rules] {written}: its slug occurs in no {MODULE_SUFFIX} file, but model lists it")
            if rule.marker == PLANNED and names_no_single_rule(document, rule, source.text):
                problems.append(
                    f"[rules] {written}: its first sentence must be exactly 'Replaces **<current name>**.'; a planned "
                    "rule replaces one rule"
                )
            for replaced in _replaced(source, rule):
                target = rule_id(document.id, replaced.slug)
                if replaced.slug and target not in uncovered:
                    problems.append(
                        f"[rules] {target}: replaced by the planned rule {written}, so uncovered must list it"
                    )
    problems += [
        f"[rules] {written}: the rule stands in neither model nor uncovered"
        for written, found in rules.items()
        if written not in counts and any(rule.marker != PLANNED for rule in found)
    ]
    return problems


def _unknown(document: Document, written: str) -> str:
    cited = split_citation(written)
    if cited is None or cited[0] != document.id:
        return f"no rule ID {document.id}#<slug>"
    return f"{document.id} has no such rule"


def _occurs(slug: str, module: str) -> bool:
    """Whether ``slug`` stands in ``module`` as a whole token, not as a part of a longer slug or word."""
    return re.search(rf"(?<![A-Za-z0-9_-]){re.escape(slug)}(?![A-Za-z0-9_-])", module) is not None


def _replaced(source: ModelSource, rule: Rule) -> list[Rule]:
    """The rules in force that the planned ``rule`` names in its ``Replaces`` sentence."""
    if rule.marker != PLANNED:
        return []
    name = replaced_name(source.document, rule, source.text)
    if name is None:
        return []
    slug = rule_slug(name)
    return [
        other
        for other in source.document.rules
        if other is not rule
        and other.marker != PLANNED
        and (" ".join(other.name.split()) == name or (slug and rule_slug(other.name) == slug))
    ]
