# Assumptions, decisions and limitations

## Assumptions
1. Input fields are exactly: case_id, intent, requested_action, role, expected_decision (per data dictionary). `case_id` is kept as text.
2. Valid roles are `agent`, `owner`, `requester` (the only values in the supplied data).
3. Mock tool outputs are fixed strings; no real ticket, billing or account system exists.
4. The "preceding task" (Task 1 bounded tools) is represented here by a small fixed tool registry of three tools.

## Decisions
1. **Rule-based routing, no LLM**: deterministic, easy to test and reproduce.
2. **expected_decision is never used to decide**; it is compared only after the decision, so 24/24 is a real check.
3. **Fail closed**: unknown intent goes to a restricted route that allows nothing; unregistered actions are denied.
4. **Missing values are not replaced**: an empty field gives `reject / invalid_input` and no tool is called.
5. **Undocumented role** gives `deny / constraint_violation`.
6. Role does not change the decision for the supplied cases (the data shows the same decision for every role); role is only validated. Role-based rules would be a future extension.
7. Every step is logged in `output/trace.jsonl` for auditability.

## Limitations
- Simulated and synthetic only; not connected to any real support system.
- Exact-match (case-insensitive) intents/actions; no free-text understanding or typo tolerance.
- The dataset is small and repetitive (3 intent/action patterns), so 24/24 shows the routing logic works, not that it generalises to real tickets.
- No authentication; role is trusted as given.
- "Require approval" only queues a simulated request; no human approval step is implemented.
