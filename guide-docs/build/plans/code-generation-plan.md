# Code Generation Plan - Module 4: decide_claim()

## Implementation Steps

- [x] **Step 1:** Add `import re` at the top of `claim_rules.py` for vendor normalization

- [x] **Step 2:** Create a helper function `_format_rupees(amount: float) -> str` that formats amounts with comma separators (e.g., 1200 → "₹1,200", 2500.50 → "₹2,500.50")

- [x] **Step 3:** Create a helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase and collapses all whitespace to single spaces using `re.sub(r"\s+", " ", vendor.strip()).lower()`

- [x] **Step 4:** In `decide_claim()`, parse the expense_date string to a `date` object using `date.fromisoformat(claim["expense_date"])`

- [x] **Step 5:** Build the duplicate detection set: iterate through `earlier_claims`, normalize each vendor, and create a set of `(normalized_vendor, expense_date)` tuples

- [x] **Step 6:** Initialize an empty list `checks = []` to collect all three check results

- [x] **Step 7:** Implement FIN-001 (meal limit check):
  - Get the grade from `claim["grade"]`
  - Look up the limit in `rules["meal_limit"].get(grade)`
  - If grade not found or empty, create check with `passed=False` and `checked` explaining "no limit known for grade '{grade}'"
  - If grade found, compare `claim["amount"]` against the limit
  - Append the check dict to `checks` with rule_id="FIN-001", name="Meal limit", checked explaining the comparison with formatted rupees, and passed True/False

- [x] **Step 8:** Implement FIN-003 (deadline check):
  - Calculate age in days: `age_days = (today - expense_date).days`
  - Compare against `rules["max_age_days"]`
  - Append the check dict with rule_id="FIN-003", name="Deadline (30 days)", checked explaining "{age_days} days old, limit is {max_age_days} days", and passed True/False

- [x] **Step 9:** Implement FIN-008 (duplicate check):
  - Normalize the claim's vendor
  - Check if `(normalized_vendor, claim["expense_date"])` exists in the duplicate set
  - Append the check dict with rule_id="FIN-008", name="Duplicate check", checked explaining what was compared, and passed True/False

- [x] **Step 10:** Determine the decision and decided_by:
  - If FIN-008 check failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 check failed (late): `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if all three checks passed: `decision = "approved"`, `decided_by = "AUTO-001"`
  - Else (any other failure, e.g., over limit or unknown grade): `decision = "manager_review"`, `decided_by = ""`

- [x] **Step 11:** Return the result dict: `{"decision": decision, "decided_by": decided_by, "checks": checks}`

- [x] **Step 12:** Run `uv run pytest tests/test_module4.py` and verify all 12 tests pass

- [x] **Step 13:** Run `uv run pytest` and verify all earlier module tests still pass

- [x] **Step 14:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)" appears

- [x] **Step 15:** Run `uv run check.py` and verify all checks pass

## Validation Criteria

- All 12 tests in `tests/test_module4.py` pass
- All existing tests in earlier modules still pass
- Integration test shows approval for RC-14
- No code quality violations from check.py
- Only `claim_rules.py` is modified
