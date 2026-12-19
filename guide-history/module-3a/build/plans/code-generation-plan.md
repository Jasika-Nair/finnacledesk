# Code Generation Plan - Module 3a

## Steps to Add get_my_expense_claims Tool

### Step 1: Add import statement for csv module
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py` with the other imports
- [x] Add `from pathlib import Path` for file path handling

**Why:** The tool needs csv.DictReader to read expense_claims.csv, and Path to build a cross-platform file path.

---

### Step 2: Define the empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
- [x] Add docstring: "Input model for get_my_expense_claims. Accepts no fields."
- [x] Leave the class body with only `pass` (no field definitions)

**Why:** An empty Pydantic model enforces that the tool accepts zero arguments, so the AI model has no way to specify an employee_id. This is the key security guardrail.

---

### Step 3: Define the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator (no arguments needed, like search_handbook)
- [x] Define `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add `ctx: Context` as the only parameter (no other inputs)

**Why:** The Context parameter gives access to request metadata where asker_id lives. No other parameters means no arguments from the model.

---

### Step 4: Write the tool's docstring for the AI model
- [x] Write multi-line docstring describing:
  - What the tool does: "Get the expense claims of the employee who is asking"
  - Input: "No input parameters"
  - Return format: "JSON list of claims, newest first (by expense_date)"
  - Each field and its format: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD), vendor (string), category (string), amount (number in rupees), status (string), decided_by (string, may be empty), submitted_on (YYYY-MM-DD)

**Why:** The AI model reads this docstring to understand what the tool does and what it returns. Clear field descriptions help the model interpret and present the data correctly.

---

### Step 5: Extract and validate asker_id from metadata
- [x] Call `asker_id = asker_id_from(ctx)` to get the asker from metadata
- [x] Add `if not asker_id:` check
- [x] Raise `ValueError("No asker_id in request metadata")` if missing
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The tool must know who is asking. If asker_id is missing, the request is malformed and must fail immediately with a clear error message.

---

### Step 6: Read and filter the CSV
- [x] Build the file path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file and create `csv.DictReader`
- [x] Filter claims: `claims = [row for row in reader if row["employee_id"] == asker_id]`

**Why:** DictReader gives us each row as a dictionary with field names as keys. We filter to only include rows where employee_id matches the asker, enforcing the privacy rule.

---

### Step 7: Convert amount field to numeric type
- [x] For each claim in the list, convert amount: `claim["amount"] = int(claim["amount"]) if "." not in claim["amount"] else float(claim["amount"])`

**Why:** CSV reads everything as strings. The requirements specify amounts should be numeric (int for whole numbers, float for decimals) so the model can interpret them as quantities, not text.

---

### Step 8: Sort claims by expense_date descending
- [x] Sort the claims list: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why:** "Newest first" means most recent expense_date comes first. The reverse=True parameter gives descending order.

---

### Step 9: Return claims as JSON
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** The tool must return a string (MCP protocol). json.dumps converts the Python list to JSON. ensure_ascii=False preserves any Unicode characters in vendor names.

---

### Step 10: Run the test suite
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Check the output for the summary line

**Why:** The locked tests verify all requirements: privacy, sorting, fields, no-input enforcement, error handling, and empty results.

---

### Step 11: Run manual verification commands
- [x] Run `uv run tools_check.py --as E017` and verify output shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify output shows EXP-0031 then EXP-0027

**Why:** These manual checks confirm the tool works through the real MCP protocol, not just in isolated tests.

---

### Step 12: Run project-wide checks
- [x] Run `uv run check.py` and verify all checks pass

**Why:** Ensures code quality, formatting, and type hints meet project standards.
