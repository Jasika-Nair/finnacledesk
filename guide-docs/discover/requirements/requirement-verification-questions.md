# Requirement Verification Questions - Module 4

## Question 1: Duplicate detection timing
When checking for duplicates (FIN-008), should we compare the new claim against `earlier_claims` only, or should we also check if the vendor and date would create a duplicate with itself?

A. Compare only against `earlier_claims` (the function's input list)  
B. Also validate that the claim's own vendor and date are present  
C. Assume the caller ensures valid data  
D. Other (please describe)

**Recommended: A** - The function signature and tests show `earlier_claims` as a separate list, and the docstring says "if an earlier claim has the same vendor and date". The claim being decided isn't in `earlier_claims` yet.

[Answer]:A

---

## Question 2: Vendor normalization specifics
For duplicate detection, vendors match "ignoring capitals and extra spaces". Should we also handle other whitespace like tabs and newlines?

A. Only spaces (as stated: "extra spaces")  
B. All whitespace (spaces, tabs, newlines, etc.)  
C. Normalize to a single space using regex `\s+`  
D. Other (please describe)

**Recommended: C** - This is the most robust approach and matches how `claims_store.py`'s `normalise_vendor()` works (uses `\s+`). It treats all whitespace uniformly.

[Answer]:C

---

## Question 3: Date comparison boundary
The rule says "at most max_age_days old" (30 days passes, 31 fails). Should the age calculation be `today - expense_date` or `(today - expense_date).days`?

A. Use `(today - expense_date).days` to get integer day count  
B. Compare as `today - expense_date <= timedelta(days=30)`  
C. Either approach (they're equivalent)  
D. Other (please describe)

**Recommended: A** - Converting to `.days` gives an integer that's clearer to reason about and matches the docstring's phrasing: "30 days passes, 31 fails" implies counting discrete days.

[Answer]:A

---

## Question 4: Missing or unknown grade handling
When a grade is unknown (empty string or not in the meal_limit dict), should we include FIN-001 in the checks with `passed=False`, or handle it differently?

A. Add FIN-001 check with `passed=False` and `checked` explaining the grade is unknown  
B. Add FIN-001 check with `passed=False` and `checked` showing "grade '?' not found"  
C. Skip FIN-001 check entirely when grade is unknown  
D. Other (please describe)

**Recommended: A** - The tests show `test_no_known_limit_for_the_grade_goes_to_the_manager` expects the function to return `manager_review`, and `test_each_check_says_what_was_compared` verifies every check has a `checked` field. Including it with `passed=False` documents why it failed.

[Answer]:A

---

## Question 5: Rule check order and short-circuiting
Should the function evaluate all three rules every time, or can it short-circuit after finding a failure?

A. Always evaluate all three rules and populate all three checks  
B. Short-circuit: stop after the first failure  
C. Short-circuit for refusals only (FIN-003, FIN-008)  
D. Other (please describe)

**Recommended: A** - The test `test_each_check_says_what_was_compared` expects all checks present, and the docstring specifies returning `checks: [...]` with all three. This gives complete visibility into what was evaluated.

[Answer]:A

---

## Question 6: Check "checked" field format
What level of detail should the `checked` field contain for each rule?

A. Concise: "₹2501 against limit ₹2500 for grade 3"  
B. Descriptive: "amount ₹2501 compared to meal limit ₹2500 for grade 3"  
C. Minimal: "2501 vs 2500"  
D. Other (please describe)

**Recommended: B** - The test requires `check["checked"]` exists and the docstring says "what was compared". A descriptive format makes the audit trail readable without being verbose, which matters for a finance system where people review decisions.

[Answer]:D--Each checked field must explain what was compared in plain language. Display amounts as whole rupees with comma separators. For example: "₹1,200 against the grade 3 limit of ₹2,500".

---

## Assumptions

1. **Pure function contract**: `decide_claim()` makes no I/O calls, no AI calls, no database access. All inputs arrive as arguments. This makes it testable and prevents external manipulation.

2. **Date strings are valid ISO format**: The `expense_date` in `claim` and `earlier_claims` are valid "YYYY-MM-DD" strings that can be parsed by `datetime.date.fromisoformat()`.

3. **Amount is numeric**: The `amount` field in `claim` is a number (int or float), not a string requiring parsing.

4. **Earlier claims structure**: Each dict in `earlier_claims` has at least `vendor` and `expense_date` keys (matching what `claims_store.get_claims_for()` returns).

5. **Rules dict is well-formed**: The `rules` dict always contains `{"meal_limit": {...}, "max_age_days": int}` where `meal_limit` is a dict mapping grade strings to numeric limits.

6. **Decision precedence**: Refusals always win over approvals, and "not clearly fine" goes to manager review, never approval. This is the core guardrail: when in doubt, involve a human.

7. **Return format**: The function returns exactly `{"decision": str, "decided_by": str, "checks": list[dict]}` where each check is `{"rule_id": str, "name": str, "checked": str, "passed": bool}`.
