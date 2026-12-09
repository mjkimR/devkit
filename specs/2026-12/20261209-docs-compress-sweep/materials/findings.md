## dist/agt/adaptive/dev bundles (P1 1, P2 5; ~45-50 lines)
C1 P1 ask adaptive playbooks/agent-asset-conversion/SKILL.md:93 step 8.3 return-field list matches only swarm-worker -> "Compare the return with the mapped archetype's Return section and with the evidence the converted asset requires." (also role-overlay.md:22 same drift, correctness)
C2 P2 ask adaptive skills/adaptive-dev/SKILL.md:10-11 duplicate documents routing -> delete; fold "maintaining formal domain, design or operations documents" into step 8
C3 P2 ask adaptive AGENTS.md:18-20 constitution repeats documents routing -> delete (check CAP-DLV-adaptive-development)
C4 P2 ask adaptive references/current-context.md:18-20 -> "Fill Documents as the template states; use `documents.md` for maintenance."
C5 P2 ask adaptive agent-asset-conversion/references/project-bundle.md:11-57 duplicates devkit in-repo-bundle.md:11-55 (drifted) -> point to in-repo-bundle, keep deltas (~40 lines)
C6 P2 auto authoring rules/skill_document_size/guide.md:17-18 delete "The default is 12 KiB. "
## catalog bundles (P2 8; ~28 lines)
K1 auto app_uiux design-guidance.md:41-42 -> "- Make states explain what happened, what remains and what action is available."
K2 ask design-guidance.md:87-99 provenance list -> move to bundle README.md; keep 2 sentences (pinned "copies none of its text" kept)
K3 ask design-guidance.md:81-85 dup SKILL step 8 -> "Verify as SKILL.md step 8 directs. Record tools and states; a screenshot review does not establish interaction or real-user usability." (test pins both files; test change)
K4 ask orchestration.md:63-66 dup SKILL step 1 Impeccable question -> delete 2 sentences (pinned; test change)
K5 ask orchestration.md:138-140 Accept step 5 dup SKILL step 9 -> delete (pinned; test change)
K6 auto deep_research synthesis.md:11 dup SKILL step 8 sentence -> delete
K7 auto maintenance test-management references/execution.md:48-49 + :82-87 §5 dup assessment.md -> delete
K8 ask review-refactor references/applying.md:60-62 -> "- Exception: a compatibility-path removal that criteria.md §2 classifies as behavior-preserving stays in the batch's work item; its change record still names the inputs no longer accepted."
## spec bundle non-skill (P1 2, P2 4; ~8 lines)
P1a P1 ask workflows/sdd-proposal.md:55,:73-74 frontmatter comments cite nonexistent "01 §..." -> delete parentheticals (also .py docstrings out of scope: policy/repositories/branches.py:1, proposals/usecases/backlog.py:1, governance/usecases/hygiene.py:1)
P1b P1 ask workflows/sdd-session-feature.md:108 garbled dup of source-feedback rules -> "- At `report-session`, follow \"At completion\" in the `spec` skill's `references/source-feedback.md` for the FB IDs in the agreed scope. Capture-only observations stay open; no new session artifact is created."
P3 auto sdd-proposal.md:94 + sdd-spec-feature.md:146 delete "This document keeps only the rules the schema cannot express."
P4 auto sdd-spec-bugfix.md:168 -> "All other rules of the `sdd-spec-feature` body apply; its stages map: ..." (keep pinned substring)
P5 ask AGENTS.md.jinja:81-82 template list dup docs constitution -> "- Templates: the docs context lists the document templates; proposal: `.devkit/managed/spec/templates/proposal.md`."
P6 ask subagents/development-worker.md.jinja:87-88 delete reviewer/inspect duties sentence (keep pinned next sentence)
Note: proposal_boundaries/guide.md:17,25,71-72 uses repo paths as examples (self-containment, report)
## spec bundle skills (P2 7; ~15 lines)
S1 auto spec/SKILL.md.jinja:23 merge deep-research/discovery sentences -> "An explicit `/deep-research` or `/discovery` invocation is not intake either: follow its own skill without playbook discovery, classification or a Unit; work it later informs starts as ordinary intake."
S2 auto spec-delegate/references/worker.md:38-41 drop "; no Hub invocation is promised" + dup replace-not-union; keep "Inspect remains optional locally and in cloud"
S3 ask spec-orchestrate/references/git-operator-dispatch.md:42-43 remove model mapping sentences (volatile)
S4 ask git-operator-dispatch.md:15-17 + spec-delegate/references/payload.md:25 field list dup of git-operator Input -> pointer (keep pinned "every job","same operator","preparation list ... per item")
S5 auto spec-entrypoints/references/backfill.md:15-17 -> "Core eligibility also permits canonical DESIGN targets (step 2's DESIGN rules); report the skip evidence of ineligible DOMAIN/OPS and artifact paths rather than manufacturing anchors."
S6 auto spec-specify/references/screens.md:5 -> "- **Screens**: add a `Screens` section to `spec.md` with one draft per screen, ..."
S7 ask formal-docs assessment paragraph duplicated in 5 files (planning.md:21-25, spec-plan/SKILL.md:26-30, completion.md.jinja:7-10, spec-sync:18-20, spec-review:46-48); test pins all 5 -> likely deliberate; canonical completion.md
Note: spec/references/roadmap-catalog.md:9 cites ARCH-01-introduction-and-goals in shipped bundle (self-containment, report)
## SPLIT capability docs (P1 1, P2 4) — all ask
SP1 P2 docs-bundle asset contract: CAP-DOCS-document-model.md:581-622 + CAP-HARN-agent-guidance.md:180-210,:407-414,:416-442 -> new documents capability docs-bundle (~108 lines; 13 anchor citations to rewrite incl contract markers in test_generic_subagents.py:181,193, test_orchestration_skill.py:26-28, ADR traces). Q: authoring paragraphs 211-231?
SP2 P2 CAP-DIST-sync-and-transactions.md config sections (125-330,556-576,579-602,631-655,658-675) -> new distribution capability project-configuration (~290 lines; 0 anchor rewrites; 6 ID citations retarget)
SP3 P2 CAP-HARN-agent-guidance.md:324-395 feedback capture policy -> new delivery capability feedback-capture or fold into CAP-DLV-project-policy (~72; 10 section citations)
SP4 P2 CAP-HARN-agent-guidance.md:453-508 backlog/milestones -> new delivery capability backlog-and-milestones or CAP-DLV-proposal-planning (~56; traceability UC links)
SP5 P1 CAP-HARN-agent-guidance.md:309-322,528-543,545-554,556-571 duplicates (drifted) -> pointers to CAP-DLV-delivery-workflows §4.8, CAP-DLV-adaptive-development, CAP-DLV-deep-research (~50 removed; ADR traces)
Kept: CAP-DOCS-contract-evidence, CAP-DLV-delivery-workflows, CAP-GOV-spec-rules, CAP-DOCS-document-model (ex SP1)
Report: structural misplacements in CAP-GOV-spec-rules (rules 7-9 of decision-supersession at 546-554), delivery-workflows link-only stubs 502-513, 594-597
## delivery caps A-M (P2 18; ~110 lines) — finder report detail in transcript; summary:
DA1 auto adaptive-assignments small filler (:247,:98,:115,:147,:193,:286,:287,:314,:267-268,:308,:53)
DA2 ask adaptive-assignments:273 delete errors.py model hint
DA3 auto adaptive-development:39-46,:226-232 rule-ID lists -> ranges (texts in finder report)
DA4 auto adaptive-development:362-365 -> "Planned direction follows `CAP-DLV-adaptive-development#planned-direction-documents`."
DA5 ask adaptive-development:322-348 evidence-scoring test support section -> move into helper docstring (~27)
DA6 auto delivery-roles :35, :280-288 ADR cites, :113-123 rewrite (text in report)
DA7 ask delivery-roles:323-331 stage-role mapping -> pointer to CAP-DLV-delivery-workflows
DA8 ask delivery-roles:87-89,:110 drop model names, keep levels
DA9 auto delivery-workflows:507-513 §4.6.1/§4.6.2, :594-597 Worker result inspection, :440-441 dup
DA10 ask delivery-workflows:580 feedback-consolidation dup -> replacement text
DA11 ask delivery-workflows:471-475 envelope synopsis -> pointer
DA12 ask cli-and-output:275-281 Integration verification boundary dup (also CAP-WT-task-worktrees:212-218)
DA13 auto cli-and-output:63 exit row parenthesis -> "(`ARGUMENT_INVALID`, table below; also `--anchor` without `--unit`)"
DA14 ask human-interaction:105 JSON error list -> pointer
DA15 ask drift-reconciliation:79-81 -> MUST follow CAP-DLV-maintenance-history (text in report)
DA16 ask maintenance-history:23,:42 "four maintenance playbooks" (test-management not composed?) -> name the four
DA17 auto idea-discovery:87 delete planning leftover sentence
DA18 ask cross-doc role return prose adaptive-development:262-266 vs deep-research:156-159 (cite across independent bundles?)
## delivery caps P-W (P1 1, P2 15; ~110 lines)
DP1 P1 auto lost link labels: workflow-definitions.md:106 -> "role vocabulary (`CAP-DLV-workflow-orchestration` §4)"; :133 -> "is the `handoff` gate policy (`CAP-DLV-workflow-orchestration`)"; workflow-envelopes.md:54 -> "one workflow segment (`CAP-DLV-workflow-orchestration`)" (cause 5e23cec5d; check whole repo for same)
DP2 ask proposal-planning:428-483 pointer-only sections -> one "### 4.5 Lifecycle interfaces"; fix :222 (~40)
DP3 auto proposal-handoff:401-403,429-431,437-439,433-435 dup acceptance §4.5/project-policy -> citations
DP4 ask proposal-acceptance internal dups 176-177,155-156,158-159,186-187 + 217-224 vs project-policy rules
DP5 ask exit boilerplate in acceptance:97-98, authoring:111-112, handoff:370-371 -> cite ARCH-08-1-agent-output
DP6 ask "Optional maintenance history" para in performance-pass:178, review-refactor:127, weekly-report:105 (+drift-reconciliation DA15) -> cite CAP-DLV-maintenance-history
DP7 ask registration failure text handoff:171-173, spec-bundles:104-106 -> cite CAP-COLL-work-scope-registry §4.6
DP8 ask handoff:162-168,:78,:86-88 rollback + skeleton list -> cite planning#roll-back-a-failed-write, spec-bundles §4.3
DP9 ask proposal-planning:224 rule 15 shorten (text in report)
DP10 auto proposal-planning:153,:169 delete "(01 §5.1)"
DP11 performance-pass dups: rule7 clause (ask), change rule 7 vs quiet-machine (ask), §6 172-173 (auto)
DP12 ask YAML binding restated workflow-definitions:19, workflow-envelopes:26 -> cite CAP-DOCS-document-model#frontmatter-grammar
DP13 ask gate semantics workflow-definitions:175 (auto-able), :91 vs orchestration:98
DP14 auto filler sentences: handoff:173, :282-283; envelopes:82-83; planning:163; project-policy:234; spec-bundles:312, :106-107; sdd-baseline-adoption:85, :89-90
DP15 auto uiux-improvement:233, :251, :252
DP16 auto workflow-orchestration:132 recap sentence
Note: release-handbook:73-75 vs 161-164 contradiction (drift, report)
## remaining caps (P1 3, P2 18; ~160 lines)
RC1 P1 ask CAP-HARN-agent-guidance.md:258-273 drifted skill reference list (22 of 39) -> "Each skill keeps its references under `<skill>/references/`; each reference names the moment to read it (principle 5)."
RC2 P1 ask CAP-HARN-agent-guidance.md:189-201 docs:core instruction table drifted (8 of 11) -> pointer (overlaps SP1)
RC3 P1 ask CAP-WT-task-worktrees.md:165-203 module layout drifted -> keep MUST para + :203; pointer to source
RC4 ask CAP-ADV-agent-advisory-protocol.md:291-302 Authoring Checklist recap -> delete
RC5 auto CAP-ADV:289 delete "This changes neither..."
RC6 auto CAP-COLL-work-scope-registry L201-203, L271, L278-279, L407-408 (texts in report)
RC7 ask CAP-COLL:64 CleanupTarget formats -> move out
RC8 ask CAP-HARN:293-294,302-303 vs CAP-COLL:276-277,332-334,384-386 dedupe
RC9 ask CAP-CMP-bounded-execution:34 zombie mechanics -> move out
RC10 ask CAP-CMP:62,:110 fixture list + measurements
RC11 auto CAP-GATE-commit-gates L23, L37, L98, L220
RC12 auto CAP-HARN-agent-guidance L376-377, L455, L382, L352-354, L449, L459, L468
RC13 ask CAP-HARN:459 milestone procedure dup of spec milestone-completion.md -> keep contract, cite reference (overlaps SP4)
RC14 ask CAP-HARN-command-mount:44-56,100-124,142-147 restates ARCH-08-1-agent-output -> pointer
RC15 auto CAP-INT-mcp-services L125-127, L159, L170-171
RC16 auto CAP-SRCH-document-search:65 -> "Workspace commands, tests and sandboxed runs therefore need no network."
RC17 ask CAP-SRCH:69-78 module list + :37,:47,:61 benchmark figures
RC18 auto CAP-TRACE-code-entrypoints L101-104, L222-223
RC19 auto CAP-VIEW L70, L208, L240-241
RC20 ask CAP-WT:212-218 Integration verification boundary (dup with DA12) -> cite CAP-INT-mcp-services#confirmed-landing
RC21 auto CAP-WT:81-82 -> "The library `finish` takes no landing parameter."
## dist/docs/gov caps (P1 2, P2 22; ~110 lines)
DG1 P1 auto CAP-DIST-workspace-ownership.md:89-90 -> "the host guidance block (`ARCH-08-2-resource-taxonomy`) between `<!-- DEVKIT:START -->` and `<!-- DEVKIT:END -->`." (lost link label, 5e23cec5d)
DG2 P1 ask CAP-GOV-spec-rules.md:546-554 move decision-supersession rules 7-9 after rule 6 (:510)
DG3 ask templates-cite-rendered-md fact x6 -> canonical CAP-DIST-workspace-ownership §3 (156-159)
DG4 ask presentation precedence x4 -> canonical sync-and-transactions "Presentation language"
DG5 ask source-snapshot boundary x4 -> canonical CAP-DIST-in-repo-bundles §7 (move unique MUSTs)
DG6 ask auto-selected list x3 -> cite CAP-DIST-content-packages
DG7 ask sync-and-transactions:187-191 level table dup -> cite agent-projections §3
DG8 ask CAP-DOCS-document-model:232-240 restates decision-supersession -> cite CAP-GOV-spec-rules
DG9 ask CAP-DOCS-namespaces:158-163 delete; extend §3.4 dir list
DG10 auto CAP-GOV-rule-authoring:125-130 inputs -> cite evaluation-lifecycle (text in report)
DG11 ask CAP-GOV-rules-engine:30-52 file tree -> pointer (overlaps drift G4)
DG12 ask hard-coded counts spec-rules:22,:631; document-model:583-584,:343 -> drop numbers
DG13 auto leftover "existing ... unchanged" sentences (list in report: manifest-spec:274; context-and-playbooks:260-261,:241,:117; content-packages:250; workspace-ownership:278; sync:575,:643; document-model:158,:171-172,:315-316,:320-321,:341-344; rules-engine:97-98,:112; evaluation-lifecycle:172-173,:229; spec-rules:631,:668-669)
DG14 auto CAP-DOCS-document-lookup:304-307 delete
DG15 auto CAP-DOCS-document-search:148-150 delete
DG16 auto document-lookup:25-28 shorten
DG17 auto contract-evidence:28-34 shorten
DG18 auto document-model:92 shorten
DG19 auto document-model:311-313 shorten
DG20 auto agent-projections:112-113, :244-245, :255-257
DG21 auto sync-and-transactions:297-305, :222-223, :317-319
DG22 auto in-repo-bundles:19-23 merge
DG23 auto spec-rules §3.3 :119,:128,:141; :624
DG24 auto documentation-ownership:121-122 delete
## docs bundle + AGENTS.md (P1 4, P2 14; ~95 lines)
DB1 P1 ask seed/docs/architecture/ARCH-08-cross-cutting.md:14-33 authoring principles contradict contract-authoring -> delete section
DB2 P1 ask seed/docs/decisions/README.md:18-39 schema dup of templates/decision.md (drifted) -> pointer; keep pinned 41-49; shrink :5
DB3 P1 ask instructions/capability-writing.md:53-55 slug algorithm incomplete (+templates/capability.md:21) -> example + resolve check (A) or add missing steps (B)
DB4 P1 auto rules/document_summary/guide.md:12-14 add UX/DESIGN/DOMAIN/OPS; delete :72-74
DB5 auto rules/spec_format/guide.md:124 replacement (text in report)
DB6 ask instructions/architecture-writing.md:17-31 -> 3 bullets (text in report)
DB7 ask instructions/document-writing.md:64-70 Related Instructions -> delete
DB8 auto instructions/living-spec-writing.md:122-123, :140
DB9 auto capability-writing.md:49 delete
DB10 ask templates/milestone.md:14, :30-32 delete placement prose
DB11 auto templates/decision.md:36 -> "- <rationale clause naming the drivers the chosen option satisfies>."
DB12 auto seed/docs/README.md:12-14 2-cell rows
DB13 auto seed/docs/materials/README.md:3,:9,:15
DB14 auto seed capabilities/usecases/ux README filler
DB15 ask seed ARCH-06-runtime-view.md:14-17 delete overview
DB16 ask guidance/docs-pointer.md remove fragment (pinned test_distribution.py:103; CAP-DOCS-document-model:584)
DB17 ask root AGENTS.md:53-59 Packages list -> one line
DB18 ask root AGENTS.md:41-51 Agent-First "in short" bullets -> drop
## SPLIT bundle assets (P2 7, all ask, all pinned by path)
BS1 spec-orchestrate/SKILL.md.jinja:28-45 Waves -> references/waves.md (+worker-records.md:31-44?)
BS2 spec-tasks/SKILL.md:31-52 Opt-in waves -> references/waves.md
BS3 spec-sync/SKILL.md:86-110 Formal document maintenance -> references/formal-documents.md
BS4 spec/references/review-loop.md:89-113 §6 lens fan-out -> references/lens-fan-out.md (6 citations)
BS5 app-uiux-improve/references/orchestration.md:56-168 Impeccable -> references/impeccable-session.md (~1220 words)
BS6 workflows/sdd-proposal.md:112 rejection procedure -> spec/references/proposal-rejection.md
BS7 docs instructions/ux-writing.md:25-53 surfaces -> new instruction (signals conflict; least confident)
## Verdicts DA/DP (13 passed, 19 adjusted, 2 refuted)
refuted: DA18 (independent bundles; keep both)
passed: DA2, DA3 (exact ranges; :226-232 is 33-41 and 43), DA4, DA6 (keep chain, MAY dispatch), DA8, DA9, DA10 (keep CAP-HARN + ADR cites), DA12(=RC20), DA13, DA14, DA16 (name four; test-management not composed), DA17, DP1, DP4, DP7 (keep spec-bundles:103), DP9 (keep label + no-shared-report clause), DP10, DP11 (#entry label pinned), DP13, DP16
adjusted:
- DA1: delete :247 clause, :308, :267-268; keep :53; parentheticals -> restore as section links (#verification/#records/#commands), not filler
- DA5: move schema+verdicts+limits into helper docstring; materials cite goes stale (ok, historical)
- DA7: point only stage part; keep triage/decomposer sentence
- DA11: keep "A session writes none."
- DA15/DP6: keep "MUST NOT ... prompt for it" (stronger than rule 13) or widen rule 13
- DP2: keep §4.11 active-work provider paragraph; fix :222
- DP3: :433-435 cite project-policy#decision-boundaries-and-task-intent, keep plain-handoff fact
- DP5: only strip "Warnings exit 0 (1 under --strict...)"; keep uv run devkit spelling sentence
- DP8: keep :162-168 unique facts (or move into planning rule 5); keep spec.md handoff fields
- DP12: keep format-specific clauses
- DP14: keep spec-bundles:106-107, handoff:282 landing/INTEGRATION_REQUEST_STALE, sdd-baseline:90 normal SDD route
- DP15: only :233 clause; keep :251-252
Extra lost labels (5e23cec5d) to fix: CAP-DIST-sync-and-transactions:285, CAP-DIST-context-and-playbooks:168, CAP-GOV-evaluation-lifecycle:45, ARCH-08-2-resource-taxonomy:139 (+:56,:209 stray "the"), CAP-DLV-workflow-orchestration:132, CAP-DIST-manifest-spec:159 (+:35), docs/development/reference/gate.md:162, CAP-DIST-in-repo-bundles:102
Open: ADR-opt-in-maintenance-history §5 mentions a "separate reference" no bundle ships
## Verdicts RC/DG/SP (20 passed, 30 adjusted, 0 refuted)
RC1 pass (23 of 39). RC2 pass: keep 189-190 + 203-209 MUSTs; pointer stays in §4.3; apply before SP1.
RC3 adj: keep as stable prose: no cross-area import MUST, start runs `devkit sync --locked`, merge-tree Git 2.38+ (WORKTREE_GIT_UNSUPPORTED), conflict code, ConflictSettler ours/theirs, never reads generated registry, prospective-commit determinism, gh env hardening + 60s bound, error-codes link :172; drop file inventory only.
RC4 pass. RC5 pass. RC6 pass w/ guards (keep no relocation/fallback + ADR cite; keep CLI advisory boundary fact; don't touch §4.8 Codes table).
RC7 adj: keep stale-detection meaning in rule 7; move only class/field spellings; cite CAP-DLV-proposal-handoff:274.
RC8 pass (keep COLL "neither horizon grants or refuses a write"). RC9 pass w/ guard (keep early end on zombies, full 5s where no check, leader reaped last). RC10 pass w/ guard (keep test path + "each new tool or output shape adds a fixture").
RC11 adj: 23, 37 ok; 98, 220 only with clause-by-clause check.
RC12 pass w/ guards (449 keep "accepts no approval token, persists no lifecycle request"; 468 keep "no extra archive-only gate"; 376-377 keep duplicates sentence); apply before SP3/SP4.
RC13 adj: trim procedure only; keep contracts (themes bind nothing, multi-unit theme preference, activation out-of-order); inside SP4 if adopted.
RC14 adj: DO NOT replace 44-56 (rules 1-4 anchored by contract markers; rule 2 prefixes); 100-124, 142-147 may point to ARCH-08-1-agent-output; keep -w, wave check example, resolve/scope sweep errors.
RC15 pass w/ guards. RC16 pass. RC17 adj: keep :71, :78 link; fix dangling "corpus below" (:33, 0.35 cutoff) and :47 if benchmark goes; keep "Dense ranking does not replace BM25".
RC18 pass (keep retired liveness 101-102). RC19 pass w/ guard (208 reword not delete; keep 240-241 no-scan clause).
RC20 pass; with DA12 both -> same one-line pointer to CAP-INT-mcp-services#confirmed-landing + CAP-DLV-delivery-workflows §4.8.
RC21 adj -> ask: keep "`FinishResult` has no `push` field" (ADR trace); collapse only param list.
DG1 pass. DG2 pass (insert after rule 6 before line 512). DG3 pass ask (6 copies; keep short clause+cite in context-and-playbooks).
DG4 pass ask (settle SP2 first). DG5 pass ask (retarget ADR-bundle-source-snapshots:49,:51 traces editorially). DG6 pass (also drift: sync:122 omits devkit).
DG7 adj: cut from "On Claude Code and Codex" mid-187; keep 187 first sentence. DG8 adj: keep "RULE-document-reference also resolves the ID an in-part line cites".
DG9 pass. DG10 adj: keep ADR-rules-run-scoping, ** grammar, None=every run, target-only rules leave inputs unset.
DG11 adj: optional; G4 just fixed the tree; keep :54.
DG12 pass ask (counts accurate; volatility). DG13 adj: delete only manifest-spec:274, content-packages:250, document-model:158, rules-engine:112; reword (keep facts) for the rest.
DG14 pass. DG15 pass w/ guard. DG16 pass w/ guard. DG17 adj: keep all 7 ADR cites + source-failure outcomes. DG18 pass (keep alias-on-merge MAY + ADR). DG19 pass (keep ADR-supersession exclusion + entrypoints MUST :314).
DG20 adj: 112-113 per DG3; 244-245 keep facts (canonical for DG7); 255-257 keep ADR cite.
DG21 pass w/ guard (keep ADR + links); apply before SP2. DG22 pass. DG23 pass (keep plain-text IDs not checked; :624 unverified). DG24 pass.
SP1 adj: 10 live anchor cites (incl 5 test markers, 3 ADR traces) + ~10 ADR section traces if §4.3 moves (editorial allowed per CAP-DOCS-document-model:247-249); authoring paras 211-231 stay in HARN; edit document-model summary.
SP2 adj: ~12-15 plain-ID cites; keep [presets]/selection keys (125-162) with §2; extract subagent policy, template, checkout-local config, presentation, shared approach. Conflict: draft PROP-host-only-delivery-model plans edits to sync 575-600.
SP3 adj: fold into CAP-DLV-project-policy preferred (avoid third copy); ~6 cites; no ADR traces.
SP4 adj: new doc preferred (proposal-planning already 400+); cites document-model:169,:182 (retarget), proposal-planning:425, UC-route-development-intent:60,:145 + UC frontmatter, ADR-archive-moves-by-author:18.
SP5 adj: move HARN-unique facts into delivery-workflows §4.8 first (312-320 list; 569-571 MUSTs), then pointers; deep-research pointer (cloud-handoff missing); ADR traces editorial.
Ordering: RC2 before SP1; RC12 before SP3/SP4; DG4, DG21 before SP2; DG12 with DG13 and inside SP1.
## Verdicts C/K/P/S/DB/BS (24 passed, 20 adjusted, 9 refuted)
refuted (drop): P4 (override clause), DB10 (facts only here for docs-only consumers), BS7 (keep together), DB5, DB6, DB14 (text unavailable; low value)
DB8 adj: only :122-123 dup; keep :140 caveat "No check enforces the rules below".
DB13 adj: trim filler on :3, :15; keep :9 fact (dates from Git, no frontmatter enforced).
passed: C1 (role-overlay.md:22 same drift: fix generically), C2, C3, C4, C6, K2 (keep :99 license warning; no agent file may point to README), K3, K4, K5 (test edits), K8, P1a (+ "01 §" also in planning.py:4, scaffold.py:164,666, base/branches.py:2), P1b, P3, P5, P6, S4 (keep pins; payload.md must not contain `.devkit/managed/spec/subagents/<role>.md`), S5, S6, DB1, DB2, DB3 (A/B decision), DB7 (list drifted: omits ux-writing), DB9, DB11, DB12 (merge 3rd cell into 2nd, not drop), DB15, DB17 (point to root README), DB18, BS1, BS3, BS5
adjusted: C5 (in-repo-bundle is the less precise copy; deltas larger; cross-bundle opt-out), K1 (add "success" to :73), K6 (re-lead step 8), K7 (lines 48-49 auto; §5 ask, fold "Compare the same revision..." into assessment.md), S1 -> ask, S2 (keep "no Hub invocation is promised"), S3 (drop model names only; keep :43-45), S7 (only planning.md vs spec-plan/SKILL.md dup), DB4 (fold "including retired nodes" + spec-format double-quote xref into §1 instead of deleting), DB16 (narrows trigger; test_distribution.py:103 + CAP-DOCS-document-model:584 + bundle.toml:137-139,221), BS2 (recommend keep), BS4 (7 cites + review-loop.md:3 + tests :20,:146), BS6 (line 113; also hygiene.py:77 advisory text, feedback-hygiene:89, spec-next:37, sdd-proposal:101, tests 303-335)
