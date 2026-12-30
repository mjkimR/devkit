# Planning evidence for `SPEC-essential-kit-skillify`

Checked at `8a9cc27676caca04af2caecf0d39687396725623`. The setup Scout inspected sources.
These are development checks to perform, not results of an installation trial.

## Planning comparison

| Option assessed by the planner | Immediate work | Later effects |
| --- | --- | --- |
| Minimal change, ask the creator to review each run | One copy of the instructions | Every user needs the creator. Without it the independent run in [AC-04] loses the review. |
| Selected structure, generate a short review procedure with each local skill | Author the example and check a fresh reader | A repository can edit or retire its procedure locally. Updating the creator leaves earlier outputs unchanged. Each finding still has one owner. |

`CAP-DIST-essential-bundle#task-retrospective` ends at advice. `CAP-DIST-essential-bundle#polish-skill`
starts from a skill that already exists. Neither entry creates an independent local procedure.
The user's independent reuse and change-control requirements decide the comparison.

## What proves that the repository can use the skill?

- `CAP-DIST-in-repo-bundles` sections 1–4 and `guides/install/new-repository.md:22–31` support an ordinary
  development dependency even in a repository with no Python application. Verify the root environment.
  An editable single-project dependency and a workspace member with a root dev dependency are alternatives.
- `tools/devkit-dev/pyproject.toml:9–10` and `pyproject.toml:64,81` show the local provider.
  `tools/devkit-dev/src/devkit_dev/bundle/bundle.toml:31–43` and `.devkit/config.toml:7` show how a
  selected preset includes a skill. A registration alone does not select it.
- `packages/devkit-dist/src/devkit_dist/features/distribution/cli/bundles.py:27–42` previews a source
  without consumer state. Compare the installed receipt and host projection. The explicit list in
  `guides/install/bundle-recommendations.md:46` and the lists in `ARCH-05-1-containers` lines 195–201
  and `ARCH-05-2-components` lines 78–84 need to reflect the asset.
- `CAP-DOCS-document-model` lines 458–488 and the installed `knowledge-usage` and `knowledge-writing`
  guidance distinguish a citable passage from a session observation. Verify a real evidence row and
  retrieval using different wording. Keep procedure requirements local even when retrieval fails.

## Portability check and refusal replay

Take the same local trial to a documentation task. The applicable passage and version still determine
whether it supplements an existing sense. A conflict still needs judgment. With only read access the
agent returns the candidate. With permission to add evidence it can verify the updated address by lookup
and exact citation. None of those decisions requires a skill, a session boundary or a designated topic.

The fixture repair adds a separate decision. A finding about the generator can inform an open choice,
but it cannot cancel a prescribed reset. Compare the next agent's actions after refusal. An unchanged
source file alone cannot demonstrate that the agent ran the step.
