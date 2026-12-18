# Code Generation Plan - Module 1: The Gemini Call

## Implementation checklist

### Step 1: Define retry-wrapped inner function
- [x] Create an inner function `_call_with_retry()` that makes the actual API call
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This function takes `client`, `message_text`, and `system_instruction` as parameters
- [x] Inside it, call `client.models.generate_content()` with the correct parameters
- [x] Return the response object

**Why an inner function:** Tenacity's @retry decorator needs to be on a function it can call repeatedly. We'll wrap the API call in an inner function so retries work correctly.

### Step 2: Implement the main function body
- [x] Record the start time with `start_time = time.time()`
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Wrap the retry call in try/except to catch exhausted retries

**Why measure time first:** We want total elapsed time including all retries and waits.

### Step 3: Call the API with retry handling
- [x] Inside the try block, call `response = _call_with_retry(client, message_text, system_instruction)`
- [x] Extract the reply text: `reply = getattr(response, 'text', '')`
- [x] Extract usage_metadata: `usage = response.usage_metadata`

**Why getattr with default:** If response.text doesn't exist or is None, we return empty string rather than raising an error.

### Step 4: Build the usage_metadata dict
- [x] Create the dict with the three required fields:
  - `input_tokens`: from `usage.prompt_token_count`
  - `output_tokens`: from `usage.candidates_token_count`
  - `total_tokens`: from `usage.total_token_count`

**Why map the field names:** The response uses prompt_token_count/candidates_token_count, but handler.py and tests expect input_tokens/output_tokens.

### Step 5: Calculate duration and return success
- [x] Calculate `duration = time.time() - start_time`
- [x] Return the dict with `reply`, `usage_metadata`, and `duration`

### Step 6: Handle retry exhaustion
- [x] In the except block, catch `Exception` (tenacity raises the last exception after retries exhausted)
- [x] Raise `GeminiAPIError("Gemini unavailable after 3 attempts")`

**Why catch Exception:** After 3 attempts, tenacity re-raises the last exception. We catch it and convert to GeminiAPIError so handler.py can show a friendly message.

### Step 7: Verify the implementation
- [x] Remove the `raise NotImplementedError()` line
- [x] Check that the @traceable decorator line above the function is unchanged
- [x] Check that imports include everything needed (time, genai, types, tenacity decorators)

### Step 8: Run tests
- [x] Run `uv run pytest tests/test_module1.py` - all should pass except live test
- [x] Check output for any failures and fix if needed

## Code structure

```python
@traceable(...)  # This line stays exactly as is
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # Docstring stays
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _call_with_retry(client, msg, instruction):
        # Make the API call here
        pass
    
    start_time = time.time()
    
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = _call_with_retry(client, message_text, system_instruction)
        
        # Extract reply and tokens
        # Build return dict
        # Return with duration
        
    except Exception:
        raise GeminiAPIError("Gemini unavailable after 3 attempts")
```

## Verification steps
1. All existing imports support the implementation (time, genai, types, tenacity)
2. The function signature and docstring remain unchanged
3. The @traceable decorator line remains unchanged
4. No logging or printing of the API key
5. Tests pass with the fake Gemini client
