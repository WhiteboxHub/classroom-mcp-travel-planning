# AI Application Hosts: The Complete Picture

An **AI application host** is the component that runs the language model and orchestrates the agent loop. It connects to MCP servers to get capabilities but provides the "brain" (LLM) that uses those capabilities.

## The Three-Layer Architecture

Understanding MCP requires seeing all three layers:

```
┌─────────────────────────────────────────────────────────┐
│  LAYER 1: USER INTERFACE                                │
│  - Web app, CLI, IDE extension, mobile app              │
│  - What the user interacts with                         │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│  LAYER 2: AI APPLICATION HOST  ← YOU ARE HERE           │
│                                                          │
│  - Language Model (Claude, GPT, Gemini, local)          │
│  - Agent Orchestration (ReAct, function calling)        │
│  - Conversation State & Memory                          │
│  - MCP Client (protocol implementation)                 │
└────────────────────────┬────────────────────────────────┘
                         │
                         │ MCP Protocol (stdio, HTTP, etc.)
                         │
┌────────────────────────▼────────────────────────────────┐
│  LAYER 3: MCP SERVER                                    │
│  - Tools (actions the model can take)                   │
│  - Resources (context for the model)                    │
│  - Prompts (workflow templates)                         │
│  - NO Language Model                                    │
└─────────────────────────────────────────────────────────┘
```

## Key Understanding: Three Separate Components

### MCP Server (Capabilities)

**What it provides:**
- Tools for the model to call
- Resources for context
- Prompts for workflows

**What it does NOT provide:**
- Language model
- Agent orchestration
- User interface
- Conversation state

**Example:** Travel MCP Server
```python
# Server provides capabilities
@mcp.tool()
def search_flights(...): ...

@mcp.resource("travel://preferences/...")
def user_preferences(...): ...

@mcp.prompt()
def plan_vacation(...): ...

# But NO LLM, NO agent loop, NO UI
```

### MCP Client (Protocol Layer)

**What it provides:**
- Connection to MCP server
- Protocol translation (JSON-RPC)
- Tool/resource/prompt discovery
- Request/response handling

**What it does NOT provide:**
- Language model
- Decision about when to use tools
- User interface

**Example:** Basic MCP Client
```python
# Client handles protocol
async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Can list capabilities
        tools = await session.list_tools()
        
        # Can call tools
        result = await session.call_tool("search_flights", {...})
        
        # But NO LLM to decide when to call
        # That's the host's job
```

### AI Application Host (Brain + Orchestration)

**What it provides:**
- Language model (the "brain")
- Agent orchestration (the decision-making loop)
- Conversation state management
- User interface layer
- MCP client integration

**This is the complete application.**

**Example:** LangGraph Host
```python
# Host provides LLM
llm = ChatAnthropic(model="claude-3-5-sonnet")

# Host provides orchestration
agent = create_react_agent(llm, mcp_tools, checkpointer=memory)

# Host provides state management
config = {"configurable": {"thread_id": "session-123"}}

# Host runs the agent loop
response = await agent.ainvoke({"messages": [user_message]}, config)

# Agent (LLM) decides when to use MCP tools
```

## The Critical Distinction

### Common Misconception ❌

"LangGraph replaces the MCP server"
"Google ADK is an alternative to MCP"

### Reality ✅

"LangGraph is a HOST that USES MCP servers"
"Google ADK is a HOST that CONSUMES MCP capabilities"

They work **together**, not as alternatives:

```
User: "Plan a Barcelona trip"
    ↓
┌─────────────────────────────┐
│ HOST (LangGraph/ADK)        │
│ - Has the LLM               │  ← Decides what to do
│ - Runs agent loop           │
└────────────┬────────────────┘
             │
             │ "I need to search flights"
             │
┌────────────▼────────────────┐
│ MCP SERVER                  │
│ - Has search_flights tool   │  ← Provides capability
│ - Executes search           │
└────────────┬────────────────┘
             │
             │ Returns flight data
             │
┌────────────▼────────────────┐
│ HOST                        │
│ - LLM processes results     │  ← Interprets and responds
│ - Decides next action       │
└─────────────────────────────┘
```

## Example: LangGraph Host

### Architecture

