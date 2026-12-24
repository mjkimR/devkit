----------------------------- MODULE Ownership -----------------------------
(* Behaviour over time of one request, its published ref, and sessions that  *)
(* each work in their own clone. Rule IDs are given in comments. Where a     *)
(* rule leaves behaviour open (an undecided cell in Decisions.tla), every     *)
(* behaviour is allowed. Conflicting records are not modelled here.          *)
EXTENDS Naturals, Sequences, FiniteSets, TLC

CONSTANTS
  Sessions,      \* subset of {"a1","a2","b1"}: a1 and a2 are sessions of task A, b1 of task B
  MaxReq,        \* number of request IDs: the request and its possible successors
  MaxChg,        \* number of changes users may ask for
  MaxFaults,     \* number of crashes and lost acknowledgments
  MatchMode,     \* how a retry finds its published match (retry-reuses):
                 \*   "tip": compare with the record at the current tip
                 \*   "history": also look for the change's own commit in the history
  SilentRefusal, \* TRUE: a refused retry that no rule tells to report may end silently
  OtherEnds,     \* TRUE: resolve the return_other / sessionReclass_other conflict in favour of ending
  Dropped        \* rules switched off, to show that the properties can fail

VARIABLES
  hist,          \* published ref: sequence of [recs, op, by, n]; index = tip
  approach,      \* task -> "pickA" (Adaptive) or "pickS" (SDD), fixed when the task is resolved
  seen,          \* session -> tip its clone last read
  pc,            \* session -> "idle","prepared","retry","decide","down"
  cand,          \* session -> provisional candidate kept in its clone
  work,          \* session -> request it is delivering or planning, 0 if none
  chg, faults,   \* counters
  reused, reported  \* changes whose retry reused a published result / reported and stopped
vars == <<hist, approach, seen, pc, cand, work, chg, faults, reused, reported>>

On(rule) == rule \notin Dropped
TaskOf(s) == IF s = "b1" THEN "B" ELSE "A"
Reqs == 1..MaxReq
Ops  == {"pickA","pickS","pause","resume","complete","return","drop","reclass"}
Live  == {"Queued","Draft","Active","Paused"}
Ended == {"Completed","Returned"}
None  == [st |-> "None", task |-> "-", origin |-> 0, succ |-> 0, outcome |-> FALSE]
NoCand == [op |-> "none", id |-> 0, n |-> 0, base |-> 0]

Tip     == Len(hist)
Recs    == hist[Tip].recs
Snap(s) == hist[seen[s]].recs
FreeId(recs) == IF \E i \in Reqs : recs[i].st = "None"
                THEN CHOOSE i \in Reqs : recs[i].st = "None" /\ \A j \in 1..(i-1) : recs[j].st # "None"
                ELSE 0

(* What a change does to the published records.                              *)
Apply(recs, op, id, t) ==
  CASE op = "pickA"    -> [recs EXCEPT ![id].st = "Active", ![id].task = t]     \* adaptive-pickup
    [] op = "pickS"    -> [recs EXCEPT ![id].st = "Draft", ![id].task = t]      \* sdd-pickup
    [] op = "pause"    -> [recs EXCEPT ![id].st = "Paused"]                     \* pause-keeps-the-claim
    [] op = "resume"   -> [recs EXCEPT ![id].st = "Active"]                     \* resume-match
    [] op = "complete" -> [recs EXCEPT ![id].st = "Completed", ![id].outcome = TRUE]  \* retained-outcome
    [] op = "return"   ->                                                       \* explicit-return, one-successor
         IF On("one-successor")
         THEN [recs EXCEPT ![id].st = "Returned", ![id].succ = FreeId(recs),
                           ![FreeId(recs)] = [None EXCEPT !.st = "Queued", !.origin = id]]
         ELSE [recs EXCEPT ![id].st = "Returned"]
    [] op = "drop"     -> [recs EXCEPT ![id].st = "Disposed"]                   \* authorized-disposition
    [] op = "reclass"  -> [recs EXCEPT ![id].st = "Disposed"]                   \* session-reclassification

(* When a session of task t may prepare op on id, given the records it reads. *)
Legal(recs, op, id, t) ==
  LET r == recs[id]  own == r.task = t IN
  CASE op \in {"pickA","pickS"} -> /\ r.st = "Queued" /\ approach[t] = op
                                   /\ \A j \in Reqs : recs[j].task # t          \* fresh-task
    [] op = "pause"    -> own /\ r.st = "Active"                                \* original-task, competing-claim
    [] op = "resume"   -> own /\ r.st \in {"Paused"} \cup (IF On("no-reopening") THEN {} ELSE Ended)
    [] op = "complete" -> own /\ r.st \in {"Active","Paused"}                   \* from Paused: undecided, so allowed
    [] op = "return"   -> (own \/ OtherEnds) /\ r.st \in {"Active","Paused"} /\ FreeId(recs) # 0
    [] op = "drop"     -> r.st = "Queued" \/ (own /\ r.st \in {"Active","Paused"})  \* second part: undecided, so allowed
    [] op = "reclass"  -> (own \/ OtherEnds) /\ r.st = "Draft"

