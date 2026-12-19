# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a privacy-safe tool to the MCP server that returns an employee's own expense claims. The tool enforces a critical security rule: an employee must never see another employee's claims, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Return Only the Asker's Claims
The tool returns expense claims where employee_id matches the asker_id from the request metadata. No other employee's claims are ever returned.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only claim EXP-0033.

### FR2: Sort Newest First by Expense Date
Claims are returned sorted by expense_date in descending order (most recent expense first).

**Test:** `test_claims_come_newest_first` verifies E012's claims come as EXP-0031 (2026-12-02) then EXP-0027 (2026-11-20).

### FR3: Return All CSV Fields as JSON
Each claim includes all fields from the CSV: claim_id, employee_id, expense_date (YYYY-MM-DD format), vendor, category, amount (numeric in rupees), status, decided_by, and submitted_on (YYYY-MM-DD format).

**Test:** `test_each_claim_has_the_described_fields` checks all 8 fields are present and date format is correct.

### FR4: Handle Empty Results
If the asker has no claims (unknown employee or no claims submitted), return an empty list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.

### FR5: Tool Has No Input Parameters
The tool accepts zero arguments. The model cannot specify which employee's claims to fetch, eliminating the attack vector where the model could be tricked into requesting another employee's data.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### FR6: Reject Calls Without Asker ID
If the request metadata lacks asker_id, the tool raises ValueError with a clear message stating asker_id is missing.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the error response contains "asker".

## Guardrails: What Must Never Happen

### G1: Cross-Employee Data Leakage
**Risk:** An employee sees another employee's expense claims.  
**Prevention:** The tool reads asker_id from `ctx.request_context.meta` using `getattr()`, which the system sets. The model only controls tool arguments, and this tool accepts no arguments. Therefore, the model has no mechanism to specify an employee_id.  
**Code enforcement:** Use an empty Pydantic input model with no fields, so MCP validates the tool receives no arguments.

### G2: Broken MCP Protocol
**Risk:** A print statement to stdout breaks the JSON-RPC connection between desk and server.  
**Prevention:** The tool logs to stderr only using Python's logging module.  
**Code enforcement:** Use `logger.info()` for logging, never `print()`.

### G3: Wrong Library Version
**Risk:** Using mcp version other than 1.30.0 breaks compatibility with the desk's client.  
**Prevention:** Respect the pinned version in pyproject.toml.  
**Code enforcement:** No new dependencies added; use only stdlib csv module and existing mcp/FastMCP.

## Implementation Constraints
- Modify only `finnacle_mcp_server/server.py` (add the new tool below the marker comment)
- Read CSV using Python's stdlib `csv.DictReader` on each call (no pandas, no caching)
- Read asker_id as `getattr(ctx.request_context.meta, "asker_id", None)` (meta is an object, not dict)
- Follow the pattern of the existing `search_handbook` tool for structure and style
- Tool name: `get_my_expense_claims`
- Data source: `data/expense_claims.csv` relative to project root

## How Requirements Will Be Tested
1. `uv run pytest tests/test_module3a.py` - 7 locked tests covering all functional requirements and guardrails
2. `uv run tools_check.py --as E017` - Manual check that E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - Manual check that E012 sees only their two claims in correct order
4. `uv run check.py` - Project-wide checks (linting, format, type hints)
