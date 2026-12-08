from __future__ import annotations

from devkit_dist.features.distribution.services.bundles.invocation import CLAUDE_KEY, CODEX_FILE, codex_policy
from devkit_dist.features.project.repositories.receipt import MANAGED_PATH

NAME = "devkit-playbook"
MANAGED_ROOT = f"{MANAGED_PATH}/_devkit/skills/{NAME}"

BODY = """# Playbook discovery and use

Use this skill only when the user explicitly invokes devkit-playbook for the
current task, or confirms a playbook another installed entry skill offered. The invocation applies to that task only and does not activate
playbook search for future tasks in the conversation. When another installed
entry skill offers a playbook and the user confirms it, that confirmation is
the explicit invocation of the named playbook: retrieve it as below.

For an exact playbook named by the user for this task, or an explicitly
configured external schedule naming that exact ID, skip discovery and run
`uv run devkit playbook get <bundle>/<playbook>` in the synchronized workspace.
Use the manifest asset ID, not its header name; a declared alias (a previous
asset ID) names the same playbook, whose canonical id the result reports, and is
explicit invocation of it. Retrieval grants no execution
authority. If context.required is true, load the returned context argv in the same workspace (or pass -w),
once per agent context and again after it is lost; apply the full constitution
and relevant instructions. Follow the complete returned body, resolving needed
relative resources against the parent of source.path. Start fresh progress and
check prerequisites on every run. Preserve workflow gates, permissions and user
constraints; unavailable approval UI is not approval. External systems own
cadence, launch, retries, overlap control and execution history.

For explicitly requested discovery:

1. Translate the requested task into an English search query. Preserve canonical
   technical names. Run from the synchronized consumer project:
   `uv run devkit playbook search "<English query>"`.
   Search indexes name and description only. Results include candidate
   metadata, scores, and readable paths, never procedure bodies. A score ranks
   candidates against each other; it is not confidence that a procedure applies.
2. Select a relevant candidate from the returned metadata. Do not scan or load
   the complete playbook catalog. If needed, refine the English query. If none
   fits, perform the requested task using the applicable project guidance.
3. Retrieve the selected playbook with `uv run devkit playbook get <bundle>/<playbook>`.
   If context.required is true and the context is not already loaded, run its
   context argv once per agent context and again after context loss. If false,
   proceed without a context load. Do not call get-context to probe for sources.
   Apply the full constitution and relevant instruction bodies when loaded.
4. Follow the complete returned body, check its prerequisites, and resolve
   needed relative resources against the parent of source.path. Existing
   permissions and user constraints still apply. On each new execution, start
   fresh procedure progress.
5. Only in this explicitly requested discovery: if no suitable playbook was
   found, after successfully completing the task ask whether the user wants to add the reusable procedure as a playbook.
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
        "description: Search and reuse occasional task procedures only when the user explicitly invokes devkit-playbook or confirms an offered playbook.\n"
    )
    if agent == "claude-code":
        frontmatter += f"{CLAUDE_KEY}: true\n"
    files = {"SKILL.md": (frontmatter + "---\n\n" + BODY).encode()}
    if agent in {None, "codex"}:
        files[CODEX_FILE] = codex_policy(False)
    return files
