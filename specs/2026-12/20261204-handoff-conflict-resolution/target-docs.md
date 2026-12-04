---
id: PROP-handoff-conflict-resolution-target
title: Handoff conflict resolution target blueprint
summary: "Plans the Living Spec and guidance changes that add devkit spec proposal settle-conflicts, which settles ID-only base-merge conflicts left by handoff reference rewrites."
status: draft
proposal: SPEC-handoff-conflict-resolution
created_at: 2026-12-04
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
---

# [PROP-handoff-conflict-resolution-target] Handoff conflict resolution target blueprint

This is the future contract for `SPEC-handoff-conflict-resolution`. The planned rules 3-5 in
`CAP-DLV-proposal-handoff` section 3 are written; the rest below is the non-rule change Development makes.

## Before and after

| Need | Before | After |
| --- | --- | --- |
| Base merge stops on sibling proposal files | Hand-settle each path: `git checkout --theirs` (fails on a base deletion), `devkit rules fix` | `uv run devkit spec proposal settle-conflicts` settles every ID-only path and stages it |
| Tell an ID rewrite from a real edit | Read the hunks | Three-way check against the merge base with the PROP-to-SPEC map of both committed trees (rule 3); the other side wins unchanged (rule 4); real conflicts stay unmerged and are listed |
| A promoted ADR conflicts on a citation line | Hand-settle | Same rule; any non-ID ADR edit stays with the Host |

## `CAP-DLV-proposal-handoff`

- Summary and section 2 In-Scope: add the `settle-conflicts` command (settling ID-only conflicts of handoff reference
  rewrites during a base merge). `entrypoints` unchanged (the `cli/proposals.py` and `proposals` feature paths cover
  it; add the new use case module if Development puts it in its own file).
- Section 4.3, last paragraph: replace the SHOULD recipe ("take the base version of that file and run
  `devkit rules fix` on it") with: when merging the base into `dev-<slug>` conflicts on files the handoff rewrote, the
  Host runs `devkit spec proposal settle-conflicts` (rules 3-5) and settles only what it reports as remaining. Keep
  the `FB-handoff-rewrite-edits-sibling-draft` citation and add `FB-handoff-rewrite-conflicts-recur-in-milestone`.
- Section 4.5: add `uv run devkit spec proposal settle-conflicts` (task worktree, merge in progress; no slug).
- Section 4.6: add the output lines:
  - `[SETTLED: <path> kept=base|task result=content|deleted]` per settled path;
  - `[UNSETTLED: <path> reason=content|no-base|unreadable|conflict-type|not-markdown|outside-scan]` per path left
    unmerged;
  - `[CONFLICTS: settled=<n> unsettled=<n>]`, then `[NEXT_CMD: uv run devkit rules fix]` when none remains.
  JSON: `{"settled": [{"path", "kept", "result"}], "unsettled": [{"path", "reason"}]}`.
- Section 4.8 preamble: `settle-conflicts` exits `1` when unmerged paths remain (a negative result, not a warning)
  and `2` when it refuses; the composed-handoff meaning of `1` stays.
- Section 4.8: `SPEC_MERGE_NOT_IN_PROGRESS` (`ERROR`, `INPUT_ERROR`): no merge is in progress in the worktree;
  nothing changed (exit `2`). `SPEC_CONFLICTS_REMAIN` (`NOTICE`): unmerged paths remain, listed by `[UNSETTLED]`;
  `[ACTION]` resolves them by hand (exit `1`). Development may rename the codes within the `SPEC_` prefix.

## Guidance and package documents

- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/references/recovery.md.jinja`,
  "Base merge after a Git refusal" step 2: after `devkit generated resolve`, run
  `devkit spec proposal settle-conflicts`; resolve only what it lists as unsettled by hand. Steps 3-5 unchanged.
  Apply `agent-asset-writing` (`uv run devkit get-context authoring`).
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md`, "Sibling
  drafts": replace the `git checkout --theirs` recipe with the command; keep the explanation of why siblings are
  rewritten. Update `packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py`, which asserts
  the old text.
- `packages/devkit-spec/README.md`: list the command with the other `proposal` commands.

## Unchanged

- `devkit integration integrate` and its settler (`packages/devkit/`), `RULE-document-reference`, the handoff rewrite
  and every ADR under `docs/decisions/`.
