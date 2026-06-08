# Basic MCP Client (TypeScript)

A minimal TypeScript client demonstrating core MCP protocol operations using the official MCP SDK.

## Purpose

This example shows the fundamental operations every MCP client must perform:
1. Connect to an MCP server
2. Discover available capabilities (tools, resources, prompts)
3. Call tools with parameters
4. Read resources by URI
5. Retrieve prompt templates
6. Close connections cleanly

## Prerequisites

```bash
# Install dependencies
npm install @modelcontextprotocol/sdk
npm install typescript ts-node @types/node

# Or using package.json
npm install
```

## Running the Example

```bash
# Run with ts-node
npx ts-node client.ts

# Or compile and run
npx tsc client.ts
node client.js
```

## What the Example Does

### Step-by-Step Flow

**1. Create Client**
```typescript
const client = new Client({
  name: "travel-planner-client",
  version: "1.0.0"
});
```
Creates an MCP client instance with identity information.

**2. Connect via stdio**
```typescript
const transport = new StdioClientTransport({
  command: "npx",
  args: ["-y", "@modelcontextprotocol/server-travel"]
});
await client.connect(transport);
```
Starts the MCP server as a child process and connects via stdin/stdout.

**3. Discover Tools**
```typescript
const tools = await client.listTools();
// Returns: search_flights, search_hotels, book_flight, etc.
```
Retrieves the list of all tools the server provides.

**4. Discover Resources**
```typescript
const resources = await client.listResources();
const templates = await client.listResourceTemplates();
// Templates: weather://forecast/{city}/{date}
```
Retrieves direct resources and resource templates.

**5. Discover Prompts**
```typescript
const prompts = await client.listPrompts();
// Returns: plan_vacation prompt
```
Retrieves available prompt templates.

**6. Call a Tool**
```typescript
const result = await client.callTool({
  name: "search_flights",
  arguments: {
    origin: "SFO",
    destination: "BCN",
    date: "2024-06-15",
    passengers: 2
  }
});
```
Executes the `search_flights` tool with specified parameters.

**7. Read a Resource**
```typescript
const weather = await client.readResource({
  uri: "weather://forecast/Barcelona/2024-06-15"
});
```
Fetches weather forecast data from the server.

**8. Get a Prompt**
```typescript
const prompt = await client.getPrompt({
  name: "plan_vacation",
  arguments: {
    destination: "Barcelona",
    duration: "7",
    budget: "3000",
    interests: ["art", "food", "architecture"]
  }
});
```
Retrieves the structured prompt template with arguments filled in.

**9. Close Connection**
```typescript
await client.close();
```
Cleanly shuts down the connection and the server process.

## Expected Output

```
=== MCP Basic Client Example ===

Step 1: Creating MCP client...
Step 2: Connecting to travel MCP server...
✓ Connected to MCP server

Step 3: Discovering tools...
Found 6 tools:
  - search_flights: Search for available flights
  - search_hotels: Search for hotel accommodations
  - book_flight: Book a selected flight
  - book_hotel: Book a selected hotel
  - convert_currency: Convert between currencies
  - get_exchange_rate: Get current exchange rates

Step 4: Discovering resources...
Found 0 direct resources:
Found 3 resource templates:
  - weather://forecast/{city}/{date}: Weather forecast
  - travel://flights/{origin}/{destination}: Flight options
  - travel://preferences/{user_id}: User preferences

Step 5: Discovering prompts...
Found 1 prompts:
  - plan_vacation: Plan a complete vacation

Step 6: Calling tool: search_flights
Arguments: {
  "origin": "SFO",
  "destination": "BCN",
  "date": "2024-06-15",
  "passengers": 2
}
Tool result:
Found 3 flights from SFO to BCN on 2024-06-15...

Step 7: Reading resource: weather://forecast/Barcelona/2024-06-15
Resource content:
  City: Barcelona
  Date: 2024-06-15
  Temperature: 19-26°C
  Conditions: Partly cloudy

Step 8: Getting prompt: plan_vacation
Arguments: {
  "destination": "Barcelona",
  "duration": "7",
  "budget": "3000",
  "interests": ["art", "food", "architecture"]
}
Prompt messages:
  Message 1 (system):
    You are a helpful travel planning assistant...
  Message 2 (user):
    I want to plan a 7-day trip to Barcelona...

Step 9: Closing connection...
✓ Connection closed

=== Example Complete ===
```

## Key Concepts

### Transport Layer

This example uses **stdio transport**:
- Server runs as a child process
- Communication via stdin/stdout
- Suitable for local servers

Other transports available:
- **HTTP with SSE** - For remote servers
- **WebSocket** - For bidirectional streaming

### JSON-RPC Protocol

MCP uses JSON-RPC 2.0 format. The SDK handles this automatically:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list"
}
```

### Content Types

Tool results and resource contents can be:
- **text** - Plain text or JSON strings
- **image** - Image data
- **resource** - Embedded resource references

## Using in a Real Application

This basic client shows the protocol, but a real application would:

### 1. Connect to Multiple Servers

```typescript
const travelClient = await connectToServer("travel-server");
const weatherClient = await connectToServer("weather-server");
const calendarClient = await connectToServer("calendar-server");

const allTools = [
  ...(await travelClient.listTools()).tools,
  ...(await weatherClient.listTools()).tools,
  ...(await calendarClient.listTools()).tools,
];
```

### 2. Integrate with AI Model

```typescript
const tools = await client.listTools();

const response = await aiModel.generate({
  messages: conversationHistory,
  tools: tools.tools, // Make tools available to model
});

if (response.toolCalls) {
  for (const call of response.toolCalls) {
    const result = await client.callTool(call);
    conversationHistory.push({ role: "tool", content: result });
  }
}
```

### 3. Request User Approval

```typescript
async function callToolWithApproval(name: string, args: any) {
  // Check if tool requires approval
  if (requiresApproval(name)) {
    const approved = await showApprovalDialog({
      tool: name,
      arguments: args,
      description: getToolDescription(name),
    });

    if (!approved) {
      return { error: "User declined operation" };
    }
  }

  return await client.callTool({ name, arguments: args });
}
```

### 4. Handle Errors

```typescript
try {
  const result = await client.callTool({
    name: "search_flights",
    arguments: args,
  });
} catch (error) {
  if (error.code === "TOOL_NOT_FOUND") {
    console.error("Tool doesn't exist");
  } else if (error.code === "INVALID_PARAMS") {
    console.error("Invalid parameters:", error.message);
  } else {
    console.error("Tool execution failed:", error);
  }
}
```

## Production Considerations

For production use, add:

✅ **Connection Management**
- Reconnection logic for dropped connections
- Connection pooling for multiple servers
- Health checks

✅ **Error Handling**
- Retry logic with exponential backoff
- Timeout handling
- Graceful degradation

✅ **Security**
- Validate tool parameters
- Sanitize resource URIs
- Use secure credential management
- Implement rate limiting

✅ **Monitoring**
- Log all tool calls
- Track latency metrics
- Monitor error rates
- Set up alerting

✅ **User Experience**
- Show progress indicators during tool calls
- Provide clear approval dialogs
- Handle cancellation gracefully
- Display helpful error messages

## Further Reading

- [MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification)
- [stdio Transport](https://spec.modelcontextprotocol.io/specification/basic/transports/)
