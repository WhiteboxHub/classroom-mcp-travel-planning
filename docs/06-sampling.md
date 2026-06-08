# Sampling: Server-Requested Model Generation

**Sampling** is when an MCP server requests that the client's language model generate content. This is the reverse of the normal flow where the model decides to call server tools.

## The Core Concept

In standard MCP:
```
Model → "I need to search flights" → Calls tool → Server
```

In sampling:
```
Server → "I need the model to summarize this" → Requests generation → Client/Model
```

## Key Principle: The Server Does NOT Own the Model

This is fundamental to understanding sampling:

```
┌─────────────────────────┐
│  CLIENT/HOST            │
│  - Has the LLM          │ ← Controls model access
│  - Pays for tokens      │ ← Controls costs
│  - Chooses which model  │ ← Controls which LLM
└────────────┬────────────┘
             │
             │ MCP Protocol
             │
┌────────────▼────────────┐
│  SERVER                 │
│  - NO LLM               │ ← Does not have model
│  - Has data/tools       │ ← Provides capabilities
│  - Can REQUEST sampling │ ← Can ask, not command
└─────────────────────────┘
```

**The server has data and logic.**
**The client has the language model.**
**Sampling bridges this gap.**

## Why Sampling Exists

### Problem: Server Has Data, Needs AI Analysis

A server might have data that would benefit from AI processing:
- Structured data that needs natural language summarization
- Multiple options that need comparison and recommendation
- Raw data that needs interpretation for users

But the server shouldn't:
- Host its own language model (expensive, complex)
- Force a specific model choice (user should decide)
- Control the client's API costs (user pays, user decides)

### Solution: Request Generation Through Client

The server asks the client: "Please use YOUR model to process this data."

The client decides:
- Whether to allow the request
- Which model to use (Claude, GPT, Gemini, local model)
- What token limits to apply
- Whether to ask the user for approval

## Travel Planning Example

### Scenario: Itinerary Summarization

The travel server has found multiple options and wants to provide an AI-generated summary:

```python
# Server has search results
flights = [
    {"airline": "United", "price": 650, "stops": 0, "duration": "12h 30m"},
    {"airline": "Lufthansa", "price": 580, "stops": 1, "duration": "16h 45m"},
    {"airline": "Air France", "price": 620, "stops": 1, "duration": "16h 30m"},
    {"airline": "Budget Air", "price": 450, "stops": 2, "duration": "18h 45m"}
]

# Server wants AI summary but doesn't have a model
# So it requests sampling from the client
```

**Without sampling:**
```python
# Server does basic text processing (no AI)
return {
    "flights": flights,
    "note": "4 flights found. Cheapest: $450. Fastest: 12h 30m."
}
```

**With sampling:**
```python
# Server requests client's model to generate summary
sampling_request = {
    "prompt": f"""Analyze these flight options and provide a brief summary 
    highlighting the best value option:
    
    {json.dumps(flights, indent=2)}
    
    Provide 2-3 sentences recommending the best choice for a typical traveler.""",
    "max_tokens": 150,
    "temperature": 0.3
}

# Client receives request
# Client asks user: "Server wants to use your Claude API. Allow?"
# If yes, client calls its model
summary = client_llm.generate(sampling_request["prompt"])

# Returns to server:
# "The Lufthansa flight at $580 offers the best value, with only one 
#  short layover and reasonable duration. While Budget Air is cheaper, 
#  the two stops and 18-hour journey make it less appealing for most travelers."
```

### Why This Matters

**For the user:**
- Gets AI-powered insights
- Keeps control over which model is used
- Pays for tokens they approve
- Can deny sampling requests they don't want

**For the server:**
- Can offer intelligent summaries without hosting a model
- Stays focused on data and logic
- Works with any client (each can use different models)
- Doesn't need API keys or model management

**For the ecosystem:**
- Clean separation of concerns
- Users control costs and model choice
- Servers remain lightweight
- Flexibility in model selection

## How Sampling Works

### 1. Server Makes Request

```python
# Pseudocode - actual API may differ
sampling_request = mcp.request_sampling(
    prompt="Summarize these flight options: {...}",
    max_tokens=150,
    temperature=0.3,
    stop_sequences=["\n\n"]
)
```

### 2. Client Receives Request

The client (application host) receives the sampling request with:
- The prompt text
- Generation parameters (tokens, temperature)
- Context about why sampling is needed

### 3. Client Decides

The client must decide whether to allow sampling:

```python
# Client's sampling policy
if not sampling_policy.allow_server_sampling:
    return error("Sampling disabled in settings")

if sampling_request.max_tokens > user_limit:
    return error("Token limit exceeded")

if "sensitive_keyword" in sampling_request.prompt:
    return error("Prompt contains sensitive content")

# Ask user for approval
if require_user_approval:
    user_choice = ask_user(
        "The travel server wants to use your LLM to summarize results. Allow?"
    )
    if not user_choice:
        return error("User declined sampling")
```

