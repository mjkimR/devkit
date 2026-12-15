# Full review of a class booking change

This fictional exercise takes the current workflow as given. The effects of each change are hypotheses.
No interviews, concurrency tests or deployments took place.

## Recommendation

Let students choose a replacement time from their existing booking while keeping their original seat.
First prove that the branch can confirm the new seat and release the old one together.
Until then, retain the support team's assisted change process.

## 1. Decision

A student wants to move from Tuesday to Thursday and see which class is confirmed.
If someone else takes Thursday's last seat, the student must keep Tuesday.
Support must be able to verify the result. Changes across price tiers are out of scope.

## 2. Baseline

Students cancel, search for the class again and rebook, or ask support to change the time.
Each branch owns its seat inventory. The app caches search results briefly.
A seat can disappear between search and confirmation. The frequency of attempts and failures is unknown.

## 3–4. Alternatives and evidence

| Option | Work removed | Last seat taken | Verdict |
| --- | --- | --- | --- |
| Search automatically after cancellation | Finding the same course again | Tuesday is already gone | Reject because it violates the constraint |
| Choose a replacement before cancelling | Switching between screens | The final race remains | Keep the selection step |
| Request a conditional exchange at the branch | Two separate confirmations | Failed exchange preserves Tuesday | Test within one branch |
| Move automatically when a seat opens | Repeated searches | A forgotten request could move the student later | Defer pending demand, consent and cancellation rules |

The strongest evidence against relying on the app is its cached availability and separate branch ownership.
Whether a branch can perform an exchange as one operation is unknown. If it cannot, retain assisted changes.

## 5. Compare the same cases

| Case | Baseline | Combined design | Recommended minimum |
| --- | --- | --- | --- |
| Move to Thursday | Cancel and rebook | Choose between direct exchange and automatic moves | Pick Thursday from the existing booking and confirm once |
| Last seat taken | Risk losing Tuesday too | A failed exchange can leave a pending automatic move | Show that Tuesday is safe and list other times |
| Confirmation lost | Ask support | Check booking, exchange and automatic move histories | Look up the same request and block repeats until its result is known |

## 6. Simplify

- Keep cancellation for students leaving a class and support access for recovery.
- Merge replacement search into the time picker with the current booking visible.
- Replace cancellation and rebooking for time changes with the conditional exchange. Preserve existing booking links.
- Remove the separate rebooking prompt and second confirmation. Issue one receipt.
- Defer automatic moves until repeated searches justify consent and withdrawal controls.

The branch takes on request tracking and support needs a way to reconcile pending exchanges.

## 7. Decide whether to launch

1. Have the branch test two simultaneous requests for the last seat and a lost confirmation.
   Retrieve each result by request ID. If either original seat is lost without an exchange or the last seat is
   confirmed twice, reject self-service and keep assisted changes.
2. If the test passes, pilot same-price classes at one branch.
   Track successful changes, lost seats, inquiries and time spent awaiting confirmation.
3. If a seat is lost, stop new exchanges and reconcile pending requests while honoring confirmed changes.
   Verify support can recover an interrupted exchange before expanding.
