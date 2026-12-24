----------------------------- MODULE Decisions -----------------------------
(* Completeness of the rule list in rules.md: one total function             *)
(* Outcome over States \X Events. No behaviour spec: TLC only evaluates the  *)
(* ASSUMEs below and prints the holes.                                       *)
EXTENDS Naturals, Sequences, FiniteSets, TLC

StateOrder == <<"Queued","Draft","Active","Paused","Completed","Returned","Disposed","Conflicting">>
States == {StateOrder[i] : i \in 1..8}

RuleIds == {
 "one-owner","neutral-record","formal-by-default","conflicting-evidence","visible-conflict",
 "no-invented-owner","reading-claims-nothing",
 "capture","queue-on-decision","immediate-work","no-expiry","unclaimed-before-change",
 "single-publication","provisional-candidate","no-forced-ref","other-checkouts","last-valid-owner",
 "fresh-task","adaptive-pickup","sdd-pickup","sdd-depth","refused-sdd-pickup","no-fallback-binding",
 "protected-records","standalone-workspace",
 "original-task","resume-match","retry-reuses","retry-rebuilds","competing-claim","unknown-outcome",
 "pause-keeps-the-claim",
 "request-content","outgoing-prerequisites","incoming-prerequisites","explicit-waiver","projected-graph",
 "open-feedback","milestone-membership","placement-on-return","origin-is-history",
 "explicit-return","one-successor","no-reopening","returned-is-inactive","independent-successor",
 "retained-outcome","unproven-completion","completion-proof","absence-is-no-delivery",
 "unchanged-history","reserved-identities","authorized-disposition","session-reclassification"}

Planning == "CAP-DLV-proposal-planning"
Handoff  == "CAP-DLV-proposal-handoff"
Backlog  == "CAP-DLV-backlog-and-milestones"
Adaptive == "CAP-DLV-adaptive-development"
Neighbours == {Planning, Handoff, Backlog, Adaptive}

Kinds == {"allow","refuse","impossible","outside","undecided","conflict"}
Cell(k,n,r,w) == [kind |-> k, next |-> n, rules |-> r, why |-> w]
Allow(n,r) == Cell("allow", n, r, "")
Refuse(r)  == Cell("refuse", {}, r, "")
Imp(w)     == Cell("impossible", {}, {}, w)
Out(d)     == Cell("outside", {}, {}, d)
Und(w)     == Cell("undecided", {}, {}, w)
Conf(r,w)  == Cell("conflict", {}, r, w)

(* Events. Suffix: _owner = a session of the owning task (the only live one); *)
(* _second = another session of that task while the first may still be live;  *)
(* _other = a session of a different task; no suffix = performer irrelevant.  *)
Events == {
 "read","recommend","prereqCheck","age","userDefers","edit","feedback","referenceRewrite",
 "adaptivePickup","adaptivePickup_usedTask","sddPickup","sddPickup_mismatch","fallbackBind",
 "workFromCandidate","publishStale","forceRef","changeOwner_noDurableDestination",
 "work_owner","work_second","work_other",
 "pause_owner","pause_second","pause_other",
 "resume_owner","resume_second","resume_other","resume_noMatch",
 "complete_owner","complete_second","complete_other","complete_unproven",
 "return_owner","return_second","return_other","return_noUserDecision",
 "dispose_user","dispose_other","dispose_noUserDecision",
 "sessionReclass_owner","sessionReclass_other","sessionReclass_reviewedOrAccepted",
 "formalOpOrCleanup",
 "retryPickup_own","retryPickup_other","retryChange_match","retryChange_noMatch","retryUnknown",
 "contradictionFound","repairFromEvidence","repairByGuess"}

