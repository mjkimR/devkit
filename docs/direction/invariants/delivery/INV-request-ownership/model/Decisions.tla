----------------------------- MODULE Decisions -----------------------------
(* Completeness of INV-request-ownership: one total function Outcome over    *)
(* States \X Events. TLC evaluates the ASSUMEs and prints the holes.        *)
(* The Subject table has 8 states. The model splits                         *)
(* Conflicting by approved-repair and disputed-end into ConflictingLive,      *)
(* ConflictingEnded (the evidence shows that the attempt ended) and           *)
(* ConflictingDisputed (the evidence leaves open whether it ended).           *)
EXTENDS Naturals, Sequences, FiniteSets, TLC

StateOrder == <<"Queued","Draft","Active","Paused","Completed","Returned","Disposed","ConflictingLive","ConflictingEnded","ConflictingDisputed">>
N == 10
States == {StateOrder[i] : i \in 1..N}

RuleIds == {
 "one-owner","neutral-record","formal-by-default","conflicting-evidence","visible-conflict",
 "no-invented-owner","reading-claims-nothing","approved-repair","disputed-end",
 "capture","queue-on-decision","immediate-work","no-expiry","unclaimed-before-change","take-before-work",
 "source-comparison","single-publication","provisional-candidate","no-forced-ref","other-checkouts","last-valid-owner","landing-check",
 "fresh-task","adaptive-pickup","sdd-pickup","sdd-depth","refused-sdd-pickup","no-fallback-binding",
 "protected-records","standalone-workspace","draft-state","leftover-branch",
 "original-task","resume-match","retry-reuses","retry-rebuilds","competing-claim","unknown-outcome",
 "pause-keeps-the-claim","reported-refusal","ordered-change","resume-before-work","sessions-of-one-task",
 "request-content","outgoing-prerequisites","incoming-prerequisites","explicit-waiver","projected-graph",
 "open-feedback","milestone-membership","placement-on-return","origin-is-history","fixed-original",
 "explicit-return","one-successor","no-reopening","returned-is-inactive","independent-successor",
 "retained-outcome","unproven-completion","completion-proof","absence-is-no-delivery",
 "unchanged-history","reserved-identities","authorized-disposition","session-reclassification",
 "drop-of-taken-work","ways-out"}

Planning == "CAP-DLV-proposal-planning"
Handoff  == "CAP-DLV-proposal-handoff"
Backlog  == "CAP-DLV-backlog-and-milestones"
Adaptive == "CAP-DLV-adaptive-development"
Neighbours == {Planning, Handoff, Backlog, Adaptive}

(* "merged": the cell asks the same question as the named event in this      *)
(* state. It is resolved there and not counted as a question of its own.     *)
Kinds == {"allow","refuse","impossible","outside","undecided","conflict","merged"}
Cell(k,n,r,w) == [kind |-> k, next |-> n, rules |-> r, why |-> w]
Allow(n,r) == Cell("allow", n, r, "")
Refuse(r)  == Cell("refuse", {}, r, "")
Imp(w)     == Cell("impossible", {}, {}, w)
Out(d)     == Cell("outside", {}, {}, d)
Und(w)     == Cell("undecided", {}, {}, w)
Conf(r,w)  == Cell("conflict", {}, r, w)
M(e)       == Cell("merged", {}, {}, e)

