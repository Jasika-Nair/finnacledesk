# Module 5: Requirement Verification Questions

## Question 1: Token validation order
When `check_token()` finds multiple problems (bad form AND expired, or bad signature AND expired), which outcome should it return?

A. Return "invalid" for any structural or signature problem, even if also expired (check signature first)  
B. Return "expired" if the expiry check fails, regardless of signature (check expiry first)  
C. Return "invalid" only if the form is wrong; otherwise check expiry, then signature  
D. Other (please describe)

**Recommended:** A - The tests show that a badly-formed token returns "invalid", and a token with the wrong signature returns "invalid". Checking the signature before expiry means an attacker can't learn whether a forged token would have been valid if it weren't expired.

[Answer]:A

## Question 2: Claim ID validation
Should `check_token()` validate that the claim_id part matches the pattern `EXP-\d+` (like the TOKEN_PATTERN in approvals.py suggests)?

A. Yes, reject tokens where claim_id doesn't match `EXP-\d+`  
B. No, accept any claim_id as long as the signature is valid  
C. Other (please describe)

**Recommended:** A - The docstring says "claim IDs look like EXP-0035" and the TOKEN_PATTERN in approvals.py enforces `EXP-\d+`. Validating this prevents tokens with arbitrary strings.

[Answer]:A

## Question 3: Expiry boundary
The docstring says a token is expired when "now is at or after the expiry". Should we reject a token when `now == expires_at`?

A. Yes, reject when `now >= expires_at` (at or after means expired)  
B. No, accept when `now == expires_at`, reject only when `now > expires_at`  
C. Other (please describe)

**Recommended:** A - The test `test_an_expired_link_is_refused` explicitly checks `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, which means `now == expiry` should return "expired".

[Answer]:A

## Question 4: Empty or whitespace tokens
Should `check_token()` handle `None`, empty strings, or whitespace-only strings?

A. Yes, return ("invalid", "", "") for None, empty, or whitespace-only input  
B. No, assume the caller always provides a valid string  
C. Other (please describe)

**Recommended:** A - The test includes `check_token("", KEY, NOW) == ("invalid", "", "")`, and `approvals.py` calls `.strip()` on tokens, suggesting we should handle these cases gracefully.

[Answer]:A

## Question 5: record_decision transaction handling
The rule says `record_decision()` doesn't commit, and approvals.py manages the transaction. Should `record_decision()` catch any exceptions?

A. No, let exceptions propagate; approvals.py will roll back  
B. Yes, catch and handle database errors  
C. Other (please describe)

**Recommended:** A - The docstring says "approvals.py runs this inside its own transaction" and approvals.py has try/except/rollback logic. Our function should be simple: execute the UPDATE and return the result.

[Answer]:A

## Question 6: Decision values in record_decision
The `record_decision()` function receives `new_status` as a parameter. Should we validate that it's either "approved" or "rejected"?

A. No, trust the caller (approvals.py) to pass the right value  
B. Yes, validate that new_status is in ["approved", "rejected"]  
C. Other (please describe)

**Recommended:** A - The function signature and docstring don't mention validation, and approvals.py's `DECISIONS` dict already maps "approve"/"reject" to "approved"/"rejected". The function should trust its caller.

[Answer]:A

---

## Assumptions

1. **Signature encoding:** The payload for HMAC will be encoded as UTF-8 bytes before signing, and the result will be lowercase hexadecimal (Python's `.hexdigest()` default).

2. **Token parts separator:** The token format uses dots (`.`) to separate the four parts: `claim_id.decision.expires_at.signature`.

3. **Decision values:** The token's decision part must be exactly "approve" or "reject" (lowercase), matching the `DECISIONS` keys in approvals.py.

4. **Expiry format:** The expires_at part is a Unix timestamp (integer seconds since 1970-01-01 UTC), written as decimal digits.

5. **Signature length:** The signature part must be exactly 64 hexadecimal characters (32 bytes in hex), matching HMAC-SHA256 output.

6. **Database schema:** The claims table has columns `claim_id`, `status`, and `decided_by`, and the WHERE clause `status = 'manager_review'` identifies claims still waiting.

