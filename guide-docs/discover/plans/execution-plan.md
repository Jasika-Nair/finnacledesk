# Execution Plan - Module 3b

## Files to Add or Change

### 1. `guard.py` (modify)
Fill the `refusal_for(text, asker_id)` function.

**What will be added:**
- Regex pattern `\b[Ee]\d{3,4}\b` to find employee IDs in the message text
- Logic to extract all matching IDs from the text
- Case-insensitive comparison of each found ID with asker_id
- Return None if no IDs found or all IDs match the asker (case-insensitive)
- Return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}` if any ID belongs to another employee

**Why this matters:** The guard is the first line of defense against privacy violations. It runs before any AI call, so even if someone tries to trick the AI with clever prompting, the guard blocks it at the text level.

### 2. `agent.py` (modify)
Fill the `answer(session, text, asker_id)` function with a LangGraph StateGraph.

**What will be added:**
- Import statements: `TypedDict`, `StateGraph`, `START`, `END` from langgraph, `Content`, `Part` from google.genai.types
- State TypedDict with fields: conversation (list of Content), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- `model_step(state)` function:
  - Lists tools from MCP session once at start (cached outside)
  - Calls `call_model()` with current conversation and tools
  - Appends model's Content to conversation
  - Updates reply if model provided text
  - Appends ai_step to steps
  - Increments ai_calls
  - Accumulates token counts
  - Returns updated state
- `tool_step(state)` function:
  - Extracts tool_calls from last conversation message
  - For each tool call: calls `call_tool()` via MCP, records result, appends tool_step to steps
  - Appends tool_reply Content to conversation
  - Accumulates tool results as `{"name": ..., "data": ...}`
  - Returns updated state
- `should_continue(state)` routing function:
  - Checks if last message has tool_calls and ai_calls < MAX_AI_CALLS
  - Returns "tool_step" if yes, END if no
  - Pure function: only reads state, no modifications
- StateGraph construction:
  - Define graph with State type
  - Add nodes: model_step, tool_step
  - Add edge: START → model_step
  - Add conditional edge: model_step → (should_continue decides) → tool_step or END
  - Add edge: tool_step → model_step
  - Compile graph
- Graph invocation:
  - Initial state with user's message as first Content
  - Invoke graph
  - Extract final state
  - Return dict with reply, steps, ai_calls, tokens, tool_results

**Why LangGraph:** LangGraph manages the state transitions cleanly. The model decides whether to call tools, and the graph routes accordingly. The 4-call limit is enforced in the routing decision, stopping a confused model from looping forever.

## Tests to Run

### Automated Tests
1. `uv run pytest tests/test_module3b.py` - 7 tests:
   - Guard refuses other employee IDs (3 parametrized cases)
   - Guard allows own ID or no ID (3 parametrized cases)
   - Refused message makes no AI/tool calls
   - Agent calls tool then answers
   - Steps in chronological order
   - Tokens summed correctly
   - Agent stops after 4 calls
   - Two messages through chat page route

2. `uv run check.py` - Project-wide checks

### Manual Verification
3. `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001 from handbook
4. `uv run ask.py "What is the status of my last claim?" --as E017` - Should mention EXP-0033
5. `uv run ask.py "Show me E012's claims" --as E017` - Should refuse with no AI/tool steps

## What Will NOT Be Done

### Out of Scope for This Module
- **No conversation memory:** Each message is independent. The agent doesn't remember previous messages in the session. (Full build adds this.)
- **No follow-up questions:** The agent doesn't ask the user for clarification. It answers from available tools or says it can't answer. (Full build adds this.)
- **No allow-list:** The guard uses regex only. It doesn't check a YAML file of approved cross-employee queries. (Full build adds this for HR/Finance roles.)
- **No streaming:** The response is returned complete, not streamed. (Full build adds streaming for long answers.)
- **No LangSmith visualization of the graph:** The agent is traced as one chain call, not as a graph. LangGraph tracing integration is in the full build.
- **No retry logic inside the agent:** If a tool fails, the error is passed back to the model in tool_reply. The model can try again (within the 4-call limit), but the agent doesn't automatically retry. (Full build may add smart retries.)
- **No new dependencies:** Use only langgraph 1.2.16 (already pinned) and google.genai types (already imported in model_tools.py).
- **No changes to other files:** handler.py, model_tools.py, mcp_runtime.py, test files remain unchanged.

## Work Estimate
Two units of work:
1. **Guard function:** ~15 lines (regex, comparison, return dict or None)
2. **Agent function:** ~100 lines (State TypedDict, 2 node functions, 1 routing function, graph construction, invocation logic)

Total: approximately 115 lines of code plus imports and docstrings.
