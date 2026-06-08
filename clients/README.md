# MCP Client Examples

## Overview

**MCP servers expose capabilities. MCP clients consume them.**

An MCP client is any application that connects to one or more MCP servers to access tools, resources, and prompts. The client acts as a bridge between the user, the AI model, and the external capabilities provided by MCP servers.

## How MCP Clients Work

### The Client's Responsibilities

1. **Connect to MCP Servers**
   - Establish connections to one or more MCP servers
   - Manage transport layer (stdio, HTTP, WebSocket)
   - Handle connection lifecycle

2. **Discover Capabilities**
   - List available tools from all connected servers
   - List available resources and templates
   - List available prompts
   - Present capabilities to the AI model

3. **Orchestrate Tool Calls**
   - Pass user requests to the AI model
   - Provide discovered tools to the model
   - Execute tool calls requested by the model
   - Return results to the model

4. **Manage Context**
   - Read MCP resources when needed
   - Pass resource content to the model as context
   - Subscribe to resource updates

5. **Request User Approval**
   - Detect sensitive operations (sending emails, booking flights)
   - Ask user for confirmation before executing
   - Allow users to review tool calls and parameters

6. **Present Results**
   - Show the model's responses to the user
   - Display tool execution results
   - Format outputs in a user-friendly way

## Travel Planning Example

Let's see how a client orchestrates multiple MCP servers for travel planning.

### Scenario

User: "Plan a 7-day trip to Barcelona for 2 people with a $3,000 budget. We love art and food."

### Server Setup

The client connects to three MCP servers:

**1. Travel Server**
- Tools: `search_flights`, `search_hotels`, `book_flight`, `book_hotel`
- Resources: `travel://preferences/{user_id}`, `travel://itineraries/*`
- Prompts: `plan_vacation`

**2. Weather Server**
- Resources: `weather://forecast/{city}/{date}`
- Tools: `subscribe_weather_alerts`

**3. Calendar/Email Server**
- Tools: `create_calendar_event`, `send_email`
- Resources: `calendar://events/{date_range}`

### Client Workflow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. Client Initialization                                    │
├─────────────────────────────────────────────────────────────┤
│ • Connect to Travel Server (stdio)                          │
│ • Connect to Weather Server (stdio)                         │
│ • Connect to Calendar/Email Server (stdio)                  │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Capability Discovery                                     │
├─────────────────────────────────────────────────────────────┤
│ • tools/list → 6 tools from all servers                     │
│ • resources/list → Direct resources available               │
│ • resources/templates/list → Template patterns              │
│ • prompts/list → plan_vacation prompt                       │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. User Request Processing                                  │
├─────────────────────────────────────────────────────────────┤
│ • User sends message to client                              │
│ • Client passes message + tool definitions to AI model      │
│ • Model analyzes request and decides on actions             │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. Resource Reading (Context Gathering)                     │
├─────────────────────────────────────────────────────────────┤
│ Model requests: weather://forecast/Barcelona/2024-06-15     │
│ → Client calls Weather Server: resources/read               │
│ → Returns: 7-day forecast (19-26°C, sunny)                  │
│                                                              │
│ Model requests: travel://preferences/user-123               │
│ → Client calls Travel Server: resources/read                │
│ → Returns: User prefers aisle seats, 4-star hotels          │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. Tool Execution (Search Phase)                            │
├─────────────────────────────────────────────────────────────┤
│ Model wants: search_flights(SFO, BCN, 2024-06-15, 2)        │
│ → Client shows tool call to user                            │
│ → User reviews (no approval needed - read-only)             │
│ → Client calls Travel Server: tools/call                    │
│ → Returns: 3 flight options                                 │
│                                                              │
│ Model wants: search_hotels(Barcelona, 2024-06-15, 7, 2)     │
│ → Client calls Travel Server: tools/call                    │
│ → Returns: 5 hotel options                                  │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ 6. Model Recommendations                                    │
├─────────────────────────────────────────────────────────────┤
│ • Model synthesizes all gathered information                │
│ • Presents flight and hotel recommendations                 │
│ • Shows cost breakdown ($2,525 within budget)               │
│ • Suggests daily itinerary based on interests               │
│ • Asks user for approval to book                            │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ 7. Tool Execution with Approval (Booking Phase)             │
├─────────────────────────────────────────────────────────────┤
│ Model wants: book_flight(flight_id, passengers, payment)    │
│ → Client detects sensitive operation                        │
│ → Client shows approval dialog to user:                     │
│   "Book United UA 847 for $1,300?"                          │
│ → User approves                                             │
│ → Client calls Travel Server: tools/call                    │
│ → Returns: Confirmation UA-BCN-789456                       │
│                                                              │
│ Model wants: book_hotel(hotel_id, dates, payment)           │
│ → Client requests approval again                            │
│ → User approves                                             │
│ → Client calls Travel Server: tools/call                    │
│ → Returns: Confirmation HOTEL-BCN-321654                    │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ 8. Finalization                                             │
├─────────────────────────────────────────────────────────────┤
│ Model wants: create_calendar_event(trip dates)              │
│ → Client calls Calendar/Email Server: tools/call            │
│ → Returns: Event created                                    │
│                                                              │
│ Model wants: send_email(user, itinerary)                    │
│ → Client requests approval (sending email)                  │
│ → User approves                                             │
│ → Client calls Calendar/Email Server: tools/call            │
│ → Returns: Email sent                                       │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ 9. Present Final Output                                     │
├─────────────────────────────────────────────────────────────┤
│ • Client shows complete trip summary                        │
│ • Display confirmation numbers                              │
│ • Show calendar integration confirmation                    │
│ • Indicate email was sent                                   │
│ • Present next steps (check-in, etc.)                       │
└─────────────────────────────────────────────────────────────┘
```

## Key Client Patterns

### Pattern 1: Tool Approval Gating

```
if (tool.name === "book_flight" || tool.name === "send_email") {
  const approved = await client.requestUserApproval({
    tool: tool.name,
    params: tool.arguments,
    description: "This will charge your card"
  });
  
  if (!approved) {
    return { error: "User declined" };
  }
}

