# MCP Travel Planning: Educational Repository

This repository teaches Model Context Protocol (MCP) through a practical travel planning scenario with a complete working implementation.

## What You'll Learn

- How MCP servers expose capabilities (Tools, Resources, Prompts)
- How AI applications consume MCP servers (LangGraph, Google ADK)
- Advanced concepts: Sampling, Elicitation, and Roots
- The three-layer architecture: UI → Host → Server
- Building production-ready MCP servers with FastMCP
- Creating AI agents that orchestrate multiple capabilities

## Quick Start

```bash
# 1. Run the FastMCP mock server
cd server
pip install -e .
python -m travel_mcp_server

# 2. In another terminal, inspect with simple client
cd apps/simple-client
pip install mcp
python inspect_server.py

# 3. Or run an AI agent (requires API key)
cd apps/langgraph-host
export ANTHROPIC_API_KEY='your-key-here'
pip install langgraph langchain-anthropic mcp
python app.py
```

## Repository Structure

```
├── server/                 - FastMCP mock server (production-ready structure)
│   ├── src/
│   │   └── travel_mcp_server.py    - Complete MCP server implementation
│   ├── tests/
│   │   └── test_contract_examples.py - Contract tests
│   ├── pyproject.toml      - Python package configuration
│   ├── README.md           - Server documentation
│   └── ADVANCED_CONCEPTS.md - Sampling, elicitation, roots explained
│
├── apps/                   - AI application hosts (consume the server)
│   ├── simple-client/      - Server inspector (no LLM needed)
│   │   ├── inspect_server.py
│   │   └── README.md
│   ├── langgraph-host/     - ReAct agent with LangGraph
│   │   ├── app.py
│   │   └── README.md
│   ├── google-adk-host/    - Gemini agent with Google ADK
│   │   ├── agent.py
│   │   └── README.md
│   └── README.md           - Host architecture and comparison
│
├── docs/                   - Comprehensive learning guides
│   ├── 01-core-server-features.md  - MCP fundamentals
│   ├── 02-tools.md                 - Model-controlled actions
│   ├── 03-resources.md             - Application-controlled context
│   ├── 04-prompts.md               - User-controlled workflows
│   ├── 05-multi-server-workflow.md - Multiple servers working together
│   ├── 06-sampling.md              - Server-requested model generation
│   ├── 07-elicitation.md           - Server-requested user input
│   ├── 08-roots.md                 - Client-provided file boundaries
│   ├── 09-ai-application-hosts.md  - Complete architecture explained
│   └── diagrams.md                 - Visual guides
│
├── examples/               - JSON schemas and templates
│   ├── tools/             - Tool definitions
│   ├── resources/         - Resource templates
│   ├── prompts/           - Prompt examples
│   └── workflows/         - Complete workflow examples
│
├── clients/               - Legacy client examples (reference only)
│   └── ...               - TypeScript, Python integration examples
│
└── slides/               - Presentation materials
    └── mcp-core-server-features-outline.md
```

## The FastMCP Mock Server

A complete, classroom-ready MCP server built with FastMCP:

**Features:**
- ✅ 6 tools: `search_flights`, `check_weather`, `search_hotels`, `create_calendar_event`, `send_email`, `build_itinerary`
- ✅ 6 resources: Static (preferences, past trips, calendar) + Templates (weather, flights, activities)
- ✅ 3 prompts: `plan_vacation`, `compare_flight_options`, `draft_travel_email`
- ✅ Educational examples of sampling, elicitation, and roots
- ✅ Mock data only (no real APIs, secrets, or databases)
- ✅ Comprehensive test suite
- ✅ Production-ready package structure

**Running the server:**
```bash
cd server
pip install -e .

# Run directly
python -m travel_mcp_server

# Or use entry point
travel-mcp-server

# Run tests
pytest

# Inspect with MCP Inspector
npx @modelcontextprotocol/inspector python -m travel_mcp_server
```

**What's included:**
- Mock flight, hotel, and weather data
- User preferences and past trip history
- Complete itinerary builder
- Calendar and email integration (mock)
- Educational pseudocode for advanced concepts

