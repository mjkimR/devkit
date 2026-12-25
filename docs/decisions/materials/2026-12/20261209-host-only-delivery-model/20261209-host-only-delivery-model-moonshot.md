# Moonshot return and classification (Planning turn 1)

`moonshot` was briefed with the goal, success outcomes, hard invariants and the settled low-priority constraint only;
it read no repository content.

## Return (condensed)

- **Design A: only a Host; unattended is a Host with a proxy human.** One guidance tree with no pipeline text; an
  abstract "operator channel" (chat, PR comment, label); a committed consent ledger with default-deny for unattended
  runs; a later pipeline is a Host started in CI; the render switch stays accepted as a deprecated no-op with a
  one-line notice, never removed in a way that changes the sync interface.
- **Design B: capability-gated guidance.** Replace the topology dimension with runtime capabilities
  (`operator_interactive`, `can_delegate`, ...) printed as an opt-in header; a few one-line callouts remain.
- **Design C: freeze and quarantine.** Tag a "pipeline LTS", move pipeline text to a frozen archive bundle, keep the
  switch accepted with a pin-that-version notice.
- **Design D: minimal edit.** Move all conditional text into one "Unattended operation" appendix the switch includes
  or excludes.
- **Ideas:** (1) measure tokens before and after; (2) an opt-in "guidance diet" lint for topology words; (3) the PR as
  the Host's notebook; (4) a scheduled job replacing the dispatcher; (5) golden-output sync tests; (6) do nothing now,
  adopt operator-channel wording opportunistically.
- **Its recommendation:** D or C now, A's operator-channel wording for new text, defer the ledger and CI-Host template,
  B only if Host environments diverge.

## Classification against the Planning design

| Design or idea | Divergence | Class | Route |
| --- | --- | --- | --- |
| A, render switch as a deprecated no-op | Keep `--cloud/--local` and `[execution]` accepted with a notice instead of removing them | genuinely better for compatibility, blocked by no rule | raised: option in the compatibility question |
| A, consent ledger | Committed per-proposal pre-approval file | lacked context: approval boundaries `ask`/`auto` and `devkit spec policy` already cover it | counted |
| A, operator channel and CI Host | Abstract question channel; pipeline as a Host in CI | no divergence in substance: proposal section 3.6 invariants 2 and 4 | counted |
| B | Capability header instead of a render dimension | no better: no capability differs across current Host environments (scout-04) | counted |
| C | Pipeline LTS and frozen bundle | lacked context: pinned wheel refs already let a consumer stay on any version; no consumer renders cloud (scout-01) | counted |
| D | Keep cloud text in one switched appendix | lacked context: no consumer renders cloud, and the text local agents still read is unconditional (scout-03) | counted |
| Idea 1, measure first | Before/after word counts as a checkable outcome | genuinely better, blocked by no rule | Planning decision: baseline recorded in `20261209-host-only-delivery-model-evidence.md` |
| Idea 2, topology-word lint | New opt-in check | lacked context: the repository adds a check only for a concrete failure (AGENTS.md Guardrails); none exists | counted |
| Idea 3, PR as notebook | Living PR comment as resumable state | lacked context: committed envelopes and run files are the resumable state | counted |
| Idea 4, scheduled trigger | Cron or label starts a CI Host | out of scope: a future pipeline is autohub's concern | counted |
| Idea 5, golden-output sync tests | Snapshot render output | lacked context: the byte-identical sync rule of `CAP-DIST-sync-and-transactions` already holds | counted |
| Idea 6, do nothing now | Opportunistic wording only | genuinely an option the draft did not offer | raised: option in the proceed question |

## Turn 2 settlement

The two raised divergences went to turn 1's q1 and q3, which were closed unanswered as superseded by the turn 2
re-plan (historical Git `f5b7f8a2d297fc2aff72636da96b9c8823d544b8:docs/proposals/PROP-host-only-delivery-model/envelopes/answer-01.yaml`). Turn 2 decided both in Planning: "do nothing now" is not offered (the user wants
the `ARCH-04-1-ecosystem-boundaries` repair inside a real scope and scope is ranked by the stated driver), and the
deprecated no-op switch is rejected as the no-op contract the render removal retires (`proposal.md` section 7).

divergences 11, raised 2, adopted 0