NR == Imp("no record exists")
NT == Imp("no task has the request")
NC == Imp("nothing is in conflict, so there is nothing to repair")
ND == Imp("reclassification applies to a formal draft and this is none")
CE == Refuse({"conflicting-evidence"})
CC == Refuse({"competing-claim"})
UH == Refuse({"unchanged-history"})
RO == Refuse({"no-reopening"})
RU == Refuse({"no-reopening","unchanged-history"})
S2 == Und("same task passes every check; no rule covers a first session that is still live")
RetryGone == Und("the retry finds a published disposition made by someone else; no retry rule names this result")
DefW == Und("no rule says whether deferring taken work means pausing or returning it")
DraftPause == Und("pausing is defined for a workspace; a draft has none")
DraftReturn == Und("no rule says whether a formal draft is an attempt that can be returned")
HostRet == Und("explicit-return says what follows the user's decision, not that only the user may return")
PausedDone == Und("no rule says whether a workspace on hold can be completed without resuming")
DropWs == Und("the user may drop a request, but no rule says what happens to its workspace (deleted, or kept as returned)")
FB == Und("no rule covers new feedback on a live record; open-feedback covers only moving it")

Same(rs) == [i \in 1..8 |-> Allow({StateOrder[i]}, rs)]
All(c)   == [i \in 1..8 |-> c]

