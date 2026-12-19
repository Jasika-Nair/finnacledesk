# Execution Plan - Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the marker comment "# Module 3a: add the get_my_expense_claims tool below this line."

**What will be added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields (enforces zero arguments)
- The `@mcp.tool()` decorated function `get_my_expense_claims` with:
  - Context parameter to access request metadata
  - Docstring describing the tool for the AI model (what it returns, field formats, no input)
  - Logic to read asker_id from metadata with `getattr(ctx.request_context.meta, "asker_id", None)`
  - ValueError raised if asker_id is missing
  - CSV reading using `csv.DictReader` from `data/expense_claims.csv`
  - Filtering claims where employee_id matches asker_id
  - Sorting by expense_date descending
  - Conversion of amount field to int/float (CSV reads as string)
  - Return as JSON string using `json.dumps()`

**Pattern followed:** The existing `search_handbook` tool shows the structure: Pydantic input model, tool decorator, docstring for the model, context parameter, logging, and JSON return.

## Tests to Run

### Automated Tests
1. `uv run pytest tests/test_module3a.py` - 7 tests in the locked test file:
   - Tool exists in MCP server
   - E017 sees only their claim (EXP-0033)
   - E012's claims come newest first (EXP-0031, EXP-0027)
   - Each claim has all 8 required fields
   - Tool input schema has no properties
   - Call without asker_id fails with appropriate error
   - Unknown employee (E999) gets empty list

2. `uv run check.py` - Project-wide checks (linting, formatting, type hints)

### Manual Verification
3. `uv run tools_check.py --as E017` - Should list only EXP-0033
4. `uv run tools_check.py --as E012` - Should list EXP-0031 and EXP-0027 in that order

## What Will NOT Be Done

### Out of Scope for This Module
- **No agent logic:** Module 3b (later) will build the agent that decides when to call this tool. For now, the tool exists but the chat page doesn't use it yet.
- **No CSV validation:** The tool assumes the CSV is well-formed and doesn't validate data quality (e.g., date formats, required fields).
- **No caching:** Each tool call reads the CSV fresh. This is simpler and sufficient for a learning module with 6 rows of test data.
- **No date parsing:** Dates stay as strings in YYYY-MM-DD format from the CSV.
- **No authentication layer:** The desk's web route is responsible for identifying the asker. This tool trusts the asker_id it receives.
- **No new dependencies:** Use only stdlib `csv` module and the existing pinned packages.
- **No changes to other files:** `mcp_runtime.py`, test files, data files, and configuration remain unchanged.

## Work Estimate
One unit of work: add one function and one input model to `server.py`, approximately 40-50 lines of code including docstring and comments.
