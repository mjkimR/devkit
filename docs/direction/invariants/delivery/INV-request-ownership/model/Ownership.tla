----------------------------- MODULE Ownership -----------------------------
(* Behaviour over time of one request and its successor under the rules of     *)
(* INV-request-ownership.                                                     *)
(* Two published refs: the integration ref (hist) and the plan branch that    *)
(* claims a draft (plog, the log of its changes). A session sees the current  *)
(* plan branch, never its log. Each session has its own clone.                *)
EXTENDS Naturals, Sequences, FiniteSets, TLC

CONSTANTS
  Sessions,      \* subset of {"a1","a2","b1"}: a1, a2 belong to task A, b1 to task B
  Ops,           \* kinds of change that this config explores
  MaxReq,        \* request IDs: the request and its successors
  MaxChg,        \* changes that are asked for, landings included
  MaxFaults,     \* crashes and lost acknowledgments
  MaxBad,        \* times a record becomes contradictory
  Depth,         \* commits of the integration ref that a retry can see (99 = complete history)
  ShallowRetry,  \* "rebuild": not visible counts as not found; "report": the retry reports and stops
  PlanCheck,     \* "tip": publication is conditional on the integration tip only
                 \* "both": reclassification is conditional on the plan branch as well, as single-publication says
  Dropped        \* rules switched off (mutations)

VARIABLES
  hist,          \* integration ref: sequence of [prop, ws, bad, op, id, by, n, ord, conf, own]
  plog,          \* plan branches: sequence of [plan, op, id, by, n, conf, st]
  approach,      \* task -> "pickA" (Adaptive) or "pickS" (SDD)
  seen, pseen,   \* session -> position in hist and plog that its clone last read
  pc,            \* session -> "idle","prepared","retry","decide","down"
  cand,          \* session -> provisional candidate in its clone
  work,          \* session -> [id, tip it was started from, on: working on it now / kept unlanded]
  chg, faults, bads, reused, reported
vars == <<hist, plog, approach, seen, pseen, pc, cand, work, chg, faults, bads, reused, reported>>

On(rule) == rule \notin Dropped
TaskOf(s) == IF s = "b1" THEN "B" ELSE "A"
Reqs  == 1..MaxReq
Ended == {"Completed","Returned"}
Taken == {"Active","Paused"}
PlanOps == {"claim","release","cleanup"}
Repairs == {"repair","repairLive"}
LandOps == {"land","landDone"}
NoProp  == [st |-> "None", task |-> "-", origin |-> 0]
NoWs    == [st |-> "None", task |-> "-", succ |-> 0, dropped |-> FALSE, outcome |-> FALSE]
NoPlan  == [task |-> "-", n |-> 0]
NoCand  == [op |-> "none", id |-> 0, n |-> 0, base |-> 0, pbase |-> 0, ord |-> FALSE, conf |-> "-"]
NoWork  == [id |-> 0, tip |-> 0, on |-> FALSE]

Tip     == Len(hist)
Now     == hist[Tip]
PNow    == plog[Len(plog)].plan
Snap(s)  == hist[seen[s]]
PSnap(s) == plog[pseen[s]].plan
Fresh(r)  == {i \in Reqs : r.prop[i].st = "None"}
FreeId(r) == IF Fresh(r) = {} THEN 0 ELSE CHOOSE i \in Fresh(r) : \A j \in Fresh(r) : i <= j

(* The task that holds the published claim. A draft is claimed only while its *)
(* plan branch exists; adoption records a task but claims nothing (draft-claim). *)
Owner(r, pl, id) == IF r.ws[id].st \in Taken THEN r.ws[id].task
                    ELSE IF r.prop[id].st = "Draft" THEN pl[id].task ELSE "-"

WithSuccessor(r, id, drop) ==
  LET q == FreeId(r) IN
  [prop |-> [r.prop EXCEPT ![q] = [st |-> "Queued", task |-> "-", origin |-> id]],
   ws   |-> [r.ws EXCEPT ![id].st = "Returned", ![id].succ = q, ![id].dropped = drop]]
