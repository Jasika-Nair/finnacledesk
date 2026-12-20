# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions with the cryptographic and database logic:

1. **`sign(payload, key)`** - Implement HMAC-SHA256 signature
   - Import `hmac` and `hashlib` modules
   - Encode payload as UTF-8 bytes
   - Create HMAC with SHA256, return lowercase hex digest

2. **`make_token(claim_id, decision, expires_at, key)`** - Build the token string
   - Join the first three parts with dots
   - Call `sign()` to get the signature
   - Append signature and return complete token

3. **`check_token(token, key, now)`** - Validate form, signature, and expiry
   - Handle None/empty/whitespace input gracefully
   - Parse token into 4 parts by splitting on dots
   - Validate each part's format (claim_id pattern, decision value, expiry digits, signature hex)
   - Recompute signature and compare with `hmac.compare_digest`
   - Check expiry: return "expired" if `now >= expires_at`
   - Return appropriate outcome tuple

4. **`record_decision(conn, claim_id, new_status)`** - Atomic first-click-wins UPDATE
   - Execute one guarded UPDATE with WHERE clause including `status = 'manager_review'`
   - Set both `status` and `decided_by` columns
   - Check row count to determine if this was the first click
   - Return boolean result

## Tests to Write
No new test files needed. The module's tests are in the locked file `tests/test_module5.py`.

## Tests to Run
1. `uv run pytest tests/test_module5.py` - Verify the four functions
2. `uv run pytest` - Ensure earlier modules still pass
3. `uv run approvals.py list` - Manual check for waiting claims with links
4. `uv run approvals.py decide "<link>"` - Manual check for decision recording
5. `uv run check.py` - Project-wide validation

## What We Will Not Do
- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding web routes or UI changes (approval pages already exist)
- Not modifying the database schema (tables already defined)
- Not changing key management (key creation and loading already implemented)
- Not adding logging or error messages (let exceptions propagate, caller handles them)
- Not adding extra validation beyond what tests require (trust caller for new_status values)

## Work Units
This module has one unit of work: implementing the four functions in `links.py`. The functions are small and tightly coupled (they call each other), so they'll be written together and tested as one piece.