### 4. Client Calls Its Model

If approved, the client uses its language model:

```python
# Client has the model, not the server
response = client_llm.generate(
    prompt=sampling_request.prompt,
    max_tokens=sampling_request.max_tokens,
    temperature=sampling_request.temperature,
    model="claude-3-5-sonnet"  # Client chooses
)

generated_text = response.content
```

### 5. Client Returns Result

The client sends the generated text back to the server:

```python
return {
    "generated_text": generated_text,
    "model_used": "claude-3-5-sonnet",
    "tokens_used": response.usage.total_tokens,
    "cost_usd": response.usage.total_tokens * 0.000003
}
```

### 6. Server Uses Result

The server incorporates the AI-generated content:

```python
return {
    "flights": flights,
    "ai_summary": generated_text,
    "note": "Summary generated by your model via sampling"
}
```

## Control Points

### Client Controls Everything About the Model

✅ **Whether to allow sampling at all**
```python
# Settings
allow_sampling: false  # Completely disabled
```

✅ **Which requests to approve**
```python
# Policy-based approval
if sampling_request.estimated_cost > $0.10:
    require_user_approval = True
```

✅ **Which model to use**
```python
# Client decides
model_choice = "claude-3-5-sonnet"  # Could be GPT-4, Gemini, local model
```

✅ **Token limits**
```python
# Enforce limits
max_tokens = min(sampling_request.max_tokens, user_limit)
```

✅ **Content filtering**
```python
# Check prompt before sending to model
if contains_inappropriate_content(sampling_request.prompt):
    deny_request()
```

✅ **Cost tracking**
```python
# Track total sampling costs
user_sampling_costs["travel_server"] += cost
if user_sampling_costs["travel_server"] > monthly_limit:
    disable_sampling_for_server("travel_server")
```

## Practical Use Cases

### 1. Summarizing Search Results

**Server has:** Complex search results with many options
**Client provides:** Model to generate user-friendly summary

```python
# 20 hotel options → "Top 3 recommendations based on your preferences..."
```

### 2. Generating Natural Language from Data

**Server has:** Structured itinerary data
**Client provides:** Model to create readable description

```python
# JSON data → "Your 7-day Barcelona adventure includes..."
```

### 3. Comparing Options

**Server has:** Multiple flight/hotel combinations
**Client provides:** Model to analyze tradeoffs

```python
# Options list → "Option A is fastest but most expensive. Option B offers..."
```

### 4. Personalizing Recommendations

**Server has:** User preferences + available options
**Client provides:** Model to craft personalized suggestions

```python
# Data + preferences → "Given your love of art and vegetarian diet, I recommend..."
```

## Security and Privacy

### Client Protections

**Prompt Inspection:**
```python
# Client can inspect prompts before sending to model
if prompt_contains_sensitive_data(sampling_request.prompt):
    # Redact or deny
    sanitized_prompt = redact_personal_info(sampling_request.prompt)
```

**Rate Limiting:**
```python
# Prevent excessive sampling requests
if server_sampling_count["travel_server"] > hourly_limit:
    deny_with_backoff()
```

**Cost Caps:**
```python
# Protect user from unexpected costs
if daily_sampling_cost > user_budget:
    notify_user_and_disable()
```

**Audit Logs:**
```python
# Track all sampling requests
log_sampling_request(
    server="travel_server",
    prompt_preview=prompt[:100],
    approved=True,
    cost=0.05
)
```

## Implementation Example

### Server Side (Pseudocode)

```python
@mcp.tool()
def search_flights_with_summary(origin: str, destination: str, date: str) -> dict:
    """Search flights with AI-generated summary."""
    
    # Server performs search
    flights = search_flights(origin, destination, date)
    
    # Server requests sampling (client must approve)
    try:
        summary_request = mcp.request_sampling(
            prompt=f"""Analyze these flight options:
            
            {json.dumps(flights, indent=2)}
            
            Recommend the best value option in 2-3 sentences.""",
            max_tokens=150,
            temperature=0.3,
            reason="Providing user with AI-powered flight recommendation"
        )
        
        # Wait for client's model to generate
        summary = summary_request.result()
        
        return {
            "flights": flights,
            "ai_recommendation": summary,
            "recommendation_source": "your_model_via_sampling"
        }
        
    except SamplingDeniedError:
        # Client declined - return without summary
        return {
            "flights": flights,
            "note": "AI summary declined"
        }
    
    except SamplingNotSupportedError:
        # Client doesn't support sampling
        return {
            "flights": flights,
            "note": "Client does not support sampling"
        }
```

### Client Side (Pseudocode)