(* Performers: _ownerTask = any session of the owning task; _second = one    *)
(* more session while the first is live; _other = a session of another task   *)
(* without the user's order; _otherOrdered = there, on the user's order.     *)
Events == {
 "read","recommend","prereqCheck","age","userDefers","edit","scopeChange_ownerTask","scopeChange_other",
 "feedback","feedback_staleTip","referenceRewrite",
 "adaptivePickup","pickup_usedTask","pickup_ownerTask","sddPickup","sddPickup_mismatch","fallbackBind",
 "sourceChanged","rollbackChanged",
 "removeLeftoverBranch_ownerTask","removeLeftoverBranch_otherApproved","removeLeftoverBranch_otherUnapproved","takeOver_otherOrdered",
 "workFromCandidate","publishChange_staleTip","forceRef","changeOwner_noDurableDestination",
 "work_ownerTask","work_second","work_other","work_otherOrdered",
 "land_ownerTask","landAndComplete_ownerTask","land_other","land_otherOrdered",
 "pause_ownerTask","pause_other","pause_otherOrdered_confirmed","pause_otherOrdered_unconfirmed",
 "resume_ownerTask","resume_other","resume_noMatch",
 "complete_ownerTask","complete_unproven","complete_other","complete_otherOrdered",
 "return_ownerTask","return_otherOrdered_confirmed","return_otherOrdered_unconfirmed","return_noUserDecision",
 "drop_ownerTask","drop_otherOrdered_confirmed","drop_otherOrdered_unconfirmed","drop_noUserDecision",
 "splitOrReplace_user",
 "sessionReclass_ownerTask",
 "sessionReclass_reviewedOrAccepted",
 "formalOpOrCleanup",
 "retry_ownChangeLanded","retry_notLanded_stillAllowed","retry_notLanded_notAllowed","retry_refUnreadable","retry_historyIncomplete",
 "contradictionFound","repair_approved","repair_approved_reactivating","repair_unapproved","repair_withoutEvidence",
 "repair_endUndecided","repair_userFindsLive","repair_userFindsLive_successorPublished","repair_userFindsEnded"}

NR == Imp("a reader of the ref finds no record")
NT == Imp("no task has the request")
NC == Imp("nothing is in conflict, so there is nothing to repair")
CB == Refuse({"conflicting-evidence","approved-repair"})
RR == Refuse({"approved-repair"})
CC == Refuse({"competing-claim"})
UH == Refuse({"unchanged-history"})
RO == Refuse({"no-reopening"})
RU == Refuse({"no-reopening","unchanged-history"})
LC == Refuse({"landing-check"})
OU == Refuse({"ordered-change"})
(* Only a session with a stale clone still tries to change a disposed record. *)
ST == Refuse({"single-publication"})
OC == Refuse({"ordered-change"})
WO == Refuse({"ways-out"})
OP == Out(Planning)
OH == Out(Handoff)


Same(rs) == [i \in 1..8 |-> Allow({StateOrder[i]}, rs)]
All(c)   == [i \in 1..8 |-> c]

