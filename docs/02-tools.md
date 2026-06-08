# Tools: Model-Controlled Actions

Tools are functions that MCP servers expose to AI models. The model autonomously decides when to call tools based on user requests and conversation context.

## Core Concept

Tools enable AI models to perform actions in the world. Rather than just generating text, the model can search databases, send messages, create records, and modify state. The model analyzes user intent, extracts parameters from natural language, and invokes the appropriate tools.

## MCP Tool Operations

### tools/list

Returns all available tools the server provides. Each tool includes:
- **name** - Unique identifier for the tool
- **description** - What the tool does (helps the model decide when to use it)
- **inputSchema** - JSON Schema defining required and optional parameters

### tools/call

Executes a specific tool with provided arguments. The server validates inputs against the schema, performs the action, and returns results.

## Travel Planning Tools

### searchFlights

Searches for available flights between two cities on a specific date.

**Input Schema:**
- `origin` (string, required) - Departure city code (e.g., "SFO")
- `destination` (string, required) - Arrival city code (e.g., "BCN")
- `date` (string, required) - Travel date in YYYY-MM-DD format
- `passengers` (integer, optional) - Number of travelers (default: 1)

**Output:**
```json
{
  "flights": [
    {
      "airline": "United Airlines",
      "flightNumber": "UA 847",
      "departure": "2024-06-15T10:00:00",
      "arrival": "2024-06-15T22:30:00",
      "price": 650,
      "stops": 0
    }
  ]
}
```

**Example Usage:**

User: "Find flights from San Francisco to Barcelona on June 15th for 2 people"

Model calls: `searchFlights(origin="SFO", destination="BCN", date="2024-06-15", passengers=2)`

### createCalendarEvent

Creates an event in the user's calendar.

**Input Schema:**
- `title` (string, required) - Event name
- `start` (string, required) - Start date/time in ISO 8601 format
- `end` (string, required) - End date/time in ISO 8601 format
- `description` (string, optional) - Event details
- `location` (string, optional) - Event location

**Output:**
```json
{
  "eventId": "cal_abc123",
  "status": "created",
  "url": "https://calendar.app/events/cal_abc123"
}
```

**Example Usage:**

User: "Add my Barcelona trip to my calendar from June 15-22"

Model calls: `createCalendarEvent(title="Barcelona Trip", start="2024-06-15T00:00:00", end="2024-06-22T23:59:59", location="Barcelona, Spain")`

### sendEmail

Sends an email message to specified recipients.

**Input Schema:**
- `to` (array of strings, required) - Recipient email addresses
- `subject` (string, required) - Email subject line
- `body` (string, required) - Email content
- `cc` (array of strings, optional) - CC recipients
- `attachments` (array, optional) - Files to attach

**Output:**
```json
{
  "messageId": "msg_xyz789",
  "status": "sent",
  "timestamp": "2024-06-10T14:30:00Z"
}
```

**Example Usage:**

User: "Email my itinerary to john@example.com"

Model calls: `sendEmail(to=["john@example.com"], subject="Barcelona Trip Itinerary", body="Here's your travel plan...")`

## Schema Validation

All tool inputs are validated against their JSON Schema before execution. This ensures:
- Required parameters are provided
- Data types are correct (strings, numbers, booleans, arrays, objects)
- Values meet constraints (min/max, patterns, enums)
- The server receives well-formed data

If validation fails, the model receives an error and can retry with corrected parameters.

## User Consent and Oversight

Tools represent real actions with real consequences. MCP implementations typically:

1. **Request permission** before executing tools, especially for:
   - Sending messages or emails
   - Creating or modifying records
   - Making purchases or bookings
   - Accessing sensitive data

2. **Show tool calls** to users before and after execution, displaying:
   - Which tool is being called
   - What parameters are being passed
   - What results were returned

3. **Allow cancellation** so users can stop tool execution if the model misunderstood intent

4. **Log tool usage** for auditability and debugging

This oversight ensures AI assistants remain helpful tools under user control, not autonomous agents making decisions independently.

## Key Takeaways

- Tools are model-controlled: the AI decides when to call them
- Schemas define inputs and outputs precisely
- Validation ensures data quality
- User consent maintains control and safety
- Tools turn conversational AI into actionable AI