## AI Application Hosts

Three complete examples showing different patterns for consuming MCP servers:

### 1. Simple Client (No LLM)

**Purpose:** Testing, debugging, learning MCP protocol

```bash
cd apps/simple-client
pip install mcp
python inspect_server.py
```

**What it does:**
- Lists all tools, resources, and prompts
- Calls tools directly (manual selection)
- Reads resources
- Gets prompts
- Shows educational placeholders for sampling, elicitation, roots

**Use when:** Developing/testing MCP servers, learning protocol basics

---

### 2. LangGraph Host (ReAct Agent)

**Purpose:** Complex conversational AI with state management

```bash
cd apps/langgraph-host
export ANTHROPIC_API_KEY='your-key-here'
pip install langgraph langchain-anthropic mcp
python app.py
```

**What it provides:**
- Claude LLM (or any LangChain-compatible model)
- ReAct reasoning loop (Reason → Act → Observe)
- Conversation state with checkpointing
- Autonomous tool usage
- Resources as system context
- Prompts for workflow initialization

**Use when:** Multi-turn conversations, complex reasoning, state management needed

---

### 3. Google ADK Host (Gemini Agent)

**Purpose:** Production Gemini deployments on Google Cloud

```bash
cd apps/google-adk-host
export GOOGLE_API_KEY='your-key-here'
pip install google-genai mcp
python agent.py
```

