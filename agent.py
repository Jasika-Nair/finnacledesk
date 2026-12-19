"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state that flows through the LangGraph."""
    conversation: list[types.Content]  # the growing conversation with the model
    reply: str  # the final text reply to return
    steps: list[dict]  # chronological list of ai_step and tool_step dicts
    ai_calls: int  # count of model calls so far
    input_tokens: int  # summed input tokens
    output_tokens: int  # summed output tokens
    total_tokens: int  # summed total tokens
    tool_results: list[dict]  # accumulated tool results as {"name": ..., "data": ...}


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # List tools once at the start
    tools = await list_tools(session)
    
    # Define the model step node
    async def model_step_node(state: State) -> State:
        """Call the model with the current conversation and available tools."""
        result = await call_model(state["conversation"], tools)
        
        # Update conversation with model's response
        conversation = state["conversation"] + [result["content"]]
        
        # Update reply if model provided text
        reply = result["text"] if result["text"] else state["reply"]
        
        # Append ai_step to steps
        steps = state["steps"] + [ai_step(state["ai_calls"] + 1, result)]
        
        # Increment ai_calls and accumulate tokens
        ai_calls = state["ai_calls"] + 1
        input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
        output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
        total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
        
        return {
            "conversation": conversation,
            "reply": reply,
            "steps": steps,
            "ai_calls": ai_calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "tool_results": state["tool_results"],
        }
    
    # Define the tool step node
    async def tool_step_node(state: State) -> State:
        """Execute all tools the model requested."""
        # Get the last message (model's response with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [p.function_call for p in last_message.parts if p.function_call]
        
        calls_and_results = []
        new_steps = []
        new_tool_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                seconds = round(time.time() - start, 2)
                new_steps.append(tool_step(call.name, result, seconds))
                new_tool_results.append({"name": call.name, "data": result})
                calls_and_results.append((call, result))
            except Exception as e:
                seconds = round(time.time() - start, 2)
                new_steps.append(tool_step(call.name, e, seconds))
                calls_and_results.append((call, e))
        
        # Create tool reply content for the conversation
        tool_reply_content = tool_reply(calls_and_results)
        conversation = state["conversation"] + [tool_reply_content]
        
        # Accumulate steps and tool results
        steps = state["steps"] + new_steps
        tool_results = state["tool_results"] + new_tool_results
        
        return {
            "conversation": conversation,
            "reply": state["reply"],
            "steps": steps,
            "ai_calls": state["ai_calls"],
            "input_tokens": state["input_tokens"],
            "output_tokens": state["output_tokens"],
            "total_tokens": state["total_tokens"],
            "tool_results": tool_results,
        }
    
    # Define the routing function
    def should_continue(state: State) -> str:
        """Route to tool_step if model requested tools and under MAX_AI_CALLS, else END."""
        last_message = state["conversation"][-1]
        tool_calls = [p.function_call for p in last_message.parts if p.function_call]
        
        if tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tool_step"
        else:
            return END
    
    # Build the StateGraph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step_node)
    graph.add_node("tool_step", tool_step_node)
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})
    graph.add_edge("tool_step", "model_step")
    app = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the format handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
