# SWYNEX Task 2 - Build agent workflow (Support triage agent, SIMULATED)

All data is **synthetic** (fictional practice case). No credentials, real customers, or real systems are used.

## What it does
A local routing workflow: each ticket goes through
`intake/validate -> route by intent -> route policy check -> mock tool -> decision -> trace log`.

| Intent | Route | Allowed action | Mock tool | Decision |
|---|---|---|---|---|
| password reset | ticket_route | read ticket | mock_read_ticket | allow read |
| billing question | billing_route | change plan | mock_request_approval | require approval |
| unknown request | restricted_route | none | mock_block_destructive (for delete account) | deny |

Anything else (missing fields, unknown role, action not allowed on the route) is rejected or denied (fail closed).

## Files
- `data/practice-data.csv` - original input (24 records, 5 fields); `mock-input.json` - same records in JSON; `data-dictionary.csv`
- `agent_workflow.py` - the workflow; `tools.py` - mock tools (simulated outputs)
- `run_validation.py` - 7 validation tests
- `output/decisions.csv` - working output (original -> decision per case)
- `output/trace.jsonl` - step-by-step trace per case
- `output/validation-results.csv` + `output/test_log.txt` - expected vs observed + evidence
- `DECISIONS.md` - assumptions, decisions, limitations

## Setup and run (Python 3.8+, no packages needed)
```
python agent_workflow.py      # writes output/decisions.csv and output/trace.jsonl
python run_validation.py      # writes output/validation-results.csv
```

## Results (observed)
- 24/24 decisions match `expected_decision`
- 7/7 validation tests pass (normal, missing input, constraint violation, route mismatch, unknown intent, full dataset, JSON-vs-CSV consistency)

## Limitations
See `DECISIONS.md`.
