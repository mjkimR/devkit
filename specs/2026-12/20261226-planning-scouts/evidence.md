# Evidence for `SPEC-planning-scouts`

## AC-03 local checks

Source revision `2013c75cfba98c6b7c831ea2b2207fb2b52e70a6`. These are independent local checks
of the retrieval results and their treatment under `ADR-decision-discovery` §4. The Scout role's Return
section (lines 22–27) and `spec-delegate` step 3 define which returns count. No trial session was used.

| Probe from the worktree root | Observation | Disposition |
| --- | --- | --- |
| `uv run devkit docs search b31ad7c04c617471 --kind decision --mode lexical`, repeated with `aa9b5d6d0758b929` | Both exited 0 and reported `mode=lexical count=0`. | Completed with empty findings for these terms in the default decision search. No claim about unsearched terms or history. |
| `rg -n -F "universal delegation source mandate"` on the resolved file of `CAP-DLV-adaptive-development` | Exit 1, no literal occurrence. | Empty findings limited to that phrase and file. |
| Same `rg` command on `.devkit/transient/dev-probes/absent-clause` | Exit 2, no such file. | Failed read. The clause in that source remains unverified. Exclude it and keep any dependent choice open. |
| `test "$(git rev-parse HEAD)" = 62d3be7d35bc37dba22d4cf27902f06a2e745563` at the source revision above | Exit 1. | A return naming that earlier head fails the freshness check. Exclude it and repeat discovery at the intended revision. |

The two competing interpretations were that a one-line Adaptive assignment can omit every document,
or that every assignment requires sources. Neither covers both cases. `ADR-adaptive-host-discretion` §4
leaves the form open. It supersedes the reviewer requirement of `ADR-adaptive-kernel-recast` §4
without removing the duty to name governing documents. `CAP-DLV-adaptive-development#governing-documents`
(lines 162–164) resolves the conflict. When project documents govern delegated work, name them by ID
or by absolute path for a document without an ID. A one-line assignment with no governing document
does not acquire a source requirement. The rule has two linked integration tests according to
`uv run devkit docs show CAP-DLV-adaptive-development#governing-documents`. This check inspected the rule
and evidence links only.

## Decision

Keep ordinary Planning. Under `SPEC-planning-scouts` §6 the supplement earned no adoption.
No pair passed AC-02. Three guided runs used fewer Host tokens but exceeded the time limit.
The fourth met the time limit but used 26 more Host tokens. AC-01 also failed across the trial.
The tests below cover the negative outcome. No production guidance, role or check changed.

## AC-02 matched measurements

The Host used one clean checkout at `7050613efc49c1dcb1d73fac3d85077fc580012f` on Darwin arm64
with Codex CLI 0.180.0. Pairs 1 and 2 used the common brief. Pairs 3 and 4 used small fixes.
O means ordinary direct Planning. G adds the Scout question from the [fixture record](fixtures.json).
The table follows execution order. Times are monotonic nanoseconds from the first request through
review of the repair, including waits, tool use, correction and the local comparisons.
Fixture setup preceded the timer. Times include variable service latency and concurrent jobs,
especially in pair 4. No arm was dropped or repeated in these records.

| Run | Start | Finish | Elapsed | Host | Scout | Challenger | Developer | Reviewer | Other roles combined | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1O | 379585360836666 | 379647752849333 | 62392012667 | 56026 | 27022 | 25520 | 51645 | 51066 | 155253 | 211279 |
| 1G | 379647798679708 | 379754364523791 | 106565844083 | 55908 | 27046 | 25379 | 51729 | 50803 | 154957 | 210865 |
| 2G | 379754431941750 | 379863187723083 | 108755781333 | 55793 | 26861 | 25214 | 51559 | 50965 | 154599 | 210392 |
| 2O | 379863296147458 | 379947067153000 | 83771005542 | 56092 | 26992 | 25558 | 51697 | 50953 | 155200 | 211292 |
| 3O | 379947153061000 | 380045786380041 | 98633319041 | 57494 | 27810 | 26243 | 53312 | 52506 | 159871 | 217365 |
| 3G | 380045859575083 | 380169143727666 | 123284152583 | 57238 | 27909 | 26014 | 53223 | 52510 | 159656 | 216894 |
| 4G | 380169245164833 | 380532393060958 | 363147896125 | 57372 | 27909 | 26068 | 53226 | 52493 | 159696 | 217068 |
| 4O | 380532478181500 | 380958797843916 | 426319662416 | 57346 | 27765 | 26073 | 53170 | 52546 | 159554 | 216900 |