(* Columns: Queued, Draft, Active, Paused, Completed, Returned, Disposed, Conflicting *)
Row(e) == CASE
    e = "read" -> [Same({"reading-claims-nothing"}) EXCEPT ![7] = NR,
                    ![8] = Allow({"Conflicting"}, {"conflicting-evidence","visible-conflict"})]
 [] e = "recommend" -> <<Out(Backlog), Out(Backlog), Out(Backlog), Out(Backlog), Out(Backlog),
                    Refuse({"returned-is-inactive"}), NR, CE>>
 [] e = "prereqCheck" -> <<Refuse({"unproven-completion"}), Refuse({"unproven-completion"}),
                    Refuse({"unproven-completion"}), Refuse({"unproven-completion"}),
                    Allow({"Completed"}, {"completion-proof"}), Refuse({"returned-is-inactive"}),
                    Refuse({"absence-is-no-delivery"}),
                    Und("no rule says whether a conflicting record marked completed blocks its dependents")>>
 [] e = "age" -> [Same({"no-expiry"}) EXCEPT ![5] = Allow({"Completed"}, {"unchanged-history"}),
                    ![6] = Allow({"Returned"}, {"unchanged-history"}), ![7] = NR]
 [] e = "userDefers" -> <<Imp("the work is already deferred"), DefW, DefW, DefW,
                    Allow({"Completed"}, {"capture","no-reopening"}),
                    Imp("the remaining scope is already deferred in the successor"),
                    Allow({"Queued"}, {"capture"}),
                    Und("capture asks for a neutral proposal; no rule says how it relates to the unresolved record")>>
 [] e = "edit" -> <<Allow({"Queued"}, {"unclaimed-before-change"}), Out(Planning),
                    Und("no rule covers editing the request text after an Adaptive pickup"),
                    Und("no rule covers editing the request text after an Adaptive pickup"),
                    UH, UH, NR,
                    Und("take, continue and end are barred; a plain edit is not named")>>
 [] e = "feedback" -> <<FB, FB, FB, FB, Allow({"Completed"}, {"unchanged-history"}),
                    Allow({"Returned"}, {"unchanged-history"}), NR, FB>>
 [] e = "referenceRewrite" -> <<Allow({"Queued"}, {"protected-records"}), Allow({"Draft"}, {"protected-records"}),
                    Allow({"Active"}, {"protected-records"}), Allow({"Paused"}, {"protected-records"}),
                    UH, UH, NR,
                    Und("rewriting is allowed in a live record; no rule says whether a conflicting record is live")>>
 [] e = "adaptivePickup" -> <<Allow({"Active"}, {"adaptive-pickup","fresh-task"}),
                    Refuse({"competing-claim","session-reclassification"}), CC, CC, RO, RO, NR, CE>>
 [] e = "adaptivePickup_usedTask" -> <<Refuse({"fresh-task"}), CC, CC, CC, RO, RO, NR, CE>>
 [] e = "sddPickup" -> <<Allow({"Draft"}, {"sdd-pickup","sdd-depth","fresh-task"}),
                    Refuse({"refused-sdd-pickup","competing-claim"}),
                    Refuse({"refused-sdd-pickup","competing-claim"}),
                    Refuse({"refused-sdd-pickup","competing-claim"}), RO, RO, NR, CE>>
 [] e = "sddPickup_mismatch" -> [All(Refuse({"refused-sdd-pickup"})) EXCEPT ![7] = NR]
 [] e = "fallbackBind" -> [All(Refuse({"no-fallback-binding"})) EXCEPT ![7] = NR]
 [] e = "workFromCandidate" -> All(Refuse({"provisional-candidate"}))
 [] e = "publishStale" -> All(Refuse({"single-publication"}))
 [] e = "forceRef" -> All(Refuse({"no-forced-ref"}))
 [] e = "changeOwner_noDurableDestination" -> <<Refuse({"last-valid-owner"}), Refuse({"last-valid-owner"}),
                    Refuse({"last-valid-owner"}), Refuse({"last-valid-owner"}), UH, UH, NR, CE>>
 [] e = "work_owner" -> <<NT, Out(Planning), Out(Adaptive),
                    Und("no rule says whether the task may work while its workspace is still marked on hold"),
                    RO, RO, Und("follows from the open question whether a taken request can be dropped"), CE>>
 [] e = "work_second" -> <<NT, Out(Planning), S2, S2, RO, RO,
                    Und("follows from the open question whether a taken request can be dropped"), CE>>
 [] e = "work_other" -> <<Und("no rule bars working on a queued request without taking it"),
                    CC, CC, CC, RO, RO, Imp("without a record this is new work"), CE>>
 [] e = "pause_owner" -> <<NT, DraftPause, Allow({"Paused"}, {"pause-keeps-the-claim"}),
                    Allow({"Paused"}, {"pause-keeps-the-claim"}), RU, RU, NR,
                    Und("take, continue and end are barred; pausing is not named")>>
 [] e = "pause_second" -> <<NT, DraftPause, S2, Allow({"Paused"}, {"pause-keeps-the-claim"}), RU, RU, NR,
                    Und("take, continue and end are barred; pausing is not named")>>
 [] e = "pause_other" -> <<NT, CC, CC, CC, RU, RU, NR,
                    Und("take, continue and end are barred; pausing is not named")>>
 [] e = "resume_owner" -> <<NT, Out(Planning), Allow({"Active"}, {"resume-match","original-task"}),
                    Allow({"Active"}, {"resume-match","original-task"}), RO, RO, NR, CE>>
 [] e = "resume_second" -> <<NT, Out(Planning), S2,
                    Allow({"Active"}, {"resume-match","original-task"}), RO, RO, NR, CE>>
 [] e = "resume_other" -> <<NT, CC, Refuse({"competing-claim","original-task"}),
                    Refuse({"competing-claim","original-task"}), RO, RO, NR, CE>>
 [] e = "resume_noMatch" -> <<NT, Out(Planning), Refuse({"resume-match"}), Refuse({"resume-match"}), RO, RO, NR, CE>>
 [] e = "complete_owner" -> <<NT, Out(Handoff), Allow({"Completed"}, {"retained-outcome"}), PausedDone, UH, RU, NR, CE>>
 [] e = "complete_second" -> <<NT, Out(Handoff), S2, PausedDone, UH, RU, NR, CE>>
 [] e = "complete_other" -> <<NT, CC, CC, CC, UH, RU, NR, CE>>
 [] e = "complete_unproven" -> <<NT, Out(Handoff), Refuse({"unproven-completion"}),
                    Refuse({"unproven-completion"}), UH, RU, NR, CE>>
 [] e = "return_owner" -> <<NT, DraftReturn, Allow({"Returned"}, {"explicit-return","one-successor"}),
                    Allow({"Returned"}, {"explicit-return","one-successor"}), UH, UH, NR, CE>>
 [] e = "return_second" -> <<NT, DraftReturn, Allow({"Returned"}, {"explicit-return","one-successor"}),
                    Allow({"Returned"}, {"explicit-return","one-successor"}), UH, UH, NR, CE>>
 [] e = "return_other" -> <<NT, CC,
                    Conf({"explicit-return","competing-claim"}, "end the attempt, against report the owner and stop"),
                    Conf({"explicit-return","competing-claim"}, "end the attempt, against report the owner and stop"),
                    UH, UH, NR, CE>>
 [] e = "return_noUserDecision" -> <<NT, DraftReturn, HostRet, HostRet, UH, UH, NR, CE>>
 [] e = "dispose_user" -> <<Allow({"Disposed"}, {"authorized-disposition"}), Out(Planning), DropWs, DropWs,
                    UH, UH, NR, CE>>
 [] e = "dispose_other" -> <<Allow({"Disposed"}, {"authorized-disposition"}), CC, CC, CC, UH, UH, NR, CE>>
 [] e = "dispose_noUserDecision" -> [All(Refuse({"authorized-disposition"})) EXCEPT ![7] = NR]
 [] e = "sessionReclass_owner" -> <<Refuse({"session-reclassification"}),
                    Allow({"Disposed"}, {"session-reclassification"}), ND, ND, ND, ND, NR, CE>>
 [] e = "sessionReclass_other" -> <<Refuse({"session-reclassification"}),
                    Conf({"session-reclassification","competing-claim"},
                         "delete the draft, against report the owner and stop"), ND, ND, ND, ND, NR, CE>>
 [] e = "sessionReclass_reviewedOrAccepted" -> <<Imp("a neutral request is not in review"),
                    Refuse({"session-reclassification"}), ND, ND, ND, ND, NR, CE>>
 [] e = "formalOpOrCleanup" -> [All(Refuse({"protected-records"})) EXCEPT ![2] = Out(Planning), ![7] = NR]
 [] e = "retryPickup_own" -> <<Allow({"Active","Draft"}, {"retry-rebuilds"}), Allow({"Draft"}, {"retry-reuses"}),
                    Allow({"Active"}, {"retry-reuses"}), Allow({"Paused"}, {"retry-reuses"}),
                    Allow({"Completed"}, {"retry-reuses"}), Allow({"Returned"}, {"retry-reuses"}),
                    RetryGone, CE>>
 [] e = "retryPickup_other" -> <<Allow({"Active","Draft"}, {"retry-rebuilds"}), CC, CC, CC, RO, RO, RetryGone, CE>>
 [] e = "retryChange_match" -> [Same({"retry-reuses"}) EXCEPT ![8] = CE]
 [] e = "retryChange_noMatch" -> <<Allow({"Queued","Disposed"}, {"retry-rebuilds"}),
                    Und("retry-rebuilds names the source or a workspace as owner; a bound draft is neither"),
                    Allow({"Active","Paused","Completed","Returned"}, {"retry-rebuilds"}),
                    Allow({"Active","Paused","Returned"}, {"retry-rebuilds"}),
                    UH, UH, RetryGone, CE>>
 [] e = "retryUnknown" -> [All(Imp("the published record establishes a source or a claim")) EXCEPT
                    ![7] = Refuse({"unknown-outcome"}), ![8] = Refuse({"unknown-outcome","conflicting-evidence"})]
 [] e = "contradictionFound" -> [All(Allow({"Conflicting"}, {"conflicting-evidence"})) EXCEPT
                    ![5] = Allow({"Conflicting"}, {"conflicting-evidence","visible-conflict"}), ![7] = NR]
 [] e = "repairFromEvidence" -> [All(NC) EXCEPT ![7] = NR,
                    ![8] = Und("no rule says who decides a repair, or which state follows when the evidence allows several")]
 [] e = "repairByGuess" -> [All(NC) EXCEPT ![7] = NR, ![8] = Refuse({"no-invented-owner"})]

