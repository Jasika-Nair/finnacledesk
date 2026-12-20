# Module 5: Code Generation Plan

## Implement the four functions in `links.py`

### Step 1: Import required modules
- [x] Add imports at the top of `links.py`: `import hmac`, `import hashlib`, `import re`

### Step 2: Implement `sign(payload, key)` function
- [x] Remove the `NotImplementedError` line
- [x] Encode payload to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest (lowercase): `.hexdigest()`

### Step 3: Implement `make_token(claim_id, decision, expires_at, key)` function
- [x] Remove the `NotImplementedError` line
- [x] Build the payload by joining first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

### Step 4: Implement `check_token(token, key, now)` function
- [x] Remove the `NotImplementedError` line
- [x] Handle None/empty input: return `("invalid", "", "")` if token is None, empty, or whitespace only
- [x] Split token by dots into exactly 4 parts; return invalid if wrong number of parts
- [x] Extract `claim_id`, `decision`, `expires_str`, `provided_signature` from parts
- [x] Validate claim_id format: must match regex `^EXP-\d+$`
- [x] Validate decision: must be "approve" or "reject"
- [x] Validate expires_str: must be 1-12 digits (parse as int, catch ValueError)
- [x] Validate signature: must be exactly 64 characters, all lowercase hex
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Recompute the expected signature: `sign(f"{claim_id}.{decision}.{expires_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(provided_signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`

### Step 5: Implement `record_decision(conn, claim_id, new_status)` function
- [x] Remove the `NotImplementedError` line
- [x] Execute UPDATE query with guarded WHERE clause:
  ```sql
  UPDATE claims 
  SET status = ?, decided_by = 'manager' 
  WHERE claim_id = ? AND status = 'manager_review'
  ```
- [x] Get the cursor result from `conn.execute()`
- [x] Check `cursor.rowcount`: if 1, return `True`; if 0, return `False`
- [x] Do not call `conn.commit()` (caller manages the transaction)

### Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py -v` to verify all tests pass
- [x] Run `uv run pytest` to ensure earlier modules still pass
- [x] Run `uv run check.py` for project-wide validation

### Step 7: Manual testing
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Copy an Approve link and run `uv run approvals.py decide "<link>"` to verify "Decision recorded: approved"
- [x] Run the same command again to verify "Decision already recorded"

