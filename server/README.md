# Travel Planning MCP Server

A Model Context Protocol (MCP) server implementation for travel planning, built with FastMCP.

## Overview

This server provides tools, resources, and prompts for travel planning applications. It demonstrates a complete MCP server implementation that the client examples in this repository consume.

## Features

### Tools
- `search_flights` - Search for available flights between cities
- `search_hotels` - Find hotel accommodations
- `book_flight` - Reserve a flight (requires approval)
- `book_hotel` - Reserve a hotel (requires approval)
- `create_calendar_event` - Add trip to calendar
- `send_email` - Send itinerary via email

### Resources
- `weather://forecast/{city}/{date}` - Weather forecasts for any city
- `travel://preferences/{user_id}` - User travel preferences
- `travel://itineraries/{trip_id}` - Saved trip itineraries

### Prompts
- `plan_vacation` - Complete vacation planning workflow with destination, duration, budget, and interests

## Installation

```bash
# Install in development mode
cd server
pip install -e .

# Or install with dev dependencies (includes pytest)
pip install -e ".[dev]"

# Or using requirements.txt (legacy)
pip install -r requirements.txt
```

## Running the Server

### As a stdio server (for local clients):

```bash
# Using the installed entry point
travel-mcp-server

# Or using Python module
python -m travel_mcp_server

# Or directly (legacy)
python src/travel_mcp_server.py
```

### Testing with MCP Inspector:

```bash
# Install MCP inspector
npx @modelcontextprotocol/inspector python -m travel_mcp_server
```

## Testing

The server includes comprehensive contract tests that verify the MCP protocol implementation:

```bash
# Run all tests
pytest

# Run tests with verbose output
pytest -v

# Run specific test file
pytest tests/test_contract_examples.py

# Run specific test class
pytest tests/test_contract_examples.py::TestToolContracts
```

## Usage with Clients

This server is designed to work with all the client examples in this repository:

### Basic MCP Client (TypeScript)
```typescript
const transport = new StdioClientTransport({
  command: "python",
  args: ["-m", "travel_mcp_server"]
});
```

### LangGraph Client (Python)
```python
toolkit = MCPToolkit(
    server_command="python",
    server_args=["-m", "travel_mcp_server"]
)
```

### Google ADK Client (Python)
```python
mcp_server_config = {
    "command": "python",
    "args": ["-m", "travel_mcp_server"]
}
```

### Configuration Clients (Claude Desktop, Cursor, VS Code)
```json
{
  "mcpServers": {
    "travel-planner": {
      "command": "python",
      "args": ["-m", "travel_mcp_server"]
    }
  }
}
```

## Implementation Details

### Built with FastMCP

FastMCP is a Python framework for building MCP servers. It provides:
- Decorator-based tool registration
- Automatic schema generation from type hints
- Resource template support
- Built-in stdio transport
- Request/response validation

### Architecture

```
server/
├── pyproject.toml           # Package configuration
├── README.md                # This file
├── requirements.txt         # Legacy dependencies
├── src/
│   └── travel_mcp_server.py # Main server implementation
└── tests/
    └── test_contract_examples.py  # Contract tests

src/travel_mcp_server.py:
├── Tools (6 functions decorated with @mcp.tool())
├── Resources (3 templates decorated with @mcp.resource())
├── Prompts (1 workflow decorated with @mcp.prompt())
└── Main entry point (main())
```

### Data Flow

```
Client Request
     ↓
MCP Protocol (JSON-RPC)
     ↓
FastMCP Router
     ↓
Tool/Resource/Prompt Handler
     ↓
Business Logic
     ↓
Response (JSON)
     ↓
Client
```

## Server Capabilities

The server declares these capabilities during initialization:

```json
{
  "capabilities": {
    "tools": {},
    "resources": {
      "subscribe": false,
      "listChanged": false
    },
    "prompts": {}
  }
}
```

## Development

### Adding a New Tool

```python
@mcp.tool()
def my_tool(param1: str, param2: int) -> dict:
    """Tool description shown to clients."""
    # Implementation
    return {"result": "data"}
```

FastMCP automatically generates the JSON Schema from type hints.

### Adding a New Resource

```python
@mcp.resource("myresource://template/{param}")
def my_resource(param: str) -> str:
    """Resource description."""
    # Generate content
    return json.dumps({"data": "value"})
```

### Adding a New Prompt

```python
@mcp.prompt()
def my_prompt(arg1: str, arg2: int) -> list[PromptMessage]:
    """Prompt description."""
    return [
        PromptMessage(role="system", content="..."),
        PromptMessage(role="user", content="...")
    ]
```

## Interactive Testing

### Test with MCP Inspector

The MCP Inspector provides a web UI for testing:

```bash
npx @modelcontextprotocol/inspector python -m travel_mcp_server
```

Open http://localhost:5173 to:
- List all tools, resources, and prompts
- Test tool calls with parameters
- Read resources with URI completion
- Invoke prompts with arguments

### Test Individual Tools Programmatically

```python
# Run server with test client
from mcp.client.stdio import stdio_client

async with stdio_client(["python", "-m", "travel_mcp_server"]) as (read, write):
    async with Client(read, write) as client:
        result = await client.call_tool("search_flights", {
            "origin": "SFO",
            "destination": "BCN",
            "date": "2024-06-15"
        })
        print(result)
```

## Production Considerations

This is an educational example. For production:

✅ **Error Handling**
- Validate all inputs
- Handle external API failures
- Return structured error responses

✅ **Authentication**
- Verify API keys in environment variables
- Implement token-based auth if needed
- Validate user permissions

✅ **Rate Limiting**
- Limit requests per client
- Implement backoff for external APIs
- Queue expensive operations

✅ **Logging**
- Log all tool calls
- Track resource access
- Monitor performance metrics

✅ **Testing**
- Unit tests for each tool
- Integration tests for workflows
- Load testing for concurrent requests

## Further Reading

- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Building MCP Servers](https://modelcontextprotocol.io/docs/building-servers)
