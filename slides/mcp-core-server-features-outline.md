# MCP Core Server Features - Presentation Outline

## 1. Title Slide

**MCP Core Server Features**

Building AI Applications with Tools, Resources, and Prompts

---

## 2. Core Building Blocks

**What is MCP?**

Model Context Protocol - a standard way to connect AI applications to external capabilities

**Three Building Blocks:**

- **Tools** - Perform actions (search, send, create)
- **Resources** - Provide context (documents, data, preferences)
- **Prompts** - Guide workflows (vacation planning, email drafting)

**Why it matters:** Separates concerns, enables composition, ensures control

---

## 3. Tools

**Model-Controlled Actions**

- Functions the AI can call autonomously
- Model decides when to invoke based on user requests
- Validated by JSON Schema
- Examples: `search_flights`, `send_email`, `create_calendar_event`

**Key Point:** The model extracts parameters from natural language and calls tools intelligently

---

## 4. How Tools Work

**Discovery:**
- Client calls `tools/list` to see available tools
- Server returns tool definitions with schemas

**Execution:**
- Model analyzes user request
- Extracts parameters (origin, destination, date)
- Calls tool via `tools/call`
- Server validates and executes
- Returns results to model

**Oversight:** Applications request user approval before executing sensitive tools

---

## 5. Tools in Travel Booking

**Example: "Find flights from San Francisco to Barcelona on June 15th for 2 people"**

Model calls:
```json
search_flights({
  "origin": "SFO",
  "destination": "BCN",
  "date": "2024-06-15",
  "passengers": 2
})
```

Server returns flight options

**Additional Tools:**
- `book_flight` - Reserve selected flight
- `search_hotels` - Find accommodations
- `convert_currency` - Calculate prices in local currency

---

## 6. Resources

**Application-Controlled Context**

- Read-only data sources
- Application decides what's available
- Two types:
  - **Direct Resources:** Specific content (`travel://itineraries/barcelona-2024`)
  - **Resource Templates:** Dynamic patterns (`weather://forecast/{city}/{date}`)

**Key Point:** Resources provide information without allowing modification

---

## 7. How Resources Work

**Discovery:**
- `resources/list` - Get all direct resources
- `resources/templates/list` - Get all templates

**Access:**
- `resources/read` - Fetch content by URI
- `resources/subscribe` - Watch for updates

**Templates:**
- Parameters in `{brackets}`
- Generate content dynamically
- Example: `weather://forecast/Barcelona/2024-06-15`

---

## 8. Resources in Travel Planning

**Weather Forecast:**
```
URI: weather://forecast/Barcelona/2024-06-15
Returns: Temperature, conditions, precipitation
```

**Flight Options:**
```
URI: travel://flights/SFO/BCN/2024-06-15
Returns: Available flights with prices and schedules
```

**User Preferences:**
```
URI: travel://preferences/user-123
Returns: Preferred airlines, seat types, hotel ratings
```

**Usage:** Model reads resources to make informed recommendations

---

## 9. Prompts

**User-Controlled Workflows**

- Reusable templates for multi-step tasks
- User explicitly invokes when ready
- Structures conversation and gathers inputs
- Coordinates tools and resources

**Key Point:** Prompts turn complex tasks into simple commands

---

## 10. How Prompts Work

**Discovery:**
- Client calls `prompts/list` to see available prompts
- Server returns prompt definitions with required arguments

**Invocation:**
- User selects prompt (e.g., "Plan Vacation")
- Fills in arguments (destination, duration, budget, interests)
- Client calls `prompts/get` with values
- Server returns conversation template
- Model follows structured workflow

**UI Patterns:** Slash commands, menu options, quick actions

---

## 11. Multi-Server Travel Planning

**Scenario:** Plan a 7-day Barcelona trip for 2 travelers, $3000 budget

**Three Servers Collaborate:**

1. **Travel Server**
   - Tools: Search/book flights and hotels
   - Resources: User preferences, past itineraries
   - Prompts: `plan_vacation`

2. **Weather Server**
   - Resources: Forecasts for any city/date
   - Tools: Weather alerts

3. **Calendar/Email Server**
   - Tools: Create events, send itineraries
   - Resources: User's calendar

**Unified Interface:** User interacts with one assistant; servers work seamlessly behind the scenes

---

## 12. End-to-End Workflow

**Step-by-Step Barcelona Trip:**

1. **Invoke:** User invokes `plan_vacation` prompt
2. **Read Resources:** Check weather, preferences, calendar availability
3. **Search Options:** Search flights and hotels (Tools)
4. **Present:** Show recommendations with cost breakdown
5. **Approve:** User confirms selections
6. **Book:** Reserve flight and hotel (Tools)
7. **Finalize:** Add to calendar, email itinerary (Tools)
8. **Subscribe:** Monitor weather updates (Tools)

**Result:** Complete trip planned, booked, and documented - all through conversational AI

---

## 13. Key Takeaways

**MCP Enables Composable AI:**

✓ **Tools perform actions** - Model-controlled, schema-validated, user-approved

✓ **Resources provide context** - Application-controlled, read-only, discoverable

✓ **Prompts guide workflows** - User-controlled, reusable, orchestrated

✓ **Multiple servers compose** - Unified interface, specialized capabilities, seamless integration

**The Result:**

AI applications that are powerful (many capabilities), safe (clear control boundaries), and extensible (add servers as needed)

**Build your own:** Start with one server, expose tools/resources/prompts, grow from there

---

## Additional Slides (Optional)

### Demo Slide
- Live demonstration of travel planning workflow
- Show tool calls, resource reads, prompt invocation
- Highlight user approval points

### Q&A Resources
- Links to MCP specification
- Example server implementations
- Community resources and tutorials
- GitHub repository with code examples

### Next Steps
- Try the travel planning example
- Build your first MCP server
- Explore the documentation
- Join the MCP community
