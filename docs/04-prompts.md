# Prompts: User-Controlled Workflows

Prompts are reusable templates that guide AI models through multi-step tasks. Users explicitly invoke prompts to trigger specific workflows, ensuring consistent experiences for common operations.

## Core Concept

Prompts package complex tasks into simple commands. Instead of explaining a multi-step process each time, users invoke a prompt that structures the conversation, gathers required information, and coordinates tools and resources.

Think of prompts as workflow templates: they define what questions to ask, what data to gather, what resources to read, and what tools to call - all in a specific sequence that produces reliable outcomes.

## MCP Prompt Operations

### prompts/list

Returns all available prompts the server provides. Each prompt includes:
- **name** - Unique identifier for the prompt
- **description** - What task the prompt accomplishes
- **arguments** - Parameters the user must provide to invoke the prompt

### prompts/get

Retrieves a specific prompt's content and instructions. The server returns:
- **name** - The prompt identifier
- **description** - Task description
- **messages** - The conversation template that guides the model
- **arguments** - Required and optional parameters with descriptions

When a user invokes a prompt, the client sends the prompt name and argument values. The server returns structured messages that initialize the conversation.

## Plan Vacation Prompt

**Name:** `plan_vacation`

**Description:** Guide through destination selection, dates, budget, and interests to create a complete travel itinerary

**Arguments:**

- **destination** (string, required)
  - Description: City or region to visit
  - Example: "Barcelona", "Iceland", "Tokyo"

- **duration** (integer, required)
  - Description: Number of days for the trip
  - Example: 7

- **budget** (number, required)
  - Description: Total budget in USD
  - Example: 3000

- **interests** (array of strings, optional)
  - Description: Activities and experiences the traveler enjoys
  - Example: ["art", "food", "hiking", "history"]

**Prompt Template:**

```
You are helping plan a {duration}-day trip to {destination} with a budget of ${budget}.

The traveler is interested in: {interests}.

Follow these steps:

1. Research the destination:
   - Read weather forecasts for the travel dates
   - Check local events and festivals
   - Review past itineraries for similar trips

2. Suggest an itinerary:
   - Daily activities matching interests
   - Restaurant recommendations
   - Transportation options
   - Cultural experiences

3. Search and compare options:
   - Flights within budget
   - Hotels or accommodations
   - Activity bookings

4. Provide cost breakdown:
   - Flights
   - Accommodations
   - Activities
   - Meals
   - Transportation
   - Buffer for unexpected expenses

5. Offer to book:
   - Create calendar events for the trip
   - Book selected flights and hotels
   - Send itinerary via email

Ask clarifying questions as needed. Present options and let the user make decisions. Get explicit approval before booking anything.
```

**Example Invocation:**

User invokes: `plan_vacation` with arguments:
```json
{
  "destination": "Barcelona",
  "duration": 7,
  "budget": 3000,
  "interests": ["art", "food", "architecture"]
}
```

The model receives the structured prompt and begins: "I'll help you plan a 7-day trip to Barcelona with a budget of $3000, focusing on art, food, and architecture. Let me start by checking the weather and available flights..."

## User-Controlled Invocation

Unlike tools (model-controlled) and resources (application-controlled), prompts are user-controlled. The user explicitly decides:

1. **When to invoke** - Prompts don't run automatically; users trigger them
2. **What arguments to provide** - Users supply specific values like destination and budget
3. **Whether to follow** - Users can deviate from the prompt's guidance if needs change

This control ensures prompts serve user intent rather than executing predetermined workflows without oversight.

## UI Patterns

Applications typically present prompts through:

**Slash Commands:** Type `/plan_vacation` in a chat interface to see argument inputs

**Menu Options:** Select "Plan Vacation" from a menu, then fill a form with destination, duration, budget, and interests

**Quick Actions:** Buttons or shortcuts for common prompts like "Plan Trip", "Book Flight", "Check Weather"

**Prompt Library:** Browse all available prompts with descriptions and examples, then select one to invoke

**Smart Suggestions:** Application recommends relevant prompts based on conversation context (e.g., suggesting "plan_vacation" when user mentions wanting to travel)

**Argument Auto-fill:** Pre-populate arguments from context (e.g., destination from previous message, budget from user preferences)

## Prompts vs Tools vs Resources

**When to use Tools:**
- Single, specific actions (search, send, create)
- Model decides when to call based on user request
- Example: Searching flights during any conversation

**When to use Resources:**
- Providing context for better decisions
- Application controls what data is available
- Example: Reading past itineraries to learn preferences

**When to use Prompts:**
- Multi-step workflows with specific structure
- User explicitly invokes when ready to start task
- Example: Complete trip planning from start to finish

In practice, prompts coordinate tools and resources: the "plan vacation" prompt reads weather resources, calls flight search tools, and sends email tools - all orchestrated through a structured workflow.

## Key Takeaways

- Prompts are user-controlled: users explicitly invoke them
- Prompts structure complex workflows into simple commands
- Arguments customize prompts for specific use cases
- Prompts coordinate multiple tools and resources
- UI patterns make prompts discoverable and easy to use
- Prompts ensure consistent experiences for common tasks
