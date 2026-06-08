# AI Application Hosts for MCP

This directory contains **AI application hosts** that consume the travel planning MCP server. These hosts demonstrate how to integrate MCP servers into AI applications.

## Critical Understanding: Hosts vs. Servers

### What is an AI Application Host?

An **AI application host** is the layer that:
- Provides the **language model** (Claude, Gemini, GPT, etc.)
- Orchestrates the **agent loop** (reasoning, tool calling, responding)
- Manages **conversation state**
- Connects to **MCP servers** to get capabilities

### What is an MCP Server?

An **MCP server** is the layer that:
- Provides **tools** (actions the model can take)
- Provides **resources** (context for the model)
- Provides **prompts** (workflow templates)
- Does **NOT** contain the language model

### They Work Together

```
┌─────────────────────────────────────────┐
│   AI APPLICATION HOST                   │
│   (LangGraph, Google ADK, Custom)       │
│                                         │
│   - Language Model (Claude/Gemini)      │
│   - Agent Loop (ReAct, function calling)│
│   - State Management                    │
│   - User Interface                      │
└─────────────┬───────────────────────────┘
              │
              │ MCP Protocol
              │ (stdio, HTTP, etc.)
              │
┌─────────────▼───────────────────────────┐
│   MCP SERVER                            │
│   (Travel Planning Server)              │
│                                         │
│   - Tools (search_flights, etc.)        │
│   - Resources (preferences, etc.)       │
│   - Prompts (plan_vacation, etc.)       │
│   - NO Language Model                   │
└─────────────────────────────────────────┘
```

### Key Point: No Replacement

**LangGraph and Google ADK do NOT replace the MCP server.**

They are **complementary**:
- The **host** provides the brain (LLM + orchestration)
- The **server** provides the capabilities (tools, resources, prompts)

Think of it like:
- **MCP Server** = Toolbox with specialized tools
- **AI Host** = Skilled worker who knows when to use each tool

## Available Hosts

### [Simple Client](./simple-client/) - No LLM

```
Simple Client (No LLM)
        ↓
    MCP Server
```

**Purpose:** Testing and inspection

**What it does:**
- Connects to MCP server
- Lists capabilities
- Calls tools directly
- Reads resources
- Gets prompts

**What it doesn't do:**
- No language model
- No autonomous decisions
- No agent loop
- Manual tool selection

**Use when:**
- Testing your MCP server
- Debugging capabilities
- Learning MCP protocol
- API documentation

---

### [LangGraph Host](./langgraph-host/) - ReAct Agent

```
User Input
    ↓
LangGraph Host
    ├─ Claude LLM (brain)
    ├─ ReAct Loop (reasoning)
    ├─ State Management (memory)
    └─ MCP Connection (capabilities)
        ↓
    MCP Server (tools/resources/prompts)
```

**Purpose:** Complex conversational AI with state

**What it provides:**
- Language model (Claude, GPT, or any via LangChain)
- ReAct reasoning loop (Reason → Act → Observe)
- Conversation state and checkpointing
- Tool calling orchestration

**What the MCP server provides:**
- Travel planning tools
- User preferences (resources)
- Workflow templates (prompts)

**Example:**
```python
# Host provides LLM and orchestration
agent = create_react_agent(
    llm=ChatAnthropic(model="claude-3-5-sonnet"),  # HOST provides
    tools=mcp_tools,                                # SERVER provides
    checkpointer=MemorySaver()                      # HOST provides
)

# Agent autonomously uses MCP tools
response = await agent.invoke({
    "messages": ["Plan a Barcelona trip"]
})
```

**Use when:**
- Multi-turn conversations
- Complex reasoning needed
- State management required
- Want LLM flexibility (any provider)

---

### [Google ADK Host](./google-adk-host/) - Gemini Agent

```
User Input
    ↓
Google ADK Host
    ├─ Gemini LLM (brain)
    ├─ Function Calling (orchestration)
    ├─ History Management (memory)
    └─ MCP Connection (capabilities)
        ↓
    MCP Server (tools/resources/prompts)
```

