# Multi-Server Travel Planning Workflow

This document demonstrates how multiple MCP servers work together through a unified interface to accomplish a complete travel planning task.

## Scenario

A user wants to plan a week-long vacation to Barcelona for 2 travelers with a $3000 budget. Three specialized MCP servers collaborate to handle different aspects of the trip.

## Server Architecture

### Travel Server
**Capabilities:**
- Tools: `search_flights`, `search_hotels`, `book_flight`, `book_hotel`
- Resources: Past itineraries, user preferences, destination guides
- Prompts: `plan_vacation`, `compare_destinations`

### Weather Server
**Capabilities:**
- Resources: Weather forecasts via `weather://forecast/{city}/{date}`
- Tools: `subscribe_weather_alerts`

### Calendar/Email Server
**Capabilities:**
- Tools: `create_calendar_event`, `send_email`
- Resources: User's calendar via `calendar://events/{date_range}`

## Complete Workflow: Barcelona Trip

### Step 1: Prompt Invocation

**User Action:** Invoke `plan_vacation` prompt

**Arguments Provided:**
```json
{
  "destination": "Barcelona",
  "departure_date": "2024-06-15",
  "return_date": "2024-06-22",
  "budget": 3000,
  "travelers": 2
}
```

The Travel Server receives the prompt and initializes the planning workflow.

### Step 2: Context Gathering (Resources)

**Model reads resources from multiple servers:**

**Weather Server:**
- Resource: `weather://forecast/Barcelona/2024-06-15`
- Content: 7-day forecast showing warm, partly cloudy weather (19-26°C)
- Usage: Inform packing suggestions and activity planning

**Travel Server:**
- Resource: `travel://preferences/user-123`
- Content: User prefers aisle seats, 4-star hotels, enjoys art museums
- Usage: Filter flight and hotel options

**Calendar Server:**
- Resource: `calendar://events/2024-06-01/2024-06-30`
- Content: User has availability, no conflicts with June 15-22
- Usage: Confirm travel dates work with existing commitments

### Step 3: Research and Options (Tools)

**Model calls tools to find options:**

**Travel Server - Search Flights:**

Tool Call: `search_flights`
```json
{
  "origin": "SFO",
  "destination": "BCN",
  "departure_date": "2024-06-15",
  "return_date": "2024-06-22",
  "passengers": 2
}
```

Result: 3 flight options ranging from $1,160-$1,450 for 2 travelers

**Travel Server - Search Hotels:**

Tool Call: `search_hotels`
```json
{
  "city": "Barcelona",
  "checkin": "2024-06-15",
  "checkout": "2024-06-22",
  "guests": 2,
  "min_rating": 4
}
```

Result: 5 hotel options ranging from $140-$220 per night

### Step 4: Recommendations

**Model synthesizes information:**

"Based on the weather forecast and your preferences, here's a suggested itinerary:

**Flights:** United UA 847 (nonstop, $1,300 for both travelers)
- Outbound: June 15, 10:00 AM - 10:30 PM
- Return: June 22, 1:00 PM - 5:30 PM

**Hotel:** Hotel Arts Barcelona (4.5 stars, $175/night = $1,225 total)
- Beachfront location
- Near Gothic Quarter and museums

**Daily Budget:** ~$60/day for meals and activities

**Total Cost:** $2,525 (within $3,000 budget)

**Activities:**
- Day 1-2: Gothic Quarter, La Rambla, Picasso Museum
- Day 3: Sagrada Familia, Park Güell
- Day 4: Beach day, seafood dinner
- Day 5: Montserrat day trip
- Day 6: Tapas tour, Flamenco show
- Day 7: Shopping, departure prep

Would you like to proceed with booking?"

### Step 5: User Approval

**User:** "Yes, book the flight and hotel"

This explicit approval triggers booking actions.

### Step 6: Booking (Tools with Approval)

**Travel Server - Book Flight:**

Tool Call: `book_flight`
```json
{
  "flight_id": "UA_847_2024_06_15",
  "passengers": 2,
  "payment_method": "card_123"
}
```

Result: Confirmation number UA-BCN-789456

**Travel Server - Book Hotel:**

Tool Call: `book_hotel`
```json
{
  "hotel_id": "hotel_arts_barcelona",
  "checkin": "2024-06-15",
  "checkout": "2024-06-22",
  "guests": 2,
  "payment_method": "card_123"
}
```

Result: Confirmation number HOTEL-BCN-321654

### Step 7: Finalization (Tools)

**Calendar Server - Add Events:**

Tool Call: `create_calendar_event`
```json
{
  "title": "Barcelona Trip",
  "start": "2024-06-15T00:00:00",
  "end": "2024-06-22T23:59:59",
  "description": "Flight confirmations: UA-BCN-789456, HOTEL-BCN-321654",
  "location": "Barcelona, Spain"
}
```

Result: Event created, visible in user's calendar

**Email Server - Send Itinerary:**

Tool Call: `send_email`
```json
{
  "to": ["user@example.com"],
  "subject": "Barcelona Trip Itinerary - June 15-22, 2024",
  "body": "Your Barcelona trip is confirmed!\n\nFlight: UA 847...\nHotel: Hotel Arts...\nActivities: ...",
  "attachments": ["itinerary.pdf"]
}
```

Result: Email sent successfully

**Weather Server - Subscribe to Updates:**

Tool Call: `subscribe_weather_alerts`
```json
{
  "city": "Barcelona",
  "start_date": "2024-06-15",
  "end_date": "2024-06-22"
}
```

Result: Subscribed, will notify if forecast changes significantly

### Step 8: Completion

**Model confirms:**

"Your Barcelona trip is fully booked!

✓ Flights confirmed (UA-BCN-789456)
✓ Hotel reserved (HOTEL-BCN-321654)
✓ Added to your calendar
✓ Itinerary emailed
✓ Subscribed to weather updates

Total cost: $2,525 (under budget by $475)

You'll receive weather alerts if conditions change. Have a wonderful trip!"

## Key Observations

### Unified Interface

The user interacted with one assistant, but three servers worked behind the scenes. The MCP protocol unified their capabilities seamlessly.

### Control Boundaries

- **User controlled:** Prompt invocation, booking approval
- **Application controlled:** Available resources, data access
- **Model controlled:** Which tools to call, when to call them

### Orchestration

The model coordinated:
1. Resource reads from Weather and Calendar servers
2. Tool calls to Travel server for searching
3. Approval checkpoint before booking
4. Tool calls to Travel, Calendar, and Email servers for finalization

### Error Handling

If any tool call fails (e.g., flight unavailable), the model can:
- Try alternative options
- Adjust recommendations
- Ask user for guidance
- Continue with partial completion

### Real-World Value

This workflow demonstrates MCP's power:
- **Specialized servers** focus on specific domains
- **Composable capabilities** combine for complex tasks
- **Consistent protocol** enables interoperability
- **Clear control** maintains user agency

## Extending the Workflow

Additional servers could integrate seamlessly:

- **Currency Server:** Convert budget to EUR for local context
- **Restaurant Server:** Book dinner reservations
- **Translation Server:** Provide Spanish phrases
- **Insurance Server:** Offer travel insurance options
- **Transportation Server:** Book airport transfers

Each server follows the same MCP pattern, exposing tools, resources, and prompts that the model orchestrates based on user needs.
