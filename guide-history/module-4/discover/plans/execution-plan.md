# Execution Plan - Module 4: decide_claim()

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation:
- Parse the expense date from ISO string to `datetime.date`
- Build the duplicate detection set once from `earlier_claims`
- Evaluate FIN-001: check amount against `rules["meal_limit"][grade]`
- Evaluate FIN-003: check age as `(today - expense_date).days <= rules["max_age_days"]`
- Evaluate FIN-008: check if `(normalized_vendor, expense_date)` exists in the set
- Determine decision and decided_by based on which checks passed
- Return the result dict with decision, decided_by, and all three checks

## Tests to Write

No new test files. The existing `tests/test_module4.py` is locked and contains 12 tests covering:
- Exact limit boundaries (at limit passes, one rupee over fails)
- Grade-specific limits (grades 1, 2, 3)
- Unknown grades (empty string goes to manager review)
- Date boundaries (30 days passes, 31 days refused)
- Duplicate detection with whitespace normalization
- Decision precedence (duplicate wins over deadline)
- Check structure and content

## Tests to Run

1. `uv run pytest tests/test_module4.py` - all 12 locked tests must pass
2. `uv run pytest` - all earlier module tests must still pass (regression check)
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - integration test expecting "Approved automatically (AUTO-001)"
4. `uv run check.py` - code quality checks must all pass

## What We Will Not Do

- Not changing any given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- Not modifying the locked test file `tests/test_module4.py`
- Not adding AI calls, file I/O, or database access inside `decide_claim()`
- Not adding extra features beyond the three rules (FIN-001, FIN-003, FIN-008)
- Not creating new modules or refactoring existing code outside the scope

## Implementation Notes

The implementation requires:
- `import re` for vendor normalization with `\s+` pattern
- `from datetime import date` already imported in the file
- Helper function or inline logic to format rupee amounts with commas for the `checked` field
- Careful handling of the grade lookup to distinguish between "grade exists but over limit" (manager review) and "grade unknown" (also manager review)

This is a single unit of work: one function in one file.
