# Elicitation: Server-Requested User Input

**Elicitation** is when an MCP server requests structured input from the user through the client's interface. The client mediates all interaction between the server and user.

## The Core Concept

The server needs information from the user, but:
- The server has no direct access to the user
- The client controls the user interface
- The client protects user privacy
- The client validates all input

Elicitation lets the server request what it needs while the client maintains control.

```
Server → "I need hotel_style and dietary_restrictions" → Client
    ↓
Client → Displays form/prompts in its UI → User
    ↓
User → Selects "boutique" and ["vegetarian"] → Client
    ↓
Client → Validates and returns data → Server
```

## Key Principle: The Client Mediates Interaction

```
┌─────────────────────────┐
│  USER                   │
│  - Provides input       │
│  - Sees client's UI     │
│  - Trusts client        │
└────────────┬────────────┘
             │
             │ Client's UI/UX
             │
┌────────────▼────────────┐
│  CLIENT                 │
│  - Controls UI          │ ← Presents requests
│  - Validates input      │ ← Checks data
│  - Protects privacy     │ ← Mediates flow
└────────────┬────────────┘
             │
             │ MCP Protocol
             │
┌────────────▼────────────┐
│  SERVER                 │
│  - Needs information    │ ← Requests data
│  - NO direct UI access  │ ← Can't prompt user directly
│  - Receives validated   │ ← Gets structured data
│    input                │
└─────────────────────────┘
```

**The server can request input.**
**The client controls how it's collected.**
**The user provides it through the client.**

## Why Elicitation Exists

### Problem: Server Needs Information

A server might need user input to proceed:
- Missing parameters for a search
- Preferences that affect results
- Confirmation before taking action
- Clarification of ambiguous requests

