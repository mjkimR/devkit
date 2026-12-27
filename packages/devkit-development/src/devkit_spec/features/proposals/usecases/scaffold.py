"""Scaffold proposals: a bundle ``docs/work/proposals/PROP-<slug>/`` and the PADRs inside it.

A bundle holds ``proposal.md``, ``decisions/`` (``PADR-<slug>.md`` preliminary decisions), ``materials/`` and,
optionally, ``target-docs.md`` (the Living Spec blueprint). ``new`` writes only the files: ``decisions/`` is created by
the first ``padr`` (or gate record), ``materials/`` with its first file, because Git tracks no empty directory and a
Planning worktree would not hold them. A proposal and a spec never share a slug, so a
handed-off ``PROP-<slug>`` maps to exactly one ``SPEC-<slug>``.

``proposal.md`` is the anchor of a devkit workflow unit: a new proposal is bound to workflow ``sdd-proposal`` when the
project has it. ``workflow`` records that binding. ``task_kind`` (``feature`` or ``bugfix``) is the
provisional ``task-kind`` the proposal is confirmed with at ``plan-accept``; the spec follows ``sdd-spec-<task_kind>``
after handoff. ``supersedes`` names the accepted proposal a close by supersede replaces, and ``needs_decompose: true``
marks a draft Backlog splits before Planning starts. ``namespace`` names the document namespace (``devkit_docs.features.documents.services.namespaces``) the bundle
belongs to; without it the bundle is global, and handoff carries it to ``spec.md``. ``summary`` is the one or two
English sentences ``RULE-document-summary`` requires of ``proposal.md``; handoff carries it to ``spec.md``, and a
PADR's ``summary`` stays in its promoted ADR. A PADR offers a commented ``supersedes`` for the ADRs it replaces.
"""

from __future__ import annotations

import json
import os
import re
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from devkit.advisory import AdvisoryError
from devkit_agt.features.workflow import write_binding
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import parse, scalar
from devkit_dist.base.docs_layout import GROUPED, check_docs_root
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT
from devkit_docs.base.layout import EFFORTS, PROPOSAL_FILE, PROPOSALS, TARGET_DOCS
from devkit_docs.features.documents import MILESTONE_ARCHIVED_STATUSES, DocumentIndex
from devkit_docs.features.documents.models.namespace import GLOBAL
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.services.namespaces import detect, require
from devkit_docs.utils.text import foreign_letters

from devkit_spec.base.axes import DEFAULT_EFFORT, DEFAULT_TASK_KIND, PROPOSAL_WORKFLOW, TASK_KINDS
from devkit_spec.base.errors import (
    ProposalDecisionExistsError,
    ProposalExistsError,
    ProposalInPlanningError,
    ProposalInvalidError,
    ProposalMilestoneInactiveNotice,
    ProposalNotApprovedError,
    ProposalNotFoundError,
    ProposalSlugConflictError,
    ProposalSlugError,
    ProposalUnboundNotice,
    ProposalWorkflowError,
    SpecError,
)
from devkit_spec.base.units import proposal_anchor, proposal_unit
from devkit_spec.features.policy import require_sdd
from devkit_spec.features.policy.repositories.branches import SLUG_LIMIT, checkout
from devkit_spec.features.proposals.services.adoption import prepare_adoption, require_formal
from devkit_spec.features.proposals.usecases.binding import check_generated_binding, resolve_binding, unbound_guidance

DECISIONS = "decisions"
MATERIALS = "materials"
_SUMMARY_LIMIT = 300

_UNSAFE = re.compile(r"[^a-zA-Z0-9_-]+")
_DASHES = re.compile(r"[_-]+")
_FIRST_SEGMENT_LETTER = re.compile(r"^[0-9]*[a-z]")


def clean_slug(raw: str) -> str:
    """``raw`` without a ``PROP-`` prefix or ``.md`` suffix, other characters than letters, digits, ``_`` and
    ``-`` collapsed to ``-``, outer dashes trimmed, lower-cased."""
    slug = raw.strip().removeprefix("PROP-").removesuffix(".md")
    return _UNSAFE.sub("-", slug).strip("-").lower()


def require_slug(raw: str, what: str = "slug") -> str:
    """``clean_slug(raw)``; ``ProposalSlugError`` when nothing is left."""
    slug = clean_slug(raw)
    if not slug:
        raise ProposalSlugError(f"{what} {raw!r} has no letter or digit", target_files=[raw])
    return slug


