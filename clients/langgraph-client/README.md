# LangGraph MCP Client (Python)

Integration example showing how to use MCP tools within a LangGraph ReAct agent.

## Purpose

This example demonstrates:
- Converting MCP tools to LangChain/LangGraph format
- Creating a ReAct agent that uses MCP capabilities
- Autonomous agent decision-making with external tools
- Separation of concerns: MCP provides tools, LangGraph provides orchestration

## Key Concept

**MCP tools become LangChain/LangGraph tools.**

- **MCP Server** provides the tools (search_flights, search_hotels)
- **LangGraph** controls the agent workflow (when to call tools, reasoning loops)
- **Language Model** (Claude) decides which tools to use based on the user's request

## Prerequisites

```bash
# Install dependencies
pip install langchain-mcp
pip install langgraph
pip install langchain-anthropic
pip install anthropic

# Or using requirements.txt
pip install -r requirements.txt
```

## Running the Example

```bash
# Set API key
export ANTHROPIC_API_KEY="your-api-key-here"

# Run the client
python langgraph_mcp_client.py
```

## What Happens

### Step-by-Step Flow

**1. Connect to MCP Server**
```python
toolkit = MCPToolkit(
    server_command="npx",
    server_args=["-y", "@modelcontextprotocol/server-travel"]
)
```
Establishes connection to the Travel MCP server via stdio transport.

**2. Load MCP Tools**
```python
tools = await toolkit.get_tools()
# Returns LangChain tools wrapping MCP capabilities
```
The toolkit automatically converts MCP tools to LangChain's tool format.

**3. Create ReAct Agent**
```python
agent = create_react_agent(
    model=ChatAnthropic(model="claude-sonnet-4-20250514"),
    tools=tools
)
```
Creates a ReAct (Reasoning + Acting) agent with Claude and MCP tools.

**4. Invoke Agent**
```python
result = await agent.ainvoke({
    "messages": [("user", "Plan a trip to Barcelona...")]
})
```
Agent autonomously decides which tools to call and when.

### Agent Workflow

```
User Request
    ↓
Agent Reasoning: "I need to search for flights"
    ↓
[Tool Call] search_flights(origin=SFO, destination=BCN, ...)
    ↓
[Tool Result] Found 3 flights
    ↓
Agent Reasoning: "Now I need hotels"
    ↓
[Tool Call] search_hotels(city=Barcelona, ...)
    ↓
[Tool Result] Found 5 hotels
    ↓
Agent Reasoning: "I have everything needed"
    ↓
Agent Response: "Here's your complete travel plan..."
```

## Architecture

### Separation of Concerns

```
┌─────────────────────────────────────────────────────────┐
│                    User Request                         │
└─────────────────────┬───────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────┐
│                 LangGraph Agent                         │
│  • Maintains conversation state                         │
│  • Decides when to use tools                            │
│  • Orchestrates multi-step workflows                    │
│  • Manages reasoning loops                              │
└─────────────────────┬───────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────┐
│              langchain-mcp Adapter                      │
│  • Converts MCP tools to LangChain format               │
│  • Manages MCP server connection                        │
│  • Routes tool calls to MCP server                      │
└─────────────────────┬───────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────────┐
│                  MCP Server                             │
│  • Provides tools (search_flights, search_hotels)       │
│  • Executes tool logic                                  │
│  • Returns results                                      │
└─────────────────────────────────────────────────────────┘
```

### Role Clarification

| Component | Responsibility | Example |
|-----------|----------------|---------|
| **MCP Server** | Owns external capabilities | Knows how to search flights |
| **langchain-mcp** | Bridges MCP and LangChain | Converts tool schemas |
| **LangGraph** | Orchestrates agent workflow | Decides to search flights then hotels |
| **Claude** | Reasons about what to do | "I need flight options first" |

## ReAct Pattern

LangGraph's ReAct agent follows this loop:

1. **Reason** - Think about the current state and what to do next
2. **Act** - Use a tool if needed
3. **Observe** - Examine the tool's result
4. **Repeat** - Continue until the task is complete

```python
# Pseudocode of what happens internally
while not task_complete:
    thought = agent.think(current_state)
    
    if thought.requires_tool:
        tool_result = execute_tool(thought.tool_choice)
        current_state.add(tool_result)
    else:
        final_answer = agent.respond(current_state)
        break
```

