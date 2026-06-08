# Resources: Application-Controlled Context

Resources are read-only data sources that MCP servers expose to AI models. Unlike tools (which perform actions), resources provide context that helps models make better decisions and give more informed responses.

## Core Concept

Resources give AI models access to information without allowing them to modify it. The application controls what data is available, when it can be accessed, and how it's structured. This separation ensures the AI can read relevant context while the application maintains data integrity and security.

## Resource Types

### Direct Resources

Specific, addressable pieces of content identified by URI. Each resource has a fixed location and content.

**Examples:**
- `travel://itineraries/barcelona-2024` - A saved trip itinerary
- `travel://preferences/user-123` - User travel preferences
- `travel://history/flights/2023` - Past flight bookings

### Resource Templates

Patterns that generate resources dynamically based on parameters. Templates allow applications to expose structured data without listing every possible combination.

**Examples:**
- `weather://forecast/{city}/{date}` - Weather for any city and date
- `travel://flights/{origin}/{destination}/{date}` - Flight options for any route and date
- `travel://hotels/{city}/{checkin}/{checkout}` - Hotel availability for any location and dates

## MCP Resource Operations

### resources/list

Returns all direct resources currently available. Each resource includes:
- **uri** - Unique identifier for the resource
- **name** - Human-readable name
- **description** - What information the resource contains
- **mimeType** - Content format (e.g., "application/json", "text/plain")

### resources/templates/list

Returns all resource templates the server provides. Each template includes:
- **uriTemplate** - Pattern with parameters in `{brackets}`
- **name** - Human-readable name
- **description** - What kind of data the template generates
- **mimeType** - Content format

### resources/read

Retrieves the content of a specific resource by URI. Returns:
- **uri** - The requested resource identifier
- **mimeType** - Content format
- **contents** - The actual data

### resources/subscribe

Establishes a subscription to watch for changes to a resource. When the resource is updated, the server notifies the client. Useful for:
- Real-time flight price updates
- Weather forecast changes
- Itinerary modifications
- Availability notifications

## Travel Planning Resources

### Weather Forecast Template

**URI Template:** `weather://forecast/{city}/{date}`

**Description:** 7-day weather forecast for any city

**Parameters:**
- `city` - City name or code (e.g., "Barcelona", "BCN")
- `date` - Start date in YYYY-MM-DD format

**Example Resource:**

URI: `weather://forecast/Barcelona/2024-06-15`

```json
{
  "city": "Barcelona",
  "country": "Spain",
  "date": "2024-06-15",
  "temperature": {
    "high": 26,
    "low": 19,
    "unit": "celsius"
  },
  "conditions": "Partly cloudy",
  "precipitation": 10,
  "humidity": 65
}
```

**Usage Pattern:**

When a user asks "What's the weather like in Barcelona in mid-June?", the model can read `weather://forecast/Barcelona/2024-06-15` to provide an informed answer.

### Flight Search Template

**URI Template:** `travel://flights/{origin}/{destination}/{date}`

**Description:** Available flights between two cities on a specific date

**Parameters:**
- `origin` - Departure airport code (e.g., "SFO")
- `destination` - Arrival airport code (e.g., "BCN")
- `date` - Travel date in YYYY-MM-DD format

**Example Resource:**

URI: `travel://flights/SFO/BCN/2024-06-15`

```json
{
  "origin": "SFO",
  "destination": "BCN",
  "date": "2024-06-15",
  "flights": [
    {
      "airline": "United Airlines",
      "flightNumber": "UA 847",
      "departure": "10:00:00",
      "arrival": "22:30:00",
      "price": 650,
      "stops": 0,
      "duration": "12h 30m"
    },
    {
      "airline": "Lufthansa",
      "flightNumber": "LH 456",
      "departure": "14:30:00",
      "arrival": "03:15:00+1",
      "price": 580,
      "stops": 1,
      "duration": "16h 45m"
    }
  ]
}
```

**Usage Pattern:**

When planning a trip, the model can read flight options as context before recommending or booking. This separates data retrieval (resources) from action (tools).

## Parameter Completion

Resource templates support progressive parameter completion. The application or client can:

1. **List available values** for each parameter (e.g., supported cities, valid date ranges)
2. **Validate parameters** before reading (e.g., ensure date is not in the past)
3. **Suggest parameters** based on context (e.g., nearby cities, upcoming dates)
4. **Auto-complete parameters** as users type

This creates better user experiences in client applications by guiding users toward valid resource URIs.

## UI Patterns

Applications typically present resources through:

**Inline Reading:** The model automatically reads relevant resources during conversation. The user sees results but not the resource URI.

**Explicit Selection:** The application shows available resources, and the user chooses which to read. Common for browsing itineraries or documents.

**Subscription Notifications:** The application alerts users when subscribed resources change. Useful for price drops, weather changes, or availability updates.

**Search and Filter:** The application provides UI to search resource templates by parameters, showing results as the user refines criteria.

## Key Takeaways

- Resources are application-controlled: the app decides what data is available
- Direct resources are specific, addressable content
- Resource templates generate content dynamically from parameters
- Resources are read-only: models cannot modify them
- Subscriptions enable real-time updates
- Parameter completion creates better user experiences
- Resources provide context that tools use to take informed actions
