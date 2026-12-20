# Module 5: Requirements - Signed Links and "First Click Wins"

## Goal
Enable managers to approve or reject expense claims through secure, tamper-proof links. Each link can be used only once: the first decision is recorded and subsequent clicks change nothing, even if they arrive simultaneously.

## Functional Requirements

### FR1: HMAC-SHA256 signatures
The `sign(payload, key)` function creates a signature using HMAC-SHA256. The payload is encoded as UTF-8 bytes, signed with the key, and returned as 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the exact signature for a known payload, checks that different payloads and keys produce different signatures, and confirms all characters are lowercase hex.

### FR2: Token creation
The `make_token(claim_id, decision, expires_at, key)` function builds a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** `test_a_good_link_works` verifies a token starts with the claim_id and decision, has exactly 3 dots, and passes validation.

### FR3: Token validation
The `check_token(token, key, now)` function validates a token and returns `(outcome, claim_id, decision)`:
- **Form validation:** Claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is 1-12 digits, signature is 64 hex characters
- **Signature validation:** Recompute the signature and compare using `hmac.compare_digest` (never `==`) to prevent timing attacks
- **Expiry validation:** Token is expired if `now >= expires_at`
- **Outcomes:** "invalid" (form or signature wrong), "expired" (now at or after expiry), or "ok"
- For "invalid", return empty strings for claim_id and decision

**Test:** 
- `test_a_changed_letter_is_refused` verifies any altered character makes the token invalid
- `test_a_link_signed_with_another_key_is_refused` checks wrong key detection
- `test_a_badly_formed_token_is_refused` handles malformed or empty tokens
- `test_an_expired_link_is_refused` confirms `now >= expires_at` returns "expired"

### FR4: First click wins
The `record_decision(conn, claim_id, new_status)` function records the manager's decision atomically:
- Execute one UPDATE: `SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Return `True` if the row count is 1 (first click), `False` if 0 (already decided or not waiting)
- Never commit; the caller manages the transaction

**Test:**
- `test_the_first_click_records_the_decision` verifies the first click sets status and decided_by
- `test_a_second_click_changes_nothing` confirms a second click returns False and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed` ensures claims not in manager_review status are untouched

## Guardrails

### G1: Tamper-proof links
**What must never happen:** A forged or altered link cannot be accepted.

**How code enforces it:**
- `sign()` uses HMAC-SHA256, a cryptographic MAC that's impossible to forge without the secret key
- `check_token()` recomputes the signature and compares it with `hmac.compare_digest`, which prevents timing attacks where response time could reveal how many signature characters matched
- Changing any character in the token (claim ID, decision, expiry, or signature) breaks the signature and returns "invalid"

**Test:** `test_a_changed_letter_is_refused` and `test_a_link_signed_with_another_key_is_refused` verify this.

### G2: Race-safe "first click wins"
**What must never happen:** Two simultaneous clicks cannot both record a decision, or the second decision cannot overwrite the first.

**How code enforces it:**
- `record_decision()` uses one guarded UPDATE with `WHERE status = 'manager_review'` in the condition
- The database's row lock ensures only one transaction sees the status as 'manager_review'
- The first click changes the status (row count = 1); the second click finds no matching row (row count = 0)
- No separate read-then-write: the check and change happen in one atomic operation

**Test:** `test_a_second_click_changes_nothing` verifies the second click returns False and doesn't modify the database.

### G3: Secret key never exposed
**What must never happen:** The secret key cannot appear in logs, prints, or commits.

**How code enforces it:**
- The key lives only in `data/approval.key`, which is in `.gitignore`
- The four functions accept the key as a parameter but never print, log, or store it
- `approvals.py` loads the key and passes it to the functions; it stays in memory only

**Test:** Manual check at Finish stage ensures `data/approval.key` is not staged and no key appears in staged files.

## Success Criteria Summary
1. All tests in `test_module5.py` pass
2. All tests from earlier modules still pass
3. `uv run approvals.py list` shows waiting claims with links
4. `uv run approvals.py decide <link>` records the first click and refuses the second
5. `uv run check.py` passes every line