const result = await mcpServer.callTool(tool.name, tool.arguments);
```

### Pattern 2: Multi-Server Coordination

```
const allTools = [
  ...travelServer.listTools(),
  ...weatherServer.listTools(),
  ...calendarServer.listTools()
];

// Model sees unified tool list from all servers
const response = await model.generate(userMessage, { tools: allTools });

// Client routes tool calls to correct server
for (const toolCall of response.toolCalls) {
  const server = findServerForTool(toolCall.name);
  const result = await server.callTool(toolCall.name, toolCall.args);
}
```

### Pattern 3: Context Enrichment

```
// Model mentions needing weather info
if (modelNeedsWeather) {
  const weather = await weatherServer.readResource(
    `weather://forecast/${destination}/${date}`
  );
  
  // Add to conversation context
  context.push({
    role: "system",
    content: `Weather forecast: ${JSON.stringify(weather)}`
  });
}
```

## Client Implementation Types

This repository demonstrates four types of clients:

### 1. Basic MCP Client (TypeScript)
**Path:** `basic-mcp-client/`

Direct use of MCP SDK. Shows raw protocol operations.

**Best for:**
- Understanding MCP fundamentals
- Building custom integrations
- Learning protocol details

### 2. LangGraph Client (Python)
**Path:** `langgraph-client/`

Uses LangGraph for stateful agent workflows. MCP tools become LangGraph tools.

**Best for:**
- Complex multi-step agent applications
- State management across conversations
- Production agent systems

### 3. Google ADK Client (Python)
**Path:** `google-adk-client/`

Integrates MCP with Google's Agent Development Kit and Gemini models.

**Best for:**
- Google Cloud deployments
- Gemini model integration
- Enterprise applications

### 4. Configuration-Based Clients
**Path:** `other-clients/`

Applications that consume MCP servers via configuration files.

**Best for:**
- End-user applications
- No-code integration
- Quick setup

## Comparison Matrix

| Feature | Basic Client | LangGraph | Google ADK | Config Clients |
|---------|--------------|-----------|------------|----------------|
| **Setup Complexity** | Low | Medium | Medium | Minimal |
| **Code Required** | Custom | Python | Python | JSON only |
| **State Management** | Manual | Built-in | Built-in | App-dependent |
| **Multi-Server** | Manual | Easy | Easy | Easy |
| **Model Choice** | Any | Any | Gemini | App-dependent |
| **Production Ready** | Need work | Yes | Yes | Yes |
| **Learning Value** | High | High | Medium | Low |

## Getting Started

1. **Start with Basic Client** to understand MCP protocol fundamentals
2. **Explore LangGraph** if building complex agent workflows
3. **Try Google ADK** if deploying to Google Cloud
4. **Use Config Clients** for quick end-user integration

Each example builds on the same travel planning scenario, showing how different clients consume the same MCP servers.

## Important Notes

⚠️ **These are educational examples.** Production implementations require:
- Error handling and retries
- Authentication and authorization
- Rate limiting
- Proper secret management
- Logging and monitoring
- Connection pooling
- Timeout handling

⚠️ **MCP is transport-agnostic.** Examples use stdio for simplicity, but MCP supports:
- **stdio** - Local processes
- **HTTP with SSE** - Remote servers
- **WebSocket** - Bidirectional streaming

⚠️ **Package names and APIs may change.** Check official documentation:
- MCP Specification: https://spec.modelcontextprotocol.io/
- MCP TypeScript SDK: https://github.com/modelcontextprotocol/typescript-sdk
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