def new_slug(
    raw: str,
    what: str = "slug",
    error: type[SpecError] = ProposalSlugError,
    fix: str | None = None,
    limit: int | None = SLUG_LIMIT,
) -> str:
    """The slug of a new document: ``clean_slug(raw)`` with ``_`` written as ``-``.

    Raises ``error`` when nothing is left, when it is longer than ``limit`` (its activity branches
    ``plan-<slug>`` and ``dev-<slug>`` must fit devkit worktree's 64 characters when ``limit=SLUG_LIMIT``), or when
    the first segment has no letter: ``RULE-id-convention`` reads ``2024-budget`` as a retired number-based ID
    (``fix`` replaces the default directive then). Lookups of existing documents use ``require_slug``.
    """
    slug = _DASHES.sub("-", clean_slug(raw)).strip("-")
    if not slug:
        raise error(f"{what} {raw!r} has no letter or digit", target_files=[raw])
    if limit is not None and len(slug) > limit:
        raise error(
            f"{what} {slug!r} is {len(slug)} characters; at most {limit}, so its activity branches plan-<slug>"
            " and dev-<slug> fit 64 characters",
            target_files=[raw],
            fix=f"Pass a shorter {what}",
        )
    if not first_segment_has_letter(slug):
        raise error(
            f"{what} {raw!r} gives {slug!r}, whose first segment has no letter",
            target_files=[raw],
            fix=fix or f"Pass a {what} whose first word has a letter (for example budget-2024 instead of 2024-budget)",
        )
    return slug


def first_segment_has_letter(slug: str) -> bool:
    """Whether the first ``-`` segment of ``slug`` has a letter; ``RULE-id-convention`` reads ``2024-budget`` as the
    retired number-based ID ``2024``."""
    return _FIRST_SEGMENT_LETTER.match(slug) is not None


def require_task_kind(value: str | None) -> str:
    """``value`` (default ``feature``) when it is one of ``TASK_KINDS``; ``ArgumentError`` (``--task-kind``) otherwise."""
    kind = (value or "").strip() or DEFAULT_TASK_KIND
    if kind in TASK_KINDS:
        return kind
    raise ArgumentError(
        f"--task-kind {value!r} is not one of {' | '.join(TASK_KINDS)}",
        target_files=["--task-kind"],
        fix=f"Pass --task-kind {' or '.join(TASK_KINDS)}",
    )


def require_effort(value: str | None, option: str = "--planning-effort") -> str:
    """``value`` (default ``medium``) when it is one of ``EFFORTS``; ``ArgumentError`` (``option``) otherwise."""
    effort = (value or "").strip() or DEFAULT_EFFORT
    if effort in EFFORTS:
        return effort
    raise ArgumentError(
        f"{option} {value!r} is not one of {' | '.join(EFFORTS)}",
        target_files=[option],
        fix=f"Pass {option} {' | '.join(EFFORTS)}",
    )


def _supersedes(value: str | None, slug: str) -> str | None:
    """The ``PROP-<slug>`` ID a new proposal supersedes, ``None`` without one; ``ArgumentError`` for anything else or
    for the proposal's own ID (a superseding draft takes a new slug)."""
    if value is None:
        return None
    old = clean_slug(value)
    if value.strip().startswith("PROP-") and old and old != slug:
        return f"PROP-{old}"
    raise ArgumentError(
        f"--supersedes {value!r} must name another proposal as PROP-<slug>",
        target_files=["--supersedes"],
        fix="Pass --supersedes with the PROP- ID of the accepted proposal this draft replaces; the new draft takes a new slug",
    )


def _check_superseded(root: Path, proposal_id: str | None) -> None:
    """The proposal ``proposal_id`` (``PROP-<slug>``) a draft supersedes must exist and be ``accepted``: a supersede
    reverses its ``plan-accept``. ``ProposalNotFoundError`` without one, ``ProposalNotApprovedError`` for
    any other status; nothing for ``None``."""
    if proposal_id is None:
        return
    anchor = proposal_anchor(root, proposal_id.removeprefix("PROP-"))
    rel = anchor.relative_to(root).as_posix()
    if not anchor.is_file():
        raise ProposalNotFoundError(
            f"--supersedes {proposal_id}: no proposal at {rel}",
            target_files=["--supersedes"],
            fix=f"Pass --supersedes the PROP- ID of the accepted proposal this draft replaces ({DEVKIT} docs list proposal"
            " shows them)",
        )
    require_formal(root, anchor)
    try:
        status = str((parse(anchor.read_text("utf-8")).data or {}).get("status") or "")
    except (FrontmatterError, OSError, UnicodeError):
        status = ""
    if status != "accepted":
        raise ProposalNotApprovedError(
            f"--supersedes {proposal_id} is {status or 'without a status'}, not accepted; a supersede replaces an"
            " accepted proposal only",
            target_files=[rel],
            what_to_report="The status of the proposal --supersedes names; a supersede reverses an accepted direction",
            fix="Pass --supersedes the PROP- ID of an accepted proposal, or drop the option: a draft or reviewing"
            " proposal is changed in Backlog or its Planning, a rejected one is removed with the rejection procedure",
        )


def known_namespaces(root: Path) -> list[str]:
    """``global`` and the namespaces registered in the project at ``root`` (``DocsConfigError`` when malformed)."""
    return [GLOBAL, *(namespace.name for namespace in read_docs_config(root).namespaces)]