Idx(s) == CHOOSE i \in 1..8 : StateOrder[i] = s
Table == [e \in Events |-> Row(e)]
Outcome(s,e) == Table[e][Idx(s)]
Cells == States \X Events
O(c) == Outcome(c[1], c[2])

----------------------------------------------------------------------------
(* Rules that Ownership.tla uses as a guard, an effect or a property.        *)
UsedInOwnership == {
 "one-owner","single-publication","provisional-candidate","no-forced-ref","other-checkouts",
 "fresh-task","adaptive-pickup","sdd-pickup","original-task","resume-match","retry-reuses","retry-rebuilds",
 "competing-claim","pause-keeps-the-claim","explicit-return","one-successor","no-reopening",
 "retained-outcome","unchanged-history","authorized-disposition","session-reclassification"}

Static == {"neutral-record","formal-by-default","standalone-workspace","outgoing-prerequisites",
 "incoming-prerequisites","projected-graph","open-feedback","milestone-membership","placement-on-return",
 "origin-is-history","independent-successor","reserved-identities"}
Judgment == {"queue-on-decision","immediate-work","request-content","explicit-waiver"}

Cited == UNION {O(c).rules : c \in Cells}
Modelled == Cited \cup UsedInOwnership
OfKind(k) == {c \in Cells : O(c).kind = k}

