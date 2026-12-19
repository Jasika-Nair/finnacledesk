# Requirements Verification Questions - Module 3b

## Question 1: Staff ID Pattern Matching
When detecting another employee's ID in the message, should the guard:

A. Match only the exact pattern E followed by digits (E012, e012) (recommended)  
B. Also match variations like "employee 012" or "staff 012"  
C. Use a word boundary check to avoid matching inside words like "WE012xyz"  
D. Other (please describe)

**Recommended:** A with word boundaries - Match `\b[Ee]\d{3}\b` to catch E012 or e012 as complete words, avoiding false positives in codes like "WE012" while catching the standard employee ID format.

[Answer]: D-Match the letter E, uppercase or lowercase, followed by exactly three or four digits, as a complete word. Use word boundaries. Examples: E012, e012, E1234. Do not match IDs embedded inside other words. Compare employee IDs case-insensitively with the asker's ID. If any detected ID belongs to another employee, refuse the entire request.

---

## Question 2: Guard Refusal Message
What should the refusal title and reason say when another employee's ID is detected?

A. Generic: title "Access denied", reason "You can only view your own information" (recommended)  
B. Specific: title "Privacy violation", reason "You requested E012's data but you are E017"  
C. Helpful: title "Not allowed", reason "To see another employee's data, contact HR"  
D. Other (please describe)

**Recommended:** A - A clear but generic message that doesn't reveal why we're refusing (whether the other employee exists, what data they have, etc.). It's professional and doesn't leak information.

[Answer]: D-Use the exact refusal:

Title: "Only your own claims"

Reason: "You can only see your own expense claims. Other employees' claims are private."

Do not repeat the other employee's ID.

## Question 3: Agent State Structure
What should the agent's LangGraph state TypedDict contain?

A. Minimal: conversation (list of Content), reply (str), steps (list), ai_calls (int), tokens, tool_results (recommended)  
B. Also include: session and asker_id passed through state  
C. Also include: tools list cached in state  
D. Other (please describe)

**Recommended:** A - Keep state minimal. Session and asker_id can be passed via closure/partial. Tools are listed once at the start. State only holds what changes: the conversation, the reply being built, steps, counts.

[Answer]: D-Keep the conversation, reply, steps, AI call count, token usage and tool results. Everything needed by answer() must be preserved in state and built up in chronological order. Tool results should accumulate rather than overwrite previous results.

---

## Question 4: Routing Logic After Model Call
After the model step, when should the edge route to the tool step versus END?

A. Route to tools if: model requested tools AND ai_calls < MAX_AI_CALLS; else END (recommended)  
B. Route to tools if: model requested tools (ignore call limit in routing, enforce in model step)  
C. Route to tools if: model requested tools AND ai_calls < MAX_AI_CALLS AND tools are not empty  
D. Other (please describe)

**Recommended:** A - The routing edge makes the decision: if the model wants tools and we haven't hit the limit, call them. Otherwise end. This keeps the guard clear and in one place.

[Answer]: A

---

## Question 5: What Happens at MAX_AI_CALLS?
When the agent reaches 4 AI calls and the model still wants more tools, what should happen?

A. Stop immediately, return whatever reply exists (may be empty string) (recommended)  
B. Stop and return a default message like "I need more steps to answer this"  
C. Make one final AI call without tools to force an answer  
D. Other (please describe)

**Recommended:** A - The requirement says "stop after 4 AI calls". If the reply is empty, handler.py already has fallback logic that returns FINANCE_TEAM_REPLY. Keep the agent simple: just enforce the limit.

[Answer]: A

---

## Question 6: Tool Result Storage Format
How should tool results be stored in state for handler.py's citation logic?

A. List of dicts: `[{"name": tool_name, "data": result}, ...]` (recommended)  
B. Dict by tool name: `{"search_handbook": [...results...], "get_my_expense_claims": [...]}`  
C. Keep the raw tool_reply Content object  
D. Other (please describe)

**Recommended:** A - The test and handler.py expect `tool_results` as a list of `{"name": ..., "data": ...}`. This format lets handler accumulate results from multiple tool calls and filter by name for citations.

[Answer]: A

---

## Assumptions

1. **Employee ID format:** Staff IDs are always E followed by exactly 3 digits (E012, E017, etc.). The guard checks for this pattern case-insensitively with word boundaries.

2. **Case sensitivity:** The comparison between found IDs and asker_id is case-insensitive (e012 equals E012).

3. **Multiple IDs in one message:** If a message contains multiple staff IDs and any one is not the asker's, refuse the entire message.

4. **Initial conversation:** The agent starts with the user's text message as the first Content in the conversation list, role="user".

5. **Tool results accumulate:** If the model requests tools multiple times in one message, all tool results accumulate in the tool_results list.

6. **Step ordering:** Steps are appended in chronological order: ai_step after each model call, tool_step after each tool call. The final list shows the exact sequence of operations.

7. **Token accumulation:** input_tokens, output_tokens, and total_tokens are summed across all AI calls in one message.

8. **LangGraph StateGraph:** The graph uses `StateGraph` from langgraph.graph with explicit state type, START and END nodes, and conditional edges for routing.
