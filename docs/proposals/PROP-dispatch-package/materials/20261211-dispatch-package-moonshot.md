# Moonshot return and routing: PROP-dispatch-package (Planning turn 1)

- Host status: Claude Code `moonshot` subagent, native. Brief: the proposal's goal and success outcomes in plain words,
  the hard invariants (no push or merge without explicit authorization, no weakened human approval gates, no secrets in
  logs or status files, no break of published command and output compatibility) and the settled constraints (no port of
  the other agentkit features, external cleanup after merge, size medium). No repository paths, rules or code.
- The moonshot ran one web lookup on Codex sandbox behavior; it read no repository content.

## Return (condensed; every design and idea kept)

### Design A: protocol-neutral runner driven by a dispatch ticket

A neutral executor (launch, resume, filter, lock, fingerprint, status) accepts one input, a dispatch ticket (a TOML or
JSON capability manifest with paths and policies, never environment values). Two issuers produce tickets: a built-in
plain issuer (cwd = repository root, commits and push forbidden, lead read-only acceptance) and a spec-driven issuer
that reads the spec toolkit's state (task, activity branch, worktree, gates) and emits cwd = task worktree, writable
roots including the git common dir pieces for the branch, local commits on the activity branch allowed, push
forbidden, review deferred to spec records and a list of human gates the headless agent stops at. Commands:
`dispatch plan` (print the ticket), `run --ticket --brief`, `resume`, `status`, `fingerprint [--diff]`, `accept`
(plain: read-only check; spec: the review record exists and its fingerprint equals the current one).

Mechanical enforcement: a per-run git config through `GIT_CONFIG_COUNT` setting every remote's `pushurl` to a blocked
URL and a run-local `core.hooksPath` with a failing `pre-push`; a run-local `reference-transaction` hook rejecting ref
updates outside the activity branch (all ref updates in plain mode); the Codex default no-network sandbox as a second
barrier. Writable worktree: pass `git rev-parse --git-common-dir` pieces as `--add-dir`; if the sandbox still refuses
`.git`, commit by proxy (the agent writes a commit request; the runner commits outside the sandbox after validating the
branch). Secrets: an environment allowlist, redaction of token shapes, status files with ids, paths, timestamps,
fingerprints, policy names and exit codes only; raw output opt-in, redacted. Gates: a structured `gate_requested`
marker ends the turn; `resume` requires a gate decision file the lead writes after the human answers; the runner never
writes approval records. Global install as a `uv tool`; XDG state keyed by a hash of the workspace path.

Assumptions: the spec toolkit's state is readable without modifying it (else an export command is needed); review
records can be matched to a fingerprint; worktrees are standard linked worktrees; Codex supports `exec --json`,
`resume`, `--add-dir`, `-C`; Codex honors inherited `GIT_CONFIG_*`; the headless agent emits a parseable gate marker;
the toolkit has a plugin point; the lead can run shell commands; the model cache is readable with a static fallback;
one developer per machine.

### Design B: the spec toolkit is the dispatcher

The spec toolkit treats "headless host" as an executor binding (`host.executor = dispatch`) and calls `dispatch run`
itself with a ticket it authored; the lead talks only to the spec toolkit's gate interface in spec repositories.
Gates never leave the spec toolkit. Changes the spec toolkit; does not work with a lead unaware of it.

### Design C: a shadow worktree for every run (opt-in `--isolate`)

Every dispatch runs in a runner-created worktree on `dispatch/<run-id>`; the runner commits snapshots there; `accept
--apply` applies the result to the user's tree as an uncommitted patch; concurrent runs get per-worktree leases.

### Ideas

1. An append-only redacted `events.jsonl` ledger per run, with status as a projection; a heartbeat lease.
2. A content-addressed fingerprint recorded at start, end and each gate, so acceptance proves the reviewed state equals
   the current state.
3. A gate fidelity token (hash of the gate question plus fingerprint) echoed by the resume decision.
4. Mode detection is never silent: `run` refuses when the detected mode differs from the brief's declared `--mode`.
5. Policy profiles as data (`plain.toml`, `spec.toml`, stricter user profiles, hard-invariant floor).
6. In spec mode, `accept` points to the spec review record plus the fingerprint match.
7. A typed brief file validated by `run`; in spec mode it references the spec task ID.
8. A zipapp (`.pyz`) artifact beside the package.
9. A compatibility shim accepting the retired runner's flags with a deprecation notice.
10. `dispatch plan --probe`: a trivial headless turn that tries each writable root and reports whether direct or proxy
    commits work on this Codex version.

## Routing of divergences (planning.md step 3)

| Divergence | Class | Route |
| --- | --- | --- |
| Spec-driven issuer: the runner reads spec state and lets the headless agent commit on the activity branch with widened writable roots (A) | rule-forced in part: one Host and user-only gate answers (`ADR-retire-host-less-topology`, `CAP-DLV-human-interaction`), and the Codex sandbox keeps `.git` read-only (scout-04); widening `<base>/.git` exposes hooks and config | Question q1 option (b) in this turn's round |
| Spec toolkit as dispatcher (B): Codex as a process-launched worker or leaf under a Host in the user session | better on axis 1 (the Host and gates stay in the user session, Codex never writes `.git`) but blocked by the exclusion of the separate process worker (`ADR-orchestration-workers` (Codex worker execution), `docs/decisions/2026-11/20261102-orchestration-workers.md:166-167`) and by the proposal's exclusion of `packages/devkit-spec/` | Question q1 option (c): ADR revision candidate as a follow-up draft proposal |
| Commit by proxy (A) | lacked context for SDD: an SDD Host commits envelopes and worker ranges throughout a run, so a post-run proxy cannot carry the SDD record flow; for standalone and adaptive-dev it matches D10 (the lead session commits after acceptance) | Material only for SDD; D10 for the rest |
| Mechanical push guards through `GIT_CONFIG_*`, `pre-push` and `reference-transaction` hooks (A) | no better: `workspace-write` already runs with network off (scout-04) and the standalone default forbids commits in the brief; hooks injected by the runner would add a second statement of the commit policy | Material only |
| Dispatch ticket and `plan`/`accept` commands (A, idea 6, 7) | no better for the agreed surface: the four commands carry the current skill's flow; tickets matter only for the deferred spec mode | Material only; revisit in the workspace-mode follow-up if q1 selects it |
| Shadow worktree per run (C) | no better: the success outcome keeps today's in-place plain behavior; Codex `--worktree` already gives an opt-in isolated checkout | Material only |
| Content-addressed, staging-independent fingerprint (idea 2) | better and blocked by no rule: the retired runner's digest changes on `git add` alone (scout-01), which `acceptance.md:70-71` already treats as a false mismatch | Planning decision D4 in `proposal.md` |
| Mode detection never silent (idea 4) | better and blocked by no rule | Planning decision D10 (the skill states the mode it detected; SDD write dispatch is q1) |
| Event ledger, gate token, policy profiles, zipapp, compatibility shim (ideas 1, 3, 5, 8, 9) | no better: no consumer of the old status format or flags survives the cutover, and gates are deferred with workspace mode | Material only |
| Redacted raw log and environment allowlist | lacked context in part: status files already omit commands, paths and text (scout-01); the raw `--save-log` stays opt-in | Planning decision D5 (opt-in raw log written owner-only and documented as unredacted) |

No lacked-context divergence rests on a fact the Living Spec lacks; no feedback is recorded for this routing.