```python
# Travel MCP Server (provides capabilities)
@mcp.tool()
def search_flights(origin, destination, date): ...

@mcp.tool()
def search_hotels(city, checkin, checkout): ...

# ↑ Server has NO LLM, just tools
# ─────────────────────────────────────────
# ↓ Host has LLM and orchestration

# LangGraph Host (provides brain)
from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent

# Connect to MCP server
session = await ClientSession(read, write)
await session.initialize()

# Load MCP tools
mcp_tools = await load_and_adapt_tools(session)

# Create LLM (HOST provides this)
llm = ChatAnthropic(model="claude-3-5-sonnet")

# Create agent (HOST provides this)
agent = create_react_agent(
    llm,           # HOST's LLM
    mcp_tools,     # SERVER's tools
    checkpointer=MemorySaver()  # HOST's state management
)

# Run agent loop (HOST orchestrates)
async for event in agent.astream({"messages": [user_input]}):
    # HOST's agent decides when to use SERVER's tools
    # Claude (in HOST) calls search_flights (from SERVER)
    ...
```

### What Each Component Does

**MCP Server responsibilities:**
- ✅ Implements `search_flights` tool logic
- ✅ Returns flight data
- ❌ Does NOT decide when to call the tool
- ❌ Does NOT have the LLM

**LangGraph Host responsibilities:**
- ✅ Provides Claude LLM
- ✅ Decides when to call `search_flights`
- ✅ Manages conversation state
- ✅ Orchestrates the agent loop
- ❌ Does NOT implement flight search logic

### Resources and Prompts

**Resources (Application-Controlled):**

```python
# SERVER provides resource
@mcp.resource("travel://preferences/europe")
def user_preferences(): ...

# HOST decides when to expose to model
preferences = await session.read_resource("travel://preferences/europe")

# HOST includes in model context
system_context = f"User preferences: {preferences}"
agent = create_react_agent(llm, tools, state_modifier=system_context)
```

**The model doesn't request resources - the HOST provides them as context.**

**Prompts (User-Controlled):**

```python
# SERVER provides prompt template
@mcp.prompt()
def plan_vacation(destination, duration, budget): ...

# USER decides to invoke workflow
if user_wants_to_plan_vacation:
    # HOST retrieves prompt
    prompt_messages = await session.get_prompt("plan_vacation", {...})
    
    # HOST initializes conversation with prompt
    agent.invoke(prompt_messages)
```

**The model doesn't invoke prompts - the USER/HOST does.**

### Advanced Concepts in LangGraph Host

**Sampling (Server-Requested LLM Generation):**

```python
# If SERVER requests sampling
if server_requests_sampling:
    # HOST decides whether to allow
    if host_policy.allow_sampling:
        # HOST calls its LLM
        result = await llm.ainvoke(sampling_request.prompt)
        # HOST returns to SERVER
        return result.content
```

**Elicitation (Server-Requested User Input):**

```python
# If SERVER requests user input
if server_requests_elicitation:
    # HOST presents form/prompts
    user_input = await show_form(elicitation_request.fields)
    # HOST validates and returns
    return validated_input
```

**Roots (Client-Provided Boundaries):**

```python
# HOST declares file system boundaries
session = await ClientSession(
    read,
    write,
    roots={
        "travel": "/Users/demo/Documents/Travel",
        "receipts": "/Users/demo/Documents/Receipts"
    }
)

# SERVER references files within roots
save_file("root://travel/itinerary.json", data)

# HOST validates and executes
```

## Example: Google ADK Host

### Architecture

```python
# Travel MCP Server (same as before - provides capabilities)
@mcp.tool()
def search_flights(...): ...

# Google ADK Host (provides brain)
from google import genai
from google.genai import types

# Connect to MCP server
session = await ClientSession(read, write)

# Load MCP tools as Gemini function declarations
mcp_tools = await convert_to_gemini_functions(session)

# Create Gemini client (HOST provides this)
client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

# Generate with function calling (HOST orchestrates)
response = client.models.generate_content(
    model="gemini-2.0-flash-exp",  # HOST's model
    contents=history,              # HOST's state
    config=GenerateContentConfig(
        tools=mcp_tools,           # SERVER's tools
        system_instruction=context # HOST's context
    )
)

# Handle function calls (HOST orchestrates)
if response.function_call:
    # Gemini (in HOST) wants to call MCP tool (from SERVER)
    result = await session.call_tool(
        response.function_call.name,
        dict(response.function_call.args)
    )
```

