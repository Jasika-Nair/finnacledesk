# Audit Trail - Module 3b

## Start, 2026-12-19T07:06:49Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the G.U.I.D.E. workflow, existing code (handler.py, model_tools.py, mcp_runtime.py, guard.py stub, agent.py stub, test file), checklist, and project structure.

**Decision:** Starting Module 3b. This module adds privacy guardrails (guard) and an AI agent loop (agent). The guard refuses messages about other employees before any AI call. The agent runs a model→tool loop up to 4 times. Ready to move to Requirements stage.

## Start Approval, 2026-12-19T07:08:28Z
**Student said:** "proceed"
**Done:** Moving to Requirements stage.
**Decision:** Approved to proceed with requirements questions.

## Requirements, 2026-12-19T07:17:30Z
**Student said:** "proceed"
**Done:** Requirements approved. Defined 10 functional requirements (FR1-FR10) and 3 guardrails (G1-G3) covering privacy guard, agent loop, 4-call limit, step ordering, and token accumulation. Student chose to support 3-4 digit employee IDs and specified exact refusal message wording.
**Decision:** Approved to proceed with execution plan.

## Execution Plan, 2026-12-19T07:20:01Z
**Student said:** "proceed"
**Done:** Execution plan approved. Two units of work: guard.py (regex detection, case-insensitive comparison, refusal dict), agent.py (LangGraph StateGraph with model_step, tool_step, routing function, 4-call limit enforcement). Tests: pytest 7 tests, 3 manual ask.py verifications, check.py.
**Decision:** Approved to proceed with code generation plan.

## Code Generation Plan, 2026-12-19T07:21:32Z
**Student said:** "proceed"
**Done:** Code generation plan approved. 16 checkboxed steps: Part 1 (guard with regex and refusal logic), Part 2 (agent with State TypedDict, model_step, tool_step, routing function, StateGraph construction, wrappers, answer function), testing (pytest, 3 manual ask.py runs, check.py).
**Decision:** Approved to proceed with code and test run.

## Code and Test Run, 2026-12-19T07:29:16Z
**Student said:** "proceed"
**Done:** Code complete and all tests pass. Guard: 15 lines with regex pattern \b[Ee]\d{3,4}\b, case-insensitive comparison, exact refusal message. Agent: 160 lines with LangGraph StateGraph (model_step, tool_step, routing), 4-call limit enforcement. Tests: pytest 12/12 passed, E012 cites FIN-001, E017 sees EXP-0033, refused message shows only refusal step, check.py 8/8 passed.
**Decision:** Approved to proceed with Finish.

## Finish, 2026-12-19T07:29:16Z
**Student said:** "proceed"
**Done:** Module 3b complete. The guard blocks requests for other employees' data before any AI call using regex and code-enforced refusal. The agent runs a LangGraph StateGraph loop (model→tools→model) with 4-call limit enforced in routing. Both guardrails are immune to prompt injection.
**Decision:** Ready for commit. Waiting for student to stage files and provide commit message.
