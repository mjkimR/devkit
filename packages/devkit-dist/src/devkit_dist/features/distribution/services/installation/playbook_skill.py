from __future__ import annotations

from devkit_dist.features.distribution.services.bundles.invocation import CLAUDE_KEY, CODEX_FILE, codex_policy
from devkit_dist.features.project.repositories.receipt import MANAGED_PATH

NAME = "devkit-playbook"
MANAGED_ROOT = f"{MANAGED_PATH}/_devkit/skills/{NAME}"

BODY = """# Playbook discovery and use

Use this skill only when the user explicitly invokes devkit-playbook for the
current task, invokes an exact playbook, confirms an offer or has explicitly
scheduled this run by exact ID. This does not activate
playbook search for future tasks in the conversation. When another installed
entry skill offers a playbook and the user confirms it, that confirmation is
the explicit invocation of the named playbook.

A question about an ID or a rule remediation grants no execution authority.
For an ID question, answer and stop. For remediation, follow only the prescribed lookup or search.

## Exact lookup and use

1. For an invoked ID or declared alias, a confirmed offer, an explicitly scheduled
   run naming the exact ID or a selected discovery result, skip further search and run
   `uv run devkit playbook get <bundle>/<playbook>` in the synchronized workspace.
   Use the manifest asset ID or its alias. Keep the returned bundle and canonical id.
2. If lookup fails, stop and report the error. Never substitute a ranked result.
   On PLAYBOOK_ALIAS_AMBIGUOUS, request the exact asset ID.
3. If context.required is true, run context.argv in the same workspace (or pass -w)
   once per agent context and again after context loss. If false, proceed without a context load.
   Do not call get-context to probe for sources.
4. Apply the full constitution and relevant instructions. Read the complete returned body.
   Resolve needed relative resources against the parent of source.path.
5. Retrieval grants no execution authority. Before execution check prerequisites
   and apply the project's classification, workflow gates, permissions and user
   constraints. Stop if required context, the source or a prerequisite is unavailable.
   A schedule grants no future gated approval and unavailable approval UI is not approval.
6. On each execution follow the procedure with fresh progress. External systems own
   cadence, launch, retries, overlap control and execution history.

## Explicitly requested discovery

1. Translate the requested task into an English search query. Preserve canonical
   technical names. Run from the synchronized consumer project:
   `uv run devkit playbook search "<English query>"`.
   Search indexes name and description only. Results include candidate
   metadata, scores, and readable paths, never procedure bodies. A score ranks
   candidates against each other; it is not confidence that a procedure applies.
2. Select a relevant candidate from the returned metadata. Do not scan or load
   the complete playbook catalog. If needed, refine the English query.
3. If the user requested only discovery, report the results and stop.
   To use a selected candidate for the requested task, follow Exact lookup and use.
4. Only in this explicitly requested discovery, if no suitable playbook was
   found, perform the requested task using the applicable project guidance.
   After success, ask whether the user wants to add the reusable procedure as a playbook.
   Present a draft and proposed authoring bundle/source path with that question.
   Use English frontmatter: required name and description, optional aliases
   listing previous asset IDs of the playbook (never search keywords); include
   prerequisites, ordered steps, and completion conditions.
   Persist only after approval, into an available authoring source, then validate
   the bundle and sync. Never edit generated managed/native copies or installed
   wheel resources. If no source is available, provide the draft for the user.
"""


def skill_files(agent: str | None = None) -> dict[str, bytes]:
    frontmatter = (
        "---\nname: devkit-playbook\n"
        "description: Search and reuse occasional task procedures only when the user explicitly invokes "
        "devkit-playbook or an exact playbook, confirms an offered playbook or schedules the run by exact ID.\n"
    )
    if agent == "claude-code":
        frontmatter += f"{CLAUDE_KEY}: true\n"
    files = {"SKILL.md": (frontmatter + "---\n\n" + BODY).encode()}
    if agent in {None, "codex"}:
        files[CODEX_FILE] = codex_policy(False)
    return files