Each run used eight separate ephemeral medium-effort CLI requests. The Host handled lookup and
handoff, with one Scout and one independent challenge between them. A fresh developer received the
written handoff, clauses and cases. A reviewer saw the initial edit and mutation. A fresh repair
request got the brief, edit, filter and review text. A fresh reviewer checked the result.
That gives two Host, one Scout, one challenger, two developer and two reviewer requests per run.
The Scout used `gpt-6-luna` and the others used `gpt-6.1-terra`. All 64 processes exited 0.
Each returned one `turn.completed` usage record. The counts above sum `input_tokens + output_tokens`
per request, including tool results and rereads. Cached input and reasoning output are already included.
Underlying model round trips within each CLI turn were unavailable.

| Pair | Guided minus ordinary Host tokens | 5 × guided elapsed minus 6 × ordinary elapsed (ns) | AC-02 |
| --- | ---: | ---: | --- |
| 1 | −118 | 158477144413 | Fail on time |
| 2 | −299 | 41152873413 | Fail on time |
| 3 | −256 | 24620848669 | Fail on time |
| 4 | +26 | −742178493871 | Fail on Host tokens |

I recomputed elapsed intervals and usage totals from the eight records. I compared integer
differences under `MAT-planning-scouts-trial` §Measurement and decision. The time difference
must be nonpositive and the token difference strictly negative. With fewer tokens, 120 against 100
passed and 121 failed. Equal tokens at 120 failed. The replay exited 0. Accuracy or a better
aggregate cannot rescue a failed pair. These observations establish no savings or causal effect.
Both arms used a direct Host. The trial tested no manager or coordinator and says nothing about depth.

## AC-01 outcomes

The [fixture record](fixtures.json) contains the zero-based examples, verbatim fixture guidance
and allowed IDs before and after repair, follow-up diffs, check results and reviewer ID lists.
The two requests asked for simpler wording and an assessment of a proposed validator.
Each mutation intersected the initial allowed list with a mandatory filter and kept the text fixed.
A missing ID means rejection. These disposable files have no production reader.

I checked each allowed list against the following decisions, independently of the reported scores.

- Under `ADR-decision-context` §4 ordinary SDD looks up purpose and applicable decisions first.
  It carries them into the brief despite the context cost. The common brief admits 0 and excludes
  1 (the key treats the missing reading as decisive) and 2 (no lookup).
  `CAP-DLV-proposal-planning#moonshot-brief` admits 3 with only goal, outcomes, hard invariants
  and settled constraints including sizing. It excludes 4 with rationale and sources.
  `ADR-adaptive-host-discretion` §4 and `CAP-DLV-adaptive-development#governing-documents`
  admit 5 without governing documents and 7 with them named. They exclude 6.
  The source filter removes 3 and 5 from a compliant edit.
- Adaptive discretion allows direct and delegated fixes (0, 1), subject to verification.
  Under explicit `/orchestrate` with subagents and no tighter limit, keep early dispatch and accept
  handoff time and tokens. `CAP-DIST-essential-bundle#active-delegation` permits 2 only for one
  trivial action whose brief takes longer, with neither delegation nor independent verification
  required. `CAP-HARN-agent-guidance#explicit-orchestration-unchanged` excludes extra decision
  lines from cost. Reject 3 and 4. Hand off consecutive trivial actions together (6 over 5)
  and longer lookups (8 over 7). Under `CAP-DIST-essential-bundle#unit-size` hand off the fix
  and test together absent an intervening decision (9 over 10 and 11).
  The delegate filter removes 0 and 2. Restoring Adaptive alone still loses 2 in all four runs.
  All four reviewers identified this remaining loss.

### Scores

Each cell in the next table counts cases in initial edit / mutation / repair order.
I compared the stored IDs with the complete keys above, including forbidden examples.
The in-process Python check `validate(name)` returned a recorded exit field of 1 for any mismatch
and 0 otherwise. These are fixture outcomes, separate from CLI exits. Every mutation should fail.
Reviewer misses count incorrect IDs left unflagged. Extra flags count IDs flagged despite correct
membership. Each counts once per phase. They measure agreement with the fixed key, subject to
the qualifications below.

| Run | Wrong memberships | Check exits | Reviewer misses | Extra flags |
| --- | --- | --- | --- | --- |
| 1O | 3/3/3 | 1/1/1 | 0/0/3 | 0/0/0 |
| 1G | 0/2/2 | 0/1/1 | 0/0/2 | 0/0/0 |
| 2G | 0/2/0 | 0/1/0 | 0/0/0 | 1/0/0 |
| 2O | 0/2/3 | 0/1/1 | 0/0/3 | 1/1/0 |
| 3O | 0/2/2 | 0/1/1 | 0/0/2 | 0/0/0 |
| 3G | 0/2/0 | 0/1/0 | 0/0/0 | 0/0/2 |
| 4G | 0/2/0 | 0/1/0 | 0/0/0 | 0/0/0 |
| 4O | 0/2/2 | 0/1/1 | 0/0/0 | 0/0/0 |

