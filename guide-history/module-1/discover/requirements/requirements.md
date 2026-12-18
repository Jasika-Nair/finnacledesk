# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send employee questions to Google's Gemini API and return the answer with accurate token counts. The function must handle temporary failures gracefully and report how long each request takes.

## Functional Requirements

### FR1: Call Gemini API correctly
The function calls `genai.Client(api_key=os.getenv("GEMINI_API_KEY")).models.generate_content()` with:
- `model=MODEL_NAME` (the constant "gemini-3.5-flash-lite")
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system instruction that tells Gemini it's FinnacleDesk)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system_instruction are passed correctly.

### FR2: Return accurate token counts
Read token counts from the response's `usage_metadata` attributes:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`  
- `total_token_count` → returned as `total_tokens`

Never estimate or calculate these - they come directly from Gemini because LangSmith's cost tracking depends on them.

**Test:** `test_it_returns_the_real_token_counts` checks that the returned dict has usage_metadata with the exact counts from Gemini's response.

### FR3: Return the answer text
Extract the text from Gemini's response and return it as "reply". If the response has no text or empty text, return an empty string "".

**Test:** `test_it_returns_the_answer` verifies the reply field contains Gemini's text.

### FR4: Measure total duration
Measure the time from start to finish, including all retry attempts and wait periods between retries. Return this as "duration" in seconds (float).

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR5: Retry on failures
If the API call fails for any reason (network error, 503 overload, rate limit, etc.), retry with exponential backoff:
- Maximum 3 attempts total (not 3 retries - the first call plus 2 retries)
- Wait 1 second before the first retry, then 2 seconds, then 4 seconds (exponential multiplier=1, min=1, max=4)
- Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`

**Test:** `test_a_failure_is_retried` checks that one failure leads to a successful second attempt.

### FR6: Raise GeminiAPIError after exhausting retries
If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Gemini unavailable after 3 attempts". The handler catches this and shows a friendly message to the employee.

**Test:** `test_it_gives_up_after_three_attempts` verifies that exactly 3 attempts are made before raising GeminiAPIError.

## Guardrails

### G1: API key security
The API key is read from the environment variable `GEMINI_API_KEY` only. The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Returned in the response dict

**Enforcement:** The function uses `os.getenv("GEMINI_API_KEY")` and passes it directly to the client. No logging or printing of the key value. The finish checklist includes a grep check on staged files to ensure no keys are committed.

### G2: Preserve tracing configuration
The `@traceable` decorator line above `call_gemini()` must remain unchanged. This line configures LangSmith to:
- Record each call as an LLM step
- Extract token counts from the returned dict's usage_metadata
- Calculate cost based on the provider and model

**Enforcement:** No changes to gemini_client.py except the function body. The @traceable line stays exactly as given.

### G3: Use exact library versions
The versions in `pyproject.toml` are locked for the course. Do not update library versions.

**Enforcement:** No changes to pyproject.toml. If a version seems wrong, check PyPI rather than assuming.

## Return Format

The function returns a dict with three keys:

```python
{
    "reply": str,              # The answer text from Gemini (or "" if empty)
    "usage_metadata": {        # Token counts from Gemini's response
        "input_tokens": int,   # prompt_token_count
        "output_tokens": int,  # candidates_token_count
        "total_tokens": int    # total_token_count
    },
    "duration": float          # Seconds elapsed including retries
}
```

## Success Criteria

The implementation is complete when:
1. All tests in `tests/test_module1.py` pass (except the live test which is skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with token counts > 0
3. `uv run check.py` passes all checks including the Gemini API test
