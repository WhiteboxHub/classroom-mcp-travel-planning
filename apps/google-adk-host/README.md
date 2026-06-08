# Google ADK MCP Host

An AI agent built with Google's Agent Development Kit (ADK) that consumes the travel planning MCP server. Demonstrates production-ready Gemini integration with MCP tools.

## Architecture

```
User Input
    ↓
Gemini Model (google-genai)
    ↓
Function Calling Decision
    ↓
MCP Tool Provider
    ↓
Travel MCP Server (stdio)
    ↓
Tool Results → Function Response
    ↓
Gemini Follow-up
    ↓
Agent Response
```

## Key Features

- **Native Gemini Integration** - Uses Google's official `google-genai` SDK
- **Function Calling** - Gemini natively decides when to use tools
- **Multi-turn Conversations** - Maintains chat history
- **MCP Tool Adaptation** - Converts MCP tools to Gemini function declarations
- **System Instructions** - Customizable agent behavior

## Requirements

```bash
pip install google-genai mcp

# Set API key
export GOOGLE_API_KEY='your-api-key-here'
```

Get a free API key from: https://aistudio.google.com/apikey

## Usage

```bash
python agent.py
```

### Example Interaction

```
You: Search for flights from SFO to Tokyo on June 20th

[Calling tool: search_flights]
[Tool result: {"search_metadata": {...}, "flights": [...]}...]

Agent: I found several flight options for you:

1. United Airlines UA 123 - Direct flight
   Departure: 10:00 AM, Arrival: 2:30 PM (+1 day)
   Price: $850 USD

2. ANA NH 456 - Direct flight
   Departure: 2:30 PM, Arrival: 6:00 PM (+1 day)
   Price: $920 USD

Would you like more details about any of these flights?

You: What's the weather like in Tokyo in June?

[Calling tool: read_resource]
Agent: In June, Tokyo typically has warm and humid weather...
```

## How It Works

### 1. MCP to Gemini Function Declaration

The `MCPToolProvider` converts MCP tool schemas to Gemini format:

```python
# MCP Tool Schema
{
  "name": "search_flights",
  "inputSchema": {
    "type": "object",
    "properties": {
      "origin": {"type": "string", "description": "Departure airport"},
      "destination": {"type": "string", "description": "Arrival airport"}
    },
    "required": ["origin", "destination"]
  }
}

# Converted to Gemini FunctionDeclaration
FunctionDeclaration(
    name="search_flights",
    description="Search for available flights...",
    parameters={
        "type": "object",
        "properties": {
            "origin": {"type": "string", "description": "Departure airport"},
            "destination": {"type": "string", "description": "Arrival airport"}
        },
        "required": ["origin", "destination"]
    }
)
```

### 2. Function Calling Flow

When Gemini decides to call a function:

```python
response = client.models.generate_content(
    model="gemini-2.0-flash-exp",
    contents=history,
    config=GenerateContentConfig(
        tools=tool_provider.tools,  # Available functions
    )
)

# Check if response contains function call
for part in response.candidates[0].content.parts:
    if part.function_call:
        # Execute via MCP
        result = await tool_provider.execute_tool(
            part.function_call.name,
            dict(part.function_call.args)
        )

        # Return result to Gemini as function response
        history.append(Content(
            role="function",
            parts=[Part(function_response=FunctionResponse(
                name=part.function_call.name,
                response={"result": result}
            ))]
        ))

        # Generate follow-up response
        follow_up = client.models.generate_content(...)
```

### 3. Conversation History

Gemini maintains context through chat history:

```python
history = [
    Content(role="user", parts=[Part(text="...")]),
    Content(role="model", parts=[Part(text="...")]),
    Content(role="model", parts=[Part(function_call=...)]),
    Content(role="function", parts=[Part(function_response=...)]),
    Content(role="model", parts=[Part(text="...")]),
]
```

### 4. System Instructions

Configure agent behavior:

```python
system_instruction = """You are a travel planning assistant.
Always confirm before booking. Be concise and helpful."""

response = client.models.generate_content(
    model="gemini-2.0-flash-exp",
    contents=history,
    config=GenerateContentConfig(
        system_instruction=system_instruction,
        tools=tools,
    )
)
```

## Code Structure

```python
# 1. Connect to MCP server
session = await ClientSession(read, write)
await session.initialize()

# 2. Load MCP tools and convert to Gemini format
tool_provider = MCPToolProvider(session)
gemini_tools = await tool_provider.initialize()

# 3. Create Gemini client
client = genai.Client()

# 4. Generate with function calling
response = client.models.generate_content(
    model="gemini-2.0-flash-exp",
    contents=history,
    config=GenerateContentConfig(
        system_instruction="...",
        tools=gemini_tools,
    )
)

# 5. Handle function calls
if response has function_call:
    result = await tool_provider.execute_tool(...)
    # Add to history and generate follow-up
```

## When to Use This Pattern