**What it provides:**
- Gemini LLM (Google's model)
- Native function calling
- Conversation history management
- GCP ecosystem integration

**Use when:** Using Gemini, deploying on Google Cloud, enterprise requirements

---

### Key Understanding: Hosts vs. Servers

```
┌─────────────────────────┐
│  AI APPLICATION HOST    │  ← Provides LLM + orchestration
│  (LangGraph, ADK)       │     (The "brain")
└───────────┬─────────────┘
            │
            │ MCP Protocol
            │
┌───────────▼─────────────┐
│  MCP SERVER             │  ← Provides capabilities
│  (Travel Planning)      │     (Tools, resources, prompts)
└─────────────────────────┘
```

**Hosts and servers work TOGETHER, not as alternatives.**
- **Server** has tools/resources/prompts (NO LLM)
- **Host** has LLM and agent orchestration
- **Together** they create an AI agent

See [apps/README.md](apps/README.md) for detailed comparison and architecture.

## Learning Path

Follow this path to master MCP from basics to advanced concepts:

### Step 1: Understand Core Concepts (30 min)

**Read documentation:**
1. [Core Server Features](docs/01-core-server-features.md) - Tools, Resources, Prompts
2. [Tools](docs/02-tools.md) - Model-controlled actions (sampling)
3. [Resources](docs/03-resources.md) - Application-controlled context
4. [Prompts](docs/04-prompts.md) - User-controlled workflows (elicitation)
5. [Multi-Server Workflow](docs/05-multi-server-workflow.md) - Everything together

**Key takeaways:**
- Three primitives: Tools, Resources, Prompts
- Three control models: Model, Application, User
- Servers provide capabilities, hosts provide LLMs

---

### Step 2: Inspect JSON Examples (15 min)

**Review schema templates:**
```bash
examples/
├── tools/searchFlights.json         - Tool definition
├── resources/weatherForecastTemplate.json - Resource template
├── prompts/planVacationPrompt.json  - Prompt structure
└── workflows/travelPlanningFlow.json - Complete workflow
```

**What to look for:**
- Tool input schemas (parameters, types, descriptions)
- Resource URI patterns
- Prompt message structures
- How they compose into workflows

---

### Step 3: Run the FastMCP Mock Server (10 min)

**Start the server:**
```bash
cd server
pip install -e .
python -m travel_mcp_server
```

**What's happening:**
- Server starts and listens on stdio
- 6 tools are registered
- 6 resources are available
- 3 prompts are ready
- All with mock data (safe for learning)

**Keep it running for next steps.**

---

### Step 4: Inspect with Simple Client (15 min)

**In a new terminal:**
```bash
cd apps/simple-client
pip install mcp
python inspect_server.py
```

**What you'll see:**
1. **Tools listed** - All 6 tools with parameter schemas
2. **Resources listed** - Static resources and templates
3. **Prompts listed** - Workflow templates
4. **Tool call example** - `search_flights` executed
5. **Resource read example** - User preferences loaded
6. **Prompt get example** - `plan_vacation` retrieved
7. **Educational placeholders** - Sampling, elicitation, roots explained

**Key learnings:**
- How to list server capabilities
- How to call tools directly
- How to read resources
- How to get prompts
- What advanced concepts enable

---

### Step 5: Run LangGraph Host (20 min)

**Setup:**
```bash
cd apps/langgraph-host
export ANTHROPIC_API_KEY='your-key-here'
pip install langgraph langchain-anthropic mcp
python app.py
```

**What you'll observe:**
1. Host connects to MCP server
2. Loads tools and adapts for LangChain
3. Reads resources as context
4. Gets prompt to initialize workflow
5. **Claude autonomously uses MCP tools** ← Key insight
6. ReAct loop: Reason → Act → Observe → Repeat

**Example output:**
```
[Tool Call #1] check_weather
  Arguments: {'city': 'Barcelona', 'date': '2024-06-15'}

[Tool Call #2] search_flights
  Arguments: {'origin': 'SFO', 'destination': 'BCN', ...}

[Tool Call #3] search_hotels
  Arguments: {'city': 'Barcelona', ...}

Agent: I found several flight and hotel options for your Barcelona trip...
```

**Key learnings:**
- How hosts provide the LLM
- How models decide when to use tools
- How resources enrich context
- How prompts initialize workflows
- The ReAct reasoning pattern

---

### Step 6: Run Google ADK Host (20 min)

**Setup:**
```bash
cd apps/google-adk-host
export GOOGLE_API_KEY='your-key-here'
pip install google-genai mcp
python agent.py
```

**What you'll observe:**
1. Host connects to same MCP server
2. Converts tools to Gemini function declarations
3. Uses Gemini function calling (not ReAct)
4. **Gemini autonomously uses same MCP tools**
5. Different orchestration, same capabilities

**Key learnings:**
- Same server, different host
- Different LLM (Gemini vs Claude)
- Different pattern (function calling vs ReAct)
- Server capabilities are host-agnostic

---

### Step 7: Study Advanced Concepts (45 min)

**Read advanced documentation:**

1. **[Sampling](docs/06-sampling.md)** (20 min)
   - Server requests LLM generation from client
   - Client controls model, costs, approval
   - Example: AI summarizing flight options
   - **Key**: Server has data, client has model

2. **[Elicitation](docs/07-elicitation.md)** (15 min)
   - Server requests user input through client UI
   - Client mediates interaction
   - Example: Collecting hotel preferences
   - **Key**: Server needs data, client controls UX

3. **[Roots](docs/08-roots.md)** (15 min)
   - Client declares file system boundaries
   - Server references files within bounds
   - Example: Saving itineraries, reading receipts
   - **Key**: Server wants files, client controls access

4. **[AI Application Hosts](docs/09-ai-application-hosts.md)** (20 min)
   - Complete three-layer architecture
   - How hosts and servers work together
   - Multi-server patterns
   - Building your own host
   - **Key**: Hosts provide brain, servers provide capabilities

**Also review:**
- [server/ADVANCED_CONCEPTS.md](server/ADVANCED_CONCEPTS.md) - Pseudocode examples
- [apps/README.md](apps/README.md) - Host comparison and patterns

---

### Step 8: Experiment and Build (∞)

**Try these exercises:**

1. **Modify the server:**
   - Add a new tool: `cancel_booking`
   - Add a new resource: `travel://budget/{trip_id}`
   - Add a new prompt: `reschedule_trip`

2. **Customize a host:**
   - Change the LLM (try GPT-4, local model)
   - Modify the system context
   - Add approval gates for bookings

3. **Multi-server setup:**
   - Create a second MCP server (weather only)
   - Connect both to one host
   - Agent uses tools from both servers

4. **Advanced features:**
   - Implement sampling in your host
   - Add elicitation support
   - Declare roots for file operations

## Three Core Primitives

MCP is built on three fundamental concepts:

### Tools (Model-Controlled)

**The LLM decides** when to call these:

```python
@mcp.tool()
def search_flights(origin: str, destination: str, date: str) -> dict:
    """Search for flights. Model decides when to call."""
    return {"flights": [...]}
```

**Control:** Model autonomously chooses based on user needs

---

### Resources (Application-Controlled)

**The application decides** when to expose these:

```python
@mcp.resource("travel://preferences/europe")
def user_preferences() -> str:
    """User preferences. Application provides as context."""
    return json.dumps({"hotel_style": "boutique", ...})
```

**Control:** Host/client provides to model proactively

---

### Prompts (User-Controlled)

**The user explicitly invokes** these workflows:

```python
@mcp.prompt()
def plan_vacation(destination: str, duration: int, budget: float) -> list:
    """Complete vacation planning. User triggers this workflow."""
    return [
        {"role": "system", "content": "You are a travel assistant..."},
        {"role": "user", "content": f"Plan a {duration}-day trip..."}
    ]
```

**Control:** User/application decides to start workflow

## Advanced Concepts

### Sampling (Server-Requested Model Generation)

The server can request the client's LLM to generate content:

```
Server: "I have flight data. Please ask your LLM to summarize it."
    ↓
Client: Checks policy, may ask user approval
    ↓
Client: Calls its LLM with server's prompt
    ↓
Client: Returns generated text to server
```

**Key:** Server has data, client has model. Client controls costs and approval.

**Example:** AI-powered flight comparison and recommendation

---

### Elicitation (Server-Requested User Input)

The server can request structured input from the user:

```
Server: "I need hotel_style and dietary_restrictions"
    ↓
Client: Presents form/prompts in its UI
    ↓
User: Selects "boutique" and ["vegetarian"]
    ↓
Client: Validates and returns to server
```

**Key:** Server needs data, client controls UX. Client protects privacy.

**Example:** Collecting missing preferences for better recommendations

---

### Roots (Client-Provided File Boundaries)

The client declares file system areas the server can reference:

```
Client: Declares roots during connection:
  - "travel": /Users/demo/Documents/Travel
  - "receipts": /Users/demo/Documents/Receipts
    ↓
Server: References root://travel/Barcelona-Itinerary.json
    ↓
Client: Validates, asks approval, executes operation
```

**Key:** Server wants files, client controls access. Security by design.

**Example:** Saving trip itineraries, reading hotel receipts

---

**All three maintain clear control boundaries while enabling powerful capabilities.**

## Testing

### Server Tests

```bash
cd server
pip install -e ".[dev]"
pytest

# Run specific test
pytest tests/test_contract_examples.py -v

# Test a specific contract
pytest tests/test_contract_examples.py::TestToolContracts::test_search_flights_contract
```

### Manual Testing

```bash
# Test with MCP Inspector (interactive UI)
npx @modelcontextprotocol/inspector python -m travel_mcp_server

# Test with simple client (command line)
cd apps/simple-client
python inspect_server.py
```

## Key Architectural Insights

### The Three-Layer Model

```
┌───────────────────────────────────┐
│  LAYER 1: USER INTERFACE          │  ← What user sees
│  (Web, CLI, IDE, Mobile)          │
└────────────────┬──────────────────┘
                 │
┌────────────────▼──────────────────┐
│  LAYER 2: AI APPLICATION HOST     │  ← Has LLM, orchestrates
│  - Language Model                 │
│  - Agent Loop                     │
│  - State Management               │
│  - MCP Client                     │
└────────────────┬──────────────────┘
                 │
                 │ MCP Protocol
                 │
┌────────────────▼──────────────────┐
│  LAYER 3: MCP SERVER              │  ← Has capabilities
│  - Tools (actions)                │
│  - Resources (context)            │
│  - Prompts (workflows)            │
│  - NO Language Model              │
└───────────────────────────────────┘
```

### Control Models

| Primitive | Who Decides | Example |
|-----------|-------------|---------|
| **Tools** | Model (LLM in host) | Claude decides to call `search_flights` |
| **Resources** | Application (host) | Host provides user preferences as context |
| **Prompts** | User (explicit) | User invokes "plan vacation" workflow |
| **Sampling** | Server requests, client approves | Server asks for AI summary |
| **Elicitation** | Server requests, client mediates | Server asks for user input |
| **Roots** | Client provides, controls | Client declares file boundaries |

### Why This Matters

**Separation of Concerns:**
- Servers focus on capabilities (tools, data, logic)
- Hosts focus on intelligence (LLM, reasoning, state)
- Users maintain control (privacy, costs, approval)

**Flexibility:**
- One server works with any host
- One host can use multiple servers
- Switch LLMs without changing servers

**Security:**
- Servers can't access user's model or data directly
- Clients mediate all sensitive operations
- Clear boundaries prevent accidents

## Production Considerations

This is an **educational** repository with mock data. For production:

### Server Side

✅ **Replace mock data** with real APIs (flights, hotels, weather)  
✅ **Add authentication** - API keys, OAuth  
✅ **Implement rate limiting** - Prevent abuse  
✅ **Add logging** - Track tool usage  
✅ **Handle errors** - Network failures, timeouts  
✅ **Validate inputs** - Prevent injection attacks  
✅ **Add approval flows** - User confirmation for bookings  

### Host Side

✅ **Implement sampling support** - If using server requests  
✅ **Implement elicitation** - For collecting user input  
✅ **Declare roots** - If server needs file access  
✅ **Add persistent state** - Database for conversations  
✅ **Implement auth** - User accounts, sessions  
✅ **Track costs** - Monitor LLM API usage  
✅ **Add observability** - Logging, metrics, traces  

### Deployment

- **Server:** Docker container, Cloud Run, Lambda, etc.
- **Host:** Same plus LLM integration (Anthropic, OpenAI, Google)
- **UI:** Web app, mobile app, CLI, IDE extension

## Common Questions

### Q: Does LangGraph replace the MCP server?

**No.** LangGraph is a **host** that **uses** MCP servers. They work together:
- **LangGraph:** Provides LLM and orchestration
- **MCP Server:** Provides tools, resources, prompts

### Q: Can I use multiple MCP servers with one host?

**Yes.** Connect to multiple servers and combine their tools:

```python
# One host, three servers
travel_tools = await load_tools(travel_server)
weather_tools = await load_tools(weather_server)
calendar_tools = await load_tools(calendar_server)

all_tools = travel_tools + weather_tools + calendar_tools
agent = create_agent(llm, all_tools)
```

### Q: Do I need an LLM to use MCP?

**Not for testing.** The simple client doesn't use an LLM. But for autonomous agents that decide when to use tools, yes, you need an LLM (in the host).

### Q: What's the difference between tools and resources?

- **Tools:** Model decides when to call (autonomous)
- **Resources:** Application provides as context (passive)

### Q: Why have prompts when I can just write instructions?

Prompts are:
- **Reusable** workflow templates
- **User-controlled** (explicit invocation)
- **Structured** conversation starters
- **Shareable** across applications

### Q: Is sampling/elicitation/roots required?

**No.** These are advanced concepts for specific use cases:
- **Sampling:** Optional, for AI-powered server features
- **Elicitation:** Optional, for structured user input
- **Roots:** Optional, for file system operations

Core MCP (tools, resources, prompts) covers most needs.

## Contributing

This is an educational repository. Contributions welcome:
- Improve documentation clarity
- Add more examples
- Fix bugs in mock data
- Enhance host implementations
- Add new tools/resources/prompts

## License

MIT License - Free for educational and commercial use

## Resources

- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Google ADK Guide](https://ai.google.dev/adk)
- [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)

## Next Steps

1. **Follow the learning path** above (Steps 1-7)
2. **Try the exercises** in Step 8
3. **Build your own server** with real capabilities
4. **Create a custom host** with your preferred LLM
5. **Deploy to production** with proper security

Start with [Core Server Features](docs/01-core-server-features.md) and work through the documentation in order.

Happy learning! 🚀