**Purpose:** Production Gemini deployments

**What it provides:**
- Language model (Gemini)
- Native function calling
- Conversation history
- Google Cloud integration

**What the MCP server provides:**
- Travel planning tools
- User preferences (resources)
- Workflow templates (prompts)

**Example:**
```python
# Host provides Gemini and orchestration
response = client.models.generate_content(
    model="gemini-2.0-flash-exp",      # HOST provides
    contents=history,                  # HOST manages
    config=GenerateContentConfig(
        tools=mcp_tools,               # SERVER provides
        system_instruction=context     # HOST decides
    )
)
```

**Use when:**
- Using Gemini models
- Deploying on Google Cloud
- Want GCP ecosystem integration
- Enterprise requirements

---

## Comparison Matrix

| Aspect | Simple Client | LangGraph Host | Google ADK Host |
|--------|--------------|----------------|-----------------|
| **LLM** | None | Any (Claude, GPT, etc.) | Gemini only |
| **Orchestration** | Manual | ReAct loop | Function calling |
| **State Management** | None | Full checkpointing | Conversation history |
| **MCP Connection** | ✅ stdio | ✅ stdio | ✅ stdio |
| **Tool Calling** | Manual | Autonomous | Autonomous |
| **Resources** | Manual read | Auto-context | Auto-context |
| **Prompts** | Manual get | Workflow init | Workflow init |
| **Use Case** | Testing/Debug | Complex agents | GCP deployments |

## Control Models in Hosts

All three hosts demonstrate MCP's control models:

### Tools (Model-Controlled)

The **LLM decides** when to call tools:

```python
# LangGraph example
# Claude sees tools, decides to call search_flights
agent.invoke("Find flights to Barcelona")
# → Claude: "I'll search for flights" → calls search_flights()

# Google ADK example
# Gemini sees tools, decides to call via function calling
client.generate("Find hotels")
# → Gemini: function_call(search_hotels, {...})
```

### Resources (Application-Controlled)

The **host decides** when to expose resources as context:

```python
# Host reads resources from MCP server
preferences = await mcp.read_resource("travel://preferences/europe")

# Host includes in system context
system_instruction = f"""
You are a travel assistant.

USER PREFERENCES:
{preferences}

Use this context to personalize recommendations.
"""

# Model receives context (doesn't request it)
```

### Prompts (User-Controlled)

The **user explicitly invokes** workflows:

```python
# User chooses to invoke prompt
prompt_messages = await mcp.get_prompt("plan_vacation", {
    "destination": "Barcelona",
    "duration": 7,
    "budget": 3000
})

# Host initializes conversation with prompt
conversation = prompt_messages
agent.invoke(conversation)
```

## Advanced Concepts in Hosts

### Sampling (Server-Requested LLM Generation)

If the MCP server requests sampling:

```python
# Server: "Please use your LLM to summarize this data"
sampling_request = server.request_sampling(prompt, max_tokens)

# Host decides whether to allow
if host.sampling_policy.allow(sampling_request):
    # Host calls its LLM
    result = await host.llm.generate(sampling_request.prompt)
    # Returns to server
    return result
```

**Control:** Host controls model, costs, approval

### Elicitation (Server-Requested User Input)

If the MCP server requests user input:

```python
# Server: "I need hotel_style and dietary_restrictions"
elicitation = server.request_elicitation(fields=[...])

# Host presents UI to user
user_input = await host.display_form(elicitation.fields)

# Host returns validated input
return user_input
```

**Control:** Host controls UI/UX, validation, privacy

### Roots (Client-Provided File Boundaries)

The host declares file system boundaries:

```python
# Host declares roots during connection
session = await ClientSession(
    read,
    write,
    roots={
        "travel": "/Users/demo/Documents/Travel",
        "receipts": "/Users/demo/Documents/Receipts"
    }
)

# Server can reference: root://travel/itinerary.json
# Host validates and mediates all file access
```

**Control:** Host controls directories, permissions, approval

## How to Use These Examples

### 1. Start the MCP Server

