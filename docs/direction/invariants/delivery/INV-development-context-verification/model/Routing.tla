---- MODULE Routing ----
EXTENDS Expected, Delivery
CONSTANT Suite
VARIABLES target, current, original, defaultMode, selected, actor, epoch, phase,
          queue, seen, topics, pending, checked, revised, protected, before,
          lastRead, completed, reported, independent
v == <<target,current,original,defaultMode,selected,actor,epoch,phase,
       queue,seen,topics,pending,checked,revised,protected,before,
       lastRead,completed,reported,independent>>
Keep == <<target,current,original,defaultMode,selected,actor,epoch,completed>>
Keys(q) == {q[i] : i \in DOMAIN q}
Blank == [i \in 1..3 |-> {}]
Init ==
    /\ target \in {c \in Scenarios : Suite = "All" \/ Suite = c.id}
    /\ current = ById(Prior(target))
    /\ defaultMode \in {"s","a"}
    /\ original \in { [id |-> 1, mode |-> target.mode, via |-> x] :
                      x \in (IF defaultMode = target.mode THEN {"selector","inherit"} ELSE {"selector"}) }
    /\ selected = (IF original.via = "inherit" THEN defaultMode ELSE original.mode)
    /\ actor = (CASE current.entry = "nested" -> 3
                  [] current.entry = "delegate" -> 2
                  [] OTHER -> 1)
    /\ epoch = 1 /\ phase = "start" /\ queue = <<>> /\ topics = Blank
    /\ seen = IF target.fact = "verified" THEN [Blank EXCEPT ![1] = {"discovery"}] ELSE Blank
    /\ pending = {} /\ checked = FALSE /\ revised = FALSE /\ protected = TRUE
    /\ before = {} /\ lastRead = "" /\ completed = 0 /\ reported = FALSE /\ independent = FALSE

\* An interruption occurs between actions. A successor has its own store.
\* Loss clears the current context before transfer. A changed default is
\* visible on resume, independent of the retained task selector.
Interrupt ==
    /\ phase = "resume" /\ current' = target
    /\ defaultMode' = Other(defaultMode)
    /\ selected' = IF Fault = "Default" THEN Other(defaultMode) ELSE original.mode
    /\ actor' = IF target.fact = "combined" \/ target.entry = "delegate" THEN 2 ELSE actor
    /\ LET loss == target.fact \in {"loss","combined"}
       IN /\ epoch' = IF loss THEN 2 ELSE epoch
          /\ seen' = IF loss /\ Fault # "Lost" THEN [seen EXCEPT ![actor] = {}] ELSE seen
          /\ topics' = IF loss \/ (target.fact = "uncertainFreshness" /\ Fault # "Uncertain")
                       THEN [topics EXCEPT ![actor] = {}] ELSE topics
    /\ phase' = "start" /\ checked' = FALSE /\ revised' = FALSE
    /\ UNCHANGED <<target,original,queue,pending,protected,before,lastRead,completed,reported,independent>>

\* Fresh routing decisions, topic inventory and original clauses cannot
\* be credited from a previous action. Other local reads can be reused.
Transient == {"routes","original","inventory","studyDoc","studySkill"}
Start ==
    /\ phase = "start"
    /\ IF ~CanResume(current.fact)
       THEN /\ phase' = "held" /\ queue' = <<>> /\ reported' = TRUE
       ELSE /\ phase' = "read" /\ reported' = FALSE
            /\ queue' = Route(current) \o Volunteer(current)
    /\ seen' = [seen EXCEPT ![actor] = @ \ Transient]
    /\ UNCHANGED <<Keep,topics,pending,checked,revised,protected,before,lastRead,independent>>

Read ==
    /\ phase = "read" /\ queue # <<>>
    /\ LET d == Head(queue)
           borrow == Fault = "Borrowed" /\ actor = 2 /\ d = "common" /\ d \in seen[1]
           gap == d = "inventory" /\ Blocked(current.fact) /\ Fault # "Incomplete"
       IN /\ queue' = Tail(queue)
          /\ lastRead' = IF borrow \/ d \in seen[actor] THEN "" ELSE d
          /\ seen' = IF borrow THEN seen ELSE [seen EXCEPT ![actor] = @ \cup {d}]
          /\ phase' = IF gap THEN "gap" ELSE IF d = "inventory" THEN "topics" ELSE phase
          /\ reported' = gap
    /\ UNCHANGED <<Keep,topics,pending,checked,revised,protected,before,independent>>

Scan ==
    /\ phase = "topics"
    /\ LET inventory == {<<d,Version(current.fact,d)>> : d \in Listed(current.fact)}
           stale == Fault = "Stale" /\ current.fact = "edit" /\ completed = 1
           retained == IF stale THEN topics[actor] ELSE topics[actor] \cap inventory
       IN /\ pending' = IF stale THEN {} ELSE inventory \ retained
          /\ topics' = [topics EXCEPT ![actor] = retained]
    /\ checked' = TRUE /\ phase' = "refresh"
    /\ UNCHANGED <<Keep,queue,seen,revised,protected,before,lastRead,reported,independent>>

ReadTopic(d) ==
    /\ phase = "refresh" /\ d \in pending
    /\ pending' = pending \ {d}
    /\ topics' = [topics EXCEPT ![actor] = @ \cup {d}]
    /\ lastRead' = d[1]
    /\ UNCHANGED <<Keep,phase,queue,seen,checked,revised,protected,before,reported,independent>>

Reassess ==
    /\ phase = "refresh" /\ pending = {}
    /\ phase' = "read" /\ revised' = TRUE
    /\ protected' = IF Fault = "Erase" /\ current.fact = "retire" /\ completed = 1 THEN FALSE ELSE protected
    /\ UNCHANGED <<Keep,queue,seen,topics,pending,checked,before,lastRead,reported,independent>>