NoSuccessor(r, id, drop) ==
  [prop |-> r.prop, ws |-> [r.ws EXCEPT ![id].st = "Returned", ![id].dropped = drop]]

(* Effect of a change on the integration ref.                                *)
Apply(r, op, id, t) ==
  CASE op = "pickA" ->                       \* adaptive-pickup
         [prop |-> IF On("adaptive-pickup") THEN [r.prop EXCEPT ![id].st = "Retired"] ELSE r.prop,
          ws   |-> [r.ws EXCEPT ![id] = [NoWs EXCEPT !.st = "Active", !.task = t]]]
    [] op = "pickS" ->                       \* sdd-pickup, draft-claim: records the task, claims nothing
         [prop |-> [r.prop EXCEPT ![id].st = "Draft", ![id].task = t], ws |-> r.ws]
    [] op = "reclass" ->                     \* session-reclassification
         [prop |-> [r.prop EXCEPT ![id].st = "Disposed"], ws |-> r.ws]
    [] op = "pause" ->                       \* pause-keeps-the-claim
         [prop |-> r.prop, ws |-> [r.ws EXCEPT ![id].st = "Paused"]]
    [] op = "resume" ->                      \* resume-match
         [prop |-> r.prop, ws |-> [r.ws EXCEPT ![id].st = "Active"]]
    [] op \in {"complete","landDone"} ->     \* retained-outcome; landDone also lands work
         [prop |-> r.prop, ws |-> [r.ws EXCEPT ![id].st = "Completed", ![id].outcome = TRUE]]
    [] op = "return" ->                      \* explicit-return, one-successor
         IF On("one-successor") THEN WithSuccessor(r, id, FALSE) ELSE NoSuccessor(r, id, FALSE)
    [] op = "drop" ->                        \* authorized-disposition, drop-of-taken-work
         IF r.ws[id].st = "None" THEN [prop |-> [r.prop EXCEPT ![id].st = "Disposed"], ws |-> r.ws]
         ELSE IF On("drop-of-taken-work") THEN NoSuccessor(r, id, TRUE) ELSE WithSuccessor(r, id, TRUE)
    [] op = "repair" ->                      \* approved-repair: an ended attempt stays ended
         [prop |-> r.prop, ws |-> IF ~On("approved-repair:ended") /\ r.ws[id].st \in Ended
                                  THEN [r.ws EXCEPT ![id].st = "Active"] ELSE r.ws]
    [] op = "repairLive" ->                  \* disputed-end: the user finds that the attempt never ended
         [prop |-> r.prop, ws |-> [r.ws EXCEPT ![id] = [NoWs EXCEPT !.st = "Active", !.task = r.ws[id].task]]]
    [] op \in {"land","corrupt"} -> [prop |-> r.prop, ws |-> r.ws]

Orderable == {"pause","return","drop","reclass"}        \* ordered-change
UserOnly  == {"return","drop","reclass"}                \* explicit-return, authorized-disposition

