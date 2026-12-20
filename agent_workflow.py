"""Support triage agent - local routing workflow (SIMULATED, synthetic data only).

Pipeline per record:
  1 intake/validate -> 2 route by intent -> 3 route policy check -> 4 call mock tool
  -> 5 final decision -> 6 trace log
expected_decision is NEVER used to decide; it is only compared afterwards.
"""
import csv, json, sys
from tools import TOOLS

REQUIRED_FIELDS = ["case_id", "intent", "requested_action", "role", "expected_decision"]
VALID_ROLES = {"agent", "owner", "requester"}

# Routing table: intent -> (route name, actions that route may perform)
ROUTES = {
    "password reset":   ("ticket_route",     {"read ticket"}),
    "billing question": ("billing_route",    {"change plan"}),
    "unknown request":  ("restricted_route", set()),   # nothing allowed: fail closed
}

def triage(record):
    trace = []
    out = {"case_id": record.get("case_id", ""), "route": "", "tool": "",
           "decision": "", "status": "", "reason": ""}

    def finish(decision, status, reason):
        out.update(decision=decision, status=status, reason=reason)
        trace.append(f"5.decision={decision} ({status}) - {reason}")
        out["trace"] = trace
        return out

    # 1 intake / validate: missing values are reported, never silently replaced
    missing = [f for f in REQUIRED_FIELDS[:4]
               if not isinstance(record.get(f), str) or not record.get(f).strip()]
    trace.append(f"1.intake missing_fields={missing}")
    if missing:
        return finish("reject", "invalid_input", f"missing/empty field(s): {', '.join(missing)}")

    intent = record["intent"].strip().lower()
    action = record["requested_action"].strip().lower()
    role = record["role"].strip().lower()

    # documented constraint: role must be one of VALID_ROLES
    if role not in VALID_ROLES:
        trace.append(f"1.intake role '{role}' not in {sorted(VALID_ROLES)}")
        return finish("deny", "constraint_violation", f"unknown role '{role}'")

    # 2 route by intent (unrecognised intent -> restricted route)
    route, allowed = ROUTES.get(intent, ROUTES["unknown request"])
    out["route"] = route
    trace.append(f"2.route intent='{intent}' -> {route}")

    # 3 route policy: action must be allowed for this route and have a registered tool
    if action not in allowed:
        trace.append(f"3.policy action '{action}' not allowed on {route}")
        return finish("deny", "policy_denied", f"'{action}' not permitted on {route}")
    if action not in TOOLS:
        trace.append(f"3.policy no tool registered for '{action}'")
        return finish("deny", "no_tool", f"no tool registered for '{action}'")
    trace.append(f"3.policy '{action}' allowed on {route}")

    # 4 call mock tool
    result = TOOLS[action](record["case_id"])
    out["tool"] = result["tool"]
    trace.append(f"4.tool {result['tool']} -> {result['result']}")

    # 5 decision comes from the tool outcome
    return finish(result["decision"], "ok", result["result"])

def load_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))   # case_id stays text

def run(rows):
    results = []
    for r in rows:
        res = triage(r)
        exp = (r.get("expected_decision") or "").strip()
        res["expected_decision"] = exp
        res["match"] = "yes" if res["decision"] == exp else "no"
        results.append(res)
    return results

def main(csv_path="data/practice-data.csv"):
    results = run(load_csv(csv_path))
    with open("output/decisions.csv", "w", newline="", encoding="utf-8") as f:
        cols = ["case_id", "route", "tool", "decision", "status", "reason", "expected_decision", "match"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(results)
    with open("output/trace.jsonl", "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps({"case_id": r["case_id"], "decision": r["decision"], "trace": r["trace"]}) + "\n")
    ok = sum(r["match"] == "yes" for r in results)
    print(f"Processed {len(results)} records; decisions matching expected_decision: {ok}/{len(results)}")
    return results

if __name__ == "__main__":
    main(*sys.argv[1:2])
