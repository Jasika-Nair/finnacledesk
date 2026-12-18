# Execution Plan - Module 1: The Gemini Call

## Scope
Fill the body of `call_gemini()` in `gemini_client.py` to call Google's Gemini API with retry logic and return the answer with accurate token counts.

## Files to Modify

### 1. `gemini_client.py`
**What changes:** Add the implementation inside the `call_gemini()` function body (currently raises NotImplementedError).

**Why:** This is the only function we need to implement for Module 1.

**What stays the same:**
- All imports at the top
- The MODEL_NAME constant
- The GeminiAPIError class definition
- The @traceable decorator line above call_gemini()
- The function signature and docstring

## Implementation Steps

### Step 1: Add retry decorator
Apply tenacity's `@retry` decorator to the internal API call with:
- `stop_after_attempt(3)` - maximum 3 total attempts
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts

### Step 2: Measure start time
Capture `time.time()` at the beginning to calculate total duration.

### Step 3: Create Gemini client
Instantiate `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.

### Step 4: Make API call with retry
Call `client.models.generate_content()` with:
- `model=MODEL_NAME`
- `contents=message_text`
- `config=types.GenerateContentConfig(system_instruction=system_instruction)`

Wrap this in a function decorated with @retry so tenacity can retry it.

### Step 5: Extract response data
From the response object:
- Get `text` for the reply (use `getattr(response, 'text', '')` to handle empty responses)
- Get `usage_metadata.prompt_token_count` for input tokens
- Get `usage_metadata.candidates_token_count` for output tokens
- Get `usage_metadata.total_token_count` for total tokens

### Step 6: Calculate duration
Subtract start time from current `time.time()` to get elapsed seconds.

### Step 7: Return formatted dict
Return the dict with `reply`, `usage_metadata`, and `duration`.

### Step 8: Handle exhausted retries
If all 3 attempts fail, tenacity will raise the last exception. Catch it and raise `GeminiAPIError("Gemini unavailable after 3 attempts")`.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Should pass all tests except the @pytest.mark.live test (skipped without RUN_LIVE=1)

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Should return a reply with real token counts > 0

3. **Full validation:** `uv run check.py`
   - Should pass all 7 checks including the live Gemini API call

4. **Chat endpoint test:** POST to `http://127.0.0.1:8000/api/chat` with test message
   - Should return reply, steps, and usage fields

## What We Will NOT Do

- Not modifying any other files (handler.py, main.py, ask.py, check.py, ui/, tests/test_module1.py)
- Not changing pyproject.toml or library versions
- Not adding logging inside call_gemini() (tenacity handles retry logs if configured)
- Not implementing conversation history (that's for Module 3)
- Not implementing image handling (noted as future work in handler.py)
- Not adding extra error handling beyond the retry logic (keep it simple for Module 1)

## Risks and Mitigations

**Risk:** Tenacity's retry decorator might not work as expected with the structure needed.
**Mitigation:** We can implement retry logic manually with a for loop and try/except if needed.

**Risk:** The @traceable decorator might not extract usage_metadata correctly.
**Mitigation:** The tests verify this, and the existing code structure suggests it works with the dict format we return.