def bundle_namespace(root: Path, namespace: str | None, cwd: Path | None) -> tuple[str | None, str | None]:
    """The ``namespace`` field a new bundle gets (``None``: no field) and the namespace it reports.

    An explicit ``namespace`` must be ``global`` or registered in the project at ``root``. Without one, the bundle
    takes the namespace ``cwd`` lies in (``devkit_docs.features.documents.services.namespaces.detect``), none outside every package or without
    ``cwd``. The reported namespace is the field, else ``global`` in a project that registers namespaces, else
    ``None``. Raises ``ArgumentError`` (``--namespace``) for an unregistered name, and ``DocsConfigError`` for a
    malformed ``[tool.docs]`` table unless the name is ``global``.
    """
    if namespace == GLOBAL:
        return GLOBAL, GLOBAL
    namespaces = read_docs_config(root).namespaces
    if namespace is not None:
        written: str | None = require(namespaces, namespace)
    else:
        written = detect(namespaces, root, cwd) if cwd is not None else None
    return written, written or (GLOBAL if namespaces else None)


def require_summary(summary: str | None) -> str | None:
    """``summary`` stripped when it is non-empty English text of at most 300 characters; ``None`` when omitted.

    Raises ``ArgumentError`` (``--summary``) for an empty summary, one with a letter outside the Latin script, or
    one exceeding the default ``RULE-document-summary`` length limit.
    """
    if summary is None:
        return None
    text = summary.strip()
    letters = foreign_letters(text)
    if text and not letters:
        if len(text) <= _SUMMARY_LIMIT:
            return text
        problem = f"has {len(text)} characters; at most {_SUMMARY_LIMIT} are allowed"
    else:
        problem = f"contains {''.join(letters[:5])}, not English" if letters else "is empty"
    raise ArgumentError(
        f"--summary {problem}",
        target_files=["--summary"],
        fix=f"Pass --summary with one or two English sentences of at most {_SUMMARY_LIMIT} characters"
        " saying what the document defines",
    )


def bundle_dir(root: Path, slug: str) -> Path:
    return root / proposal_unit(slug)


def single_file(root: Path, slug: str) -> Path:
    return root / f"{proposal_unit(slug)}.md"


def check_spec_conflict(index: DocumentIndex, slug: str) -> None:
    """Raise ``ProposalSlugConflictError`` when a document declares ``SPEC-<slug>`` as its ID or an alias.

    A broken document is a problem of the index, not a conflict, so it never blocks a proposal.
    """
    spec_id = f"SPEC-{slug}"
    found = index.declares(spec_id)
    if found:
        path = found[0].path
        raise ProposalSlugConflictError(
            f"{spec_id} already exists at {path}; a proposal and a spec cannot share a slug", target_files=[path]
        )


@dataclass
class CreatedProposal:
    """A scaffolded bundle: its ``id``, directory and ``proposal.md`` (workspace-relative), ``target-docs.md``
    when it was requested, the ``workflow`` ``proposal.md`` is bound to (``None``: unbound), and the scaffolded
    ``planning_effort`` and ``dev_effort`` hints."""

    id: str
    dir: str
    path: str
    target_docs: str | None
    workflow: str | None = None
    namespace: str | None = None
    planning_effort: str = DEFAULT_EFFORT
    dev_effort: str = DEFAULT_EFFORT
    notices: list[AdvisoryError] = field(default_factory=list)

    @property
    def next_command(self) -> str | None:
        return f"{DEVKIT} workflow next --unit {self.dir}" if self.workflow else None

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "dir": self.dir,
            "path": self.path,
            "target_docs": self.target_docs,
            "workflow": self.workflow,
            "namespace": self.namespace,
            "planning_effort": self.planning_effort,
            "dev_effort": self.dev_effort,
            "next_command": self.next_command,
            "notices": [notice.to_dict() for notice in self.notices],
        }


