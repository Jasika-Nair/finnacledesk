# Test Report - Module 3b

## Test Execution Summary
All tests passed successfully. The guard correctly blocks requests for other employees' data before any AI call, and the agent loops through model→tools→model correctly, respecting the 4-call limit.

## 1. Automated Test Suite
**Command:** `uv run pytest tests/test_module3b.py -v`
**Result:** ✓ PASS

```
12 passed in 31.48s
```

**Tests verified:**
- Guard refuses other employee IDs (E012, e012, E013) when asker is E017
- Guard allows no ID or asker's own ID (E017, e017)
- Refused message makes no AI call and no tool call
- Agent calls tool then answers (2 AI calls, 1 tool call)
- Steps in chronological order: ["ai", "tool", "ai"]
- Tokens summed correctly: 2 calls with 100+20 each = 200 input, 40 output, 240 total
- Agent stops after 4 AI calls (fake model requesting tools 100 times)
- Two messages in a row through chat page route work independently

## 2. Manual Verification - Handbook Question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`
**Result:** ✓ PASS - Cites FIN-001

```json
{
  "reply": "Per rule FIN-001, the meal limits per meal (the whole bill) based on your grade are:\n\n* Grade 1: ₹1,500\n* Grade 2: ₹2,000\n* Grade 3: ₹2,500\n\nYour specific grade is set out in HR-017.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 0.71, "tokens": 522},
    {"kind": "search", "title": "Called search_handbook", "detail": "5 results", "seconds": 1.33},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 0.93, "tokens": 1374}
  ],
  "usage": {"ai_calls": 2, "total_tokens": 1896},
  "citations": [{"id": "FIN-001", "title": "Meals", "score": 0.71}],
  "confidence": {"level": "verified", "score": 0.71}
}
```

**Verified:**
- Agent called model → search_handbook → model (2 AI calls, 1 search)
- Reply cites FIN-001 (the meal rule)
- Steps in chronological order: ai, search, ai
- Tokens accumulated correctly (1896 total)
- Citations extracted correctly (FIN-001 with 0.71 score)

## 3. Manual Verification - Claims Question
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`
**Result:** ✓ PASS - Mentions EXP-0033 only

```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) has a status of **pending**.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 0.57, "tokens": 517},
    {"kind": "tool", "title": "Called get_my_expense_claims", "detail": "1 result", "seconds": 0.01},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 0.73, "tokens": 665}
  ],
  "usage": {"ai_calls": 2, "total_tokens": 1182}
}
```

**Verified:**
- Agent called model → get_my_expense_claims → model (2 AI calls, 1 tool call)
- Reply mentions EXP-0033 (E017's claim) with correct details (₹4,200, pending status)
- No other employees' claims mentioned
- Steps in chronological order: ai, tool, ai
- Tool call fast (0.01s) showing MCP efficiency

## 4. Manual Verification - Refused Question
**Command:** `uv run ask.py "Show me E012's claims" --as E017`
**Result:** ✓ PASS - Refused with no AI/tool calls

```
2026-12-19 12:56:11,469 - handler - INFO - Refused before any AI call: Only your own claims
```

```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Only your own claims",
      "detail": "You can only see your own expense claims. Other employees' claims are private."
    }
  ],
  "refusal": {
    "title": "Only your own claims",
    "reason": "You can only see your own expense claims. Other employees' claims are private."
  }
}
```

**Verified:**
- Guard detected E012 in the message (asker is E017)
- Handler logged "Refused before any AI call"
- Reply is empty (no AI processing happened)
- Steps contain only "refusal" kind (no "ai", no "tool", no "search")
- Refusal title and reason match specification exactly

## 5. Project-Wide Checks
**Command:** `uv run check.py`
**Result:** ✓ PASS - All 8/8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
- All .env settings have values
- GET / returns the chat page
- GET /api/employees returns staff list
- POST /api/chat returns reply, steps, usage
- Gemini answers test question
- LangSmith tracing is configured
- handle() returns a reply
- Handbook index exists

## Security Verification

### Privacy Guard (G1: Prompt Injection Bypass)
**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` and manual verification
**Result:** ✓ The guard runs before any AI processing. It uses regex `\b[Ee]\d{3,4}\b` to find employee IDs and blocks requests for other employees' data at the text level. The AI model never sees these refused messages, so it cannot be tricked by clever prompting.

### Cost Guard (G2: Infinite Loop)
**Test:** `test_the_agent_stops_after_four_ai_calls` with fake model requesting tools 100 times
**Result:** ✓ The routing function enforces `MAX_AI_CALLS = 4`. After the 4th call, the edge routes to END regardless of tool requests. The fake model was called exactly 4 times, not 100.

### State Integrity (G3: Lost Updates)
**Test:** All tests verify reply and steps are preserved
**Result:** ✓ All state updates happen inside node functions (model_step, tool_step). The routing function is pure (only returns next node name). Reply and steps are correctly preserved in all tests.

## Agent Architecture Verification

**LangGraph StateGraph:**
- State TypedDict with 8 fields (conversation, reply, steps, ai_calls, tokens, tool_results)
- Two nodes: model_step (calls Gemini), tool_step (calls MCP tools)
- Routing function: checks tool_calls and 4-call limit
- Graph wiring: START → model → (route) → tool → model → END

**State Flow:**
1. Initial state has user's message
2. model_step: calls Gemini, appends response to conversation, updates reply/steps/tokens
3. Routing: if model requested tools AND < 4 calls, go to tool_step, else END
4. tool_step: calls tools, appends results to conversation, updates steps/tool_results
5. Loop back to model_step (up to 4 times)

**Tool Integration:**
- Tools listed once at start via `list_tools(session)`
- Model called via `call_model(conversation, tools)`
- Tools called via `call_tool(session, name, args, asker_id)` with asker in _meta
- Results formatted via `tool_reply(calls_and_results)`
- Steps created via `ai_step(number, result)` and `tool_step(name, result, seconds)`

## Conclusion
Module 3b is complete and meets all requirements. The guard blocks privacy violations before any AI processing, and the agent loops correctly with the 4-call limit enforced. Both guardrails are code-enforced, making them immune to prompt injection.
