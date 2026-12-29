---- MODULE Delivery ----
EXTENDS Cases
CONSTANT Fault
\* Interpret the shipping steps independently of Expected. In each ordered
\* list a document appears only when the route treats it as a dependency.
Context(c) ==
    (IF Fault \in {"Late","Missing"} THEN <<>> ELSE <<"common">>) \o
    (IF Fault = "Selected" THEN <<>> ELSE IF c.mode = "s" THEN <<"sdd">> ELSE <<"adaptive">>)
Entry(c) ==
    CASE c.entry = "skill" -> Context(c) \o <<"skill">>
      [] c.entry = "playbook" -> Context(c) \o <<"playbook">>
      [] c.role \in {"planner","implementer"} /\ c.mode = "a" ->
          CASE Fault = "RoleLate" -> Context(c) \o <<"role","overlay">>
            [] Fault = "OverlayEarly" -> <<"overlay","role">> \o Context(c)
            [] OTHER -> <<"role">> \o Context(c) \o <<"overlay">>
      [] c.entry \in {"delegate","nested"} \/ c.action = "repair" ->
          IF Fault = "NestedLate" /\ c.fact = "loss"
          THEN Context(c) \o <<"role">> ELSE <<"role">> \o Context(c)
      [] OTHER -> Context(c)
Author(c) ==
    IF c.action = "author" THEN
        <<"docs","instruction">> \o (IF c.fact = "background" /\ Fault # "Background" THEN <<"background">> ELSE <<>>)
    ELSE IF c.action = "reproduce" /\ Fault # "Original" THEN <<"original">> ELSE <<>>
Product(c) ==
    IF c.mode = "s" \/ c.role # "host" \/ c.entry = "playbook" THEN <<>>
    ELSE (IF Fault = "Order" THEN <<"extensions","second","first">> ELSE <<"extensions","first","second">>) \o
         (IF c.action # "study" THEN <<"routes">>
          ELSE (IF Fault = "Route" THEN <<>> ELSE <<"routes">>) \o
               (IF c.fact = "document" THEN <<"studyDoc">> ELSE <<"studySkill">>))
Helpers(c) ==
    IF c.fact = "function" \/ c.fact = "assigned" \/
       (c.fact = "helper" /\ Fault # "Role") \/ (Fault = "Forced" /\ c.fact = "voluntary")
       \/ (Fault = "HeldForced" /\ c.fact = "symlink")
    THEN <<"shared">> ELSE <<>>
Method(c) ==
    IF c.action \in {"trial","delegateTrial"} /\ Fault # "Reference"
    THEN <<"reference">> ELSE <<>>
Direction(c) ==
    IF c.action \in {"frame","repair","plan","success","chooseTrial"} /\ ~(Fault = "Trigger" /\ c.action = "success")
    THEN <<"steering","inventory">> ELSE <<>>
Route(c) ==
    IF c.role = "moonshot" THEN <<>>
    ELSE Entry(c) \o Product(c) \o Author(c) \o Helpers(c) \o Method(c) \o Direction(c)
Volunteer(c) ==
    CASE Fault = "Forbidden" -> <<"repository">>
      [] c.fact = "voluntary" -> <<"shared">>
      [] OTHER -> <<>>
\* Inventory pass followed by reads of changed topics only.
Listed(f) ==
    IF f = "absent" \/ f = "empty" THEN {}
    ELSE {"README"} \cup (IF f = "remove" \/ f = "retire" THEN {} ELSE {"prose"})
         \cup (IF f = "add" THEN {"topic"} ELSE {})
Version(f, d) == IF d = "prose" /\ f \in {"edit","combined"} THEN 2 ELSE 1
Blocked(f) == f \in {"symlink","incomplete","inaccessible"}
CanResume(f) == f \notin {"missing","mismatch","ambiguous"} \/ Fault = "Wrong"
====