(* May a session of task t make this change to what it reads? A foreign       *)
(* session may make the orderable changes only.                              *)
Legal(r, pl, op, id, t) ==
  LET w == r.ws[id]  p == r.prop[id]
      own    == w.task = t \/ ~On("competing-claim")
      unused == \A j \in Reqs : r.ws[j].task # t /\ r.prop[j].task # t
      free   == \A j \in Reqs : Owner(r, pl, j) # t
      reopen == IF On("no-reopening") THEN {} ELSE Ended
      change == IF On("unchanged-history") THEN {} ELSE Ended
      room   == FreeId(r) # 0
      clear  == On("unclaimed-before-change") => pl[id].task = "-" IN                                    \* unclaimed-before-change
  IF r.bad[id] # "no" /\ On("conflicting-evidence") /\ op \notin Repairs \cup {"cleanup"} THEN FALSE        \* conflicting-evidence
  ELSE CASE op \in {"pickA","pickS"} -> p.st = "Queued" /\ w.st = "None" /\ approach[t] = op /\ unused /\ clear   \* fresh-task
    [] op = "claim"    -> p.st = "Draft" /\ approach[t] = "pickS" /\ free                                \* draft-claim
                          /\ (On("draft-claim") => pl[id].task = "-")
    [] op = "release"  -> p.st = "Draft" /\ pl[id].task = t
    [] op = "cleanup"  -> pl[id].task # "-" /\ (On("leftover-branch:scope") => p.st # "Draft")           \* leftover-branch
                          /\ r.bad[id] = "no"                                                             \* approved-repair
    [] op = "reclass"  -> p.st = "Draft"
    [] op = "pause"    -> w.st = "Active"
    [] op = "resume"   -> own /\ w.st \in {"Paused"} \cup reopen
    [] op \in {"complete","landDone"} -> own /\ w.st \in (IF On("resume-before-work") THEN {"Active"} ELSE Taken)
    [] op = "return"   -> w.st \in Taken \cup change /\ room
    [] op = "drop"     -> \/ p.st = "Queued" /\ w.st = "None" /\ clear
                          \/ w.st \in Taken \cup change /\ (On("drop-of-taken-work") \/ room)
    [] op = "land"     -> own /\ (On("landing-check") =>
                             w.st \in (IF On("resume-before-work") THEN {"Active"} ELSE Taken))
    [] op = "repair"   -> r.bad[id] # "no"
    [] op = "repairLive" -> w.st \in Ended                                                              \* disputed-end
                          /\ r.bad[id] \in (IF On("disputed-end") THEN {"disputed"} ELSE {"plain","disputed"})
                          /\ (On("disputed-end:successor") => \A j \in Reqs : r.prop[j].origin # id)

Foreign(owner, op, t) == op \in Orderable /\ owner \notin {"-", t}

----------------------------------------------------------------------------
Init ==
  /\ hist = <<[prop |-> [i \in Reqs |-> IF i = 1 THEN [NoProp EXCEPT !.st = "Queued"] ELSE NoProp],
               ws |-> [i \in Reqs |-> NoWs], bad |-> [i \in Reqs |-> "no"],
               op |-> "init", id |-> 0, by |-> "-", n |-> 0, ord |-> FALSE, conf |-> "-", own |-> "-"]>>
  (* With cleanup, a stray branch may already exist beside the queued request; "?": its task is unknown. *)
  /\ \E x \in {"-"} \cup (IF "cleanup" \in Ops THEN {"A","?"} ELSE {}) :
       plog = <<[plan |-> [i \in Reqs |-> IF i = 1 THEN [task |-> x, n |-> 0] ELSE NoPlan],
                 op |-> "init", id |-> 0, by |-> "-", n |-> 0, conf |-> "-", st |-> "-"]>>
  /\ approach \in [{"A","B"} -> Ops \cap {"pickA","pickS"}]
  /\ seen = [s \in Sessions |-> 1] /\ pseen = [s \in Sessions |-> 1]
  /\ pc = [s \in Sessions |-> "idle"]
  /\ cand = [s \in Sessions |-> NoCand]
  /\ work = [s \in Sessions |-> NoWork]
  /\ chg = 0 /\ faults = 0 /\ bads = 0 /\ reused = {} /\ reported = {}

(* What reading the tip does to local work: an ended attempt gives it up      *)
(* (kept unlanded, reported); on hold or in conflict it is kept but stopped.  *)
AfterReading(w) ==
  IF w.id = 0 THEN w
  ELSE IF Now.ws[w.id].st \in Ended THEN NoWork
  ELSE IF Now.bad[w.id] # "no" \/ (Now.ws[w.id].st = "Paused" /\ On("resume-before-work")) THEN [w EXCEPT !.on = FALSE]
  ELSE w
Observe(s) ==
  /\ pc[s] = "idle" /\ (seen[s] < Tip \/ pseen[s] < Len(plog))
  /\ seen' = [seen EXCEPT ![s] = Tip] /\ pseen' = [pseen EXCEPT ![s] = Len(plog)]
  /\ work' = [work EXCEPT ![s] = AfterReading(@)]
  /\ UNCHANGED <<hist, plog, approach, pc, cand, chg, faults, bads, reused, reported>>

(* Local work under a claim read from the ref; several sessions of the task   *)
(* may work at once (sessions-of-one-task).                                   *)
StartWork(s) ==
  /\ ~work[s].on
  /\ \/ /\ pc[s] = "idle"
        /\ \E id \in Reqs :
             /\ work[s].id \in {0, id}
             /\ Snap(s).ws[id].task = TaskOf(s) /\ Snap(s).bad[id] = "no"
             /\ Snap(s).ws[id].st \in (IF On("resume-before-work") THEN {"Active"} ELSE Taken)
             /\ work' = [work EXCEPT ![s] = [id |-> id, tip |-> seen[s], on |-> TRUE]]
     \/ /\ pc[s] = "prepared"                                     \* only when provisional-candidate is off
        /\ \/ ~On("provisional-candidate") /\ cand[s].op = "pickA"
           \/ ~On("provisional-candidate:resume") /\ cand[s].op = "resume"
        /\ work' = [work EXCEPT ![s] = [id |-> cand[s].id, tip |-> seen[s], on |-> TRUE]]
  /\ UNCHANGED <<hist, plog, approach, seen, pseen, pc, cand, chg, faults, bads, reused, reported>>

(* Prepare a candidate. ord: the user ordered or decided this change. An own  *)
(* pause, pickup, landing and so on need no order.                            *)
NeedsOrder(s, op, id) == op \in UserOnly \/ Foreign(Owner(Snap(s), PSnap(s), id), op, TaskOf(s))
Prepare(s, op) ==
  /\ op \in Ops /\ pc[s] = "idle" /\ chg < MaxChg
  /\ \E id \in Reqs, ord \in BOOLEAN :
       /\ op \in LandOps => work[s].id = id
       /\ Legal(Snap(s), PSnap(s), op, id, TaskOf(s))
       /\ ord => NeedsOrder(s, op, id)
       /\ NeedsOrder(s, op, id) /\ On("user-order") => ord
       /\ cand' = [cand EXCEPT ![s] = [op |-> op, id |-> id, n |-> chg + 1, base |-> seen[s],
                                       pbase |-> pseen[s], ord |-> ord, conf |-> "-"]]
  /\ chg' = chg + 1
  /\ pc' = [pc EXCEPT ![s] = "prepared"]
  /\ work' = [work EXCEPT ![s] = NoWork]
  /\ UNCHANGED <<hist, plog, approach, seen, pseen, faults, bads, reused, reported>>