Use Google ADK + MCP when you need:

✅ **Gemini models** - Want Google's latest LLMs  
✅ **Google Cloud** - Deploying on GCP  
✅ **Workspace integration** - Gmail, Calendar, Drive  
✅ **Vertex AI** - Enterprise ML platform  
✅ **Production deployment** - Managed infrastructure  

Don't use when:
- Need Claude/GPT models
- No Google Cloud access
- Prefer open-source frameworks

## Comparison with Other Patterns

| Pattern | LLM | State | Complexity | Best For |
|---------|-----|-------|------------|----------|
| **Simple Client** | None | None | Low | Testing |
| **LangGraph** | Any | Full | Medium | Complex agents |
| **Google ADK** | Gemini | Basic | Medium | GCP production |

## Advanced Features

### Resource Integration

Read MCP resources as context:

```python
async def load_context(session):
    """Load MCP resources into Gemini context."""
    weather = await session.read_resource("weather://forecast/Barcelona/2024-06-15")
    prefs = await session.read_resource("travel://preferences/user123")

    return f"Context:\n\nWeather: {weather}\n\nPreferences: {prefs}"

# Add to system instruction or initial message
```

### Prompt Templates

Use MCP prompts to initialize conversations:

```python
prompt_result = await session.get_prompt("plan_vacation", arguments={
    "destination": "Barcelona",
    "duration": 7,
    "budget": 3000
})

# Convert to Gemini history
history = []
for msg in prompt_result.messages:
    role = "user" if msg.role == "user" else "model"
    history.append(Content(
        role=role,
        parts=[Part(text=msg.content.text)]
    ))
```

### Safety Settings

Configure content filtering:

```python
from google.genai.types import SafetySetting, HarmCategory, HarmBlockThreshold

response = client.models.generate_content(
    model="gemini-2.0-flash-exp",
    contents=history,
    config=GenerateContentConfig(
        tools=tools,
        safety_settings=[
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                threshold=HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE
            )
        ]
    )
)
```

### Model Selection

Choose different Gemini models:

```python
models = {
    "fast": "gemini-2.0-flash-exp",      # Fast responses
    "balanced": "gemini-1.5-flash",       # Balance of speed/quality
    "advanced": "gemini-1.5-pro",         # Best reasoning
}

response = client.models.generate_content(
    model=models["balanced"],
    # ...
)
```

## Deployment Options

### Google Cloud Run

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "agent.py"]
```

Deploy:
```bash
gcloud run deploy travel-agent \
  --source . \
  --set-env-vars GOOGLE_API_KEY=$GOOGLE_API_KEY
```

### Vertex AI

Use Vertex AI Gemini endpoints for enterprise:

```python
from google.cloud import aiplatform

aiplatform.init(project="your-project", location="us-central1")

client = genai.Client(
    vertexai=True,
    project="your-project",
    location="us-central1"
)
```

### Cloud Functions

Deploy as serverless function:

```python
import functions_framework

@functions_framework.http
def travel_agent(request):
    user_message = request.json.get("message")
    # Process with Gemini + MCP
    return {"response": agent_response}
```

## Troubleshooting

**API Key Error:**
```
Error: GOOGLE_API_KEY environment variable not set
```
Get a key from https://aistudio.google.com/apikey

**Import Error:**
```
Error: No module named 'google.genai'
```
Install: `pip install google-genai`

**Function Call Loop:**
If Gemini repeatedly calls the same tool, improve the system instruction:

```python
system_instruction = """After calling a tool, wait for the user's response
before calling it again. Summarize tool results clearly."""
```

**MCP Server Connection:**
```
Error: [Errno 2] No such file or directory
```
Ensure server is installed: `cd server && pip install -e .`

## Performance Considerations

- **Gemini 2.0 Flash** - Fast, cost-effective for most use cases
- **Streaming** - Add `stream=True` for real-time responses
- **Caching** - Cache system instructions for repeated calls
- **Concurrent Calls** - Gemini can't parallelize tool calls (unlike Claude)

## Security Best Practices

1. **API Key Management** - Use Secret Manager, not environment variables
2. **Input Validation** - Validate user inputs before MCP calls
3. **Rate Limiting** - Implement per-user quotas
4. **Audit Logging** - Log all tool calls and results
5. **Content Filtering** - Enable safety settings

## Next Steps

1. Deploy to Cloud Run or Vertex AI
2. Add authentication (OAuth, Firebase Auth)
3. Integrate with Google Workspace APIs
4. Add observability (Cloud Trace, Logging)
5. Implement caching layer (Memorystore)

## Further Reading

- [Google ADK Documentation](https://ai.google.dev/adk)
- [Gemini Function Calling Guide](https://ai.google.dev/docs/function_calling)
- [Vertex AI Gemini](https://cloud.google.com/vertex-ai/docs/generative-ai/model-reference/gemini)
- [Google Cloud Run](https://cloud.google.com/run/docs)
