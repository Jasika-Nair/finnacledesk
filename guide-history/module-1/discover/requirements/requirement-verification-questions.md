# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When Gemini returns an error, should we retry all error types, or only specific ones (like rate limits and server overload)?

**Options:**
- A. Retry all exceptions from Gemini (network errors, overload, rate limits, everything)
- B. Only retry server-side errors (5xx codes), not client errors like invalid requests
- C. Only retry specific transient errors (503 overload, 429 rate limit)
- **D. Retry all exceptions - keep it simple for Module 1 (Recommended)**

**Rationale:** The tests use generic RuntimeError exceptions, suggesting we should retry any failure. This keeps the implementation simple and handles all temporary issues.

[Answer]: DD

---

## Question 2: What to include in GeminiAPIError message
After 3 failed attempts, what message should GeminiAPIError contain?

**Options:**
- **A. A short, generic message like "Gemini unavailable after 3 attempts" (Recommended)**
- B. The last error's details (message and type)
- C. A list of all 3 errors that occurred
- D. Other (please describe)

**Rationale:** handler.py catches GeminiAPIError and shows a friendly message to employees, so the error message is mainly for logs. A short, consistent message is clearest.

[Answer]: AA

---

## Question 3: Empty response handling
If Gemini returns a response object but with empty text, should we:

**Options:**
- **A. Return an empty string "" as the reply (Recommended)**
- B. Retry the call (treat it like an error)
- C. Raise an error
- D. Other (please describe)

**Rationale:** An empty response is technically successful - Gemini just had nothing to say. The handler can deal with empty replies if needed.

[Answer]: AA

---

## Question 4: Duration measurement scope
The function should return how long the call took. Should "duration" include:

**Options:**
- **A. Total time including all retry attempts and wait periods (Recommended)**
- B. Only the time of the successful API call, excluding waits
- C. The sum of all API call times, excluding wait periods between retries
- D. Other (please describe)

**Rationale:** Total elapsed time (including retries) gives the most useful measure of how long the employee had to wait for their answer.

[Answer]: AA

---

## Question 5: Logging during retries
Should the function log when a retry happens?

**Options:**
- A. Log each retry attempt with the error
- **B. No logging - let tenacity handle it if configured (Recommended)**
- C. Only log when all retries are exhausted
- D. Other (please describe)

**Rationale:** The module already has logging configured. Tenacity can be configured to log retries separately. For now, keeping it clean without additional logs keeps the implementation focused.

[Answer]: BB

---

## Question 6: Token count field names in return dict
The return dict has "usage_metadata" with fields "input_tokens", "output_tokens", "total_tokens". Should these match the response field names or use more standard names?

**Options:**
- **A. Use input_tokens, output_tokens, total_tokens (clear standard names) (Recommended)**
- B. Use prompt_token_count, candidates_token_count, total_token_count (match Gemini's exact names)
- C. Other (please describe)

**Rationale:** The docstring and handler.py already expect input_tokens/output_tokens/total_tokens. The tests also check these names.

[Answer]: AA

---

## Assumptions

1. The GEMINI_API_KEY in .env is valid and has proper access to the model
2. The MODEL_NAME constant ("gemini-3.5-flash-lite") is correct and available
3. The @traceable decorator will correctly extract usage_metadata from the returned dict
4. Response objects from Gemini will always have a usage_metadata attribute
5. The system_instruction parameter should be passed exactly as provided, with no modification