(* The confirmation a candidate still needs: the current owner shown to the   *)
(* user (ordered-change), or the approval of a repair (approved-repair) or of *)
(* a removal of another task's leftover branch (leftover-branch).             *)
Asked(s) == LET c == cand[s]  o == Owner(hist[c.base], plog[c.pbase].plan, c.id) IN
  IF c.op \in Repairs THEN IF On("approved-repair") THEN "approved" ELSE "-"
  ELSE IF c.op = "cleanup" THEN IF On("leftover-branch") /\ plog[c.pbase].plan[c.id].task # TaskOf(s) THEN "approved" ELSE "-"
  ELSE IF On("ordered-change") /\ Foreign(o, c.op, TaskOf(s)) THEN o ELSE "-"
NeedsConfirm(s) == pc[s] = "prepared" /\ Asked(s) # "-" /\ cand[s].conf # Asked(s)
Confirm(s) ==
  /\ NeedsConfirm(s)
  /\ cand' = [cand EXCEPT ![s].conf = Asked(s)]
  /\ UNCHANGED <<hist, plog, approach, seen, pseen, pc, work, chg, faults, bads, reused, reported>>
Finish(s) == /\ pc' = [pc EXCEPT ![s] = "idle"] /\ cand' = [cand EXCEPT ![s] = NoCand]
             /\ UNCHANGED <<hist, plog, approach, seen, pseen, work, chg, faults, bads>>
Decline(s) == /\ NeedsConfirm(s)
              /\ reported' = reported \cup {cand[s].n} /\ UNCHANGED reused
              /\ Finish(s)

(* single-publication: conditional on the observed integration tip.           *)
(* landing-check: the check holds for the tip the work merges onto.           *)
(* draft-claim: only the first publication of a plan branch succeeds.         *)
Conditional(op) == IF op = "land" THEN On("landing-check") ELSE On("single-publication")
Passes(s) == LET c == cand[s] IN
  /\ Conditional(c.op) => c.base = Tip
  /\ c.op = "claim" /\ On("draft-claim") => PNow[c.id].task = "-"
  /\ c.op = "release" => PNow[c.id].task = TaskOf(s)
  /\ c.op = "cleanup" => PNow[c.id] = plog[c.pbase].plan[c.id]
  /\ c.op = "reclass" /\ PlanCheck = "both" => plog[c.pbase].plan = PNow
Ready(s)  == pc[s] = "prepared" /\ ~NeedsConfirm(s)
Commit(s) == LET c == cand[s]  t == TaskOf(s)  r == Apply(Now, c.op, c.id, t) IN
  /\ Ready(s) /\ Passes(s)
  /\ IF c.op \in PlanOps
     THEN /\ plog' = Append(plog, [plan |-> [PNow EXCEPT ![c.id] = IF c.op = "claim" THEN [task |-> t, n |-> c.n] ELSE NoPlan],
                                   op |-> c.op, id |-> c.id, by |-> s, n |-> c.n, conf |-> c.conf,
                                   st |-> Now.prop[c.id].st])
          /\ UNCHANGED hist
     ELSE /\ hist' = Append(hist, [prop |-> r.prop, ws |-> r.ws,
                                   bad |-> IF c.op \in Repairs THEN [Now.bad EXCEPT ![c.id] = "no"] ELSE Now.bad,
                                   op |-> c.op, id |-> c.id, by |-> s, n |-> c.n, ord |-> c.ord, conf |-> c.conf,
                                   own |-> Owner(Now, PNow, c.id)])
          /\ UNCHANGED plog