(* Columns: Queued, Draft, Active, Paused, Completed, Returned, Disposed, ConflictingLive.    *)
(* Columns 9 and 10, ConflictingEnded and ConflictingDisputed, follow from column 8. *)
LiveStates == {"Queued","Draft","Active","Paused"}
EndedStates == {"Completed","Returned"}
Row(e) == CASE
    e = "read" -> [Same({"reading-claims-nothing"}) EXCEPT ![7] = NR,
        ![8] = Allow({"ConflictingLive"}, {"conflicting-evidence","visible-conflict","approved-repair"})]
 [] e = "recommend" -> [All(Out(Backlog)) EXCEPT ![6] = Refuse({"returned-is-inactive"}), ![7] = NR, ![8] = CB]
 [] e = "prereqCheck" -> [All(Refuse({"unproven-completion"})) EXCEPT
        ![5] = Allow({"Completed"}, {"completion-proof"}), ![6] = Refuse({"returned-is-inactive"}),
        ![7] = Refuse({"absence-is-no-delivery"}), ![8] = RR]
 [] e = "age" -> [Same({"no-expiry"}) EXCEPT ![5] = Allow({"Completed"}, {"unchanged-history"}),
        ![6] = Allow({"Returned"}, {"unchanged-history"}), ![7] = NR]
 [] e = "userDefers" -> <<Imp("the work is already deferred"), Allow({"Draft"}, {"draft-state"}), Allow({"Paused"}, {"ways-out","pause-keeps-the-claim"}),
        Allow({"Paused"}, {"ways-out","pause-keeps-the-claim"}),
        Allow({"Completed"}, {"no-reopening"}), Allow({"Returned"}, {"no-reopening"}),
        Allow({"Queued"}, {"capture"}), RR>>
 [] e = "edit" -> <<Allow({"Queued"}, {"unclaimed-before-change","single-publication"}), OP,
        Refuse({"fixed-original"}), Refuse({"fixed-original"}), UH, UH, ST, RR>>
 [] e = "scopeChange_ownerTask" -> <<NT, OP, Allow({"Active"}, {"fixed-original"}),
        Allow({"Paused"}, {"fixed-original"}), UH, UH, ST, RR>>
 [] e = "scopeChange_other" -> <<M("scopeChange_ownerTask"), M("scopeChange_ownerTask"),
        Refuse({"fixed-original"}), Refuse({"fixed-original"}), M("scopeChange_ownerTask"),
        M("scopeChange_ownerTask"), M("scopeChange_ownerTask"), M("scopeChange_ownerTask")>>
 [] e = "feedback" -> [Same({"single-publication"}) EXCEPT
        ![5] = Allow({"Completed"}, {"unchanged-history"}), ![6] = Allow({"Returned"}, {"unchanged-history"}),
        ![7] = Allow({"Disposed"}, {"open-feedback"}), ![8] = RR]
 [] e = "feedback_staleTip" -> [Same({"single-publication"}) EXCEPT
        ![5] = Allow({"Completed"}, {"single-publication","unchanged-history"}),
        ![6] = Allow({"Returned"}, {"single-publication","unchanged-history"}),
        ![7] = M("feedback"), ![8] = M("feedback")]
 [] e = "referenceRewrite" -> [Same({"protected-records"}) EXCEPT
        ![3] = Allow({"Active"}, {"protected-records","fixed-original"}),
        ![4] = Allow({"Paused"}, {"protected-records","fixed-original"}), ![5] = UH, ![6] = UH, ![7] = ST, ![8] = RR]
 [] e = "adaptivePickup" -> <<Allow({"Active"}, {"adaptive-pickup","fresh-task"}),
        Refuse({"session-reclassification"}),
        CC, CC, RO, RO, ST, CB>>
 [] e = "pickup_usedTask" -> [All(M("adaptivePickup")) EXCEPT ![1] = Refuse({"fresh-task"})]
 [] e = "pickup_ownerTask" -> [All(M("adaptivePickup")) EXCEPT ![1] = NT, ![3] = Refuse({"fresh-task"}),
        ![4] = Refuse({"fresh-task"})]
 [] e = "sddPickup" -> <<Allow({"Draft"}, {"sdd-pickup","fresh-task","draft-state"}),
        Refuse({"refused-sdd-pickup"}),
        Refuse({"refused-sdd-pickup","competing-claim"}), Refuse({"refused-sdd-pickup","competing-claim"}),
        RO, RO, ST, CB>>
 [] e = "sddPickup_mismatch" -> All(Refuse({"refused-sdd-pickup"}))
 [] e = "fallbackBind" -> All(Refuse({"no-fallback-binding"}))
 [] e \in {"sourceChanged","rollbackChanged"} -> All(Refuse({"source-comparison"}))
 [] e = "removeLeftoverBranch_ownerTask" -> [Same({"leftover-branch"}) EXCEPT ![8] = RR]
 [] e = "removeLeftoverBranch_otherApproved" -> All(M("removeLeftoverBranch_ownerTask"))
 [] e = "removeLeftoverBranch_otherUnapproved" -> [All(Refuse({"leftover-branch"})) EXCEPT ![8] = RR]
 [] e = "takeOver_otherOrdered" -> <<M("adaptivePickup"), OP, OC, OC, M("adaptivePickup"),
        M("adaptivePickup"), M("adaptivePickup"), M("adaptivePickup")>>
 [] e = "workFromCandidate" -> All(Refuse({"provisional-candidate"}))
 [] e = "publishChange_staleTip" -> All(Refuse({"single-publication"}))
 [] e = "forceRef" -> All(Refuse({"no-forced-ref"}))
 [] e = "changeOwner_noDurableDestination" -> [All(Refuse({"last-valid-owner"})) EXCEPT
        ![5] = UH, ![6] = UH, ![7] = ST, ![8] = CB]
 [] e = "work_ownerTask" -> <<NT, OP, Out(Adaptive), Refuse({"resume-before-work"}), RO, RO,
        Refuse({"session-reclassification"}), CB>>
 [] e = "work_second" -> [All(M("work_ownerTask")) EXCEPT ![3] = Allow({"Active"}, {"sessions-of-one-task"})]
 [] e = "work_other" -> <<Refuse({"take-before-work"}), M("work_ownerTask"), CC,
        Refuse({"competing-claim","resume-before-work"}), M("work_ownerTask"), M("work_ownerTask"),
        Imp("without a record this is new work"), M("work_ownerTask")>>
 [] e = "work_otherOrdered" -> [All(M("work_other")) EXCEPT ![3] = OC, ![4] = OC]
 [] e = "land_ownerTask" -> <<NT, OH, Allow({"Active"}, {"landing-check"}), Refuse({"resume-before-work"}), LC, LC, LC, CB>>
 [] e = "landAndComplete_ownerTask" -> [All(M("land_ownerTask")) EXCEPT
        ![3] = Allow({"Completed"}, {"landing-check","retained-outcome"})]
 [] e = "land_other" -> <<Refuse({"take-before-work"}), M("land_ownerTask"), CC, Refuse({"competing-claim","resume-before-work"}),
        M("land_ownerTask"), M("land_ownerTask"), M("land_ownerTask"), M("land_ownerTask")>>
 [] e = "land_otherOrdered" -> [All(M("land_other")) EXCEPT ![3] = OC, ![4] = OC]
 [] e = "pause_ownerTask" -> <<NT, M("userDefers"), Allow({"Paused"}, {"pause-keeps-the-claim"}),
        Allow({"Paused"}, {"pause-keeps-the-claim"}), RU, RU, ST, RR>>
 [] e = "pause_other" -> [All(M("pause_ownerTask")) EXCEPT ![2] = M("userDefers"), ![3] = CC, ![4] = CC]
 [] e = "pause_otherOrdered_confirmed" -> [All(M("pause_ownerTask")) EXCEPT ![2] = M("userDefers"),
        ![3] = Allow({"Paused"}, {"ordered-change","pause-keeps-the-claim"}),
        ![4] = Allow({"Paused"}, {"ordered-change","pause-keeps-the-claim"})]
 [] e = "pause_otherOrdered_unconfirmed" -> [All(M("pause_ownerTask")) EXCEPT ![2] = M("userDefers"), ![3] = OC,
        ![4] = OC]
 [] e = "resume_ownerTask" -> <<NT, OP, Allow({"Active"}, {"resume-match","original-task"}),
        Allow({"Active"}, {"resume-match","original-task","resume-before-work"}), RO, RO, ST, CB>>
 [] e = "resume_other" -> [All(M("resume_ownerTask")) EXCEPT ![3] = Refuse({"original-task","ordered-change"}),
        ![4] = Refuse({"original-task","ordered-change"})]
 [] e = "resume_noMatch" -> [All(M("resume_ownerTask")) EXCEPT ![3] = Refuse({"resume-match"}),
        ![4] = Refuse({"resume-match"})]
 [] e = "complete_ownerTask" -> <<Refuse({"take-before-work"}), OH, Allow({"Completed"}, {"retained-outcome"}),
        Refuse({"resume-before-work"}), UH, RU, ST, CB>>
 [] e = "complete_unproven" -> [All(M("complete_ownerTask")) EXCEPT ![3] = Refuse({"unproven-completion"}),
        ![4] = Refuse({"unproven-completion","resume-before-work"})]
 [] e = "complete_other" -> [All(M("complete_ownerTask")) EXCEPT ![3] = CC,
        ![4] = Refuse({"competing-claim","resume-before-work"})]
 [] e = "complete_otherOrdered" -> [All(M("complete_ownerTask")) EXCEPT ![3] = OC,
        ![4] = Refuse({"ordered-change","resume-before-work"})]
 [] e = "return_ownerTask" -> <<NT, Refuse({"draft-state"}),
        Allow({"Returned"}, {"explicit-return","one-successor"}),
        Allow({"Returned"}, {"explicit-return","one-successor"}), UH, UH, ST, CB>>
 [] e = "return_otherOrdered_confirmed" -> [All(M("return_ownerTask")) EXCEPT
        ![3] = Allow({"Returned"}, {"ordered-change","explicit-return","one-successor"}),
        ![4] = Allow({"Returned"}, {"ordered-change","explicit-return","one-successor"})]
 [] e = "return_otherOrdered_unconfirmed" -> [All(M("return_ownerTask")) EXCEPT ![3] = OU, ![4] = OU]
 [] e = "return_noUserDecision" -> [All(M("return_ownerTask")) EXCEPT ![3] = Refuse({"explicit-return"}),
        ![4] = Refuse({"explicit-return"})]
 [] e = "drop_ownerTask" -> <<Allow({"Disposed"}, {"authorized-disposition"}), OP,
        Allow({"Returned"}, {"drop-of-taken-work","authorized-disposition"}),
        Allow({"Returned"}, {"drop-of-taken-work","authorized-disposition"}), UH, UH, ST, CB>>
 [] e = "drop_otherOrdered_confirmed" -> [All(M("drop_ownerTask")) EXCEPT
        ![3] = Allow({"Returned"}, {"ordered-change","drop-of-taken-work"}),
        ![4] = Allow({"Returned"}, {"ordered-change","drop-of-taken-work"})]
 [] e = "drop_otherOrdered_unconfirmed" -> [All(M("drop_ownerTask")) EXCEPT ![3] = OU, ![4] = OU]
 [] e = "drop_noUserDecision" -> [All(Refuse({"authorized-disposition"})) EXCEPT ![5] = M("drop_ownerTask"),
        ![6] = M("drop_ownerTask"), ![7] = M("drop_ownerTask"), ![8] = M("drop_ownerTask")]
 [] e = "splitOrReplace_user" -> <<Allow({"Disposed"}, {"authorized-disposition"}), OP,
        Refuse({"ways-out","authorized-disposition"}), Refuse({"ways-out","authorized-disposition"}), UH, UH, ST, CB>>
 [] e = "sessionReclass_ownerTask" -> <<Refuse({"session-reclassification"}),
        Allow({"Disposed"}, {"session-reclassification"}),
        WO, WO, UH, UH, ST, CB>>
 [] e = "sessionReclass_reviewedOrAccepted" -> [All(M("sessionReclass_ownerTask")) EXCEPT
        ![2] = Refuse({"session-reclassification"}), ![3] = Refuse({"session-reclassification"})]
 [] e = "formalOpOrCleanup" -> [All(Refuse({"protected-records"})) EXCEPT ![2] = OP, ![7] = ST]
 [] e = "retry_ownChangeLanded" -> [Same({"retry-reuses"}) EXCEPT
        ![8] = Allow({"ConflictingLive"}, {"retry-reuses","approved-repair"})]
 [] e = "retry_notLanded_stillAllowed" -> <<
        Allow({"Queued","Draft","Active","Disposed"}, {"retry-rebuilds"}),
        Allow({"Draft","Disposed"}, {"retry-rebuilds"}),
        Allow({"Active","Paused","Completed","Returned"}, {"retry-rebuilds"}),
        Allow({"Active","Paused","Returned"}, {"retry-rebuilds"}),
        (* feedback on an ended attempt; a capture of a request that has no record *)
        Allow({"Completed"}, {"retry-rebuilds","unchanged-history"}),
        Allow({"Returned"}, {"retry-rebuilds","unchanged-history"}),
        Allow({"Queued"}, {"retry-rebuilds","capture"}), M("repair_approved")>>
 [] e = "retry_notLanded_notAllowed" -> All(Refuse({"reported-refusal"}))
 [] e = "retry_refUnreadable" -> All(Refuse({"unknown-outcome","reported-refusal"}))
 [] e = "retry_historyIncomplete" -> [All(Refuse({"retry-rebuilds","reported-refusal"})) EXCEPT ![8] = RR]
 [] e = "contradictionFound" -> [All(Allow({"ConflictingLive"}, {"conflicting-evidence"})) EXCEPT
        ![3] = Allow({"ConflictingLive","ConflictingDisputed"}, {"conflicting-evidence","disputed-end"}),
        ![4] = Allow({"ConflictingLive","ConflictingDisputed"}, {"conflicting-evidence","disputed-end"}),
        ![5] = Allow({"ConflictingEnded","ConflictingDisputed"}, {"conflicting-evidence","visible-conflict","disputed-end"}),
        ![6] = Allow({"ConflictingEnded","ConflictingDisputed"}, {"conflicting-evidence","visible-conflict","disputed-end"}),
        ![7] = NR]
 [] e = "repair_approved" -> [All(NC) EXCEPT ![7] = NR,
        ![8] = Allow(LiveStates, {"approved-repair","no-invented-owner"})]
 [] e = "repair_approved_reactivating" -> All(M("repair_approved"))
 [] e = "repair_unapproved" -> [All(M("repair_approved")) EXCEPT ![8] = RR]
 [] e = "repair_withoutEvidence" -> [All(M("repair_approved")) EXCEPT ![8] = Refuse({"no-invented-owner"})]
 [] e \in {"repair_endUndecided","repair_userFindsLive","repair_userFindsLive_successorPublished","repair_userFindsEnded"} ->
        All(M("repair_approved"))

