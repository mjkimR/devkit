# Entry evidence and alternatives

Checked at `1d1a49c8cef1ce105b7747bc7b0c3f6a70384b0d`. The only change from the assigned
base was the proposal status. See the scout findings (historical Git `2ca29a6e99a1500b4fa2a817d765960ee908d309:docs/proposals/PROP-adaptive-task-entry/envelopes/scout-01.yaml`) for lifecycle
sources, test gaps and the limits of the inspection.

## Observed task resolution

With an unset default, I sent JSON on stdin to `uv run devkit config task-approach` in fresh
processes. These command results exercise the shared policy alone.

| Request | Exit | Observed |
| --- | --- | --- |
| New `example-7` with `/adaptive-dev` | 0 | Project `sdd` from `default`, task `adaptive-dev` from `/adaptive-dev` |
| Active continuation with the returned task | 0 | Identical result |
| Same continuation with the entry repeated | 2 | `TASK_APPROACH_UNRESOLVED` |
| New `example-8` without entry | 0 | Task `sdd` from `default` |

## Planning worker comparison

| Option | Immediate work | Later cost and reversibility |
| --- | --- | --- |
| Minimal change | Skip the shared stop on explicit invocation. | Resume must infer the choice again. A valid default change can silently switch work. Local text reversal cannot reconstruct the lost origin. |
| Target structure, selected | Carry the existing task object through entry, assignments and checkpoints. Update the projected guidance tests and exercise a resumed request. | One policy owner. The Host recovers one reference per live request. Existing free-form notes need no migration. |

The settled requirement to preserve one workflow across attempts rules out the shortcut.
`SPEC-task-approach-policy` AC-02 and AC-03 cover the resolver. The caller still establishes
identity and liveness. `CAP-DLV-adaptive-development` lines 132–135, 226–237 and 246–250
already assign checkpoint, sequence and outcome facts to the Host. The kernel checks structure
and staleness, leaving task attribution to the Host (`CAP-DLV-adaptive-kernel` lines 108–121).

## Architecture inventory

Searched architecture for adaptive, task approach, development approach, task-approach and current
context. Checked the matching component diagram and text, including the following constraints.

- `ARCH-04-2-delivery-policy` line 51 retains writer isolation.
- `ARCH-05-1-containers` lines 24, 46, 82, 191–209 and `ARCH-05-2-components` lines 20–25,
  86–106, 168, 231 and 251 retain the package graph, document duties, public modules, common
  project reader and Host verification. The entry uses an existing CLI and adds no feature edge.
- `ARCH-07-deployment` lines 217–240 retain opt-in selection, independent installation and
  project ownership of context. No new seeded file or selected preset is required.

## Review and verification scope

The challenger (historical Git `2ca29a6e99a1500b4fa2a817d765960ee908d309:docs/proposals/PROP-adaptive-task-entry/envelopes/challenger-01.yaml`) found no conflicting requirement or missing
decision. On self-review, I clarified that the Host must match ownership before acting on records
from the common boundary list. The adaptive skill's `references/current-context.md` lines 25–35
describe interrupted assignments. The scope check prevents the Host from clearing another
request's boundary. Include the skill and pointer assertions in
`packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py:295-323` in Development.

Both delegated checks ran with emulated isolation. The caller compared Git trees including
untracked files before and after each pass. They matched at `169536dc6` for the scout and
`b50914e71` for the challenger. Neither reported reading outside the worktree.