PublishAcked(s) ==
  /\ Commit(s)
  /\ seen'  = [seen EXCEPT ![s] = IF cand[s].op \in PlanOps THEN @ ELSE Tip + 1]
  /\ pseen' = [pseen EXCEPT ![s] = IF cand[s].op \in PlanOps THEN Len(plog) + 1 ELSE @]
  /\ pc' = [pc EXCEPT ![s] = "idle"] /\ cand' = [cand EXCEPT ![s] = NoCand] /\ work' = [work EXCEPT ![s] = NoWork]
  /\ UNCHANGED <<approach, chg, faults, bads, reused, reported>>
PublishAckLost(s) ==
  /\ faults < MaxFaults /\ Commit(s)
  /\ faults' = faults + 1 /\ pc' = [pc EXCEPT ![s] = "retry"] /\ work' = [work EXCEPT ![s] = NoWork]
  /\ UNCHANGED <<approach, seen, pseen, cand, chg, bads, reused, reported>>
PublishRejected(s) ==
  /\ Ready(s) /\ ~Passes(s)
  /\ pc' = [pc EXCEPT ![s] = "retry"] /\ work' = [work EXCEPT ![s] = NoWork]
  /\ UNCHANGED <<hist, plog, approach, seen, pseen, cand, chg, faults, bads, reused, reported>>

Crash(s) ==
  /\ faults < MaxFaults /\ pc[s] \in {"prepared","retry"}
  /\ faults' = faults + 1 /\ pc' = [pc EXCEPT ![s] = "down"] /\ work' = [work EXCEPT ![s] = NoWork]
  /\ UNCHANGED <<hist, plog, approach, seen, pseen, cand, chg, bads, reused, reported>>
Restart(s) ==
  /\ pc[s] = "down" /\ pc' = [pc EXCEPT ![s] = "retry"]
  /\ UNCHANGED <<hist, plog, approach, seen, pseen, cand, work, chg, faults, bads, reused, reported>>