Idx(s) == CHOOSE i \in 1..N : StateOrder[i] = s
(* ConflictingEnded: the same bars as ConflictingLive, but a repair leaves    *)
(* the attempt ended (approved-repair).                                       *)
Ninth(e) == LET c == Row(e)[8] IN
  CASE e = "repair_approved" -> Allow({"Completed","Returned"}, {"approved-repair","no-invented-owner","unchanged-history"})
    [] e = "repair_approved_reactivating" -> Refuse({"approved-repair","no-reopening"})
    [] e \in {"repair_userFindsLive","repair_userFindsLive_successorPublished"} -> M("repair_approved_reactivating")
    [] c.next = {"ConflictingLive"} -> [c EXCEPT !.next = {"ConflictingEnded"}]
    [] OTHER -> c
(* ConflictingDisputed: the same bars, but the user first decides whether the *)
(* attempt ended (disputed-end).                                              *)
Tenth(e) == LET c == Row(e)[8] IN
  CASE e \in {"repair_approved","repair_approved_reactivating"} -> M("repair_endUndecided")
    [] e = "repair_endUndecided" -> Refuse({"disputed-end"})
    [] e = "repair_userFindsLive" -> Allow({"Active","Paused"}, {"approved-repair","disputed-end"})
    [] e = "repair_userFindsLive_successorPublished" -> Refuse({"disputed-end","one-owner"})
    [] e = "repair_userFindsEnded" -> Allow(EndedStates, {"approved-repair","disputed-end","no-invented-owner"})
    [] c.next = {"ConflictingLive"} -> [c EXCEPT !.next = {"ConflictingDisputed"}]
    [] OTHER -> c