```python
async def handle_sampling_request(request: SamplingRequest) -> SamplingResponse:
    """Handle server's request for model generation."""
    
    # 1. Check policy
    if not config.allow_sampling:
        raise SamplingDeniedError("Sampling disabled in settings")
    
    # 2. Estimate cost
    estimated_cost = estimate_cost(request.max_tokens, config.model)
    
    # 3. Ask user if needed
    if estimated_cost > config.auto_approve_threshold:
        user_approved = await ask_user_approval(
            f"Server requests model generation (≈${estimated_cost:.2f}). Allow?"
        )
        if not user_approved:
            raise SamplingDeniedError("User declined")
    
    # 4. Call client's model
    response = await client_llm.generate(
        prompt=request.prompt,
        max_tokens=request.max_tokens,
        temperature=request.temperature,
        model=config.model  # Client chooses
    )
    
    # 5. Track usage
    log_sampling(
        server=request.server_name,
        tokens=response.usage.total_tokens,
        cost=response.usage.total_tokens * config.cost_per_token
    )
    
    # 6. Return to server
    return SamplingResponse(
        generated_text=response.content,
        model_used=config.model,
        tokens_used=response.usage.total_tokens
    )
```

## Comparing to Normal Tool Calling

### Normal Tool Calling (Model-Controlled)

```
User: "Find flights to Barcelona"
    ↓
Client: Passes to LLM
    ↓
LLM: "I should call search_flights"
    ↓
Client: Calls server tool
    ↓
Server: Executes search, returns data
    ↓
Client: Passes data to LLM
    ↓
LLM: Generates response for user
```

**Control:** LLM decides when to call tool

### Sampling (Server-Requested)

```
User: "Find flights to Barcelona"
    ↓
(... normal tool calling happens ...)
    ↓
Server: Has results, requests AI summary
    ↓
Client: "Server wants to use my LLM. Allow?"
    ↓
User: "Yes"
    ↓
Client: Calls its LLM with server's prompt
    ↓
LLM: Generates summary
    ↓
Client: Sends summary back to server
    ↓
Server: Returns results + AI summary to client
    ↓
Client: Displays to user
```

**Control:** Server requests, client approves, client's model generates

## Best Practices

### For Server Developers

✅ **Request sampling sparingly** - Only when AI truly adds value
✅ **Provide clear reasoning** - Explain why sampling is needed
✅ **Set reasonable limits** - Keep max_tokens low
✅ **Gracefully handle denial** - Work without sampling if denied
✅ **Don't assume sampling** - Always have a fallback

### For Client Developers

✅ **Give users control** - Settings to enable/disable
✅ **Show transparency** - Display what's being sent to model
✅ **Track costs** - Show users how much sampling costs
✅ **Implement limits** - Protect users from excessive costs
✅ **Audit requests** - Log all sampling for user review

### For Users

✅ **Understand the tradeoff** - Better results vs. API costs
✅ **Review sampling requests** - Check what servers are requesting
✅ **Set budgets** - Limit maximum sampling costs
✅ **Choose when to allow** - Not all sampling adds equal value

## Future Possibilities

Sampling enables new patterns:

**Multi-step reasoning:**
```python
# Server coordinates complex analysis
step1 = request_sampling("Analyze user preferences")
step2 = request_sampling(f"Given {step1}, recommend options")
step3 = request_sampling(f"Given {step2}, create itinerary")
```

**Collaborative generation:**
```python
# Multiple servers contribute to generation
travel_context = travel_server.get_context()
weather_context = weather_server.get_context()
summary = request_sampling(f"Synthesize: {travel_context} + {weather_context}")
```

**Model-agnostic servers:**
```python
# Server works with any client's model
# Client A uses Claude, Client B uses GPT, both work
```

## Key Takeaways

1. **Sampling is server-requested model generation**
   - Server asks, doesn't command
   - Reverse of normal tool calling

2. **Server does NOT own the model**
   - Client has the LLM
   - Client pays for tokens
   - Client chooses which model

3. **Client decides whether to allow**
   - Policy-based approval
   - User confirmation option
   - Cost and content limits

4. **Travel example: summarizing options**
   - Server has flight data
   - Requests AI summary
   - Client's model generates
   - User gets intelligent recommendation

5. **Clean separation of concerns**
   - Server: data and logic
   - Client: model and costs
   - User: control and approval

## Next Steps

- [Elicitation](./07-elicitation.md) - Server-requested user input
- [Roots](./08-roots.md) - Client-provided file boundaries
- [AI Application Hosts](./09-ai-application-hosts.md) - Building applications that support sampling

## Further Reading

- [MCP Specification - Sampling](https://spec.modelcontextprotocol.io/)
- [Building MCP Servers with Sampling](https://modelcontextprotocol.io/docs/)
- [Server ADVANCED_CONCEPTS.md](../server/ADVANCED_CONCEPTS.md) - Implementation details
