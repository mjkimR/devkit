# Moonshot return and divergence classification (Planning turn 1)

Host status: native (fresh `moonshot` subagent given the brief only; it read no repository files).

## Brief given

Goal and success outcomes of the proposal in plain words (on-demand evidence-backed debrief grouped by root cause
with proposed dispositions; optional lightweight observation from session start; no observer effect; works under
any development methodology, including without feedback tooling; nothing always loaded or auto-triggered). Hard
invariants: no repository change or commit without explicit user authority, no secrets or personal data logged,
no destructive operation. Settled constraints: content-only, opt-in, explicitly user-invoked, medium size.

## Returned designs (summary)

- **A. Flight Recorder Forensics (primary)**: read the host's on-disk session transcript (which may keep turns
  that compaction removed) instead of agent recall; hand it to a fresh "blind examiner" subagent with a signal
  taxonomy (guess, silent workaround, skill miss or mis-trigger, correction loop, exploration waste, instruction
  conflict) and root-cause buckets; cite evidence by turn pointer and short paraphrase with mandatory redaction;
  dispositions through an adapter (feedback tooling when detected, else portable Markdown; fix candidates shown as
  wording diffs, never applied); observation mode is passive: only a start marker on disk, no in-session journaling.
  Critical assumption A1: a readable on-disk transcript keeps pre-compaction turns and the agent can find it.
- **B. Counterfactual replay** of selected findings in fresh subagents to separate instruction defects from noise.
- **C. User-as-sensor tags**: the user types an agreed marker when something feels off; tagged turns anchor the
  debrief; the agent treats the marker as a no-op.
- **D. Sealed pre-registration** of expected skill triggers and exploration, diffed at debrief.
- **E. Compaction focus hint** for manual compaction when no transcript exists.
- **F. Cross-session pattern mining** over several transcripts; only recurring causes become fix candidates.
- **G. Two-tier output**: a one-screen triage of the top root causes first, the evidence appendix after.
- **H. Active self-report mode** offered only as a labelled contrast condition.
- Loose ideas: friction severity by user turns and tool calls; dismissed-item list in the output; fix candidates
  phrased as "given X, the agent should do Y" regression cases.

## Divergence classification

| Divergence from the Planning design | Class | Route |
| --- | --- | --- |
| A: host transcript as the evidence source | Lacked context: the transcript scout found the path, format and compaction retention undocumented for both hosts, no documented way for a skill to learn its own transcript path, transcripts stored in plaintext with secrets, and repository precedent that keeps session logs out of retained evidence (`CAP-HOST-lifecycle-observation` journal rule; host-smoke material). The user-supplied-path variant remains a preference. | Question `q1` (user preference: optional user-supplied transcript path) |
| A: blind examiner subagent | Lacked context: without a transcript, a fresh child sees only the coordinator's summary of the session, so it removes no self-grading bias and adds delegation cost | Material only |
| A: passive observation without in-session log | No better: without a usable transcript, the start-mode log is the only record that survives compaction | Material only |
| A: evidence by pointer and paraphrase, redaction before showing or writing | Rule-forced alignment (never log secrets or PII); adopted in the rule drafts | Planning decision (already aligned) |
| C: user-flagged moments | Better (catches friction the agent does not notice, such as a mis-triggered skill), blocked by no rule, small cost | Planning decision PD-6 |
| G: triage first, evidence after | Better for the debrief's usability, blocked by no rule | Planning decision PD-7 |
| B, D, F, H | No better at the settled medium size; added token cost and procedure without evidence of need | Material only |
| E | No better: applies only to manual compaction and relies on the user | Material only |