Table == [e \in Events |-> [i \in 1..N |-> CASE i = 9 -> Ninth(e) [] i = 10 -> Tenth(e) [] OTHER -> Row(e)[i]]]
Raw(s,e) == Table[e][Idx(s)]
Step(s,e) == IF Raw(s,e).kind = "merged" THEN Raw(s,e).why ELSE e
Outcome(s,e) == Raw(s, Step(s, Step(s, e)))     \* a chain of merged cells has at most two links
Cells == States \X Events
R(c) == Raw(c[1], c[2])
O(c) == Outcome(c[1], c[2])

----------------------------------------------------------------------------
UsedInOwnership == {
 "one-owner","single-publication","provisional-candidate","no-forced-ref","other-checkouts","landing-check",
 "fresh-task","adaptive-pickup","sdd-pickup","draft-state","original-task","resume-match","retry-reuses",
 "retry-rebuilds","competing-claim","pause-keeps-the-claim","reported-refusal","ordered-change",
 "resume-before-work","explicit-return","one-successor","no-reopening","retained-outcome","unchanged-history",
 "authorized-disposition","session-reclassification","drop-of-taken-work","conflicting-evidence",
 "approved-repair","sessions-of-one-task","disputed-end"}
Static == {"neutral-record","formal-by-default","standalone-workspace","outgoing-prerequisites",
 "incoming-prerequisites","projected-graph","milestone-membership","placement-on-return",
 "origin-is-history","independent-successor","reserved-identities","sdd-depth"}