But the server shouldn't:
- Have direct access to the user (security risk)
- Control the user interface (client's responsibility)
- Store user data directly (privacy concern)

### Solution: Request Through Client

The server asks the client: "Please get this information from the user."

The client decides:
- How to present the request (form, chat, voice, etc.)
- When to ask (immediately or queue for later)
- What validation to apply
- Whether to allow the request at all

## Travel Planning Example

### Scenario: Missing Hotel Preferences

The user asks to search for hotels, but the server needs preferences to provide good results:

```python
# User request
"Find hotels in Barcelona for June 15-22"

# Server has basic info but needs preferences
origin = "Barcelona"
checkin = "2024-06-15"
checkout = "2024-06-22"

# Missing crucial preferences:
# - hotel_style: luxury? budget? boutique? business?
# - dietary_restrictions: for breakfast options
# - preferred_departure_time: for checkout planning
```

**Without elicitation:**
```python
# Server must guess or use defaults
hotels = search_hotels(
    city="Barcelona",
    checkin=checkin,
    checkout=checkout,
    hotel_style="any",  # Generic results
    max_results=50      # Overwhelming
)
```

**With elicitation:**
```python
# Server requests specific preferences
preferences = request_elicitation(
    message="I need a few preferences to find the best hotels:",
    fields=[
        {
            "name": "hotel_style",
            "type": "select",
            "label": "What hotel style do you prefer?",
            "description": "This helps narrow down to hotels you'll love",
            "options": [
                {"value": "luxury", "label": "Luxury (5-star, full service)"},
                {"value": "boutique", "label": "Boutique (unique, design-focused)"},
                {"value": "budget", "label": "Budget (economical, clean)"},
                {"value": "business", "label": "Business (work-friendly)"}
            ],
            "required": True
        },
        {
            "name": "dietary_restrictions",
            "type": "multi_select",
            "label": "Any dietary restrictions for breakfast?",
            "options": [
                {"value": "vegetarian", "label": "Vegetarian"},
                {"value": "vegan", "label": "Vegan"},
                {"value": "gluten_free", "label": "Gluten-Free"},
                {"value": "none", "label": "No restrictions"}
            ],
            "required": False
        },
        {
            "name": "preferred_departure_time",
            "type": "select",
            "label": "Preferred checkout time?",
            "description": "Late checkout may cost extra",
            "options": [
                {"value": "early_10am", "label": "Early (10:00 AM)"},
                {"value": "standard_11am", "label": "Standard (11:00 AM)"},
                {"value": "late_12pm", "label": "Late (12:00 PM)"}
            ],
            "required": True
        }
    ],
    timeout_seconds=300
)

# Client displays this appropriately
# User provides: {"hotel_style": "boutique", ...}
# Server gets validated, structured data

hotels = search_hotels(
    city="Barcelona",
    hotel_style=preferences["hotel_style"],  # Targeted results
    dietary_options=preferences["dietary_restrictions"],
    checkout_preference=preferences["preferred_departure_time"]
)
```

### Why This Matters

**For the user:**
- Gets better, personalized results
- Uses familiar UI (client's interface)
- Data stays with trusted client
- Can refuse to provide information

**For the server:**
- Gets structured, validated data
- Can request exactly what it needs
- Doesn't need to build UI
- Works with any client's interface

**For the client:**
- Controls user experience
- Validates all input before sending
- Protects user privacy
- Can deny inappropriate requests

## How Elicitation Works

### 1. Server Makes Request

```python
# Pseudocode - actual API may differ
elicitation_request = mcp.request_elicitation(
    message="I need preferences to search effectively:",
    fields=[
        {
            "name": "hotel_style",
            "type": "select",
            "label": "Preferred hotel style?",
            "options": ["luxury", "boutique", "budget", "business"],
            "required": True,
            "default": "boutique"
        },
        {
            "name": "dietary_restrictions",
            "type": "multi_select",
            "label": "Dietary restrictions?",
            "options": ["vegetarian", "vegan", "gluten_free", "none"],
            "required": False
        }
    ],
    timeout_seconds=300,
    reason="To provide personalized hotel recommendations"
)
```

### 2. Client Receives Request

The client gets the elicitation request with:
- Message explaining why input is needed
- Field definitions (name, type, label, options)
- Validation rules (required, constraints)
- Timeout for response

### 3. Client Decides

The client must decide whether to allow elicitation:

```python
# Client's elicitation policy
if not elicitation_policy.allow_server_requests:
    return error("Elicitation disabled in settings")

if len(request.fields) > max_fields_per_request:
    return error("Too many fields requested")

# Check field types are supported
for field in request.fields:
    if field.type not in supported_field_types:
        return error(f"Unsupported field type: {field.type}")

# Check if appropriate time to ask user
if user_is_busy():
    queue_for_later(request)
    return pending()
```

### 4. Client Presents to User

The client displays the request in its native UI:

**Web client:**
```html
<form>
  <h3>The travel server needs preferences:</h3>
  
  <label>What hotel style do you prefer?</label>
  <select name="hotel_style" required>
    <option value="luxury">Luxury (5-star, full service)</option>
    <option value="boutique" selected>Boutique (unique, design-focused)</option>
    <option value="budget">Budget (economical, clean)</option>
    <option value="business">Business (work-friendly)</option>
  </select>
  
  <label>Dietary restrictions for breakfast?</label>
  <input type="checkbox" name="dietary" value="vegetarian"> Vegetarian
  <input type="checkbox" name="dietary" value="vegan"> Vegan
  <input type="checkbox" name="dietary" value="gluten_free"> Gluten-Free
  
  <button type="submit">Submit</button>
</form>
```

**CLI client:**
```
The travel server needs preferences:

What hotel style do you prefer?
  1. Luxury (5-star, full service)
  2. Boutique (unique, design-focused)
  3. Budget (economical, clean)
  4. Business (work-friendly)
Choose [1-4]: 2

Dietary restrictions for breakfast? (comma-separated numbers, or 0 for none)
  1. Vegetarian
  2. Vegan
  3. Gluten-Free
Choose: 1

Preferred checkout time?
  1. Early (10:00 AM)
  2. Standard (11:00 AM)
  3. Late (12:00 PM)
Choose [1-3]: 3
```

**Voice client:**
```
"The travel server needs some preferences. What hotel style do you prefer? 
You can say luxury, boutique, budget, or business."

User: "Boutique"

"Got it, boutique. Any dietary restrictions for breakfast? 
You can say vegetarian, vegan, gluten-free, or none."

User: "Vegetarian"

"Understood. What's your preferred checkout time? 
Early at 10 AM, standard at 11 AM, or late at noon?"

User: "Late checkout"
```

### 5. Client Validates Input

Before sending to server, the client validates:

```python
# Validate required fields
for field in request.fields:
    if field.required and field.name not in user_input:
        show_error(f"{field.label} is required")
        return

# Validate types
if request.fields["hotel_style"].type == "select":
    if user_input["hotel_style"] not in allowed_options:
        show_error("Invalid hotel style")
        return

# Validate multi-select
if request.fields["dietary"].type == "multi_select":
    for value in user_input["dietary"]:
        if value not in allowed_options:
            show_error(f"Invalid dietary option: {value}")
            return

# Sanitize input
sanitized_input = {
    "hotel_style": sanitize_string(user_input["hotel_style"]),
    "dietary_restrictions": [
        sanitize_string(v) for v in user_input.get("dietary", [])
    ],
    "preferred_departure_time": sanitize_string(
        user_input["preferred_departure_time"]
    )
}
```

### 6. Client Returns Data

The client sends validated, structured data to server:

```python
return ElicitationResponse(
    success=True,
    values={
        "hotel_style": "boutique",
        "dietary_restrictions": ["vegetarian"],
        "preferred_departure_time": "late_12pm"
    },
    timestamp=datetime.now().isoformat()
)
```

### 7. Server Uses Data

The server receives clean, structured data:

```python
# Server can trust this data is validated
preferences = elicitation_request.result()

hotels = search_hotels(
    city="Barcelona",
    hotel_style=preferences["hotel_style"],
    breakfast_options=preferences["dietary_restrictions"],
    checkout_time=preferences["preferred_departure_time"]
)

return {
    "hotels": hotels,
    "personalization": {
        "based_on": "your preferences",
        "hotel_style": preferences["hotel_style"],
        "dietary_accommodated": True
    }
}
```

## Field Types

Elicitation supports various field types:

### Text Input

```python
{
    "name": "guest_name",
    "type": "text",
    "label": "Primary guest name",
    "required": True,
    "placeholder": "John Doe",
    "max_length": 100
}
```

### Number Input

```python
{
    "name": "max_budget",
    "type": "number",
    "label": "Maximum budget per night (USD)",
    "required": True,
    "min": 50,
    "max": 1000,
    "default": 200
}
```

### Single Select

```python
{
    "name": "hotel_style",
    "type": "select",
    "label": "Preferred hotel style",
    "options": [
        {"value": "luxury", "label": "Luxury"},
        {"value": "boutique", "label": "Boutique"},
        {"value": "budget", "label": "Budget"}
    ],
    "required": True,
    "default": "boutique"
}
```

### Multi Select

```python
{
    "name": "amenities",
    "type": "multi_select",
    "label": "Must-have amenities",
    "options": [
        {"value": "wifi", "label": "WiFi"},
        {"value": "pool", "label": "Swimming Pool"},
        {"value": "gym", "label": "Fitness Center"},
        {"value": "spa", "label": "Spa"}
    ],
    "required": False,
    "min_selections": 0,
    "max_selections": 3
}
```

### Boolean

```python
{
    "name": "allow_smoking",
    "type": "boolean",
    "label": "Allow smoking rooms?",
    "required": True,
    "default": False
}
```

### Date

```python
{
    "name": "preferred_checkin_date",
    "type": "date",
    "label": "Preferred check-in date",
    "required": True,
    "min_date": "2024-06-01",
    "max_date": "2024-12-31"
}
```

## Control Points

### Client Controls Everything About the Interaction

✅ **Whether to allow elicitation**
```python
# Settings
allow_elicitation: false  # Completely disabled
```

✅ **How to present requests**
```python
# Web client: HTML forms
# CLI client: Terminal prompts
# Voice client: Spoken questions
# Each client uses its native UI
```

✅ **When to ask user**
```python
# Immediate
present_now(elicitation_request)

# Queued
queue_for_appropriate_time(elicitation_request)

# Batched
batch_multiple_requests([request1, request2])
```

✅ **What validation to apply**
```python
# Client enforces rules
validate_required_fields()
validate_data_types()
validate_ranges()
sanitize_input()
```

✅ **User privacy**
```python
# Client controls what data is shared
if field.name == "credit_card":
    deny_request()  # Never share payment info

if field.name contains "password":
    deny_request()  # Never share credentials
```

## Practical Use Cases

### 1. Missing Required Parameters

```python
# User: "Book a hotel in Barcelona"
# Server needs: checkin, checkout, guests

elicit({
    "checkin": {"type": "date", "label": "Check-in date"},
    "checkout": {"type": "date", "label": "Check-out date"},
    "guests": {"type": "number", "label": "Number of guests"}
})
```

### 2. Refining Search Criteria

```python
# Too many results - need preferences

elicit({
    "price_range": {
        "type": "select",
        "options": ["budget", "mid-range", "luxury"]
    },
    "neighborhood": {
        "type": "select",
        "options": ["gothic_quarter", "eixample", "barceloneta"]
    }
})
```

### 3. Confirming Actions

```python
# Before booking, confirm details

elicit({
    "confirm_booking": {
        "type": "boolean",
        "label": f"Confirm booking {hotel_name} for ${total_cost}?"
    },
    "special_requests": {
        "type": "text",
        "label": "Any special requests?",
        "required": False
    }
})
```

### 4. Collecting Traveler Information

```python
# Need passenger details for booking

elicit({
    "traveler_name": {
        "type": "text",
        "label": "Full name (as on passport)"
    },
    "date_of_birth": {
        "type": "date",
        "label": "Date of birth"
    },
    "passport_number": {
        "type": "text",
        "label": "Passport number",
        "pattern": "^[A-Z0-9]{6,9}$"
    }
})
```

## Security and Privacy

### Client Protections

**Request Filtering:**
```python
# Deny sensitive data requests
sensitive_fields = ["password", "credit_card", "ssn", "api_key"]

for field in elicitation_request.fields:
    if any(s in field.name.lower() for s in sensitive_fields):
        deny_request("Sensitive data requested")
```

**Rate Limiting:**
```python
# Prevent excessive requests
if server_elicitation_count["travel_server"] > hourly_limit:
    deny_with_backoff()
```

**User Consent:**
```python
# Explain data usage
show_modal(f"""
The {server_name} server is requesting:
  - {field1.label}
  - {field2.label}

This data will be:
  - Sent to the server for processing
  - Not stored by the client
  - Used only for this request

Allow? [Yes] [No]
""")
```

**Data Sanitization:**
```python
# Clean all input before sending
sanitized = {
    key: sanitize_html(value) if isinstance(value, str) else value
    for key, value in user_input.items()
}
```

## Implementation Example

### Server Side (Pseudocode)

```python
@mcp.tool()
def search_hotels_personalized(
    city: str,
    checkin: str,
    checkout: str,
    guests: int = 2
) -> dict:
    """Search hotels with elicited preferences."""
    
    # Server needs preferences for good results
    try:
        preferences = mcp.request_elicitation(
            message="I need a few preferences to find the best hotels:",
            fields=[
                {
                    "name": "hotel_style",
                    "type": "select",
                    "label": "What hotel style do you prefer?",
                    "options": [
                        {"value": "luxury", "label": "Luxury (5-star)"},
                        {"value": "boutique", "label": "Boutique (unique)"},
                        {"value": "budget", "label": "Budget (economical)"},
                        {"value": "business", "label": "Business (work-friendly)"}
                    ],
                    "required": True
                },
                {
                    "name": "dietary_restrictions",
                    "type": "multi_select",
                    "label": "Dietary restrictions for breakfast?",
                    "options": [
                        {"value": "vegetarian", "label": "Vegetarian"},
                        {"value": "vegan", "label": "Vegan"},
                        {"value": "gluten_free", "label": "Gluten-Free"},
                        {"value": "none", "label": "No restrictions"}
                    ],
                    "required": False
                },
                {
                    "name": "preferred_departure_time",
                    "type": "select",
                    "label": "Preferred checkout time?",
                    "options": [
                        {"value": "early_10am", "label": "Early (10:00 AM)"},
                        {"value": "standard_11am", "label": "Standard (11:00 AM)"},
                        {"value": "late_12pm", "label": "Late (12:00 PM)"}
                    ],
                    "required": True
                }
            ],
            timeout_seconds=300,
            reason="To provide personalized hotel recommendations"
        )
        
        # Wait for user input through client
        user_prefs = preferences.result()
        
        # Search with preferences
        hotels = search_hotels(
            city,
            checkin,
            checkout,
            guests,
            hotel_style=user_prefs["hotel_style"],
            dietary_options=user_prefs.get("dietary_restrictions", []),
            checkout_pref=user_prefs["preferred_departure_time"]
        )
        
        return {
            "hotels": hotels,
            "personalized": True,
            "preferences_used": user_prefs
        }
        
    except ElicitationDeniedError:
        # Client or user declined
        return search_hotels_generic(city, checkin, checkout, guests)
    
    except ElicitationTimeoutError:
        # User didn't respond in time
        return {
            "error": "Preference collection timed out",
            "fallback": search_hotels_generic(city, checkin, checkout, guests)
        }
```

### Client Side (Pseudocode)

```python
async def handle_elicitation_request(
    request: ElicitationRequest
) -> ElicitationResponse:
    """Handle server's request for user input."""
    
    # 1. Check policy
    if not config.allow_elicitation:
        raise ElicitationDeniedError("Elicitation disabled")
    
    # 2. Validate request
    if len(request.fields) > config.max_fields:
        raise ElicitationDeniedError("Too many fields")
    
    # 3. Check for sensitive data
    for field in request.fields:
        if is_sensitive_field(field.name):
            raise ElicitationDeniedError(f"Sensitive field: {field.name}")
    
    # 4. Present to user (client's UI)
    if config.interface == "web":
        user_input = await show_web_form(request)
    elif config.interface == "cli":
        user_input = await show_cli_prompts(request)
    elif config.interface == "voice":
        user_input = await voice_dialogue(request)
    
    # 5. Validate input
    validated = {}
    for field in request.fields:
        value = user_input.get(field.name)
        
        # Check required
        if field.required and not value:
            raise ValidationError(f"{field.label} is required")
        
        # Check type
        if field.type == "select" and value not in field.options:
            raise ValidationError(f"Invalid option for {field.label}")
        
        # Sanitize
        validated[field.name] = sanitize(value, field.type)
    
    # 6. Log for audit
    log_elicitation(
        server=request.server_name,
        fields=list(validated.keys()),
        user_approved=True
    )
    
    # 7. Return to server
    return ElicitationResponse(
        success=True,
        values=validated,
        timestamp=datetime.now().isoformat()
    )
```

## Best Practices

### For Server Developers

✅ **Request only what you need** - Don't ask for unnecessary data
✅ **Provide clear labels** - Explain what each field is for
✅ **Include descriptions** - Help users understand why you need it
✅ **Handle denial gracefully** - Work without elicited data if denied
✅ **Set reasonable timeouts** - Give users time to respond
✅ **Explain the reason** - Tell users why you need this information

### For Client Developers

✅ **Respect user preferences** - Allow disabling elicitation
✅ **Use native UI** - Present requests in familiar interface
✅ **Validate thoroughly** - Check all input before sending
✅ **Protect privacy** - Never share sensitive data
✅ **Provide transparency** - Show users what will be shared
✅ **Queue appropriately** - Don't interrupt at bad times

### For Users

✅ **Review requests** - Check what servers are asking for
✅ **Deny if uncomfortable** - You control your data
✅ **Understand the benefit** - Better input = better results
✅ **Check privacy settings** - Configure what you're willing to share

## Key Takeaways

1. **Elicitation is server-requested user input**
   - Server asks for specific data
   - Client mediates the interaction

2. **Client controls the interaction**
   - Decides how to present requests
   - Validates all input
   - Protects user privacy

3. **User provides through client**
   - Uses familiar UI
   - Trusts client, not server
   - Can refuse to provide data

4. **Travel example: hotel preferences**
   - Server needs style, dietary, checkout preferences
   - Client presents form
   - User selects "boutique", "vegetarian", "late checkout"
   - Server gets structured, validated data

5. **Privacy by design**
   - Server never accesses user directly
   - Client validates and sanitizes
   - User maintains control

## Next Steps

- [Roots](./08-roots.md) - Client-provided file boundaries
- [AI Application Hosts](./09-ai-application-hosts.md) - Building clients that support elicitation
- [Server ADVANCED_CONCEPTS.md](../server/ADVANCED_CONCEPTS.md) - Implementation details

## Further Reading

- [MCP Specification - Elicitation](https://spec.modelcontextprotocol.io/)
- [Building MCP Clients](https://modelcontextprotocol.io/docs/building-clients)
- [User Input Best Practices](https://www.nngroup.com/articles/form-design-placeholders/)
