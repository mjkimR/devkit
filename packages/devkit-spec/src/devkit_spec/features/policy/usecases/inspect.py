"""Load and validate the effective specification delivery policy."""

import json
from dataclasses import asdict
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_agt.features.workflow import WorkflowConfig, load_workflow_config
from devkit_agt.features.worktree import WorktreeConfig, read_worktree_config
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.features.project import ResolveTaskApproach, TaskApproachResult, read_development_approach

from devkit_spec.base.errors import ApprovalKeyIgnoredWarning
from devkit_spec.features.policy.services.config import APPROVAL_GATES, SpecConfig, check_approvals, read_spec_config
from devkit_spec.features.policy.services.lifecycle import LifecycleInactiveError

# Keys that name no gate: ``exception`` is a shared stage a person always handles (03 §2).
NOT_GATES = ("exception", "plan-intent")


def _project_policy(root: Path) -> tuple[WorkflowConfig, WorktreeConfig, SpecConfig]:
    workflow = load_workflow_config(root)
    check_approvals(workflow.approvals)
    return workflow, read_worktree_config(root), read_spec_config(root)


def _continuation(root: Path, task_context: str) -> tuple[TaskApproachResult, str]:
    # Resolve the original JSON first so duplicate fields and configuration errors survive.
    resolved = ResolveTaskApproach().execute(root, task_context)
    request = json.loads(task_context) if isinstance(task_context, str) else None
    if request is None or request["mode"] != "continue":
        raise ArgumentError("Supply a mode=continue JSON request with the original active task evidence")
    return resolved, json.dumps(request, sort_keys=True, separators=(",", ":"))


class InspectPolicyUseCase(BaseUseCase):
    """InspectPolicy execution boundary."""

    def execute(self, root: Path, *, task_context: str | None = None) -> tuple[dict, list[AdvisoryError]]:
        workflow, worktree, spec = _project_policy(root)
        gates = [*APPROVAL_GATES, *sorted(set(workflow.approvals) - set(APPROVAL_GATES) - set(NOT_GATES))]
        notices: list[AdvisoryError] = [
            ApprovalKeyIgnoredWarning(
                f"[workflow.approvals] {key} has no effect: "
                + (
                    "plan-intent is a retired SDD approval key"
                    if key == "plan-intent"
                    else "exception is a stage a person always handles, not a gate"
                ),
                target_files=[".devkit/config.toml"],
                fix=f"Remove {key} from [workflow.approvals] in .devkit/config.toml",
            )
            for key in sorted(set(workflow.approvals) & set(NOT_GATES))
        ]
        approvals = {
            gate: {
                "policy": workflow.policy(gate),
                "source": "config" if gate in workflow.approvals else "default",
            }
            for gate in gates
        }
        stages_off = sorted(stage for stage in workflow.stages if workflow.stage_policy(stage) == "off")
        feedback = asdict(spec.feedback)
        git = {
            "worktree": spec.worktree,
            "pull_request": worktree.pull_request,
            "delete_branch": worktree.delete_branch,
            "setup": worktree.setup,
        }
        routing = {"depth_escalation": spec.depth_escalation}
        if task_context is None:
            development = {"development": asdict(read_development_approach(root))}
        else:
            resolved, _ = _continuation(root, task_context)
            development = {"development": asdict(resolved.project), "task": asdict(resolved.task)}
        return {
            **development,
            "approvals": approvals,
            "stages_off": stages_off,
            "git": git,
            "routing": routing,
            "feedback": feedback,
        }, notices


def require_sdd(root: Path, *, task_context: str | None = None) -> str | None:
    """Check this checkout before mutation and return a safe continuation for nested operations."""
    continuation = None
    if task_context is None:
        approach = read_development_approach(root).approach
    else:
        _project_policy(root)
        resolved, continuation = _continuation(root, task_context)
        approach = resolved.task.approach
    if approach != "sdd":
        raise LifecycleInactiveError(
            "SDD lifecycle mutation is inactive for the adaptive-dev development approach",
            target_files=[".devkit/config.toml"] if task_context is None else ["--task-context"],
        )
    return continuation