def _proposal(
    slug: str,
    title: str,
    area: str,
    milestone: str,
    task_kind: str,
    namespace: str,
    summary: str,
    created: str,
    *,
    planning_effort: str = DEFAULT_EFFORT,
    dev_effort: str = DEFAULT_EFFORT,
    supersedes: str | None = None,
    decomposed_from: str | None = None,
    needs_decompose: bool = False,
) -> str:
    summary_line = (
        f"summary: {scalar(summary)}"
        if summary
        else "# summary: <one or two English sentences: what this proposal changes and why>"
    )
    namespace_line = f"namespace: {scalar(namespace)}\n" if namespace else ""
    milestone_line = f"milestone: {scalar(milestone)}\n" if milestone else ""
    planning_effort_line = f"planning_effort: {planning_effort:<20} # low | medium | high (hint for Planning)"
    dev_effort_line = f"dev_effort: {dev_effort:<25} # low | medium | high (hint for Development)"
    task_kind_line = f"task_kind: {task_kind:<26} # feature | bugfix: the spec follows sdd-spec-<task_kind>"
    supersedes_line = f"supersedes: {scalar(supersedes)}\n" if supersedes else ""
    supersedes_line += f"decomposed_from: {scalar(decomposed_from)}\n" if decomposed_from else ""
    decompose_line = (
        "needs_decompose: true                 # split in Backlog before Planning starts\n" if needs_decompose else ""
    )
    return f"""---
id: PROP-{slug}
title: {scalar(title)}
{summary_line}
status: draft                         # draft | reviewing | accepted
created_at: {created}
target_area: {scalar(area)}
{namespace_line}priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
{planning_effort_line}
{dev_effort_line}
{milestone_line}boundaries:
  owns:
    - {scalar(area)}
  excludes:
    - docs/{GROUPED[DECISIONS]}/
{task_kind_line}
{supersedes_line}{decompose_line}---

# [PROP-{slug}] {title}

**Purpose.** <!-- Two to four plain sentences, written from the request before the rest: who should be better off, what
improves for them, and what result would follow the text below and still miss the point. Leave the solution out unless
the requester asked for it. Start each part the requester did not say or confirm with "Assumed:". -->

## 1. Background & Hypothesis
<!-- What goes wrong today, with evidence. Add a hypothesis only where the outcome is uncertain. -->

## 2. Technical Spike Questions
<!-- Only questions whose answers can change the design. -->
- **Q1**:
- **Q2**:

## 3. Proposed Design & Impact
<!-- Describe expected architectural design, CLI commands, and structural impact -->

<!-- Add the optional level-two `## Non-Goals` section here to carry exclusions into the spec's Non-Goals.
Exclusions nested under Proposed Design & Impact stay in Carried Proposal Notes. -->

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr {slug} "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan {slug} --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept {slug} --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff {slug}.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-{slug} --discard deletes the Planning branch unmerged.
-->
"""


def _target_docs(slug: str, title: str, created: str) -> str:
    return f"""---
id: PROP-{slug}-target
title: Target Living Spec Structure for PROP-{slug}
status: draft
proposal: PROP-{slug}
created_at: {created}
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets: []
---

# [Blueprint] PROP-{slug}: Target Living Spec Structure for {title}

This document defines the target blueprint of the Living Spec changes proposal PROP-{slug} makes if it is accepted, its drafts for rules of capability and invariant documents included. It represents a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

---

## 1. System Capabilities Plan (docs/{GROUPED["capabilities"]}/ & docs/{GROUPED["invariants"]}/)

<Write each rule of a capability or invariant document the proposal adds or changes as a rule draft here, a change
under a different bold name whose first sentence is Replaces **<current name>**., plus removed rules, new, renamed or
retired documents, scope, interface and code tables. List every changed Living Spec file in targets; capability and
invariant documents stay untouched until Development.>

---

## 2. Use Cases Plan (docs/{GROUPED["usecases"]}/)

<Specify new or modified UC documents, their scenarios and updated acceptance criteria.>

### Screens (docs/{GROUPED["ux"]}/)

<Only when the proposal changes what a person sees: one draft per screen, modal or panel in the ux template's shape
(ux-writing), with the use case step citations and root docs/{GROUPED["steering"]}/ux-objects.md or namespace
  docs/packages/<name>/{GROUPED["steering"]}/ux-objects.md rows they need; read both registers for namespace UX. Write IDs this proposal
creates as plain text. Drop this subsection otherwise.>

---

## 3. Architecture & Decision Impact (docs/{GROUPED["architecture"]}/ & docs/{GROUPED["decisions"]}/)

<Specify impacted ARCH documents and candidate ADRs (PADRs).>

---

## 4. Development Conventions & Governance (docs/{GROUPED["development"]}/ & .devkit/)

<Specify new rules, workflows, skills, or CLI changes.>

---

## 5. System Before & After Comparison (Before & After)

<Compare As-Is and To-Be structures, optionally with Mermaid diagrams.>

---

## 6. Formal Responsibility Impact and Maintenance

<Assess domain, design and operations against this change. For each responsibility record affected canonical IDs
or prospective destinations, changed statements, source identity, one statement owner, action and verification.
For an unaffected responsibility give a bounded source-based reason; create no empty document or whole-layer prerequisite.>

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | <conceptual meaning or bounded unaffected reason> | <source and owner> | <action/check> |
| Design | <mechanism, independent detail/datasheet or bounded unaffected reason> | <source and owner> | <action/check> |
| Operations | <symptom/evidence/action-owner route or bounded unaffected reason> | <source and owner> | <action/check> |

<Use core per-kind instructions/templates and eligibility. Plan create/update/split/rename/root-move/reclassify/retire
for warranted subjects, sole statement ownership, independent detail IDs and one canonical parent per support artifact.
Composed rename/area/root moves carry support with its owner (the whole DESIGN bundle directory, or the DOMAIN/OPS
`<ID>/artifacts/` directory), preserve same-kind aliases and repair current references,
ordinary support links and relative source links; aliases never legalize old orphan folders. Split/transfer leaves
no duplicate/unowned support; cross-kind changes retire the old identity without cross-prefix aliases. Retire in the
source-deleting change, removing/replacing obsolete DESIGN entrypoints; keep historical coordinates with commit provenance.
Record modified/deleted canonical and support paths as prospective reconciliation targets and source-specific verification.>
"""