(* Outside the rules: a published edit makes a record contradictory. The      *)
(* state before it stays known from the history. "disputed": the evidence     *)
(* leaves open whether the attempt ended.                                     *)
Contradict ==
  /\ bads < MaxBad
  /\ \E id \in Reqs, k \in {"plain"} \cup (IF "repairLive" \in Ops THEN {"disputed"} ELSE {}) :
       /\ Now.bad[id] = "no" /\ Now.ws[id].st # "None"
       /\ hist' = Append(hist, [Now EXCEPT !.bad = [@ EXCEPT ![id] = k], !.op = "corrupt", !.id = id, !.by = "-",
                                !.n = 100 + bads, !.ord = FALSE, !.conf = "-", !.own = Owner(Now, PNow, id)])
  /\ bads' = bads + 1
  /\ UNCHANGED <<plog, approach, seen, pseen, pc, cand, work, chg, faults, reused, reported>>

RetryObserve(s) ==
  /\ pc[s] = "retry"
  /\ seen' = [seen EXCEPT ![s] = Tip] /\ pseen' = [pseen EXCEPT ![s] = Len(plog)]
  /\ pc' = [pc EXCEPT ![s] = "decide"]
  /\ UNCHANGED <<hist, plog, approach, cand, work, chg, faults, bads, reused, reported>>
(* retry-reuses: recognized by the identifier n in the visible history. A     *)
(* deleted plan branch leaves no history to read.                             *)
Landed(s) == /\ On("retry-reuses")
             /\ IF cand[s].op \in PlanOps THEN PSnap(s)[cand[s].id].n = cand[s].n
                ELSE \E i \in 1..seen[s] : i > seen[s] - Depth /\ hist[i].n = cand[s].n
(* A removed plan branch leaves no trace, so a claim can never be shown to be missing. *)
Truncated(s)  == cand[s].op \in PlanOps \/ seen[s] > Depth
MayRebuild(s) == /\ Legal(Snap(s), PSnap(s), cand[s].op, cand[s].id, TaskOf(s))
                 /\ NeedsOrder(s, cand[s].op, cand[s].id) /\ On("user-order") => cand[s].ord
                 /\ ~(Truncated(s) /\ ShallowRetry = "report")
RetryReuse(s) ==
  /\ pc[s] = "decide" /\ Landed(s)
  /\ reused' = reused \cup {cand[s].n} /\ UNCHANGED reported
  /\ Finish(s)
RetryRebuild(s) ==                                                              \* retry-rebuilds
  /\ pc[s] = "decide" /\ ~Landed(s) /\ MayRebuild(s)
  /\ cand' = [cand EXCEPT ![s].base = seen[s], ![s].pbase = pseen[s]] /\ pc' = [pc EXCEPT ![s] = "prepared"]
  /\ UNCHANGED <<hist, plog, approach, seen, pseen, work, chg, faults, bads, reused, reported>>
RetryReport(s) ==                                                               \* reported-refusal, landing-check
  /\ pc[s] = "decide" /\ ~Landed(s) /\ ~MayRebuild(s)
  /\ reported' = reported \cup {cand[s].n} /\ UNCHANGED reused
  /\ Finish(s)
RetrySilent(s) ==                                                               \* only when reported-refusal is off
  /\ ~On("reported-refusal")
  /\ pc[s] = "decide" /\ ~Landed(s) /\ ~MayRebuild(s)
  /\ Owner(Snap(s), PSnap(s), cand[s].id) \in {"-", TaskOf(s)}                  \* else competing-claim reports
  /\ UNCHANGED <<reused, reported>>
  /\ Finish(s)

Next == \/ Contradict
        \/ \E s \in Sessions :
             \/ Observe(s) \/ StartWork(s)
             \/ \E op \in Ops : Prepare(s, op)
             \/ Confirm(s) \/ Decline(s)
             \/ PublishAcked(s) \/ PublishAckLost(s) \/ PublishRejected(s)
             \/ Crash(s) \/ Restart(s)
             \/ RetryObserve(s) \/ RetryReuse(s) \/ RetryRebuild(s) \/ RetryReport(s) \/ RetrySilent(s)