----------------------------------------------------------------------------
ASSUME RuleCount == Cardinality(RuleIds) = 54
ASSUME Total == \A e \in Events : /\ DOMAIN Table[e] = 1..8
                                  /\ \A s \in States : Outcome(s,e).kind \in Kinds
ASSUME DecidedCellsCite == \A c \in Cells : O(c).kind \in {"allow","refuse"} =>
                              O(c).rules # {} /\ O(c).rules \subseteq RuleIds
ASSUME ConflictNamesTwo == \A c \in Cells : O(c).kind = "conflict" =>
                              Cardinality(O(c).rules) >= 2 /\ O(c).rules \subseteq RuleIds
ASSUME AllowHasNext == \A c \in Cells : IF O(c).kind = "allow"
                              THEN O(c).next # {} /\ O(c).next \subseteq States ELSE O(c).next = {}
ASSUME ReasonsGiven == \A c \in Cells : /\ O(c).kind \in {"impossible","undecided","conflict"} => O(c).why # ""
                                        /\ O(c).kind = "outside" => O(c).why \in Neighbours
(* no-reopening, unchanged-history: an ended attempt may only be found in conflict. *)
ASSUME EndedStaysEnded == \A s \in {"Completed","Returned"}, e \in Events :
                              Outcome(s,e).next \subseteq {s, "Conflicting"}
(* Every rule has exactly one class. *)
ASSUME Classified == /\ Static \cap Judgment = {} /\ Modelled \cap (Static \cup Judgment) = {}
                     /\ Modelled \cup Static \cup Judgment = RuleIds

ASSUME PrintT(<<"events", Cardinality(Events), "cells", Cardinality(Cells)>>)
ASSUME \A k \in Kinds : PrintT(<<"count", k, Cardinality(OfKind(k))>>)
ASSUME \A c \in OfKind("conflict")  : PrintT(<<"CONFLICT", c[1], c[2], O(c).rules, O(c).why>>)
ASSUME \A c \in OfKind("undecided") : PrintT(<<"UNDECIDED", c[1], c[2], O(c).why>>)
ASSUME PrintT(<<"modelled", Cardinality(Modelled), "static", Cardinality(Static), "judgment", Cardinality(Judgment)>>)
ASSUME PrintT(<<"used only in Ownership", UsedInOwnership \ Cited>>)
ASSUME PrintT(<<"used by no cell and no part of Ownership", RuleIds \ Modelled>>)
=============================================================================
