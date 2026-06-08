# Google ADK MCP Client (Python)

Integration example showing how to use MCP tools with Google's Agent Development Kit and Gemini models.

## Purpose

This example demonstrates:
- Loading MCP tools into Google ADK
- Creating a Gemini-powered agent with MCP capabilities
- Autonomous agent orchestration using external tools
- Clear separation: MCP owns capabilities, ADK owns agent logic

## Key Concept

**ADK agent can use MCP tools through an MCP toolset adapter.**

- **MCP Server** owns external capabilities (search flights, book hotels)
- **ADK Agent** owns agent orchestration (reasoning, planning, execution)
- **Gemini** decides which tools to call based on the task

## Prerequisites

```bash
# Install dependencies
pip install google-generativeai
pip install mcp

# Or using requirements.txt
pip install -r requirements.txt
```

## Running the Example

```bash
# Set API key
export GOOGLE_API_KEY="your-google-api-key-here"

# Run the client
python adk_mcp_client.py
```

## What Happens

### Step-by-Step Flow

**1. Define MCP Server Parameters**
```python
mcp_server_config = {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-travel"],
    "env": {"TRAVEL_API_KEY": "..."}
}
```
Specifies how to start and connect to the MCP server.

**2. Load MCP Tools**
```python
# Conceptual pattern:
toolset = MCPToolset(**mcp_server_config)
tools = await toolset.list_tools()
```
Retrieves tool definitions from the MCP server.

**3. Create ADK Agent**
```python
# Conceptual pattern:
agent = genai.Agent(
    model="gemini-2.0-flash-exp",
    tools=tools  # MCP tools in Gemini format
)
```
Creates a Gemini agent with access to MCP tools.

**4. Invoke Agent**
```python
response = await agent.generate_content(
    "Plan a 7-day trip to Barcelona..."
)
```
Agent autonomously uses tools to complete the task.

### Agent Workflow

```
User Request: "Plan a Barcelona trip"
         ↓
┌─────────────────────────────────────────────┐
│ Gemini Reasoning                            │
│ "I need flight and hotel information"       │
└─────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────┐
│ Tool Selection                              │
│ Decision: Call search_flights               │
└─────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────┐
│ MCP Server Execution                        │
│ search_flights(SFO, BCN, 2024-06-15, 2)     │
│ → Returns 3 flight options                  │
└─────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────┐
│ Gemini Reasoning                            │
│ "Good options. Now need hotels."            │
└─────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────┐
│ Tool Selection                              │
│ Decision: Call search_hotels                │
└─────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────┐
│ MCP Server Execution                        │
│ search_hotels(Barcelona, dates, 2)          │
│ → Returns 5 hotel options                   │
└─────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────┐
│ Gemini Synthesis                            │
│ Creates complete travel plan                │
│ • Flight recommendations                    │
│ • Hotel recommendations                     │
│ • Daily itinerary                           │
│ • Budget breakdown                          │
└─────────────────────────────────────────────┘
```

## Architecture

### Separation of Concerns

```
┌──────────────────────────────────────────────────────┐
│                  User Request                        │
└───────────────────────┬──────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────┐
│              Google ADK Agent                        │
│  • Gemini 2.0 model for reasoning                    │
│  • Function calling orchestration                    │
│  • Conversation state management                     │
│  • Multi-turn interaction handling                   │
└───────────────────────┬──────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────┐
│             MCP Toolset Adapter                      │
│  • Converts MCP tools to Gemini format               │
│  • Manages MCP server connection                     │
│  • Routes function calls to MCP server               │
│  • Handles tool execution results                    │
└───────────────────────┬──────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────┐
│              Travel MCP Server                       │
│  • Provides search_flights tool                      │
│  • Provides search_hotels tool                       │
│  • Executes tool logic                               │
│  • Returns structured results                        │
└──────────────────────────────────────────────────────┘
```

## Expected Output

```
=== Google ADK MCP Client Example ===

Step 1: Defining MCP server connection...
✓ Server config defined

Step 2: Loading MCP tools...
Loaded 2 tools from MCP server:
  - search_flights: Search for available flights
  - search_hotels: Search for hotel accommodations

Step 3: Creating ADK Agent with Gemini...
✓ Agent created with Gemini 2.0 Flash

Step 4: Asking agent to plan Barcelona vacation...
User: "Plan a 7-day trip..."

Agent workflow:

[Agent Thinking]
User wants a 7-day Barcelona trip for 2 people, $3,000 budget.
I need to search for flights first.

[Tool Call] search_flights(origin=SFO, destination=BCN, ...)

[Tool Result]
Found 3 flights: United UA 847 ($650), Lufthansa LH 456 ($580), ...

[Agent Thinking]
Good flight options. Now searching for hotels.

[Tool Call] search_hotels(city=Barcelona, ...)

[Tool Result]
Found 5 hotels: Hotel Arts Barcelona ($175/night), ...

[Agent Response]
────────────────────────────────────
Barcelona 7-Day Trip Plan

✈️  FLIGHTS: United UA 847, $1,300 total
🏨  HOTEL: Hotel Arts Barcelona, $1,225 total
🗓️  ITINERARY: Daily activities...
💰  TOTAL: $2,925 (within budget)

Would you like me to proceed with booking?
────────────────────────────────────
```