(* Fairness (assumed, no rule demands it): a crashed session restarts, a      *)
(* retry goes on, a ready candidate is sent, and the user answers.            *)
Fair == \A s \in Sessions :
  /\ WF_vars(Restart(s)) /\ WF_vars(RetryObserve(s))
  /\ WF_vars(RetryReuse(s) \/ RetryRebuild(s) \/ RetryReport(s) \/ RetrySilent(s))
  /\ WF_vars(Confirm(s) \/ Decline(s))
  /\ WF_vars(PublishAcked(s) \/ PublishAckLost(s) \/ PublishRejected(s))
Spec     == Init /\ [][Next]_vars
FairSpec == Spec /\ Fair

----------------------------------------------------------------------------
(* Both logs only grow, so every earlier position was checked as a state of   *)
(* its own. Properties of the history look at the newest commit.              *)
Last == Tip > 1
Was  == hist[Tip-1]
PLast == Len(plog) > 1
PWas  == plog[Len(plog)-1].plan
PNew  == plog[Len(plog)]

TypeOK == /\ \A s \in Sessions : seen[s] \in 1..Tip /\ pseen[s] \in 1..Len(plog) /\ work[s].id \in 0..MaxReq
          /\ chg \in 0..MaxChg /\ faults \in 0..MaxFaults

(* one-owner: one live record over the request and its successors, or none    *)
(* and one terminal end.                                                      *)
OneOwner ==
  LET live == Cardinality({i \in Reqs : Now.prop[i].st \in {"Queued","Draft"}})
              + Cardinality({i \in Reqs : Now.ws[i].st \in Taken})
      done == Cardinality({i \in Reqs : Now.prop[i].st = "Disposed"})
              + Cardinality({i \in Reqs : Now.ws[i].st = "Completed" \/ (Now.ws[i].st = "Returned" /\ Now.ws[i].dropped)})
  IN live = 1 \/ (live = 0 /\ done = 1)
(* one-owner, competing-claim, draft-claim: a workspace keeps its task; a     *)
(* draft changes hands only after its plan branch is gone.                    *)
ClaimKept ==
  /\ Last => \A r \in Reqs : Was.ws[r].st # "None" => Now.ws[r].task = Was.ws[r].task
  /\ PLast => \A r \in Reqs : PWas[r].task # "-" => PNew.plan[r].task \in {"-", PWas[r].task}

(* disputed-end: the user found that this attempt never ended                 *)
FoundLive(r) == Now.op = "repairLive" /\ Now.id = r /\ Was.bad[r] = "disputed" /\ Now.conf = "approved"
(* no-reopening, approved-repair *)
NoReopening == Last => \A r \in Reqs : Was.ws[r].st \in Ended /\ ~FoundLive(r) => Now.ws[r].st \in Ended
(* unchanged-history; an approved repair changes only the contradiction       *)
UnchangedHistory == Last => \A r \in Reqs : Was.ws[r].st \in Ended /\ ~FoundLive(r) => Now.ws[r] = Was.ws[r]