Judgment == {"queue-on-decision","immediate-work","request-content","explicit-waiver"}
Cited == UNION {O(c).rules : c \in Cells}
Modelled == Cited \cup UsedInOwnership
OfKind(k) == {c \in Cells : R(c).kind = k}

----------------------------------------------------------------------------
ASSUME RuleCount == Cardinality(RuleIds) = 68
ASSUME Total == \A e \in Events : /\ DOMAIN Table[e] = 1..N
                                  /\ \A s \in States : Raw(s,e).kind \in Kinds
ASSUME MergedResolves == \A c \in OfKind("merged") : R(c).why \in Events /\ O(c).kind # "merged"
ASSUME DecidedCellsCite == \A c \in Cells : O(c).kind \in {"allow","refuse"} =>
                              O(c).rules # {} /\ O(c).rules \subseteq RuleIds
ASSUME ConflictNamesTwo == \A c \in Cells : O(c).kind = "conflict" =>
                              Cardinality(O(c).rules) >= 2 /\ O(c).rules \subseteq RuleIds
(* A missing or a conflicting decision fails the run. *)
ASSUME EverythingDecided == OfKind("undecided") = {} /\ OfKind("conflict") = {}
ASSUME AllowHasNext == \A c \in Cells : IF O(c).kind = "allow"
                              THEN O(c).next # {} /\ O(c).next \subseteq States ELSE O(c).next = {}