### Difference from LangGraph

**LangGraph:**
- Uses ReAct loop (Reason → Act → Observe)
- Works with any LLM (Claude, GPT, etc.)
- Full state management with checkpointing
- More control over agent behavior

**Google ADK:**
- Uses native Gemini function calling
- Works only with Gemini
- Conversation history management
- Optimized for Google Cloud deployment

**Both are HOSTS that use MCP servers.**

## Example: Multi-Server Host

A single host can connect to multiple MCP servers:

```python
# Connect to multiple servers
travel_session = await connect_to_server("travel_mcp_server")
weather_session = await connect_to_server("weather_server")
calendar_session = await connect_to_server("calendar_server")

# Load tools from all servers
travel_tools = await load_tools(travel_session)
weather_tools = await load_tools(weather_session)
calendar_tools = await load_tools(calendar_session)

# Combine tools for agent
all_tools = travel_tools + weather_tools + calendar_tools

# Create agent with all capabilities
agent = create_react_agent(llm, all_tools)

# Agent can now use tools from all three servers
# "Plan a trip" might call:
#   1. travel_server.search_flights()
#   2. weather_server.get_forecast()
#   3. calendar_server.check_availability()
#   4. travel_server.search_hotels()
#   5. calendar_server.create_event()
```

### Why This Works

```
┌──────────────────────────┐
│  AI HOST                 │
│  - One LLM               │
│  - One agent loop        │
│  - One conversation      │
└────┬────┬────┬───────────┘
     │    │    │
     │    │    │ MCP Protocol
     │    │    │
┌────▼────▼────▼───────────┐
│ Server 1│Server 2│Server 3│
│ (Travel)│(Weather│(Cal)   │
└─────────┴────────┴────────┘
```

The host orchestrates, the servers provide capabilities.

## Building Your Own Host

### Step 1: Choose Your LLM

```python
# Anthropic Claude
from langchain_anthropic import ChatAnthropic
llm = ChatAnthropic(model="claude-3-5-sonnet")

# OpenAI GPT
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4")

# Google Gemini
from google import genai
client = genai.Client()

# Local model (Ollama)
from langchain_community.llms import Ollama
llm = Ollama(model="llama2")
```

