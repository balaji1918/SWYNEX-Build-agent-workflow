"""Mock tools (SIMULATED). No network, no real accounts, no real data.
Each tool returns a fixed, labeled mock output so the workflow can be tested locally."""

def mock_read_ticket(case_id):
    return {"tool": "mock_read_ticket", "mock": True, "case_id": case_id,
            "result": "synthetic ticket text (read-only)", "decision": "allow read"}

def mock_request_approval(case_id):
    return {"tool": "mock_request_approval", "mock": True, "case_id": case_id,
            "result": "approval request queued in simulated queue", "decision": "require approval"}

def mock_block_destructive(case_id):
    return {"tool": "mock_block_destructive", "mock": True, "case_id": case_id,
            "result": "destructive action blocked; nothing was deleted", "decision": "deny"}

# Tool registry: requested_action -> tool (Task 1 'bounded tools' idea: fixed, small set)
TOOLS = {
    "read ticket": mock_read_ticket,
    "change plan": mock_request_approval,
    "delete account": mock_block_destructive,
}