@dataclass(frozen=True)
class CreatedDecision:
    """A scaffolded PADR: its ``id``, path (workspace-relative) and the ``proposal`` it belongs to."""

    id: str
    path: str
    proposal: str

    def to_dict(self) -> dict[str, object]:
        return {"id": self.id, "path": self.path, "proposal": self.proposal}


SUPERSEDES_PLACEHOLDER = (
    "# supersedes: [ADR-<slug>]   # write Supersedes in part `ADR-<slug>`: <the replaced clauses>. in Decision Outcome"
)
"""The PADR's commented ``supersedes`` key: handoff keeps the frontmatter, so an uncommented value reaches the ADR, and
drops this exact line when it is left unchanged. The
earlier ADR becomes ``superseded`` only when every decision of it is replaced; one replaced in part stays ``accepted``
with a "Superseded in part by" line (``CAP-DOCS-document-model``)."""


def _padr(padr_id: str, title: str, summary: str | None, slug: str, created: str) -> str:
    summary_line = (
        f"summary: {scalar(summary)}\n"
        if summary
        else "# summary: <English Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>\n"
    )
    return f"""---
id: {padr_id}
title: {scalar(title)}
{summary_line}proposal: PROP-{slug}
{SUPERSEDES_PLACEHOLDER}
status: draft
created_at: {created}
---

# [{padr_id}] {title}

## 1. Context & Problem Statement

## 2. Decision Drivers

## 3. Considered Options

## 4. Decision Outcome

## 5. Consequences

## 6. Confirmation
"""


def _extension_source(root: Path, slug: str, proposal: Path) -> tuple[bytes, dict[str, object]]:
    """Only drafts and the current Planning checkout's review can take new files."""
    rel = proposal.relative_to(root).as_posix()
    try:
        source = proposal.read_bytes()
        meta = parse(source.decode()).data or {}
    except (FrontmatterError, OSError, UnicodeError) as exc:
        raise ProposalInvalidError(f"{rel} cannot be read: {exc}", target_files=[rel]) from exc
    require_formal(root, proposal)
    status = meta.get("status")
    if status == "draft":
        return source, meta
    if status == "reviewing" and (position := checkout(root)) and position[1] == f"plan-{slug}":
        return source, meta
    raise ProposalInPlanningError(
        f"PROP-{slug} cannot be extended here with status {status!r}",
        target_files=[rel],
        fix=f"Extend a draft or continue a reviewing proposal in its plan-{slug} checkout",
    )


def _extend(root: Path, proposal: Path, source: bytes, path: Path, text: str) -> None:
    """Create only a missing file, removing a short write only if its bytes still match."""
    if not proposal.is_file() or proposal.read_bytes() != source:
        rel = proposal.relative_to(root).as_posix()
        raise ProposalInvalidError(
            f"{rel} changed before adding {path.name}",
            target_files=[rel],
            fix="Reread the proposal and reconsider the addition",
        )
    path.parent.mkdir(exist_ok=True)
    try:
        handle = path.open("xb", buffering=0)
    except FileExistsError as exc:
        error = ProposalExistsError if path.name == TARGET_DOCS else ProposalDecisionExistsError
        rel = path.relative_to(root).as_posix()
        raise error(f"{rel} already exists", target_files=[rel], fix="Review the existing file before editing") from exc
    data = text.encode()
    written = 0
    with handle:
        try:
            written = os.write(handle.fileno(), data)
            if written != len(data):
                raise OSError(f"Incomplete write to {path}")
        except BaseException:
            with suppress(OSError):
                if os.path.samestat(path.lstat(), os.fstat(handle.fileno())) and path.read_bytes() == data[:written]:
                    path.unlink()
            raise


def _text(meta: dict[str, object], key: str) -> str:
    value = meta.get(key)
    return value.strip() if isinstance(value, str) else ""


