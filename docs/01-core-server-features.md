# Core MCP Server Features

MCP servers expose three core capabilities to AI applications: Tools, Resources, and Prompts. Each serves a distinct purpose and has different control mechanisms.

## Tools: Model-Controlled Actions

**What they are:** Functions that perform actions in the world.

**Who controls them:** The model decides when to call tools based on user requests and conversation context.

**Purpose:** Enable the AI to take actions on behalf of users - searching databases, sending messages, creating records, modifying state.

**Examples:**

- `search_flights` - Search for available flights between cities
- `send_message` - Send an email or chat message
- `create_calendar_event` - Add an event to the user's calendar
- `book_hotel` - Reserve a hotel room
- `convert_currency` - Convert amounts between currencies

When a user says "Find me flights to Paris," the model recognizes this as a search action and calls the appropriate tool with extracted parameters.

## Resources: Application-Controlled Context

**What they are:** Read-only data sources that provide context to the model.

**Who controls them:** The application decides what resources are available and when they can be accessed.

**Purpose:** Give the AI access to relevant information - documents, knowledge bases, user preferences, historical data.

**Examples:**

- Retrieve saved trip itineraries
- Access weather forecast databases
- Read user travel preferences
- Query flight price history
- Browse hotel reviews and ratings

When planning a trip, the application might expose the user's past itineraries as resources so the model can learn preferences and suggest similar destinations.

## Prompts: User-Controlled Workflows

**What they are:** Reusable templates that guide the AI through multi-step tasks.

**Who controls them:** Users explicitly invoke prompts to trigger specific workflows.

**Purpose:** Package complex tasks into simple commands - creating consistent experiences for common operations.

**Examples:**

- `plan_vacation` - Guide through destination selection, dates, budget, and interests to create a complete itinerary
- `summarize_meetings` - Extract key points and action items from meeting transcripts
- `draft_email` - Generate professional emails based on purpose and tone
- `compare_destinations` - Analyze multiple travel options based on criteria
- `expense_report` - Compile trip expenses into formatted reports

When a user invokes the "plan vacation" prompt, it structures the conversation to gather all necessary information and coordinate multiple tools and resources.

## Control Flow Summary

**Tools** are controlled by the model's intelligence - it decides when they're needed.

**Resources** are controlled by the application's logic - it decides what data is available.

**Prompts** are controlled by the user's intent - they decide when to trigger workflows.

This separation of concerns creates a flexible system where:
- Models can autonomously take actions
- Applications can safely gate access to data
- Users can reliably trigger complex workflows

In our travel planning scenario, these three features work together: a user invokes the "plan vacation" prompt (user control), which helps the model read past itineraries (application control) and book flights (model control).
