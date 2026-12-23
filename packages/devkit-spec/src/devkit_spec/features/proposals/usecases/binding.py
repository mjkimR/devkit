"""Bind a new anchor (a spec bundle's ``spec.md``, a proposal's ``proposal.md``) to a devkit workflow.

The workflow is resolved and validated with devkit's own ``Workspace`` (project definitions in
``.devkit/workflows/`` and synchronized ones), before anything is written. A workflow named explicitly must resolve
and validate; only legacy callers may leave an unavailable default unbound with a notice.
"""

from __future__ import annotations

from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_agt.features.workflow import Binding, WorkflowNotBindableError, Workspace
from devkit_core.core.frontmatter import parse
from devkit_core.core.logs import get_logger
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_spec.base.axes import DEFAULT_WORKFLOW
from devkit_spec.base.errors import ProposalWorkflowError, SpecError

_log = get_logger(__name__)


def unbound_guidance(root: Path, unit: str, default: str) -> tuple[str, tuple[str, ...]]:
    """The fix and details of an unbound notice for ``unit``: the exact bind command when one workflow other than
    ``default`` is available, else the available workflow ids as details to choose from."""
    try:
        ids = sorted({doc.id for doc in Workspace(root, lint=None, ancestor=None).definitions() if doc.id != default})
    except AdvisoryError:
        ids = []
    if len(ids) == 1:
        return f"Once it fits the unit, bind it with `{DEVKIT} workflow bind --unit {unit} --workflow {ids[0]}`", ()
    if not ids:
        return (
            f"Make {default} available ({DEVKIT} sync with its bundle selected), then bind it with "
            f"`{DEVKIT} workflow bind --unit {unit} --workflow {default}`",
            (),
        )
    return (
        "Bind it to the workflow that fits the unit: run the matching command in [DETAIL]",
        tuple(f"{DEVKIT} workflow bind --unit {unit} --workflow {workflow}" for workflow in ids),
    )


def check_generated_binding(root: Path, anchor: Path, text: str, binding: Binding | None) -> None:
    """Check the exact generated status, metadata and binding before creating any directory."""
    if binding is None:
        return
    workspace = Workspace(root, lint=None, ancestor=None)
    doc = workspace.definition(binding.workflow)
    if workspace.anchor_for(doc) != anchor.name:
        target = anchor.relative_to(root).as_posix()
        raise WorkflowNotBindableError(
            f"{doc.id} cannot bind {target}: its anchor is {workspace.anchor_for(doc)}",
            target_files=[target],
            fix=f"Select a workflow with anchor {anchor.name} or repair the project override before retrying",
        )
    projected = {**(parse(text).data or {}), "workflow": binding.workflow}
    workspace.require_bindable_anchor(doc, projected, anchor.relative_to(root).as_posix())


def resolve_binding(
    root: Path,
    value: object,
    source: str,
    *,
    field: str = "workflow",
    default: str = DEFAULT_WORKFLOW,
    required: bool = False,
    error: type[SpecError] = ProposalWorkflowError,
    projected: dict[str, object] | None = None,
) -> tuple[Binding | None, AdvisoryError | None]:
    """The binding for ``value`` (a workflow id, or ``None``/empty for ``default``), or ``None`` with the reason.

    ``source`` names where ``value`` came from (a file, or a command option) and ``field`` its key, for messages. An
    explicit ``value`` that is not a string, does not resolve, does not validate or names a definition by a path that
    is not the one discovered for its id (devkit's ``Workspace.require_bindable``, ``WORKFLOW_NOT_BINDABLE``) raises
    ``error``. Identified tasks set ``required`` so a missing default also refuses before any write.
    """
    if value is not None and not isinstance(value, str):
        raise error(f"{source}: {field} must be a workflow id", target_files=[source])
    explicit = (value or "").strip()
    workflow = explicit or default
    try:
        workspace = Workspace(root, lint=None, ancestor=None)
        doc = workspace.definition(workflow)
        # A binding records only the id: a definition named by a path must be the one discovered for that id.
        workspace.require_bindable(doc, explicit or None)
    except AdvisoryError as exc:
        if required:
            raise error(
                f"{workflow} cannot be bound for this SDD task: {exc.message}",
                f"{exc.code}: {exc.message}",
                *exc.details,
                target_files=[source],
                fix=f"Restore the selected {workflow} definition, then run {DEVKIT} sync and {DEVKIT} workflow validate before retrying",
            ) from exc
        if explicit:
            raise error(
                f"{field} {workflow} cannot be bound: {exc.message}",
                f"{exc.code}: {exc.message}",
                *exc.details,
                target_files=[source],
            ) from exc
        _log.info("default workflow %s not bound: %s (%s)", workflow, exc.message, exc.code)
        return None, exc
    if projected is not None:
        anchor = root / source
        if workspace.anchor_for(doc) != anchor.name or workspace.locate_anchor(anchor.parent) != anchor.name:
            raise error(
                f"{doc.id} does not use {source} as its anchor",
                target_files=[source],
                fix=f"Restore the {doc.id} definition with anchor {anchor.name} before adopting the proposal",
            )
        workspace.require_bindable_anchor(doc, projected, source)
    return Binding(doc.id), None