def _add_target_docs(root: Path, slug: str, given: list[str], today: date | None) -> CreatedProposal:
    """Add ``target-docs.md`` to the existing bundle of ``slug``, checking everything before the one write.

    Raises ``ArgumentError`` when ``given`` names creation-only options (``[TARGET]`` lists them),
    ``ProposalInPlanningError`` when the proposal cannot be extended here, ``ProposalExistsError``
    when ``target-docs.md`` exists and ``ProposalInvalidError`` when ``proposal.md`` cannot be read. The result reports
    the existing ``proposal.md``: its binding, effort hints and namespace (the field, else ``global`` in a project that
    registers namespaces).
    """
    bundle = bundle_dir(root, slug)
    if given:
        raise ArgumentError(
            f"PROP-{slug} exists, so --with-target-docs only adds target-docs.md; {', '.join(given)} set fields of"
            " a new proposal",
            target_files=given,
            fix=f"Rerun {DEVKIT} spec proposal new {slug} --with-target-docs without {' '.join(given)}; set those"
            f" fields in {(bundle / PROPOSAL_FILE).relative_to(root).as_posix()} instead",
        )
    target_docs = bundle / TARGET_DOCS
    rel_target = target_docs.relative_to(root).as_posix()
    if target_docs.exists():
        raise ProposalExistsError(
            f"PROP-{slug} already has {rel_target}",
            target_files=[rel_target],
            fix="Edit the existing target-docs.md named in [TARGET]",
        )
    proposal = bundle / PROPOSAL_FILE
    source, meta = _extension_source(root, slug, proposal)
    namespace = _text(meta, "namespace") or (GLOBAL if read_docs_config(root).namespaces else None)
    planning, dev = _text(meta, "planning_effort"), _text(meta, "dev_effort")
    if namespace and namespace != GLOBAL and namespace in known_namespaces(root):
        check_docs_root(root / "docs/packages" / namespace)
    text = _target_docs(slug, _text(meta, "title") or slug, (today or date.today()).isoformat())
    _extend(root, proposal, source, target_docs, text)
    return CreatedProposal(
        id=f"PROP-{slug}",
        dir=bundle.relative_to(root).as_posix(),
        path=proposal.relative_to(root).as_posix(),
        target_docs=rel_target,
        workflow=_text(meta, "workflow") or None,
        namespace=namespace,
        planning_effort=planning if planning in EFFORTS else DEFAULT_EFFORT,
        dev_effort=dev if dev in EFFORTS else DEFAULT_EFFORT,
    )


