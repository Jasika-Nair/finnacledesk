# Audit Trail - Module 3a

## Start, 2026-12-19T05:30:00Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the G.U.I.D.E. workflow, existing code (server.py with search_handbook pattern, mcp_runtime.py, test file, data files), checklist, and project structure.

**Decision:** Starting Module 3a. This module adds a privacy-sensitive tool that returns expense claims for the employee who is asking, with asker_id coming from request metadata (never from model arguments). Ready to move to Requirements stage.

## Start Approval, 2026-12-19T05:33:16Z
**Student said:** "approve and proceed"
**Done:** Moving to Requirements stage.
**Decision:** Approved to proceed with requirements questions.

## Requirements, 2026-12-19T05:55:09Z
**Student said:** "proceed"
**Done:** Requirements approved. Defined 6 functional requirements (FR1-FR6) and 3 guardrails (G1-G3) covering privacy, protocol safety, and versioning. Student chose to sort by expense_date (not submitted_on) for "newest first".
**Decision:** Approved to proceed with execution plan.

## Execution Plan, 2026-12-19T05:56:44Z
**Student said:** "proceed"
**Done:** Execution plan approved. One unit of work: modify only finnacle_mcp_server/server.py to add the get_my_expense_claims tool (empty Pydantic model, tool function with CSV reading, filtering, sorting). Tests: pytest, tools_check for E017 and E012, check.py.
**Decision:** Approved to proceed with code generation plan.

## Code Generation Plan, 2026-12-19T06:03:00Z
**Student said:** "proceed"
**Done:** Code generation plan approved. 12 checkboxed steps: imports, empty Pydantic model, tool function with metadata validation, CSV reading and filtering, amount type conversion, sorting by expense_date descending, JSON return, and all tests.
**Decision:** Approved to proceed with code and test run.

## Code and Test Run, 2026-12-19T06:06:34Z
**Student said:** "proceed"
**Done:** Code complete and all tests pass. Added get_my_expense_claims tool to server.py with empty Pydantic input model, asker_id validation, CSV filtering, amount type conversion, and expense_date sorting. Tests: pytest 7/7 passed, E017 sees only EXP-0033, E012 sees EXP-0031 and EXP-0027 in correct order, check.py 8/8 passed.
**Decision:** Approved to proceed with Finish.

## Finish, 2026-12-19T06:06:34Z
**Student said:** "proceed"
**Done:** Module 3a complete. The get_my_expense_claims tool enforces privacy by reading asker_id from request metadata and accepting zero arguments from the AI model. Each employee sees only their own claims, sorted by expense_date descending.
**Decision:** Ready for commit. Waiting for student to stage files and provide commit message.