The server must be running first (though it's launched automatically by hosts):

```bash
cd server
pip install -e .
python -m travel_mcp_server
```

### 2. Run a Host

Each host is self-contained:

```bash
# Simple client (no API key needed)
cd apps/simple-client
pip install mcp
python inspect_server.py

# LangGraph host
cd apps/langgraph-host
export ANTHROPIC_API_KEY='your-key'
pip install langgraph langchain-anthropic mcp
python app.py

# Google ADK host
cd apps/google-adk-host
export GOOGLE_API_KEY='your-key'
pip install google-genai mcp
python agent.py
```

### 3. Observe the Interaction

Watch how:
1. **Host** provides the LLM
2. **Host** orchestrates the agent loop
3. **Host** connects to MCP server
4. **Server** provides tools/resources/prompts
5. **Model** autonomously uses server capabilities

## Building Your Own Host

To create a custom host:

### 1. Choose Your LLM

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

# Local model (Ollama, etc.)
from langchain_community.llms import Ollama
llm = Ollama(model="llama2")
```

### 2. Connect to MCP Server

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

### 3. Load MCP Tools

```python
# List tools from server
tools_result = await session.list_tools()

# Adapt to your LLM framework
# (See LangGraph or Google ADK examples for adapters)
```

### 4. Create Agent Loop

```python
# ReAct-style (LangGraph)
agent = create_react_agent(llm, tools, checkpointer=memory)

# Function calling (Gemini)
response = client.generate_content(
    model="gemini-2.0-flash-exp",
    tools=tools,
    contents=history
)

# Custom loop
while not done:
    response = llm.invoke(messages, tools=tools)
    if response.tool_calls:
        results = execute_tools(response.tool_calls)
        messages.extend(results)
    else:
        done = True
```

### 5. Handle Resources and Prompts

```python
# Resources (application-controlled)
preferences = await session.read_resource("travel://preferences/europe")
system_context = f"User preferences: {preferences}"

# Prompts (user-controlled)
if user_invokes_workflow:
    prompt_msgs = await session.get_prompt("plan_vacation", args)
    conversation = prompt_msgs
```

## Common Patterns

### Pattern 1: Simple Tool Execution

```python
# Host provides LLM, server provides tool
result = await session.call_tool("search_flights", {
    "origin": "SFO",
    "destination": "BCN",
    "date": "2024-06-15"
})
```

### Pattern 2: Autonomous Agent

```python
# Host orchestrates, model decides, server executes
agent = create_agent(llm, mcp_tools)
response = agent.invoke("Plan a trip")
# → Model autonomously calls multiple MCP tools
```

### Pattern 3: Resource-Enriched Context

```python
# Host reads resources, includes in context
prefs = await mcp.read_resource("travel://preferences/europe")
trips = await mcp.read_resource("travel://past-trips/Spain-2023")

system_msg = f"User Context:\n{prefs}\n{trips}"
agent = create_agent(llm, tools, system=system_msg)
```

### Pattern 4: Prompt-Initialized Workflow

```python
# User invokes prompt, host executes workflow
prompt = await mcp.get_prompt("plan_vacation", {
    "destination": "Barcelona",
    "duration": 7,
    "budget": 3000
})

agent.invoke(prompt.messages)
# → Guided multi-step planning workflow
```

## Key Takeaways

1. **Hosts provide the brain** (LLM + orchestration)
2. **Servers provide capabilities** (tools, resources, prompts)
3. **They're complementary**, not alternatives
4. **Different hosts for different needs** (testing, agents, production)
5. **MCP is the bridge** between host and server
6. **Control models matter**:
   - Tools: Model-controlled
   - Resources: Application-controlled
   - Prompts: User-controlled

## Next Steps

1. Try each host with the travel MCP server
2. Compare their approaches
3. Build your own custom host
4. Integrate with your preferred LLM
5. Deploy to production

## Further Reading

- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [Building MCP Clients](https://modelcontextprotocol.io/docs/building-clients)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Google ADK Guide](https://ai.google.dev/adk)
- [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