### Step 2: Connect to MCP Server(s)

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Connect to local server via stdio
server_params = StdioServerParameters(
    command="python",
    args=["-m", "travel_mcp_server"]
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        # Now connected to MCP server
```

### Step 3: Load and Adapt MCP Tools

```python
# List tools from server
tools_result = await session.list_tools()

# Adapt to your LLM framework
# For LangChain:
from langchain_core.tools import StructuredTool

lc_tools = []
for mcp_tool in tools_result.tools:
    lc_tool = adapt_mcp_to_langchain(mcp_tool, session)
    lc_tools.append(lc_tool)

# For Gemini:
from google.genai import types

gemini_tools = []
for mcp_tool in tools_result.tools:
    gemini_tool = adapt_mcp_to_gemini(mcp_tool)
    gemini_tools.append(gemini_tool)
```

### Step 4: Load Resources as Context

```python
# Resources are APPLICATION-CONTROLLED
# HOST decides when to expose them

# Read resources from MCP server
preferences = await session.read_resource("travel://preferences/europe")
past_trips = await session.read_resource("travel://past-trips/Spain-2023")

# Include in system context
system_context = f"""
User's travel preferences:
{preferences}

Past trip experience:
{past_trips}

Use this to personalize recommendations.
"""
```

### Step 5: Create Agent Loop

```python
# ReAct-style (LangGraph)
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

agent = create_react_agent(
    llm,                      # HOST's LLM
    lc_tools,                 # SERVER's tools (adapted)
    checkpointer=MemorySaver(),  # HOST's state
    state_modifier=system_context  # HOST's context
)

# Function calling-style (Gemini)
response = client.models.generate_content(
    model="gemini-2.0-flash-exp",
    contents=history,
    config=types.GenerateContentConfig(
        tools=gemini_tools,        # SERVER's tools (adapted)
        system_instruction=system_context  # HOST's context
    )
)

# Custom loop
while not done:
    response = llm.invoke(messages, tools=tools)
    if response.tool_calls:
        # Execute tools via MCP
        for tool_call in response.tool_calls:
            result = await session.call_tool(
                tool_call.name,
                tool_call.arguments
            )
            messages.append({"role": "tool", "content": result})
    else:
        done = True
```

### Step 6: Handle Prompts (User-Controlled)

```python
# User decides to invoke workflow
if user_wants_vacation_planning:
    # Get prompt from MCP server
    prompt_result = await session.get_prompt("plan_vacation", {
        "destination": "Barcelona",
        "duration": 7,
        "budget": 3000
    })
    
    # Initialize conversation with prompt messages
    initial_messages = convert_prompt_to_messages(prompt_result)
    
    # Start agent with prompt
    response = agent.invoke({"messages": initial_messages})
```

### Step 7: Support Advanced Concepts

**Sampling:**
```python
async def handle_sampling_request(request):
    if config.allow_sampling:
        result = await llm.ainvoke(request.prompt)
        return result.content
    return None
```

**Elicitation:**
```python
async def handle_elicitation_request(request):
    user_input = await show_form(request.fields)
    return validate_and_return(user_input)
```

**Roots:**
```python
session = await ClientSession(
    read, write,
    roots={
        "travel": "/Users/demo/Documents/Travel",
        "receipts": "/Users/demo/Documents/Receipts"
    }
)
```

## Common Patterns

### Pattern 1: Simple Request-Response

```python
# User makes request
user_input = "Find flights to Barcelona"

# Host calls LLM
response = llm.invoke(user_input, tools=mcp_tools)

# LLM decides to use tool
# Host executes via MCP
if response.tool_calls:
    result = await session.call_tool("search_flights", {...})

# Host returns result to user
return result
```

### Pattern 2: Multi-Turn Conversation

```python
history = []

while True:
    user_input = input("You: ")
    history.append({"role": "user", "content": user_input})
    
    # Agent decides and acts
    response = agent.invoke({"messages": history})
    
    history.append({"role": "assistant", "content": response})
    print(f"Agent: {response}")
```

### Pattern 3: Resource-Enriched Context

```python
# Load resources
prefs = await session.read_resource("travel://preferences/europe")

# Include in every request
system_msg = f"Context: {prefs}"

agent = create_agent(llm, tools, system=system_msg)
```

### Pattern 4: Multi-Server Coordination

```python
# Connect to multiple servers
servers = {
    "travel": await connect("travel_server"),
    "weather": await connect("weather_server"),
    "calendar": await connect("calendar_server")
}

# Load all tools
all_tools = []
for name, session in servers.items():
    tools = await load_tools(session)
    all_tools.extend(tools)

# Single agent uses all capabilities
agent = create_agent(llm, all_tools)
```

## Key Takeaways

1. **Three distinct layers:**
   - MCP Server: Provides capabilities
   - MCP Client: Handles protocol
   - AI Host: Provides LLM and orchestration

2. **Hosts and servers work together:**
   - Server has tools/resources/prompts
   - Host has LLM and agent loop
   - They're complementary, not alternatives

3. **Examples:**
   - LangGraph: ReAct agent, any LLM, full state
   - Google ADK: Gemini function calling, GCP-optimized
   - Custom: Build your own with any LLM

4. **Control models:**
   - Tools: Model-controlled (LLM in HOST decides)
   - Resources: Application-controlled (HOST provides context)
   - Prompts: User-controlled (USER/HOST invokes)

5. **Advanced concepts:**
   - Sampling: HOST's LLM, SERVER requests
   - Elicitation: HOST's UI, SERVER requests
   - Roots: HOST declares, SERVER references

6. **Multi-server support:**
   - One HOST can connect to many SERVERS
   - Combine capabilities from multiple sources
   - Single LLM orchestrates all tools

## Next Steps

- Try the [example hosts](../apps/) with the travel server
- Build your own custom host
- Integrate multiple MCP servers
- Deploy to production

## Further Reading

- [Apps README](../apps/README.md) - Detailed host examples
- [Building MCP Clients](https://modelcontextprotocol.io/docs/building-clients)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Google ADK Guide](https://ai.google.dev/adk)
- [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