## Expected Output

```
=== LangGraph MCP Client Example ===

Step 1: Connecting to Travel MCP server...
✓ Connected to server

Step 2: Loading MCP tools...
Loaded 6 tools:
  - search_flights: Search for available flights between cities
  - search_hotels: Search for hotel accommodations
  - book_flight: Book a selected flight
  - book_hotel: Book a selected hotel
  - convert_currency: Convert between currencies
  - get_exchange_rate: Get current exchange rates

Step 3: Creating LangGraph ReAct agent...
✓ Agent created with MCP tools

Step 4: Invoking agent with user request...
User: "Plan a 7-day trip to Barcelona for 2 people..."

Agent workflow:
  [Agent] I'll help you plan a trip to Barcelona...
  [Tool Call] search_flights(...)
  [Tool Result] {"flights": [...]}
  [Agent] Great! Found several options. Now for hotels...
  [Tool Call] search_hotels(...)
  [Tool Result] {"hotels": [...]}
  [Agent] Here's a complete plan: Flights: $1,300...

=== Example Complete ===
```

## Advantages of LangGraph + MCP

### 1. State Management

LangGraph automatically maintains conversation state across tool calls:

```python
# Conversation state is preserved
agent.invoke({"messages": [("user", "Find flights to Barcelona")]})
# Later in the conversation:
agent.invoke({"messages": [("user", "What about hotels?")]})
# Agent remembers we're planning a Barcelona trip
```

### 2. Error Recovery

LangGraph can retry failed tool calls:

```python
agent = create_react_agent(
    model=llm,
    tools=tools,
    max_iterations=10,  # Allow retries
)
```

### 3. Human-in-the-Loop

Add approval gates for sensitive operations:

```python
from langgraph.prebuilt import ToolNode

def should_continue(state):
    last_message = state["messages"][-1]
    if "book_" in last_message.tool_calls[0]["name"]:
        # Request approval for booking
        return "request_approval"
    return "continue"

# Add conditional edge for approval
graph.add_conditional_edges("agent", should_continue)
```

### 4. Multi-Server Coordination

Easily combine tools from multiple MCP servers:

```python
travel_tools = await MCPToolkit("travel-server").get_tools()
weather_tools = await MCPToolkit("weather-server").get_tools()
calendar_tools = await MCPToolkit("calendar-server").get_tools()

all_tools = travel_tools + weather_tools + calendar_tools

agent = create_react_agent(model=llm, tools=all_tools)
```

## Production Considerations

For production use:

✅ **Add Checkpointing**
```python
from langgraph.checkpoint.memory import MemorySaver

checkpointer = MemorySaver()
agent = create_react_agent(model=llm, tools=tools, checkpointer=checkpointer)
```

✅ **Implement Streaming**
```python
async for event in agent.astream_events(input_data):
    if event["event"] == "on_chat_model_stream":
        print(event["data"]["chunk"].content)
```

✅ **Add Monitoring**
```python
from langsmith import traceable

@traceable
async def run_agent(user_input):
    return await agent.ainvoke({"messages": [("user", user_input)]})
```

✅ **Handle Timeouts**
```python
import asyncio

try:
    result = await asyncio.wait_for(
        agent.ainvoke(input_data),
        timeout=30.0
    )
except asyncio.TimeoutError:
    print("Agent took too long")
```

## Comparison: Basic Client vs LangGraph

| Feature | Basic MCP Client | LangGraph Client |
|---------|------------------|------------------|
| **Tool Discovery** | Manual | Automatic |
| **Tool Routing** | Manual | Automatic |
| **State Management** | Manual | Built-in |
| **Error Handling** | Manual | Built-in |
| **Multi-step Logic** | Manual | Agent-driven |
| **Conversation Context** | None | Maintained |
| **Complexity** | Low | Medium |
| **Use Case** | Learning, simple scripts | Production agents |

## Further Reading

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [langchain-mcp Package](https://github.com/langchain-ai/langchain-mcp)
- [ReAct Pattern Paper](https://arxiv.org/abs/2210.03629)
- [LangSmith for Monitoring](https://smith.langchain.com/)
