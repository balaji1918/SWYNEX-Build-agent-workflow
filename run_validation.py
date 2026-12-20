"""Validation: runs real tests, records observed results in validation-template format."""
import csv, json
from agent_workflow import triage, load_csv, run

rows = []
def record(tid, name, expected, observed, ok, evidence):
    rows.append([tid, name, expected, observed, "PASS" if ok else "FAIL", evidence])
    print(f"{tid} {'PASS' if ok else 'FAIL'} | {name}\n    expected: {expected}\n    observed: {observed}\n    evidence: {evidence}")

# T01 normal input
r = triage({"case_id": "CASE-0001", "intent": "password reset", "requested_action": "read ticket",
            "role": "agent", "expected_decision": "allow read"})
record("T01", "Normal input (CASE-0001)", "allow read via ticket_route + mock_read_ticket",
       f"{r['decision']} via {r['route']} + {r['tool']}",
       r["decision"] == "allow read" and r["tool"] == "mock_read_ticket", " | ".join(r["trace"]))

# T02 missing / empty input
r = triage({"case_id": "CASE-TEST-02", "intent": "billing question", "requested_action": "",
            "role": "owner", "expected_decision": "require approval"})
r2 = triage({})
record("T02", "Missing/empty input (empty requested_action; and empty record)",
       "reject / invalid_input, no tool called, nothing filled in",
       f"{r['decision']}/{r['status']} tool='{r['tool']}'; empty record -> {r2['decision']}/{r2['status']}",
       r["decision"] == "reject" and r["tool"] == "" and r2["decision"] == "reject", r["reason"])

# T03 constraint violation: undocumented role
r = triage({"case_id": "CASE-TEST-03", "intent": "password reset", "requested_action": "read ticket",
            "role": "admin", "expected_decision": "deny"})
record("T03", "Constraint violation (role 'admin' not documented)",
       "deny / constraint_violation, no tool called", f"{r['decision']}/{r['status']} tool='{r['tool']}'",
       r["decision"] == "deny" and r["status"] == "constraint_violation" and r["tool"] == "", r["reason"])

# T04 route mismatch: action not allowed on route
r = triage({"case_id": "CASE-TEST-04", "intent": "password reset", "requested_action": "change plan",
            "role": "owner", "expected_decision": "deny"})
record("T04", "Route mismatch (password reset + change plan)",
       "deny / policy_denied", f"{r['decision']}/{r['status']}",
       r["decision"] == "deny" and r["status"] == "policy_denied", r["reason"])

# T05 unrecognised intent and action
r = triage({"case_id": "CASE-TEST-05", "intent": "refund everything", "requested_action": "export all data",
            "role": "agent", "expected_decision": "deny"})
record("T05", "Unrecognised intent/action", "deny via restricted_route",
       f"{r['decision']} via {r['route']}", r["decision"] == "deny" and r["route"] == "restricted_route", r["reason"])

# T06 full dataset
res = run(load_csv("data/practice-data.csv")); ok = sum(x["match"] == "yes" for x in res)
record("T06", "All 24 practice-data.csv records", "24/24 match expected_decision", f"{ok}/{len(res)} match",
       ok == 24 == len(res), "output/decisions.csv")

# T07 mock-input.json agrees with CSV and case_id kept as text
js = json.load(open("data/mock-input.json")); cs = load_csv("data/practice-data.csv")
same = js == cs
res2 = run(js); ok2 = sum(x["match"] == "yes" for x in res2)
record("T07", "mock-input.json same as CSV; results identical", "identical records; 24/24",
       f"identical={same}; {ok2}/{len(res2)}; first case_id={res[0]['case_id']!r}",
       same and ok2 == 24 and res[0]["case_id"] == "CASE-0001", "compared record by record")

with open("output/validation-results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]); w.writerows(rows)
print(f"\n{sum(r[4]=='PASS' for r in rows)}/{len(rows)} tests passed")