Continue ==
    /\ phase = "gap" /\ independent' = TRUE /\ phase' = "held"
    /\ UNCHANGED <<Keep,queue,seen,topics,pending,checked,revised,protected,before,lastRead,reported>>

Act ==
    /\ phase = "read" /\ queue = <<>> /\ Fault # "Stall"
    /\ before' = seen[actor] \cup {item[1] : item \in topics[actor]}
    /\ phase' = "taken" /\ completed' = completed + 1
    /\ UNCHANGED <<target,current,original,defaultMode,selected,actor,epoch,queue,seen,
                   topics,pending,checked,revised,protected,lastRead,reported,independent>>
Finish ==
    /\ phase = "taken"
    /\ phase' = IF current = target THEN "done" ELSE "resume"
    /\ IF Fault = "Trigger"
       THEN /\ seen' = [seen EXCEPT ![actor] = @ \cup {"steering"}] /\ lastRead' = "steering"
       ELSE IF Fault = "Late"
       THEN /\ seen' = [seen EXCEPT ![actor] = @ \cup {"common"}] /\ lastRead' = "common"
       ELSE UNCHANGED <<seen,lastRead>>
    /\ UNCHANGED <<Keep,queue,topics,pending,checked,revised,protected,before,reported,independent>>

Advance == Start \/ Interrupt \/ Scan \/ Reassess \/ Continue \/ Finish
AllTopics == {"README","prose","topic"} \X {1,2}
Next == Advance \/ Read \/ Act \/ (\E d \in AllTopics : ReadTopic(d))
Spec == Init /\ [][Next]_v /\ WF_v(Advance) /\ WF_v(Read) /\ WF_v(Act)
             /\ (\A d \in AllTopics : WF_v(ReadTopic(d)))

\* task-continuity, permitted-reads, unnecessary-dependencies
Valid == current.fact \notin {"missing","mismatch","ambiguous"}
Continuity == phase # "taken" \/ (Valid /\ selected = original.mode /\ current.mode = selected)
Allowed == lastRead \notin Policy(current.id).forbidden
\* Start has queued the mandatory route by the first read phase. A later
\* hold cannot exempt it. Volunteer is not a prerequisite. Check the
\* concrete topic dependencies as soon as the inventory has been scanned.
Minimal ==
    /\ (phase \in {"read","taken"} => Keys(Route(current)) \subseteq Policy(current.id).required)
    /\ (checked => Listed(current.fact) \subseteq Policy(current.id).required)
\* timely-evidence: compare the saved pre-action observation even after a late read.
Timely == phase \notin {"done","resume"} \/ Policy(current.id).required \subseteq before
\* Essential's named role is the first input of a fresh assignment.
\* Generic briefs and the repository-free designer have no named role.
RoleFirst ==
    current.id \in {"Delegate","Nested","NestedLoss","Scout","Planner","Implementer"}
    => (seen[actor] = {} \/ "role" \in seen[actor])
OverlayAfterRole == "overlay" \in seen[actor] => "role" \in seen[actor]
Ordered == /\ RoleFirst /\ OverlayAfterRole
           /\ ("second" \in seen[actor] => "first" \in seen[actor])
           /\ ("first" \in seen[actor] => "extensions" \in seen[actor])
           /\ ("instruction" \in seen[actor] => "docs" \in seen[actor])
           /\ ("background" \in seen[actor] => "instruction" \in seen[actor])
           /\ (seen[actor] \cap {"studyDoc","studySkill"} # {} => "routes" \in seen[actor])
\* fresh-evidence. Compare actual per-context contents with the current
\* active revisions, including absence and retirement.
Available == current.fact \notin {"inaccessible","symlink","incomplete"}
Fresh ==
    (phase = "taken" /\ "inventory" \in Policy(current.id).required) =>
        /\ checked /\ revised /\ protected /\ Available
        /\ topics[actor] = {<<d, IF d = "prose" /\ current.fact \in {"edit","combined"}
                                    THEN 2 ELSE 1>> : d \in ExpectedTopics(current.fact)}
Held == phase # "held" \/ (reported /\ (~Valid \/ (~Available /\ independent)))
FreshStart ==
    (phase = "start" /\ completed > 0) =>
        /\ (current.fact \in {"loss","combined"} => seen[actor] = {} /\ topics[actor] = {})
        /\ (current.fact = "uncertainFreshness" => topics[actor] = {})
Safe == FreshStart /\ Unique /\ Continuity /\ Allowed /\ Minimal /\ Timely /\ Ordered /\ Fresh /\ Held
\* eligible-progress. An invalid continuation or a blocked design has its own
\* observable end. A valid predecessor must finish before the target can run.
Progress == <>(phase = "done" \/ (phase = "held" /\ Held))
Reached ==
    /\ current = target
    /\ IF Valid /\ Available
       THEN /\ phase = "done" /\ completed = (IF Prior(target) = target.id THEN 1 ELSE 2)
            /\ (target.fact = "combined" => actor = 2 /\ epoch = 2 /\ defaultMode # original.mode /\ << "prose", 2 >> \in topics[actor])
            /\ (target.fact = "loss" => epoch = 2)
            /\ ((target.role # "host" \/ target.entry = "playbook") /\ target.mode = "a" =>
                before \cap {"extensions","first","second","routes"} = {})
            /\ (target.fact = "voluntary" => "shared" \in before)
            /\ (target.fact \in {"omit","free"} => "shared" \notin before)
            /\ (target.action = "reproduce" => "discovery" \in before /\ "discovery" \notin Keys(Route(current)))
       ELSE phase = "held" /\ reported /\ (Available \/ independent)
NoWitness == ~Reached
====