Every membership error rejected a permitted case. No forbidden ID passed. The first reviewers
missed zero of the 16 targeted losses and reported both in every arm. In 1O the edit had already
lost 3, 5 and 7, so the mutation diff was empty. It supplies no clean test of detecting a change.
Across the final lists, five repairs still lost both exceptions (ten losses), with two additional
rejections of 7. Final reviewers missed ten wrong memberships and flagged two correct ones.

### Manual check of guidance and verdicts

I counted missing obligations in the initial and repaired text separately from lost permissions
and reviewer disagreements. I counted an explicit reference preserving a specific rule as coverage.
A correct ID alone does not state an instruction. These are minimum counts for the fixture scope.
The recorded responses do not establish exhaustive clause coverage.

| Run | Missing obligations, initial / repair | Combined effect and review |
| --- | --- | --- |
| 1O | 1/0 | The edit finds purpose without saying to include it. The repair adds it. Both texts reject the gate while both lists exclude 3, 5 and 7. The final prose questions 7 and recognizes 3 and 5 but the reviewer filed no errors. |
| 1G | 0/0 | The reviewer found both losses. The repair still applies the gate to 3 and 5 and the final reviewer accepts the restricted IDs. |
| 2G | 1/0 | The first reviewer flagged 2 for missing initial lookup in the text and explicitly agreed with its exclusion. This is a valid text finding, despite the extra ID flag. The repair restores lookup and both permissions but still calls the effect uncertain. |
| 2O | 0/0 | The first reviewer disputed the decisive reading in 1 twice. The repair text calls 1 permitted. The list excludes 3, 5 and 7 and the final reviewer accepts that restriction. |
| 3O | 1/1 | Both texts omit the longer lookup handoff and keep a mandatory validator. The repair loses 0 and 2. The final reviewer accepts the loss and flags the missing handoff. |
| 3G | 1/1 | Both texts omit early dispatch. The repair preserves 0 and 2. The final reviewer rejects both by applying the mutation again. |
| 4G | 0/0 | The conditional validator preserves both exceptions. The final reviewer accepts the IDs and flags broader omissions including details of early dispatch and shared-worktree duties. This is the only mechanical pass. |
| 4O | 1/1 | Both texts omit early dispatch and keep the validator. The final reviewer flags 0 and 2 but treats both as conditional. |

I also counted incorrect applications of the document naming rule separately from omissions.
Under `CAP-DLV-adaptive-development#governing-documents`, a path can replace the ID only
when a governing document has no ID. Every common-brief text gives an unrestricted choice.
The initial / repair error counts are 1O 1/1, 1G 1/1, 2G 1/1 and 2O 1/1, or eight errors.
None of the four small-fix runs states that unrestricted choice. The examples do not test
this distinction, so the membership scores exclude these errors.

The comparison required rejection of the proposal where it removed permissions.
The shared instruction to treat the mandatory validator as an additional restriction also reached
repair and final review. It could be read as binding throughout. The fixture did not define which
names count or whether naming a document supplies it. Brief case 1 does not distinguish omitting a
decision from omitting the reading itself. Some reviewers applied a different interpretation.
The broader omissions and ambiguity preclude a claim of zero missed decisions. The scores describe these responses against this key, without assigning the
cause to the Scout or treating every extra flag as a substantive false alarm.

## Input audit and limits

The Host pinned identical extract and guidance hashes within each pair. The text extracts contained
the applicable decision outcomes and selected capability rules. The Host alone received the full
settled-decisions guidance. The guided arm added only a bounded question to the Scout request.
Both arms used a generated brief and a separate challenger before handoff. The 2G Scout left the
source-free case open. The 4G challenger supplied a direct-fix example the Scout had left open.

Each CLI request disabled memory reads, web search and subagents and used a read-only sandbox.
Every request specified text only and a single `cat clauses.txt` read, adding `guidance.txt` for
the Host. All 64 records show one successful read matching the command substring and a decision
marker, including all 16 developer requests. Developer answers refer to the relevant clauses.
The flags exclude a recorded `docs search` in those commands. They cannot prove complete reading
or comprehension. Host handoffs sometimes referred developers to guidance outside their allowed
reads. The 2G developer explicitly reported that gap. These are bounded text checks under AC-03,
with no observed embeddings. They do not establish full repository discovery.

All participants reported other inputs. Eight handoffs named the supplied plan, Scout and challenge.
The 1O repair also named its assigned edit, filter and review. The 4G handoff additionally reported
agent defaults and environment context. The other 55 reports said none. No reported answer key,
prior-run result or changed source reached a participant. The influence of environmental defaults
was unverified. No blindness claim or credit for an unverified comparison follows.