Target(op) == CASE op = "pause" -> "Paused" [] op = "resume" -> "Active" [] op = "complete" -> "Completed"
                [] op = "return" -> "Returned" [] op \in {"drop","reclass"} -> "Disposed" [] OTHER -> "-"

(* retry-reuses *)
Match(s) ==
  LET c == cand[s]  r == Snap(s)[c.id] IN
  \/ c.op \in {"pickA","pickS"} /\ r.task = TaskOf(s) /\ r.st \notin {"Queued","Disposed"}
  \/ c.op \notin {"pickA","pickS"} /\ r.st = Target(c.op)
  \/ MatchMode = "history" /\ \E i \in 1..seen[s] : hist[i].n = c.n

----------------------------------------------------------------------------
Init ==
  /\ hist = <<[recs |-> [i \in Reqs |-> IF i = 1 THEN [None EXCEPT !.st = "Queued"] ELSE None],
               op |-> "init", by |-> "-", n |-> 0]>>
  /\ approach \in [{"A","B"} -> {"pickA","pickS"}]
  /\ seen = [s \in Sessions |-> 1]
  /\ pc = [s \in Sessions |-> "idle"]
  /\ cand = [s \in Sessions |-> NoCand]
  /\ work = [s \in Sessions |-> 0]
  /\ chg = 0 /\ faults = 0 /\ reused = {} /\ reported = {}

(* Read the current tip. A session that sees its attempt ended stops (no-reopening). *)
Observe(s) ==
  /\ pc[s] = "idle" /\ seen[s] < Tip
  /\ seen' = [seen EXCEPT ![s] = Tip]
  /\ work' = IF work[s] # 0 /\ Recs[work[s]].st \in Ended \cup {"Disposed"}
             THEN [work EXCEPT ![s] = 0] ELSE work
  /\ UNCHANGED <<hist, approach, pc, cand, chg, faults, reused, reported>>

(* Prepare a candidate from the last read tip. A session that prepares a     *)
(* change other than a pickup or resume stops its own work first.            *)
Prepare(s, op) ==
  /\ pc[s] = "idle" /\ chg < MaxChg
  /\ \E id \in Reqs :
       /\ Legal(Snap(s), op, id, TaskOf(s))
       /\ cand' = [cand EXCEPT ![s] = [op |-> op, id |-> id, n |-> chg + 1, base |-> seen[s]]]
  /\ chg' = chg + 1
  /\ pc' = [pc EXCEPT ![s] = "prepared"]
  /\ work' = [work EXCEPT ![s] = 0]
  /\ UNCHANGED <<hist, approach, seen, faults, reused, reported>>

(* Start or continue delivery (Active) or planning (Draft) under a claim that *)
(* the session has read from the published ref. A second session of the task, *)
(* and work while Paused, are undecided and therefore allowed.                *)
StartWork(s) ==
  /\ work[s] = 0
  /\ \/ /\ pc[s] = "idle"
        /\ \E id \in Reqs : /\ Snap(s)[id].task = TaskOf(s)
                            /\ Snap(s)[id].st \in {"Draft","Active","Paused"}
                            /\ work' = [work EXCEPT ![s] = id]
     \/ /\ ~On("provisional-candidate")
        /\ pc[s] = "prepared" /\ cand[s].op \in {"pickA","pickS"}
        /\ work' = [work EXCEPT ![s] = cand[s].id]
  /\ UNCHANGED <<hist, approach, seen, pc, cand, chg, faults, reused, reported>>

StopWork(s) ==
  /\ work[s] # 0
  /\ work' = [work EXCEPT ![s] = 0]
  /\ UNCHANGED <<hist, approach, seen, pc, cand, chg, faults, reused, reported>>

(* single-publication: conditional on the observed tip.                      *)
Commit(s) ==
  LET c == cand[s]
      from == Recs IN    \* rule off: the change is merged into a tip it was not checked against
  /\ pc[s] = "prepared"
  /\ On("single-publication") => c.base = Tip
  /\ hist' = Append(hist, [recs |-> Apply(from, c.op, c.id, TaskOf(s)), op |-> c.op, by |-> s, n |-> c.n])