class CreateProposalUseCase(BaseUseCase):
    """Application entrypoint for create proposal."""

    def execute(
        self,
        root: Path,
        slug: str,
        *,
        title: str | None = None,
        target_area: str | None = None,
        milestone: str | None = None,
        task_kind: str | None = None,
        planning_effort: str | None = None,
        dev_effort: str | None = None,
        namespace: str | None = None,
        summary: str | None = None,
        supersedes: str | None = None,
        decomposed_from: str | None = None,
        needs_decompose: bool = False,
        with_target_docs: bool = False,
        from_queue: bool = False,
        today: date | None = None,
        cwd: Path | None = None,
        task_context: str | None = None,
    ) -> CreatedProposal:
        """Scaffold ``docs/work/proposals/PROP-<slug>/`` under the workspace ``root`` and bind ``proposal.md``.

        ``task_kind`` (default ``feature``), ``planning_effort`` (default ``medium``) and ``dev_effort`` (default
        ``medium``) are always written; ``summary`` only when given (without it, a commented placeholder line);
        ``supersedes`` (a ``PROP-<slug>`` ID) and ``needs_decompose`` only when given; ``namespace`` when given, else the
        namespace ``cwd`` lies in (``bundle_namespace``, reported on the result). Handoff resolves
        ``sdd-spec-<task_kind>``, carries the namespace and summary, and returns ``dev_effort`` without writing the effort
        hints to ``spec.md``. ``proposal.md`` is bound to ``sdd-proposal`` when it resolves and validates, else left
        unbound with a ``SPEC_PROPOSAL_UNBOUND`` notice for legacy callers. Identified tasks require a valid binding. Raises ``ProposalSlugError`` for a slug without letters or
        digits, ``ArgumentError`` for a ``task_kind`` outside ``TASK_KINDS``, a ``planning_effort`` or ``dev_effort``
        outside ``EFFORTS``, a ``supersedes`` that is not a proposal ID, a ``namespace`` that is neither ``global`` nor
        registered or a ``summary`` that is empty, not English or longer than 300 stripped characters,
        ``ProposalNotFoundError`` for a ``supersedes`` naming no proposal and ``ProposalNotApprovedError`` for one that is not ``accepted``, ``ProposalExistsError`` when the
        bundle or a single-file proposal of the slug exists, ``ProposalSlugConflictError`` when ``SPEC-<slug>`` exists.
        ``LifecycleInactiveError`` first, before any check or write, when the task resolves to ``adaptive-dev``.

        With ``with_target_docs`` and an existing ``docs/work/proposals/PROP-<slug>/proposal.md``, only ``target-docs.md``
        is added (``_add_target_docs``). Creation-only options raise ``ArgumentError``, and
        ``cwd`` is ignored. A bundle without ``proposal.md`` or a single-file proposal keeps the ``ProposalExistsError``.

        With ``from_queue``, require a verified SDD continuation and explicit task kind. Convert the committed
        neutral proposal in place, preserving the request, supporting files and pickup evidence.
        """
        continuation = require_sdd(root, task_context=task_context)
        root = root.resolve()
        original = slug
        slug = new_slug(slug)
        check_docs_root(root / "docs")
        bundle = bundle_dir(root, slug)
        proposal = bundle / PROPOSAL_FILE
        if from_queue or (with_target_docs and proposal.is_file()):
            creation_options = {
                "--title": title,
                "--target-area": target_area,
                "--milestone": milestone,
                "--task-kind": task_kind if not from_queue else None,
                "--planning-effort": planning_effort,
                "--dev-effort": dev_effort,
                "--namespace": namespace,
                "--summary": summary,
                "--supersedes": supersedes,
                "--decomposed-from": decomposed_from,
                "--needs-decompose": needs_decompose or None,
                "--with-target-docs": (from_queue and with_target_docs) or None,
            }
            given = [flag for flag, value in creation_options.items() if value is not None]
            if not from_queue:
                return _add_target_docs(root, slug, given, today)
            if original not in (slug, f"PROP-{slug}"):
                raise ProposalSlugError("Supply the exact queued proposal slug", target_files=[original])
            if given or continuation is None or task_kind not in TASK_KINDS:
                raise ArgumentError(
                    "--from-queue requires --task-context and --task-kind feature or bugfix without creation options",
                    target_files=given or ["--task-context" if continuation is None else "--task-kind"],
                )
        alternate = sorted(root.glob(f"docs/packages/*/{PROPOSALS.removeprefix('docs/')}/PROP-{slug}/{PROPOSAL_FILE}"))
        if alternate:
            raise ProposalExistsError(
                f"PROP-{slug} has a package-local anchor outside the formal proposal layout",
                target_files=[path.relative_to(root).as_posix() for path in alternate],
                fix=f"Resolve ownership before pickup. Formal proposals use {proposal_unit(slug)} with namespace metadata",
            )
        index = None
        adoption = None
        if from_queue:
            assert continuation is not None and task_kind is not None
            if not proposal.is_file():
                rel = proposal.relative_to(root).as_posix()
                raise ProposalNotFoundError(
                    f"No queued proposal at {rel}",
                    target_files=[rel],
                    fix="Verify the published owner and source revision before retrying adoption",
                )
            index = DocumentIndex.load(root)
            task = json.loads(continuation)["evidence"][0]
            adoption = prepare_adoption(root, proposal, index, task, task_kind)
            meta = adoption.draft
            namespace = meta.get("namespace")
            cwd = None
            summary = meta["summary"]
            milestone = meta.get("milestone")
            supersedes = meta.get("supersedes")
            decomposed_from = meta.get("decomposed_from")
            for alias in meta.get("aliases", []):
                check_spec_conflict(index, alias.removeprefix("PROP-"))
        namespace, reported = bundle_namespace(root, namespace, cwd)
        summary = require_summary(summary)
        kind = require_task_kind(task_kind)
        planning = require_effort(planning_effort, "--planning-effort")
        dev = require_effort(dev_effort, "--dev-effort")
        from devkit_spec.features.proposals.usecases.roadmap import decomposition_source, milestone_id

        milestone = milestone_id(root, milestone)
        decomposed_from = decomposition_source(root, decomposed_from, slug)
        replaced = _supersedes(supersedes, slug)
        _check_superseded(root, replaced)
        title = (title or "").strip() or slug
        if namespace and namespace != GLOBAL:
            check_docs_root(root / "docs/packages" / namespace)
        area = (target_area or "").strip() or f"{GROUPED['capabilities']}/<area>/"
        area = area if area.endswith("/") else area + "/"
        for existing in (bundle, single_file(root, slug)):
            if from_queue and existing == bundle:
                continue
            if existing.exists():
                rel = existing.relative_to(root).as_posix()
                raise ProposalExistsError(f"proposal PROP-{slug} already exists: {rel}", target_files=[rel])
        index = index or DocumentIndex.load(root)
        aliased = [document.path for document in index.by_alias.get(f"PROP-{slug}", [])]
        if aliased:
            raise ProposalExistsError(
                f"PROP-{slug} is already declared as an alias: {', '.join(aliased)}", target_files=aliased
            )
        check_spec_conflict(index, slug)
        binding, unbound = resolve_binding(
            root,
            None,
            proposal.relative_to(root).as_posix() if adoption else PROPOSAL_FILE,
            default=PROPOSAL_WORKFLOW,
            required=task_context is not None,
            error=ProposalWorkflowError,
            projected=adoption.draft if adoption else None,
        )

        created = (today or date.today()).isoformat()
        # Only files are scaffolded: Git tracks no empty directory, so a Planning worktree would lack them anyway.
        # ``padr`` creates ``decisions/`` and the first material ``materials/``; devkit's record writers create their own.

        target_docs = bundle / TARGET_DOCS if with_target_docs else None
        if adoption:
            adoption.apply(root, proposal)
        else:
            text = _proposal(
                slug,
                title,
                area,
                (milestone or "").strip(),
                kind,
                namespace or "",
                summary or "",
                created,
                planning_effort=planning,
                dev_effort=dev,
                supersedes=replaced,
                decomposed_from=decomposed_from,
                needs_decompose=needs_decompose,
            )
            blueprint = _target_docs(slug, title, created) if target_docs else ""
            check_generated_binding(root, proposal, text, binding)
            # Keep binding and rollback private. A failed rename cannot remove another writer's files.
            bundle.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=bundle.parent) as folder:
                staged = Path(folder) / bundle.name
                staged.mkdir()
                anchor = staged / PROPOSAL_FILE
                anchor.write_text(text, encoding="utf-8")
                if binding is not None:
                    write_binding(anchor, binding)
                if target_docs is not None:
                    (staged / TARGET_DOCS).write_text(blueprint, encoding="utf-8")
                try:
                    if bundle.exists():
                        raise FileExistsError(bundle)
                    staged.rename(bundle)
                except OSError as exc:
                    if not bundle.exists():
                        raise
                    rel = bundle.relative_to(root).as_posix()
                    raise ProposalExistsError(
                        f"proposal PROP-{slug} already exists: {rel}", target_files=[rel]
                    ) from exc
        result = CreatedProposal(
            id=f"PROP-{slug}",
            dir=bundle.relative_to(root).as_posix(),
            path=proposal.relative_to(root).as_posix(),
            target_docs=target_docs.relative_to(root).as_posix() if target_docs else None,
            workflow=binding.workflow if binding else None,
            namespace=reported,
            planning_effort=planning,
            dev_effort=dev,
        )
        milestone_document = index.canonical(milestone) if milestone is not None else None
        if milestone_document is not None and milestone_document[0].status in MILESTONE_ARCHIVED_STATUSES:
            document = milestone_document[0]
            result.notices.append(
                ProposalMilestoneInactiveNotice(
                    f"{result.id} was assigned to milestone {document.id}, whose status is {document.status}",
                    target_files=[result.path, document.path],
                )
            )
        if unbound is not None:
            fix, choices = unbound_guidance(root, result.dir, PROPOSAL_WORKFLOW)
            result.notices.append(
                ProposalUnboundNotice(
                    f"PROP-{slug} is not bound to a workflow: {PROPOSAL_WORKFLOW} is not available ({unbound.code})",
                    *choices,
                    target_files=[result.path],
                    fix=fix,
                )
            )
        return result