ASSUME ReasonsGiven == \A c \in Cells : /\ O(c).kind \in {"impossible","undecided","conflict"} => O(c).why # ""
                                        /\ O(c).kind = "outside" => O(c).why \in Neighbours
(* no-reopening, unchanged-history *)
ASSUME EndedStaysEnded == \A s \in {"Completed","Returned"}, e \in Events :
                              Outcome(s,e).next \subseteq {s, "ConflictingEnded", "ConflictingDisputed"}
(* approved-repair: no way back to a live state through a conflict either. *)
ASSUME EndedStaysEndedAfterRepair == \A e \in Events :
                              Outcome("ConflictingEnded",e).next \subseteq {"Completed","Returned","ConflictingEnded"}
(* disputed-end: only the user's finding brings a disputed attempt back. *)
ASSUME OnlyUserFindsLive == \A e \in Events :
     Outcome("ConflictingDisputed",e).next \cap LiveStates # {} => e = "repair_userFindsLive"
(* leftover-branch: removing a leftover branch changes no state. *)
ASSUME CleanupChangesNothing == \A s \in States,
     e \in {"removeLeftoverBranch_ownerTask","removeLeftoverBranch_otherApproved"} : Outcome(s,e).next \subseteq {s}
(* draft-state: a draft never returns to Queued. *)
ASSUME DraftNeverQueued == \A s \in {"Draft"}, e \in Events :
                              "Queued" \notin Outcome(s,e).next
(* resume-before-work: a workspace on hold is never completed directly. *)
ASSUME PausedNeverCompleted == \A e \in Events : "Completed" \notin Outcome("Paused",e).next
(* drop-of-taken-work: only untaken work is disposed of. *)
ASSUME TakenNeverDisposed == \A s \in {"Active","Paused"}, e \in Events : "Disposed" \notin Outcome(s,e).next
ASSUME Classified == /\ Static \cap Judgment = {} /\ Modelled \cap (Static \cup Judgment) = {}
                     /\ Modelled \cup Static \cup Judgment = RuleIds

ASSUME PrintT(<<"events", Cardinality(Events), "cells", Cardinality(Cells)>>)
ASSUME \A k \in Kinds : PrintT(<<"count", k, Cardinality(OfKind(k))>>)
ASSUME \A c \in OfKind("conflict")  : PrintT(<<"CONFLICT", c[1], c[2], O(c).rules, O(c).why>>)
ASSUME \A c \in OfKind("undecided") : PrintT(<<"UNDECIDED", c[1], c[2], O(c).why>>)
ASSUME PrintT(<<"modelled", Cardinality(Modelled), "static", Cardinality(Static), "judgment", Cardinality(Judgment)>>)
ASSUME PrintT(<<"modelled only in Ownership", UsedInOwnership \ Cited, "only in Decisions", Cited \ UsedInOwnership>>)
=============================================================================