## Advantages of ADK + MCP

### 1. Native Gemini Integration

```python
# Gemini models with multimodal capabilities
agent = genai.Agent(
    model="gemini-2.0-flash-exp",
    tools=mcp_tools,
    # Can also process images, audio, video
)
```

### 2. Google Cloud Deployment

Easy deployment to Google Cloud Platform:

```python
# Deploy to Cloud Run
from google.cloud import run_v2

service = run_v2.Service(
    name="travel-agent",
    template=run_v2.ServiceTemplate(
        containers=[run_v2.Container(
            image="gcr.io/project/agent:latest"
        )]
    )
)
```

### 3. Grounding Support

Use MCP resources for grounding:

```python
# Read MCP resource for context
weather = await mcp_server.read_resource(
    "weather://forecast/Barcelona/2024-06-15"
)

# Add as grounding data
agent = genai.Agent(
    model="gemini-2.0-flash-exp",
    tools=mcp_tools,
    grounding_data=[weather]
)
```

### 4. Multi-Server Coordination

Combine tools from multiple MCP servers:

```python
travel_tools = await load_mcp_tools("travel-server")
weather_tools = await load_mcp_tools("weather-server")
calendar_tools = await load_mcp_tools("calendar-server")

all_tools = travel_tools + weather_tools + calendar_tools

agent = genai.Agent(model="gemini-2.0-flash-exp", tools=all_tools)
```

## Role Clarification

### What MCP Server Does
- ✅ Implements tool logic (how to search flights)
- ✅ Manages external API connections
- ✅ Validates tool parameters
- ✅ Returns structured results
- ✅ Handles errors and retries

### What MCP Server Does NOT Do
- ❌ Decide when to use tools (agent's job)
- ❌ Manage conversation state (agent's job)
- ❌ Reason about user requests (model's job)
- ❌ Synthesize results (agent's job)

### What ADK Agent Does
- ✅ Analyzes user requests
- ✅ Decides which tools to call
- ✅ Manages conversation flow
- ✅ Synthesizes tool results
- ✅ Generates responses

### What ADK Agent Does NOT Do
- ❌ Implement tool logic (server's job)
- ❌ Connect to external APIs (server's job)
- ❌ Store tool implementations (server's job)

## Production Considerations

For production use:

✅ **Authentication**
```python
import google.auth

credentials, project = google.auth.default()
agent = genai.Agent(model="gemini-2.0-flash-exp", credentials=credentials)
```

✅ **Error Handling**
```python
try:
    response = await agent.generate_content(user_request)
except Exception as e:
    logger.error(f"Agent failed: {e}")
    return fallback_response()
```

✅ **Monitoring with Cloud Logging**
```python
from google.cloud import logging

client = logging.Client()
logger = client.logger("travel-agent")

logger.log_text(f"Tool call: {tool_name}")
```

✅ **Rate Limiting**
```python
from google.api_core import retry

@retry.Retry(predicate=retry.if_exception_type(ResourceExhausted))
async def call_agent(request):
    return await agent.generate_content(request)
```

## Comparison: LangGraph vs Google ADK

| Feature | LangGraph + MCP | Google ADK + MCP |
|---------|-----------------|------------------|
| **Model** | Any (Claude, GPT, Gemini) | Gemini |
| **Platform** | Model-agnostic | Google Cloud |
| **Deployment** | Any cloud or on-prem | GCP-optimized |
| **State Management** | Explicit graphs | Built-in |
| **Multimodal** | Via LangChain | Native |
| **Grounding** | Manual | Native |
| **Best For** | Flexibility | GCP deployments |

Both approaches work with MCP servers identically - the difference is in agent orchestration, not capability access.

## Further Reading

- [Google AI for Developers](https://ai.google.dev/)
- [Gemini API Documentation](https://ai.google.dev/docs)
- [Google Cloud Run](https://cloud.google.com/run/docs)
- [Function Calling with Gemini](https://ai.google.dev/docs/function_calling)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