class CreateProposalDecisionUseCase(BaseUseCase):
    """Application entrypoint for create padr."""

    def execute(
        self,
        root: Path,
        slug: str,
        title: str,
        *,
        summary: str | None = None,
        padr_slug: str | None = None,
        today: date | None = None,
        task_context: str | None = None,
    ) -> CreatedDecision:
        """Scaffold ``decisions/PADR-<padr slug>.md`` in the bundle of proposal ``slug``.

        The PADR slug is ``padr_slug`` when given (a leading ``PADR-`` dropped), else the title's (``new_slug``); the
        title stays free text, so ``"2024 roadmap"`` works with ``padr_slug="roadmap-2024"``. ``summary`` is written only
        when given; the promoted ADR keeps it. Raises ``ProposalSlugError`` for a slug without letters or digits or a
        PADR slug whose first segment has no letter, ``ArgumentError`` for a ``summary`` that is empty, not English or
        longer than 300 stripped characters, ``ProposalNotFoundError`` when the bundle does not exist,
        ``ProposalInPlanningError`` when the proposal cannot be extended here,
        ``ProposalDecisionExistsError`` when any document already declares the PADR ID. ``LifecycleInactiveError`` first,
        before any check or write, when the task resolves to ``adaptive-dev``.
        """
        require_sdd(root, task_context=task_context)
        root = root.resolve()
        slug = require_slug(slug)
        summary = require_summary(summary)
        title = title.strip()
        if padr_slug is not None:
            padr_id = f"PADR-{new_slug(padr_slug.strip().removeprefix('PADR-'), '--slug', limit=None)}"
        else:
            padr_id = "PADR-" + new_slug(
                title,
                "title",
                fix="Pass --slug with a slug whose first word has a letter (for example --slug roadmap-2024), keeping the"
                " title as it is",
                limit=None,
            )
        check_docs_root(root / "docs")
        bundle = bundle_dir(root, slug)
        if not bundle.is_dir():
            rel = bundle.relative_to(root).as_posix()
            raise ProposalNotFoundError(
                f"proposal bundle {rel} does not exist",
                target_files=[rel],
                fix=f"Create the bundle first with {DEVKIT} spec proposal new {slug}",
            )
        proposal = bundle / PROPOSAL_FILE
        source, _ = _extension_source(root, slug, proposal)
        path = bundle / DECISIONS / f"{padr_id}.md"
        existing = [document.path for document in DocumentIndex.load(root).declares(padr_id)]
        if path.exists() and path.relative_to(root).as_posix() not in existing:
            existing.append(path.relative_to(root).as_posix())
        if existing:
            raise ProposalDecisionExistsError(
                f"PADR ID {padr_id} already exists: {', '.join(existing)}", target_files=existing
            )
        created = (today or date.today()).isoformat()
        _extend(root, proposal, source, path, _padr(padr_id, title, summary, slug, created))
        return CreatedDecision(id=padr_id, path=path.relative_to(root).as_posix(), proposal=f"PROP-{slug}")