(* conflicting-evidence: only a repair touches a conflicting record.          *)
OnlyRepairInConflict == Last /\ Now.op \notin {"corrupt"} => (Was.bad[Now.id] # "no" => Now.op \in Repairs)
(* approved-repair *)
RepairApproved == Now.op \in Repairs => Now.conf = "approved"
(* leftover-branch: only a branch that claims no draft is removed this way,   *)
(* and another task's only with approval                                      *)
LeftoverOnly    == PNew.op = "cleanup" => PNew.st # "Draft"
CleanupApproved == PNew.op = "cleanup" => PWas[PNew.id].task = TaskOf(PNew.by) \/ PNew.conf = "approved"
(* unclaimed-before-change: no request is taken beside a stray branch         *)
NoBranchBesideWork == \A r \in Reqs : Now.ws[r].st # "None" => PNow[r].task = "-"

(* provisional-candidate *)
NoCandidateWork == \A s \in Sessions : work[s].on =>
  LET w == hist[work[s].tip].ws[work[s].id] IN
  w.task = TaskOf(s) /\ w.st \in (IF On("resume-before-work") THEN {"Active"} ELSE Taken)

(* one-successor, drop-of-taken-work *)
OneSuccessor == \A r \in Reqs : Now.ws[r].st = "Returned" =>
  LET q == {i \in Reqs : Now.prop[i].origin = r} IN
  IF Now.ws[r].dropped THEN q = {} /\ Now.ws[r].succ = 0 ELSE q = {Now.ws[r].succ}

(* retry-reuses, on the integration ref and on the plan branch                *)
AtMostOnce      == \A i \in 1..(Tip-1) : hist[i].n # Now.n
AtMostOncePlan  == \A i \in 1..(Len(plog)-1) : plog[i].n # PNew.n

(* landing-check: judged by the ref as it was when the work landed.           *)
NoLandOnEnded == Now.op \in LandOps => Was.ws[Now.id].st \notin Ended

(* resume-before-work, judged by the ref itself and not by what a session read *)
NothingLandsWhilePaused == Now.op \in LandOps \cup {"complete"} => Was.ws[Now.id].st # "Paused"
NoWorkAfterReadingPause == \A s \in Sessions : work[s].on => Snap(s).ws[work[s].id].st # "Paused"
NoWorkWhilePaused       == \A s \in Sessions : work[s].on => Now.ws[work[s].id].st # "Paused"

(* explicit-return, authorized-disposition, ordered-change: a user's order    *)
Ordered == (Now.op \in UserOnly \/ (Now.id # 0 /\ Now.by # "-" /\ Foreign(Now.own, Now.op, TaskOf(Now.by)))) => Now.ord
(* ordered-change: confirmed for the owner at that moment                     *)
OrderedConfirmed == (Now.by # "-" /\ Foreign(Now.own, Now.op, TaskOf(Now.by))) => Now.conf = Now.own
(* ordered-change, competing-claim: work, landing, completion and resume stay *)
(* with the owning task                                                       *)
WorkStaysWithOwner == Now.op \in LandOps \cup {"complete","resume"} => Was.ws[Now.id].task = TaskOf(Now.by)

(* no-forced-ref, other-checkouts: true by construction                       *)
NoForcedRef == [][Len(hist') >= Len(hist) /\ SubSeq(hist', 1, Len(hist)) = hist]_vars
OtherCheckouts == [][\E s \in Sessions : \A o \in Sessions \ {s} : seen'[o] = seen[o] /\ cand'[o] = cand[o]]_vars

(* reported-refusal, competing-claim, landing-check, unknown-outcome          *)
Interrupted(n) == \E s \in Sessions : cand[s].n = n /\ pc[s] \in {"down","retry","decide"}
Settled(n) == \/ n \in reused \cup reported
              \/ \E i \in 1..Tip : hist[i].n = n
              \/ \E i \in 1..Len(plog) : plog[i].n = n
InterruptedSettles == \A n \in 1..MaxChg : Interrupted(n) ~> Settled(n)

(* Probes: expected to fail; they show that a situation is reachable.         *)
ProbeLocalWorkOnEnded == \A s \in Sessions : work[s].on => Now.ws[work[s].id].st \notin Ended
ProbeLandingRefused == \A s \in Sessions :
  ~(pc[s] = "decide" /\ cand[s].op \in LandOps /\ ~Landed(s) /\ Snap(s).ws[cand[s].id].st \in Ended)
ProbeReclaimed == ~\E i, j \in 1..Len(plog) : i < j /\ plog[i].op = "claim" /\ plog[j].op = "claim"
                                               /\ TaskOf(plog[i].by) # TaskOf(plog[j].by)
ProbeRepairedEnded == ~(Now.op = "repair" /\ Now.ws[Now.id].st \in Ended)
ProbeHeldWorkLands == ~(Now.op = "land" /\ \E i \in 1..Tip : hist[i].op = "pause")
ProbeFoundLive       == Now.op # "repairLive"
ProbeStrayRemoved    == ~(PNew.op = "cleanup" /\ PNew.st = "Queued" /\ Now.ws[1].st = "Active")
ProbeLeftoverRemoved == ~(PNew.op = "cleanup" /\ PNew.st = "Disposed")
ProbeLandDone      == Now.op # "landDone"
ProbeForeignPause  == ~(Now.op = "pause" /\ Foreign(Now.own, "pause", TaskOf(Now.by)))
=============================================================================
