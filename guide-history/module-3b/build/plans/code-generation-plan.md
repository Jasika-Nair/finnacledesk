# Code Generation Plan - Module 3b

## Part 1: The Guard (guard.py)

### Step 1: Import re module for regex
- [x] Add `import re` at the top of guard.py

**Why:** We need regex to find employee ID patterns in the text.

---

### Step 2: Define the employee ID regex pattern
- [x] Create pattern constant: `EMPLOYEE_ID_PATTERN = re.compile(r'\b[Ee]\d{3,4}\b')`

**Why:** This pattern matches E followed by 3 or 4 digits as a complete word (E012, e012, E1234), avoiding false matches inside other words.

---

### Step 3: Implement refusal_for function logic
- [x] Find all employee IDs in text using `EMPLOYEE_ID_PATTERN.findall(text)`
- [x] If no IDs found, return None (let it through)
- [x] For each found ID, compare case-insensitively with asker_id using `.upper()`
- [x] If any ID doesn't match asker_id, return refusal dict: `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- [x] If all IDs match asker_id (or no IDs), return None

**Why:** The guard blocks requests for other employees' data at the text level before any AI processing. Case-insensitive comparison handles e012 vs E012.

---

## Part 2: The Agent (agent.py)

### Step 4: Add imports for LangGraph and types
- [x] Add `import time` for timing tool calls
- [x] Add `from typing import TypedDict` for state type
- [x] Add `from google.genai import types` for Content and Part
- [x] Add `from langgraph.graph import StateGraph, START, END` for graph construction
- [x] Add `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

**Why:** LangGraph needs explicit state types. We use the helper functions from model_tools to keep the code clean.

---

### Step 5: Define the State TypedDict
- [x] Create `class State(TypedDict):` with fields:
  - `conversation: list[types.Content]` - the growing conversation with the model
  - `reply: str` - the final text reply to return
  - `steps: list[dict]` - chronological list of ai_step and tool_step dicts
  - `ai_calls: int` - count of model calls so far
  - `input_tokens: int` - summed input tokens
  - `output_tokens: int` - summed output tokens
  - `total_tokens: int` - summed total tokens
  - `tool_results: list[dict]` - accumulated tool results as {"name": ..., "data": ...}

**Why:** TypedDict gives us type hints and makes the state structure explicit. Each field tracks one aspect of the conversation or metrics.

---

### Step 6: Implement model_step function
- [x] Define `def model_step(state: State, tools: list[dict]) -> State:`
- [x] Extract `conversation` from state
- [x] Call `result = await call_model(conversation, tools)` 
- [x] Append `result["content"]` to conversation
- [x] If `result["text"]`, set `reply = result["text"]`
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to steps
- [x] Increment `ai_calls` by 1
- [x] Add result's input_tokens, output_tokens, total_tokens to state's accumulators
- [x] Return updated state dict

**Why:** The model_step calls Gemini and updates all state fields. It increments ai_calls so we can enforce the 4-call limit. It preserves the model's Content object in the conversation for Gemini 3's thought signatures.

---

### Step 7: Implement tool_step function
- [x] Define `def tool_step(state: State, session, asker_id) -> State:`
- [x] Extract last message from conversation (the model's Content with tool_calls)
- [x] Get `tool_calls` from that Content's parts
- [x] For each tool call:
  - Record start time
  - Call `result = await call_tool(session, call.name, call.args, asker_id)`
  - Calculate elapsed seconds
  - Append `tool_step(call.name, result, seconds)` to steps
  - Append `{"name": call.name, "data": result}` to tool_results
  - Collect (call, result) tuple for tool_reply
- [x] Create tool_reply Content from collected tuples: `tool_reply(calls_and_results)`
- [x] Append tool_reply Content to conversation
- [x] Return updated state dict

**Why:** The tool_step executes all tools the model requested and formats the results back into the conversation. It accumulates tool_results for handler.py's citation logic. Timing each tool call helps with debugging slow tools.

---

### Step 8: Implement should_continue routing function
- [x] Define `def should_continue(state: State) -> str:`
- [x] Get last message from conversation
- [x] Check if it has function_call parts: `tool_calls = [p.function_call for p in last.parts if p.function_call]`
- [x] If `tool_calls` and `state["ai_calls"] < MAX_AI_CALLS`, return "tool_step"
- [x] Otherwise return END

**Why:** This pure function enforces the two guardrails: (1) only route to tools if model requested them, (2) stop after 4 AI calls. It's pure (only reads state, no modifications) because LangGraph ignores state changes in edges.

---

### Step 9: Build the StateGraph
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step_wrapper)` and `graph.add_node("tool_step", tool_step_wrapper)`
- [x] Add edge: `graph.add_edge(START, "model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})`
- [x] Add edge: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`

**Why:** This wiring creates the loop: START → model → (route) → tool → model → (route) → END. The conditional edge is where the 4-call limit is enforced.

---

### Step 10: Create wrapper functions for nodes with closures
- [x] Create `model_step_wrapper` that captures `tools` and calls model_step
- [x] Create `tool_step_wrapper` that captures `session` and `asker_id` and calls tool_step

**Why:** LangGraph nodes receive only state as argument. We need to pass tools, session, and asker_id into our node functions, so we use closures or functools.partial to capture them.

---

### Step 11: Implement the answer function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] List tools once: `tools = await list_tools(session)`
- [x] Create initial state with:
  - `conversation = [types.Content(role="user", parts=[types.Part(text=text)])]`
  - `reply = ""`
  - `steps = []`
  - `ai_calls = 0`
  - All token counts = 0
  - `tool_results = []`
- [x] Invoke graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict: `{"reply": final_state["reply"], "steps": final_state["steps"], "ai_calls": final_state["ai_calls"], "input_tokens": final_state["input_tokens"], "output_tokens": final_state["output_tokens"], "total_tokens": final_state["total_tokens"], "tool_results": final_state["tool_results"]}`

**Why:** The answer function is the entry point. It sets up initial state, runs the graph, and extracts the final result in the format handler.py expects.

---

### Step 12: Run automated tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all 7 tests pass

**Why:** The tests verify: guard works, refused messages bypass agent, agent loops correctly, steps in order, tokens summed, 4-call limit enforced, works through chat route.

---

### Step 13: Run manual verification - handbook question
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001

**Why:** This tests the real Gemini model with the real search_handbook tool. It confirms the agent can find handbook answers.

---

### Step 14: Run manual verification - claims question
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify the reply mentions EXP-0033 only (not other employees' claims)

**Why:** This tests the get_my_expense_claims tool works through the agent and respects the asker_id metadata.

---

### Step 15: Run manual verification - refused question
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify the response is a refusal
- [x] Verify steps show only "refusal" kind, no "ai" or "tool" steps

**Why:** This confirms the guard blocks the request before any AI call or tool call happens.

---

### Step 16: Run project-wide checks
- [x] Run `uv run check.py` and verify all checks pass

**Why:** Ensures code quality, no regressions in existing features.
