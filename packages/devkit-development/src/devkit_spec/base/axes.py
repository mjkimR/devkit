"""The delivery vocabulary every feature shares: task kinds, the default effort and workflow ids.

The effort field names and values of proposal frontmatter are the document layer's (``devkit_docs.base.layout``).
"""

from collections.abc import Iterable

TASK_KINDS = ("feature", "bugfix")
DEFAULT_TASK_KIND = "feature"
DEFAULT_EFFORT = "medium"
SDD_WORKFLOW_PREFIX = "sdd-"
PROPOSAL_WORKFLOW = "sdd-proposal"
SPEC_WORKFLOW_PREFIX = "sdd-spec-"


# [SHARED: is_sdd_owned topic=documents summary="Tell whether a document belongs to an SDD workflow"]
# [USE_WHEN: "deciding whether spec commands or rules apply to a proposal or spec"]
# [NOT_WHEN: "choosing the workflow of a new document"]
def is_sdd_owned(workflows: Iterable[str]) -> bool:
    """Whether any of ``workflows`` (a document's current and historical workflow ids) is an SDD workflow."""
    return any(workflow.startswith(SDD_WORKFLOW_PREFIX) for workflow in workflows)


def spec_workflow(task_kind: str) -> str:
    """Return the workflow for the task kind."""
    return f"{SPEC_WORKFLOW_PREFIX}{task_kind}"


DEFAULT_WORKFLOW = spec_workflow(DEFAULT_TASK_KIND)
BUGFIX_WORKFLOW = spec_workflow("bugfix")
