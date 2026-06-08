# LangGraph MCP Host

An AI agent application built with LangGraph that consumes the travel planning MCP server. Demonstrates stateful, multi-turn conversations with tool calling, memory, and checkpointing.

## Architecture

```
User Input
    ↓
LangGraph Agent (ReAct)
    ↓
Claude LLM (decides tool usage)
    ↓
MCP Tool Adapter
    ↓
Travel MCP Server (stdio)
    ↓
Tool Results
    ↓
Agent Response
```

## Key Features

- **Stateful Conversations** - Maintains context across multiple turns
- **Memory Checkpointing** - Conversation state persists within session
- **ReAct Pattern** - Reason → Act → Observe loop for complex tasks
- **Dynamic Tool Loading** - Automatically adapts all MCP tools
- **Type Safety** - Pydantic models generated from MCP schemas

## Requirements

```bash
pip install langgraph langchain-anthropic mcp

# Set API key
export ANTHROPIC_API_KEY='your-api-key-here'
```

## Usage

```bash
python app.py
```

### Example Interaction

```
You: I want to plan a trip to Barcelona for 5 days with a $2500 budget

Agent: I'll help you plan a trip to Barcelona! Let me search for flights and hotels.
[Uses search_flights and search_hotels tools]
I found several options. Here are the best matches for your budget...

You: What's the weather like in June?

Agent: Let me check the weather forecast for Barcelona in June.
[Uses weather resource]
The weather in Barcelona during June is...

You: Book the United flight and the Hotel Arts

Agent: Before I proceed with booking, I need to confirm:
- Flight: United Airlines UA 847 - $650
- Hotel: Hotel Arts Barcelona - $1225 for 5 nights
- Total: $1875

Shall I proceed with these bookings?
```

## How It Works

### 1. MCP Tool Adaptation

The `MCPToolAdapter` converts MCP tools into LangChain-compatible tools:

```python
class MCPToolAdapter:
    async def initialize(self):
        # List tools from MCP server
        tools_result = await self.session.list_tools()

        for mcp_tool in tools_result.tools:
            # Convert JSON Schema to Pydantic model
            InputModel = create_model(...)

            # Create async tool function
            async def tool_func(**kwargs):
                result = await self.session.call_tool(...)
                return result

            # Wrap as LangChain StructuredTool
            lc_tool = StructuredTool(...)
            self.tools.append(lc_tool)
```

### 2. ReAct Agent Creation

LangGraph's `create_react_agent` provides the reasoning loop:

```python
agent = create_react_agent(
    llm,              # Claude model
    tools,            # MCP tools (adapted)
    checkpointer=memory,  # Conversation state
)
```

The ReAct pattern:
1. **Reason** - Agent decides what to do next
2. **Act** - Calls one or more tools
3. **Observe** - Reviews tool results
4. **Repeat** - Continues until task is complete

### 3. Stateful Conversation

Memory checkpointing preserves context:

```python
config = {"configurable": {"thread_id": "travel-planning-session"}}

async for event in agent.astream(
    {"messages": [HumanMessage(content=user_input)]},
    config=config  # Links messages to same thread
):
    # Process events...
```

### 4. Streaming Events

The agent streams events as it works:

```python
async for event in agent.astream(...):
    for value in event.values():
        if "messages" in value:
            # Extract and display AI messages
```

## Code Structure

```python
# 1. Connect to MCP server
session = await ClientSession(read, write)
await session.initialize()

# 2. Load and adapt tools
adapter = MCPToolAdapter(session)
tools = await adapter.initialize()

# 3. Create LLM
llm = ChatAnthropic(model="claude-3-5-sonnet-20241022")

# 4. Create agent with memory
agent = create_react_agent(llm, tools, checkpointer=MemorySaver())

# 5. Run conversation loop
async for event in agent.astream({"messages": [...]}, config):
    # Process and display responses
```

## When to Use This Pattern

Use LangGraph + MCP when you need:

✅ **Multi-turn conversations** - Context matters across messages  
✅ **Complex reasoning** - Agent needs to plan and execute steps  
✅ **State management** - Track user preferences, partial results  
✅ **Checkpointing** - Save/resume conversations  
✅ **Tool orchestration** - Coordinate multiple tool calls  

Don't use when:
- Single-shot queries (use simple client)
- No conversation history needed
- Stateless API endpoints suffice

## Comparison with Other Patterns

| Pattern | State | Reasoning | Complexity | Best For |
|---------|-------|-----------|------------|----------|
| **Simple Client** | None | None | Low | Testing, scripts |
| **LangGraph** | Full | ReAct | Medium | Conversational agents |
| **Google ADK** | Managed | Built-in | Medium | Gemini production apps |

## Advanced Features

### Custom System Prompts

```python
from langchain_core.messages import SystemMessage

agent = create_react_agent(
    llm,
    tools,
    state_modifier=SystemMessage(
        content="You are a travel planning expert. Always confirm bookings before executing."
    )
)
```

### Resource Integration

Add MCP resources as context:

```python
async def get_context_resources(session):
    """Load MCP resources into agent context."""
    prefs = await session.read_resource("travel://preferences/user123")
    weather = await session.read_resource("weather://forecast/Barcelona/2024-06-15")

    return f"User Preferences:\n{prefs}\n\nWeather:\n{weather}"
```

### Prompt Workflows

Use MCP prompts to initialize conversations:

```python
prompt_result = await session.get_prompt("plan_vacation", arguments={
    "destination": "Barcelona",
    "duration": 7,
    "budget": 3000
})

# Inject prompt messages into agent
initial_messages = [
    msg for msg in prompt_result.messages
]
```

## Troubleshooting

**API Key Error:**
```
Error: ANTHROPIC_API_KEY environment variable not set
```
Set your Anthropic API key: `export ANTHROPIC_API_KEY='sk-...'`

**Import Error:**
```
Error: Missing required package - No module named 'langgraph'
```
Install dependencies: `pip install langgraph langchain-anthropic mcp`

**MCP Connection Error:**
```
Error: [Errno 2] No such file or directory
```
Ensure the server is installed: `cd server && pip install -e .`

**Tool Execution Failures:**
Check tool schemas match the MCP server's inputSchema. Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Performance Considerations

- **Streaming** - Use `astream()` for responsive UX
- **Checkpointing** - MemorySaver is in-memory only; use persistent storage for production
- **Tool Parallelization** - LangGraph can call multiple tools in parallel
- **Token Usage** - Track `llm.get_num_tokens()` for cost monitoring

## Next Steps

1. Add custom tools beyond MCP server
2. Implement persistent checkpointing (PostgreSQL, Redis)
3. Add human-in-the-loop for approval flows
4. Deploy with LangServe for REST API
5. Integrate with LangSmith for observability

## Further Reading

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [ReAct Pattern Explained](https://arxiv.org/abs/2210.03629)
- [LangChain MCP Integration](https://python.langchain.com/docs/integrations/tools/)
- [Building Conversational Agents](https://langchain-ai.github.io/langgraph/tutorials/introduction/)