PublishAcked(s) ==
  /\ Commit(s)
  /\ seen' = [seen EXCEPT ![s] = Tip + 1]
  /\ pc' = [pc EXCEPT ![s] = "idle"]
  /\ cand' = [cand EXCEPT ![s] = NoCand]
  /\ UNCHANGED <<approach, work, chg, faults, reused, reported>>
PublishAckLost(s) ==
  /\ faults < MaxFaults
  /\ Commit(s)
  /\ faults' = faults + 1
  /\ pc' = [pc EXCEPT ![s] = "retry"]
  /\ UNCHANGED <<approach, seen, cand, work, chg, reused, reported>>
PublishRejected(s) ==
  /\ pc[s] = "prepared" /\ On("single-publication") /\ cand[s].base # Tip
  /\ pc' = [pc EXCEPT ![s] = "retry"]
  /\ UNCHANGED <<hist, approach, seen, cand, work, chg, faults, reused, reported>>

(* A crash loses the session, not the candidate in its clone.                *)
Crash(s) ==
  /\ faults < MaxFaults
  /\ pc[s] \in {"prepared","retry"} \/ (pc[s] = "idle" /\ work[s] # 0)
  /\ faults' = faults + 1
  /\ pc' = [pc EXCEPT ![s] = "down"]
  /\ work' = [work EXCEPT ![s] = 0]
  /\ UNCHANGED <<hist, approach, seen, cand, chg, reused, reported>>
Restart(s) ==
  /\ pc[s] = "down"
  /\ pc' = [pc EXCEPT ![s] = IF cand[s] = NoCand THEN "idle" ELSE "retry"]
  /\ UNCHANGED <<hist, approach, seen, cand, work, chg, faults, reused, reported>>

(* Retry: read the tip, then decide on what was read.                        *)
RetryObserve(s) ==
  /\ pc[s] = "retry"
  /\ seen' = [seen EXCEPT ![s] = Tip]
  /\ pc' = [pc EXCEPT ![s] = "decide"]
  /\ UNCHANGED <<hist, approach, cand, work, chg, faults, reused, reported>>
Finish(s) == /\ pc' = [pc EXCEPT ![s] = "idle"] /\ cand' = [cand EXCEPT ![s] = NoCand]
             /\ UNCHANGED <<hist, approach, seen, work, chg, faults>>
RetryReuse(s) ==                                                                \* retry-reuses
  /\ pc[s] = "decide" /\ Match(s)
  /\ reused' = reused \cup {cand[s].n} /\ UNCHANGED reported
  /\ Finish(s)
StillLegal(s) == Legal(Snap(s), cand[s].op, cand[s].id, TaskOf(s))
RetryRebuild(s) ==                                                              \* retry-rebuilds
  /\ pc[s] = "decide" /\ ~Match(s) /\ StillLegal(s)
  /\ cand' = [cand EXCEPT ![s].base = seen[s]]
  /\ pc' = [pc EXCEPT ![s] = "prepared"]
  /\ UNCHANGED <<hist, approach, seen, work, chg, faults, reused, reported>>
OtherClaim(s) == LET r == Snap(s)[cand[s].id] IN r.st \in Live \ {"Queued"} /\ r.task # TaskOf(s)
RetryReport(s) ==                                                               \* competing-claim
  /\ pc[s] = "decide" /\ ~Match(s) /\ ~StillLegal(s)
  /\ reported' = reported \cup {cand[s].n} /\ UNCHANGED reused
  /\ Finish(s)
RetrySilent(s) ==   \* the record ended or was disposed of: refused, but no rule asks for a report
  /\ pc[s] = "decide" /\ ~Match(s) /\ ~StillLegal(s) /\ ~OtherClaim(s) /\ SilentRefusal
  /\ UNCHANGED <<reused, reported>>
  /\ Finish(s)

PrepareAdaptivePickup(s) == Prepare(s, "pickA")
PrepareSddPickup(s)      == Prepare(s, "pickS")
PreparePause(s)          == Prepare(s, "pause")
PrepareResume(s)         == Prepare(s, "resume")
PrepareComplete(s)       == Prepare(s, "complete")
PrepareReturn(s)         == Prepare(s, "return")
PrepareDrop(s)           == Prepare(s, "drop")
PrepareReclass(s)        == Prepare(s, "reclass")

Next == \E s \in Sessions :
  \/ Observe(s) \/ StartWork(s) \/ StopWork(s)
  \/ PrepareAdaptivePickup(s) \/ PrepareSddPickup(s) \/ PreparePause(s) \/ PrepareResume(s)
  \/ PrepareComplete(s) \/ PrepareReturn(s) \/ PrepareDrop(s) \/ PrepareReclass(s)
  \/ PublishAcked(s) \/ PublishAckLost(s) \/ PublishRejected(s)
  \/ Crash(s) \/ Restart(s)
  \/ RetryObserve(s) \/ RetryReuse(s) \/ RetryRebuild(s) \/ RetryReport(s) \/ RetrySilent(s)

(* Fairness: a crashed session restarts, a retry keeps going, and a prepared *)
(* candidate is eventually sent. No rule demands a retry; this is assumed.   *)
Fair == \A s \in Sessions :
  /\ WF_vars(Restart(s)) /\ WF_vars(RetryObserve(s))
  /\ WF_vars(RetryReuse(s) \/ RetryRebuild(s) \/ RetryReport(s) \/ RetrySilent(s))
  /\ WF_vars(PublishAcked(s) \/ PublishAckLost(s) \/ PublishRejected(s))

Spec     == Init /\ [][Next]_vars
FairSpec == Spec /\ Fair

----------------------------------------------------------------------------
(* Properties. Each is checked at every tip, so also at every past tip.      *)
TypeOK ==
  /\ \A i \in 1..Tip : hist[i].op \in Ops \cup {"init"}
  /\ \A s \in Sessions : /\ seen[s] \in 1..Tip /\ work[s] \in 0..MaxReq
                         /\ pc[s] \in {"idle","prepared","retry","decide","down"}
  /\ chg \in 0..MaxChg /\ faults \in 0..MaxFaults

(* one-owner: the request and its successors have exactly one live record,   *)
(* or none and a terminal record at the end of the chain.                    *)
LiveIds == {i \in Reqs : Recs[i].st \in Live}
OneOwner ==
  \/ Cardinality(LiveIds) = 1
  \/ LiveIds = {} /\ Cardinality({i \in Reqs : Recs[i].st \in {"Completed","Disposed"}}) = 1

(* no-reopening *)
NoReopening == \A i \in 1..Tip, j \in 1..Tip, r \in Reqs :
  i < j /\ hist[i].recs[r].st \in Ended => hist[j].recs[r].st = hist[i].recs[r].st

(* unchanged-history *)
UnchangedHistory == \A i \in 1..Tip, j \in 1..Tip, r \in Reqs :
  i < j /\ hist[i].recs[r].st \in Ended => hist[j].recs[r] = hist[i].recs[r]

(* provisional-candidate: whoever works on a request has a published claim.  *)
NoCandidateWork == \A s \in Sessions : work[s] # 0 =>
  \E i \in 1..Tip : hist[i].recs[work[s]].task = TaskOf(s)

(* one-successor: one fresh record per returned attempt, linked both ways.   *)
OneSuccessor == \A r \in Reqs : Recs[r].st = "Returned" =>
  /\ Cardinality({q \in Reqs : Recs[q].origin = r}) = 1
  /\ Recs[r].succ \in Reqs /\ Recs[Recs[r].succ].origin = r

(* retry-reuses: a published result is reused once, never applied again.     *)
AtMostOnce == \A i \in 1..Tip, j \in 1..Tip : i < j => hist[i].n # hist[j].n

(* no-reopening, unchanged-history: nobody keeps working on an ended attempt. *)
NoWorkOnEnded == \A s \in Sessions : work[s] # 0 => Recs[work[s]].st \notin Ended

(* no-forced-ref: the published history only grows.                          *)
NoForcedRef == [][Len(hist') >= Len(hist) /\ SubSeq(hist', 1, Len(hist)) = hist]_vars

(* other-checkouts: a step changes the clone of one session at most.         *)
OtherCheckouts == [][\E s \in Sessions : \A o \in Sessions \ {s} :
                       seen'[o] = seen[o] /\ cand'[o] = cand[o]]_vars

(* unknown-outcome, competing-claim, retry-rebuilds: an interrupted change is *)
(* eventually published (by itself or as a reused match) or reported.         *)
Interrupted(n) == \E s \in Sessions : cand[s].n = n /\ pc[s] \in {"down","retry","decide"}
Settled(n) == n \in reused \cup reported \/ \E i \in 1..Tip : hist[i].n = n
InterruptedSettles == \A n \in 1..MaxChg : Interrupted(n) ~> Settled(n)

(* Probe, not a rule: two sessions of the same task work at the same time.   *)
ProbeOneWorker == \A s, o \in Sessions : s # o /\ work[s] # 0 => work[o] # work[s]

(* Probe: expected to fail, which shows that a reclassification is published. *)
NeverReclass == \A i \in 1..Tip : hist[i].op # "reclass"

(* The part of NoWorkOnEnded that needs no undecided step: explicit-return   *)
(* itself lets any session of the task end the attempt.                      *)
NoWorkOnReturned == \A s \in Sessions : work[s] # 0 => Recs[work[s]].st # "Returned"
=============================================================================
