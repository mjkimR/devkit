# Backfill judgment

Re-derived at the Development head d4399b3d5 (the marker feature committed, no marker added) with
`uv run devkit docs evidence --status unverified -n 0 --format json`: 149 `unverified` rules, none in
`CAP-VIEW-repository-viewer`. Each rule is judged once against the criterion of `CAP-DOCS-document-model`
section 3.6: `review` when checking it needs an agent or a human to act or judge; `test-missing` when a deterministic
test of devkit code, a command's output, an exit code or the structure of an index or shipped file can check any part
of it. Guidance wording in a bundle asset never counts as testable, and an agent-written report or record is not a
shipped file. `review` rules get a bare `[review]` marker and no other text change; `test-missing` rules stay
unmarked. No rule is converted to prose or removed, and no test is written.

Outcome: 136 `review`, 13 `test-missing`.

| Rule | Outcome | Reason |
| --- | --- | --- |
| `CAP-DLV-adaptive-development#approach-inspection` | review | Entry-skill guidance to inspect the approach before product work; a reviewer judges the coordinator's behavior |
| `CAP-DLV-adaptive-development#inactive-entry` | review | Guidance-level stop and report by the agent (no new error code); a reviewer checks the agent's stop and reported action |
| `CAP-DLV-adaptive-development#unreadable-policy` | review | Agent obligation to report the actual error and next action; a reviewer judges the report |
| `CAP-DLV-adaptive-development#adaptive-clarification` | review | Agent clarification judgment (SHOULD); a reviewer judges which questions were asked |
| `CAP-DLV-adaptive-development#bounded-evidence` | review | Obligation on what the agent writes about observations, assumptions and limits; a reviewer judges it |
| `CAP-DLV-adaptive-development#representative-implementation` | review | Agent must supply run and verification instructions; a reviewer judges whether they are executable |
| `CAP-DLV-adaptive-development#truthful-verification` | review | Agent report content (SHAs, commands, outcomes); a reviewer checks it is truthful and complete |
| `CAP-DLV-adaptive-development#iteration-scope` | review | Permission on how the coordinator iterates (MAY); only a reviewer judges whether it was applied |
| `CAP-DLV-adaptive-development#changed-direction` | review | Agent must get user direction when goals change; a reviewer judges the agent's conduct |
| `CAP-DLV-adaptive-development#role-boundaries` | review | Contents of the delegation payload the coordinator writes; a reviewer checks the assignment and its narrowing |
| `CAP-DLV-adaptive-development#shared-interface` | review | Coordinator judgment about ownership or ordering of a shared interface; a reviewer judges it |
| `CAP-DLV-adaptive-development#voluntary-adoption` | review | Agent explains preparation and leaves activation alone; a reviewer judges the agent's conduct |
| `CAP-DLV-adaptive-development#writer-isolation` | review | Agent orchestration discipline (separate worktrees, waiting, path checks); a reviewer judges the conduct |
| `CAP-DLV-adaptive-development#recovery` | review | Lead's handling of failures and worktree preservation is agent behavior; a reviewer judges it |
| `CAP-DLV-adaptive-development#risk-based-probes` | review | Agent chooses probes and records their evidence; a reviewer judges the choice and record |
| `CAP-DLV-adaptive-development#probe-classification` | review | Agent classifies failures from evidence; a reviewer judges the classification |
| `CAP-DLV-adaptive-development#no-progress-diagnosis` | review | Agent must change strategy after repeated identical failures; a reviewer judges the agent's conduct |
| `CAP-DLV-adaptive-development#useful-recovery-facts` | review | Host must keep recovery facts in its record or report; a reviewer checks the record's content |
| `CAP-DLV-deep-research#research-authority` | review | Coordinator's write and Git authority limits are agent conduct; a reviewer checks what it actually wrote |
| `CAP-DLV-deep-research#bounded-evidence` | review | Obligation on how the agent writes about evidence; a reviewer judges the retained material |
| `CAP-DLV-deep-research#truthful-verification` | review | Agent report content about execution and limits; a reviewer judges whether it is truthful |
| `CAP-DLV-deep-research#optional-support` | review | Optional delegation judgment (MAY); a reviewer judges the coordinator's choices |
| `CAP-DLV-deep-research#independent-alternatives` | review | Research method guidance (SHOULD); a reviewer judges whether alternatives were independent |
| `CAP-DLV-deep-research#research-provenance` | review | Provenance content in the agent-written material; a reviewer checks the sources and distinctions |
| `CAP-DLV-deep-research#optional-criticism` | review | Optional use of the critic role (MAY); a reviewer judges the coordinator's choice |
| `CAP-DLV-deep-research#initial-synthesis` | review | How the agent-written synthesis distinguishes claims; a reviewer judges the retained documents |
| `CAP-DLV-deep-research#bounded-partial-result` | review | Agent records a partial material honestly; a reviewer judges its evidence and missing coverage |
| `CAP-DLV-deep-research#research-completion` | review | Content of the agent's completion report and commit instruction; a reviewer judges the report |
| `CAP-DLV-deep-research#selective-promotion` | review | Agent picks what to retain and allocates scratch without edits or deletes; a reviewer judges the material |
| `CAP-DLV-deep-research#deliverable-framing` | review | What the agent records in the brief (SHOULD); a reviewer judges the brief |
| `CAP-DLV-deep-research#usefulness` | review | Agent's usefulness check before retention (SHOULD); a reviewer judges it |
| `CAP-DLV-deep-research#selective-verification` | review | Agent's validation judgment (SHOULD); a reviewer judges which sources were reopened |
| `CAP-DLV-deep-research#retrieval-recovery` | review | Agent's retry permission within its bound (MAY); a reviewer judges the conduct |
| `CAP-DLV-deep-research#access-refusal` | review | Agent must not bypass a refused access; a reviewer judges the conduct |
| `CAP-DLV-deep-research#proportionate-follow-up` | review | Content of the agent-written synthesis; a reviewer judges how it handles uncertain benefits |
| `CAP-DLV-deep-research#recovery-provenance` | review | Content of the agent's return about the replaced retrieval; a reviewer judges it |
| `CAP-DLV-delivery-workflows#definitions-are-authoritative` | test-missing | Test devkit workflow show/next output (stage order, checks, gates, returns) and the definition schema versus its Markdown body |
| `CAP-DLV-delivery-workflows#integration-is-a-stage-not-a-persona` | review | Integration's authority and re-verification scope is agent conduct; a reviewer judges the integration diff |
| `CAP-DLV-delivery-workflows#branch-checks` | test-missing | Test that generic integration code parses no problem, question or stage-evidence records; the Host check run is reviewed |
| `CAP-DLV-design-exploration#refused-operation` | review | Coordinator agent stops on refusal and names blocked work; review of entry procedure and roles |
| `CAP-DLV-idea-discovery#context-before-questions` | review | Coordinator recovers context before asking; reviewer judges the discovery session |
| `CAP-DLV-idea-discovery#minimum-interview` | review | Coordinator's choice of which questions to ask; reviewer judges the questions |
| `CAP-DLV-idea-discovery#facts-versus-decisions` | review | Coordinator separates user decisions from assumptions; reviewer judges the output |
| `CAP-DLV-idea-discovery#bounded-first-wave` | review | Coordinator states question, bound and stop condition; reviewer judges the session |
| `CAP-DLV-idea-discovery#local-delegation` | review | Coordinator's role-worker payload contents and role write limits; reviewer checks delegation and diff |
| `CAP-DLV-idea-discovery#independence` | review | Coordinator withholds peer conclusions from explorers; reviewer judges delegation payloads |
| `CAP-DLV-idea-discovery#honest-fallback` | review | Coordinator reports missing coverage and makes no false independence claim; reviewer checks report |
| `CAP-DLV-idea-discovery#concrete-proposals` | review | Content of proposed directions; reviewer judges completeness |
| `CAP-DLV-idea-discovery#critique-timing` | review | Optional challenger assignment; reviewer judges agent conduct |
| `CAP-DLV-idea-discovery#uncertainty-routing` | review | Coordinator routes each uncertainty type to a next step; reviewer judges the routing |
| `CAP-DLV-idea-discovery#further-work` | review | Coordinator names the question and stops at the bound; reviewer judges the session |
| `CAP-DLV-idea-discovery#execution-authority` | review | Coordinator gets separate authority before acting; reviewer checks the session and repository state |
| `CAP-DLV-idea-discovery#conversation-default` | review | Coordinator returns in conversation unless a destination is asked; reviewer judges the output |
| `CAP-DLV-idea-discovery#scratch-boundary` | review | Coordinator allocates scratch and checks ignore state with no devkit command; reviewer checks paths used |
| `CAP-DLV-idea-discovery#refused-access` | review | Coordinator and roles stop refused resources without bypass; reviewer judges conduct and report |
| `CAP-DLV-idea-discovery#discovery-outcome` | review | Agent-written discovery outcome report content; reviewer checks the report |
| `CAP-DLV-idea-discovery#requested-retention` | review | Coordinator follows material conventions and leaves it uncommitted; reviewer checks the agent-written material |
| `CAP-DLV-performance-pass#intake` | review | Agent guidance on what the playbook records at intake; a reviewer judges the run report |
| `CAP-DLV-performance-pass#target-selection` | review | Agent obligation to name targets and clarify scope before timing; a reviewer checks the report |
| `CAP-DLV-performance-pass#modes` | review | Run-mode conduct and report outcome are agent behavior; a reviewer judges the run record |
| `CAP-DLV-performance-pass#resolving-review-refactor` | test-missing | devkit-catalog bundle test that each cited review-refactor heading exists; devkit playbook get source.path output test |
| `CAP-DLV-performance-pass#dispositions` | review | Disposition of candidates in the decision round is agent/user judgment recorded in the report |
| `CAP-DLV-performance-pass#approval` | review | Approval scope is a workflow obligation on the agent; a reviewer judges it |
| `CAP-DLV-performance-pass#following-edits` | review | Agent obligation not to edit receipt-owned files or stash, and to record follow-ups; reviewer checks |
| `CAP-DLV-performance-pass#revalidation` | review | Agent must re-run baseline when HEAD moves; a reviewer judges the run record |
| `CAP-DLV-performance-pass#loop-requirements` | review | Timing-loop method carried by playbook guidance and run by the agent; reviewer checks the measurement record |
| `CAP-DLV-performance-pass#real-process` | review | Agent measurement practice; reviewer checks the recorded commands and dropped runs |
| `CAP-DLV-performance-pass#same-input` | review | Agent obligation on how old code is run and not stashing; reviewer judges |
| `CAP-DLV-performance-pass#run-states` | review | Agent labels warm/cold states in its measurement record; reviewer checks |
| `CAP-DLV-performance-pass#noise-floor` | review | Statistical procedure applied by the agent in its report; reviewer verifies the computation |
| `CAP-DLV-performance-pass#quiet-machine` | review | Agent must not time during workloads and must record load; reviewer checks the record |
| `CAP-DLV-performance-pass#composite-operations` | review | Agent timing of components versus total; reviewer checks the measurement record |
| `CAP-DLV-performance-pass#attribution` | review | Profiling interpretation by the agent; reviewer judges claims in the report |
| `CAP-DLV-performance-pass#baseline-record` | review | Contents of an agent-written baseline record; reviewer checks |
| `CAP-DLV-performance-pass#candidates` | review | Candidate record contents and drop decisions are agent output; reviewer judges |
| `CAP-DLV-performance-pass#behavior-preserving` | review | Classification of a change as behavior-preserving is a reviewer judgment backed by agent evidence |
| `CAP-DLV-performance-pass#contract-change` | review | Classifying contract changes and routing them is agent/reviewer judgment |
| `CAP-DLV-performance-pass#route` | review | Route and write scope stated in the decision round by the agent; reviewer checks |
| `CAP-DLV-performance-pass#found-differences` | review | Agent must fix or re-route differences found; reviewer judges |
| `CAP-DLV-performance-pass#parallel-edits` | review | Agent scheduling of timing runs versus edit tasks; reviewer checks the record |
| `CAP-DLV-performance-pass#per-change-measurement` | review | Agent records statistics in commit bodies and re-routes no-change items; reviewer checks |
| `CAP-DLV-performance-pass#differential-inputs` | review | Agent chooses differential inputs including error cases; reviewer judges coverage |
| `CAP-DLV-performance-pass#reviewer-brief` | review | Contents of the agent-written reviewer brief; reviewer checks |
| `CAP-DLV-performance-pass#final-measurement` | review | Agent final interleaved measurement against intake; reviewer checks the report |
| `CAP-DLV-project-policy#read-through-the-command` | test-missing | Test that devkit spec policy returns the policy and fails with an error code/exit 2 on bad config |
| `CAP-DLV-project-policy#autonomy-between-boundaries` | test-missing | Test helper/validation commands emit stable codes and [ACTION] with no approval prompt for routine findings |
| `CAP-DLV-proposal-planning#planning-writes-planned-rules` | test-missing | Index check: planned markers, Replaces sentence, cited IDs exist, target-docs.md targets, base planned rules name accepted PROP/open spec |
| `CAP-DLV-release-handbook#language-boundary` | test-missing | Repo scan test: non-English characters appear only in shipped files under handbook/<lang>/ for non-en languages |
| `CAP-DLV-release-handbook#on-request-only` | review | Agent runs the handbook refresh only when the user asks during release prep; reviewer judges timing |
| `CAP-DLV-review-refactor#intake` | review | Agent records intake facts and clarifies surfaces; reviewer checks the run report |
| `CAP-DLV-review-refactor#surface-batches` | review | Batch split per surface is playbook conduct by the agent; reviewer judges |
| `CAP-DLV-review-refactor#cross-surface-findings` | review | Agent placement/deferral of cross-surface findings; reviewer checks report |
| `CAP-DLV-review-refactor#following-edits` | review | Agent keeps tests/text with changes and avoids receipt-owned files; reviewer checks the diff |
| `CAP-DLV-review-refactor#subagent-review` | review | Agent validation of subagent results and subagent limits; reviewer judges |
| `CAP-DLV-review-refactor#findings` | review | Finding contents and asking before installs are agent obligations; reviewer checks |
| `CAP-DLV-review-refactor#dispositions` | review | Disposition and approval scope decided in the decision round; reviewer judges |
| `CAP-DLV-review-refactor#reduction-grounds` | review | Recorded grounds for a reduction are agent output; reviewer judges validity |
| `CAP-DLV-review-refactor#shared-implementations` | review | Judgment of caller behavior equivalence and listed differences; reviewer checks |
| `CAP-DLV-review-refactor#preservation-evidence` | review | Agent-recorded reachability, differential and sweep evidence; reviewer judges |
| `CAP-DLV-review-refactor#helper-placement` | review | Placement under layering is a judgment raised in the decision round; reviewer checks |
| `CAP-DLV-review-refactor#route` | review | Route choice stated by the agent in the decision round; reviewer checks |
| `CAP-DLV-review-refactor#direct-mode` | review | Agent/subagent conduct on branches, scopes and no check bypasses; reviewer checks the diff |
| `CAP-DLV-review-refactor#commits-and-verification` | review | Agent commits one change at a time with evidence; reviewer checks history and records |
| `CAP-DLV-review-refactor#review-report-and-integration` | review | Reviewer brief and report contents are agent output; reviewer judges |
| `CAP-DLV-review-refactor#contract-removals` | review | Routing of contract removals is agent/reviewer judgment on the work item |
| `CAP-DLV-sdd-baseline-adoption#actual-evidence` | review | Obligation on what the agent writes in a verification report; reviewer checks the report |
| `CAP-DLV-sdd-baseline-adoption#current-choices` | review | Obligation on agent-drafted retained-choice documents (no invented history); reviewer judgment |
| `CAP-DLV-test-management#entry` | review | Playbook guidance on treating invocation as assessment-only authority; reviewer judges agent conduct |
| `CAP-DLV-test-management#repository-evidence` | review | Agent obligation to read code/tests/CI before asking; reviewer judges the session |
| `CAP-DLV-test-management#user-aims` | review | Agent questioning guidance about aims; reviewer judges question content and scope |
| `CAP-DLV-test-management#recommendation` | review | Content of the agent's synthesized recommendation; reviewer judges completeness and tradeoffs |
| `CAP-DLV-test-management#resource-safety` | review | Agent must inspect hooks/prerequisites before running commands; reviewer judges agent conduct |
| `CAP-DLV-test-management#inventory` | review | Agent-written assessment inventory content; reviewer judges what was recorded |
| `CAP-DLV-test-management#native-verification` | review | Recommendation content must keep native required checks; reviewer judges the recommendation |
| `CAP-DLV-test-management#incomplete-evidence` | review | Agent report must preserve failed/pending/unknown state; reviewer checks the report |
| `CAP-DLV-test-management#exact-revision` | review | Agent report must retain SHA, command, run ID; reviewer checks the agent-written report |
| `CAP-DLV-test-management#local-example` | review | Recommendation guidance for an active-Host arrangement; reviewer judges recommendation content |
| `CAP-DLV-test-management#cloud-example` | review | Recommendation guidance for the PR CI/nightly example; reviewer judges explanation content |
| `CAP-DLV-test-management#existing-requirements` | review | Agent routes required-check changes through the decision round; reviewer judges conduct |
| `CAP-DLV-test-management#repair-routing` | review | Agent identifies the repair mechanism or reports it absent; reviewer judges the recommendation |
| `CAP-DLV-test-management#observation` | test-missing | Devkit execution test: timeout ends observation only, cancel keeps checkout, cleanup refuses active env, keeps logs |
| `CAP-DLV-test-management#result-delivery` | review | Agent wording about completion delivery vs push notification; reviewer judges the advice |
| `CAP-DLV-test-management#comparable-evidence` | review | Agent gates tuning claims on comparable evidence; reviewer judges the report |
| `CAP-DLV-test-management#decision` | review | Contents of the agent's single change-decision round; reviewer judges the presentation |
| `CAP-DLV-test-management#evidence-limits` | review | Agent report separates executed tests from examples and keeps raw logs out; reviewer checks the report |
| `CAP-DOCS-documentation-ownership#unique-authority` | review | Author obligation on assigning normative owners; verified by a document reviewer judging ownership |
| `CAP-DOCS-documentation-ownership#orientation` | review | Author obligation to cite the owner of a repeated summary; reviewer judgment |
| `CAP-DOCS-documentation-ownership#transfer` | review | Author obligation to remove the old restatement when transferring; reviewer checks the change |
| `CAP-DOCS-documentation-ownership#role-separation` | review | Keeping domain/design/operations responsibilities apart is a reviewer judgment on document content |
| `CAP-DOCS-documentation-ownership#operational-authority` | review | Whether an operations doc routes to existing owners rather than duplicating procedures is a reviewer judgment |
| `CAP-DOCS-documentation-ownership#system-responsibility` | review | Where system-level content belongs is an author placement judgment checked by review |
| `CAP-DOCS-documentation-ownership#local-mechanism` | review | Placing local mechanisms in design is an author placement judgment checked by review |
| `CAP-DOCS-documentation-ownership#independent-usefulness` | test-missing | Docs rule test: design docs end with ## Authority boundary then ## Update triggers; domain/ops docs end with ## Update triggers |
| `CAP-DOCS-documentation-ownership#navigation` | review | Choosing links/related_* for the reader's question is an author judgment; no structural requirement |
| `CAP-GOV-rule-authoring#file-local-extraction` | test-missing | Unit test that extractors receive an immutable context and only FileFactsSource file-local accessors |
| `CAP-HARN-agent-guidance#managed-files-are-read-only` | test-missing | Test that devkit override/project bundle applies changes and devkit sync restores/flags edits under .devkit/managed/ |
| `CAP-HARN-agent-guidance#progressive-disclosure` | review | Phase-scoped loading and "Read this before" reference wording is skill guidance; reviewer judges |
| `CAP-HARN-agent-guidance#no-session-hijacking` | review | Agent conduct obligation (not ending the session or stopping work); judged by review of agent behavior |
| `CAP-HARN-agent-guidance#context` | review | Constitution section content telling agents when to read context; guidance wording, reviewer judges |
| `CAP-HARN-agent-guidance#living-spec-and-scope` | test-missing | Test devkit spec new creates specs/<YYYY-MM>/<YYYYMMDD>-<slug>/ layout; rest is constitution guidance |
| `CAP-HARN-agent-guidance#classification-and-authority` | review | Constitution section listing classification/approval guidance; wording of a bundle asset, reviewer judges |
| `CAP-HARN-agent-guidance#verification-and-completion` | review | Agent obligation to compare diff/requirements/checks before reporting completion; reviewer judges reports |
| `CAP-HARN-agent-guidance#managed-files` | review | Constitution section summarizing template paths and override guidance; bundle text, reviewer judges |
| `CAP-HARN-command-design#conditional-context` | test-missing | Bundle test: command-design instruction manifest description names create/configure/extend and body is loaded on demand only |
| `CAP-HARN-command-design#purpose` | review | Agent should identify operation/caller/existing path before adding an entry point; reviewer judgment |
| `CAP-HARN-command-design#distinct-entry-points` | review | Whether a wrapper/alias is justified is an agent/reviewer judgment carried by the instruction |
| `CAP-HARN-command-design#interfaces` | review | Instruction guidance on recipe names, hooks, help and MCP tool selection; reviewer judges meaning |
| `CAP-HARN-command-design#compatibility` | review | Preserving public commands when extending is an agent design judgment checked in review |
| `CAP-HARN-command-design#verification` | review | Agent obligation to verify retained entry points and purpose of additions; reviewer checks report |
