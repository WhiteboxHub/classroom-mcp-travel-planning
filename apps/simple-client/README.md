# Simple MCP Client - Server Inspector

A minimal Python client that demonstrates basic MCP protocol operations by inspecting the travel planning server.

## Purpose

This client shows how to:
- Connect to an MCP server via stdio transport
- List available tools, resources, and prompts
- Call tools with parameters
- Read resources by URI
- Get prompts with arguments

It serves as both a testing utility and a learning example for understanding MCP client-server communication.

## Requirements

```bash
pip install mcp
```

## Usage

```bash
python inspect_server.py
```

## What It Does

The inspector performs these operations in sequence:

1. **Initialize Connection** - Connects to the travel MCP server via stdio
2. **List Tools** - Displays all available tools with parameters
3. **List Resources** - Shows resource templates and URIs
4. **List Prompts** - Enumerates workflow prompts and their arguments
5. **Example Tool Call** - Calls `search_flights` with sample parameters
6. **Example Resource Read** - Reads `weather://forecast/Barcelona/2024-06-15`
7. **Example Prompt Get** - Retrieves `plan_vacation` prompt messages

## Expected Output

```
================================================================================
MCP Server Inspector
================================================================================
Connecting to server: python .../travel_mcp_server.py

✓ Connected successfully

================================================================================
TOOLS (Model-Controlled Actions)
================================================================================
Found 6 tools:

1. search_flights
   Description: Search for available flights between two cities.
   Parameters:
     - origin: string (required)
       Departure airport code (e.g., SFO, JFK, LAX)
     - destination: string (required)
       Arrival airport code (e.g., BCN, CDG, LHR)
     ...

[continues with resources, prompts, and examples]
```

## Code Structure

```python
async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Initialize
        await session.initialize()

        # List capabilities
        tools = await session.list_tools()
        resources = await session.list_resources()
        prompts = await session.list_prompts()

        # Call tool
        result = await session.call_tool("search_flights", arguments={...})

        # Read resource
        content = await session.read_resource("weather://forecast/Barcelona/2024-06-15")

        # Get prompt
        messages = await session.get_prompt("plan_vacation", arguments={...})
```

## Key Concepts Demonstrated

### stdio Transport
The client launches the server as a subprocess and communicates over stdin/stdout using JSON-RPC:

```python
server_params = StdioServerParameters(
    command="python",
    args=["path/to/server.py"],
    env=None
)
```

### Client Session
The `ClientSession` manages the MCP protocol lifecycle:
- Initialization handshake
- Capability negotiation
- Request/response handling
- Proper shutdown

### List Operations
MCP servers expose their capabilities through list operations:
- `list_tools()` - Discover available actions
- `list_resources()` - Find accessible data
- `list_prompts()` - See workflow templates

### Tool Calls
Tools are invoked with typed arguments:

```python
result = await session.call_tool("search_flights", arguments={
    "origin": "SFO",
    "destination": "BCN",
    "date": "2024-06-15"
})
```

### Resource Reads
Resources are accessed by URI:

```python
content = await session.read_resource("weather://forecast/Barcelona/2024-06-15")
```

### Prompt Invocations
Prompts return message arrays for conversation initialization:

```python
prompt_result = await session.get_prompt("plan_vacation", arguments={
    "destination": "Barcelona",
    "duration": 7,
    "budget": 3000
})
```

## When to Use This Pattern

Use a simple inspector client when you need to:
- Test an MCP server during development
- Debug server capabilities and responses
- Learn MCP protocol basics
- Document available tools and resources
- Verify server contract compliance

## Comparison with Other Clients

| Client Type | Use Case | Complexity |
|------------|----------|------------|
| **Simple Inspector** | Testing, learning, debugging | Low |
| **LangGraph Host** | Stateful agent workflows | Medium |
| **Google ADK Host** | Production Gemini integration | Medium |
| **IDE Integration** | User-facing applications | High |

## Next Steps

After understanding the basics with this inspector:

1. Try the [LangGraph Host](../langgraph-host/) for stateful agent patterns
2. Explore the [Google ADK Host](../google-adk-host/) for Gemini integration
3. Build your own application using the same MCP client patterns

## Troubleshooting

**Server not found:**
```
Error: [Errno 2] No such file or directory: '.../travel_mcp_server.py'
```
Make sure the server is installed: `cd server && pip install -e .`

**Import error:**
```
Error: mcp package not found
```
Install the MCP SDK: `pip install mcp`

**Connection timeout:**
- Verify the server runs standalone: `python -m travel_mcp_server`
- Check for conflicting Python versions
- Look for errors in stderr

## Further Reading

- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [Client Implementation Guide](https://modelcontextprotocol.io/docs/building-clients)
