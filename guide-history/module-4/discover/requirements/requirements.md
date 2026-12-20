# Requirements - Module 4: decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review using three business rules in pure Python. The function must be testable and immune to manipulation because it makes no AI calls, reads no files, and accesses no database—everything arrives as arguments.

## Functional Requirements

### FR1: FIN-001 Meal Limit by Grade
Check the claim amount against the meal limit for the employee's grade from the rules dict. If the grade is empty or not found in `rules["meal_limit"]`, the check fails. Amounts at or under the limit pass; amounts over the limit fail.

**Test:** `test_exactly_at_the_meal_limit_passes` verifies ₹2500 passes for grade 3. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies ₹2501 fails and goes to manager review. `test_the_limit_depends_on_the_grade` checks grade 1 limit (₹1500) vs grade 2 (₹2000).

### FR2: FIN-003 Deadline (30 Days)
Compare the expense date against today using `rules["max_age_days"]`. Parse dates with `date.fromisoformat()`, compute age as `(today - expense_date).days`, and compare the integer result. An expense 30 days old passes; 31 days old fails and is refused immediately with `decided_by="FIN-003"`.

**Test:** `test_thirty_days_old_passes` verifies 2026-11-09 passes on 2026-12-09. `test_thirty_one_days_old_is_refused_by_fin_003` verifies 2026-11-08 is refused with `decided_by="FIN-003"`.

### FR3: FIN-008 Duplicate Detection
Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims`. Normalize vendors by converting to lowercase and collapsing all whitespace runs (spaces, tabs, newlines) to a single space using `re.sub(r"\s+", " ", vendor.strip()).lower()`. If the claim's normalized `(vendor, date)` pair exists in the set, the claim is refused with `decided_by="FIN-008"`.

**Test:** `test_a_duplicate_is_refused_by_fin_008` verifies "Cafe Aroma" on 2026-12-07 is refused when earlier_claims contains "CAFE AROMA" on the same date. `test_same_vendor_on_another_day_is_not_a_duplicate` verifies different dates don't trigger duplicates.

### FR4: All Three Rules Always Evaluated
Evaluate all three rules in order (FIN-001, FIN-003, FIN-008) and populate all three checks, even if one fails. This provides a complete audit trail showing what was compared and what passed or failed.

**Test:** `test_each_check_says_what_was_compared` verifies every check has `rule_id`, `name`, `checked`, and `passed` fields.

### FR5: Decision Logic
Return `{"decision": str, "decided_by": str, "checks": list[dict]}`:
- **Refused** with `decided_by="FIN-008"` if duplicate
- **Refused** with `decided_by="FIN-003"` if past deadline (and not duplicate)
- **Approved** with `decided_by="AUTO-001"` only if all three checks pass
- **Manager review** with `decided_by=""` for anything not clearly fine: over limit, unknown grade, or any check failure that isn't an explicit refusal

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` verifies approved claims. `test_a_duplicate_wins_over_the_deadline` verifies refusals take precedence (a duplicate that's also late returns FIN-008, not FIN-003).

### FR6: Check Format
Each check is `{"rule_id": str, "name": str, "checked": str, "passed": bool}`. The `checked` field explains what was compared in plain language using whole rupees with comma separators: "₹1,200 against the grade 3 limit of ₹2,500". Rule names: "Meal limit", "Deadline (30 days)", "Duplicate check".

**Test:** `test_each_check_says_what_was_compared` verifies the structure.

## Guardrails

**G1: Code decides, not AI.** `decide_claim()` is a pure function: no AI calls, no file I/O, no database access, no clock. All inputs arrive as arguments. This prevents prompt injection attacks where receipt text tries to influence decisions ("pre-approved", "pay now").

**G2: When in doubt, human review.** Anything not explicitly passing all rules goes to `manager_review`, never `approved`. Unknown grades, over-limit amounts, and ambiguous cases require human judgment.

**G3: Refusals always win.** Duplicates (FIN-008) and late claims (FIN-003) are refused immediately. A claim that is both duplicate and late returns the duplicate refusal (FIN-008 takes precedence).

## How Requirements Will Be Tested

1. **Unit tests** in `tests/test_module4.py` (locked, 12 tests) verify edge cases: exact limits, boundary dates, duplicate detection with whitespace, decision precedence, unknown grades.

2. **Integration test** via `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` verifies end-to-end approval through the full claim workflow.

3. **Code quality** via `uv run check.py` ensures no style violations.

4. **Regression tests** via `uv run pytest` ensures earlier modules still pass.
