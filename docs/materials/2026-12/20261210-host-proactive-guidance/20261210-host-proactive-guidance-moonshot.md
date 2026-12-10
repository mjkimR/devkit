# Moonshot return and classification (Planning turn 1)

Brief: goal and success outcomes in plain words, hard invariants (secrets, destructive Git, published compatibility
contracts, user approval boundaries, user-only scope/contract/AC changes) and medium sizing. No repository paths.

## Return (summary)

- **Design A**: A1 Host triage of worker questions into user-owned, Host-judgeable and not-a-question, with an
  additive `answered_by` and `basis` field and a "decided for you" list in the next gate request; A2 one idempotent
  transition verb for accept, land and handoff plus one canonical guidance section; A3 a `checkpoint` command that
  derives the direct-mode run record from Git at stage boundaries, answer records only for real user answers; A4 the
  Host drafts Planning itself unless exploration would flood its context; A5 worker `context` written for the Host,
  the Host authoring user-facing title and context, optional `detail` field.
- **Design B**: a read-only `next` command deriving the one next action from committed state.
- **Design C**: one append-only event ledger per run, record files as projections.
- **Design D**: batch non-blocking user questions to the next gate.
- **Design E**: Host drafts the proposal, workers only attack or explore.
- **Ideas**: commit trailers as the direct-mode record; a `host-judges` policy level; a Host-decided digest at landing;
  a lint for duplicated guidance; automatic title truncation moving overflow into context; workers check the
  repository before asking.

## Classification against the Planning design

| Divergence | Class | Route |
| --- | --- | --- |
| A1 `answered_by` / `basis` field | lacked context: `by: user|host|policy` exists | counted |
| A1 "decided for you" list at the next gate | better (axis: user outcome, audit of Host answers), blocked by no rule | adopted as Planning decision D3 |
| A2 transition verb | lacked context: `accept-plan --mode accept_and_handoff` composes acceptance, merge and optional handoff with `needs_recovery` | counted |
| A2 duplicated-guidance lint | no better: unbacked check, no repeated-patch evidence for a lint | counted |
| A3 `checkpoint` command | no better: `devkit workflow envelope worker` already takes summary, effort and head in one call | counted |
| A3 answer records only for real answers | lacked context: `worker-records.md:65` already says so | counted |
| A4 / E Host runs Planning | lacked context: mode is per activity, the Host already chooses `direct` for a Planning it runs | counted (Planning decision D4 states it) |
| A5 optional `detail` field | no better: no consumer | counted |
| A5 context written for the Host | same as item (e) | not a divergence |
| B `next` state machine | lacked context: `devkit workflow next` exists | counted |
| C event ledger | no better: migration of record formats beyond the goal | counted |
| D gate batching | lacked context: one-round rule exists | counted |
| Commit trailers | no better: loses the engine hold | counted |
| `host-judges` policy level | no better: unbacked configuration | counted |
| Title overflow auto-truncation | no better: no evidence of author cost; item (f) question carries the limit | counted |
| Workers check the repository first | lacked context: `classification.md:21` | counted |

No lacked-context divergence rests on a fact the Living Spec lacks.

divergences 15, raised 0, adopted 1
