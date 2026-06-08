#!/usr/bin/env python3
"""
Google ADK MCP Host - Travel Planning Agent

Demonstrates a Google ADK agent that consumes the travel MCP server.
This is an AI APPLICATION HOST that orchestrates the model loop with Gemini.

Key Concepts:
- The MCP SERVER provides tools, resources, and prompts
- The GOOGLE ADK HOST provides the LLM (Gemini) and agent orchestration
- They work together: host has the model, server has the capabilities

Architecture:
  User Input → Google ADK Agent (Gemini + Function Calling) → MCP Tools → Server
                        ↓
              Agent uses resources for context
              Agent can invoke prompts
              [Agent could handle sampling/elicitation requests]
              [Agent could provide roots for file access]

Usage:
    export GOOGLE_API_KEY='your-key-here'
    python agent.py

Dependencies:
    pip install google-genai mcp

Note: This uses McpToolset-style pseudocode patterns where actual
      google-adk-mcp integration may differ.
"""

import asyncio
import sys
import os
import json
from pathlib import Path

try:
    from google import genai
    from google.genai import types
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError as e:
    print(f"Error: Missing required package - {e}")
    print("\nInstall dependencies with:")
    print("  pip install google-genai mcp")
    sys.exit(1)


# =============================================================================
# MCP to Google ADK Adapter (McpToolset-style)
# =============================================================================
# This adapter converts MCP tools to Gemini function declarations


class McpToolset:
    """
    Adapter that converts MCP tools to Google ADK function declarations.

    This follows the McpToolset pattern - a bridge between:
    - MCP SERVER (provides tools, resources, prompts)
    - GOOGLE ADK HOST (provides Gemini LLM and agent orchestration)
    """

    def __init__(self, session: ClientSession):
        self.session = session
        self.tools = []
        self.tool_map = {}
        self.resources = {}
        self.prompts = {}

    async def initialize(self):
        """Load capabilities from MCP server and adapt them."""

        # ============================================================
        # TOOLS: Load and adapt for Gemini Function Calling
        # ============================================================
        # Tools are MODEL-CONTROLLED: Gemini decides when to call

        print("Loading MCP tools...")
        tools_result = await self.session.list_tools()

        for mcp_tool in tools_result.tools:
            # Convert MCP tool schema to Google ADK function declaration
            input_schema = mcp_tool.inputSchema or {}
            properties = input_schema.get("properties", {})
            required = input_schema.get("required", [])

            # Build parameter schema for Gemini
            parameters = {
                "type": "object",
                "properties": {},
                "required": required
            }

            for prop_name, prop_info in properties.items():
                parameters["properties"][prop_name] = {
                    "type": prop_info.get("type", "string"),
                    "description": prop_info.get("description", "")
                }

            # Create Gemini function declaration
            function_declaration = types.FunctionDeclaration(
                name=mcp_tool.name,
                description=mcp_tool.description or f"Tool: {mcp_tool.name}",
                parameters=parameters
            )

            self.tools.append(function_declaration)
            self.tool_map[mcp_tool.name] = mcp_tool

        print(f"✓ Loaded {len(self.tools)} MCP tools")

        # ============================================================
        # RESOURCES: Load for providing context to agent
        # ============================================================
        # Resources are APPLICATION-CONTROLLED: we (the host) decide
        # when to expose them to the model

        print("\nLoading MCP resources...")
        resources_result = await self.session.list_resources()

        for resource in resources_result.resources:
            self.resources[resource.uri] = {
                "uri": resource.uri,
                "name": resource.name,
                "description": resource.description,
                "mimeType": resource.mimeType
            }

        print(f"✓ Loaded {len(self.resources)} MCP resources")

        # ============================================================
        # PROMPTS: Load for workflow invocation
        # ============================================================
        # Prompts are USER-CONTROLLED: users explicitly invoke them

        print("\nLoading MCP prompts...")
        prompts_result = await self.session.list_prompts()

        for prompt in prompts_result.prompts:
            self.prompts[prompt.name] = {
                "name": prompt.name,
                "description": prompt.description,
                "arguments": prompt.arguments
            }

        print(f"✓ Loaded {len(self.prompts)} MCP prompts")

        return self.tools

    async def execute_tool(self, tool_name: str, arguments: dict) -> str:
        """
        Execute an MCP tool and return the result.

        TOOLS are MODEL-CONTROLLED:
        Gemini decides when to call, we execute via MCP.
        """
        if tool_name not in self.tool_map:
            return f"Error: Unknown tool '{tool_name}'"

        try:
            result = await self.session.call_tool(tool_name, arguments=arguments)

            # Extract text content from result
            content_texts = []
            for content in result.content:
                if hasattr(content, 'text'):
                    content_texts.append(content.text)

            return "\n".join(content_texts) if content_texts else "No response"

        except Exception as e:
            return f"Error executing tool: {str(e)}"

    async def read_resource(self, uri: str) -> str:
        """
        Read a resource from the MCP server.

        RESOURCES are APPLICATION-CONTROLLED:
        The host (us) decides when to read and expose context to the model.
        """
        result = await self.session.read_resource(uri)
        contents = []
        for content in result.contents:
            if hasattr(content, 'text'):
                contents.append(content.text)
        return "\n".join(contents)

    async def get_prompt(self, name: str, arguments: dict) -> list:
        """
        Get a prompt from the MCP server.

        PROMPTS are USER-CONTROLLED:
        The user explicitly invokes workflows through prompts.
        """
        result = await self.session.get_prompt(name, arguments=arguments)
        messages = []
        for msg in result.messages:
            messages.append({
                "role": msg.role,
                "content": msg.content.text
            })
        return messages


# =============================================================================
# Create Google ADK Agent with MCP Tools
# =============================================================================


async def create_gemini_agent():
    """
    Create a Gemini agent connected to the MCP server.

    This function demonstrates:
    1. Connecting to local MCP server (stdio)
    2. Loading MCP tools as Gemini function declarations
    3. Creating Gemini client
    4. Providing resources as context
    5. Using prompts for workflow initialization
    """

    # ============================================================
    # 1. Connect to MCP Server (stdio to local Python server)
    # ============================================================
    server_path = Path(__file__).parent.parent.parent / "server" / "src" / "travel_mcp_server.py"
    server_params = StdioServerParameters(
        command="python",
        args=[str(server_path)],
        env=None
    )

    print("=" * 80)
    print("Google ADK Travel Agent - MCP Host")
    print("=" * 80)
    print(f"\nConnecting to MCP server: {server_path}")

    # Create stdio connection
    read, write = await stdio_client(server_params).__aenter__()
    session = await ClientSession(read, write).__aenter__()
    await session.initialize()

    print("✓ Connected to travel MCP server")

    # ============================================================
    # 2. Load MCP Tools and adapt for Gemini
    # ============================================================
    toolset = McpToolset(session)
    gemini_tools = await toolset.initialize()

    # ============================================================
    # 3. Create Gemini Client
    # ============================================================
    print("\nInitializing Gemini...")
    client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
    print("✓ Gemini client ready")

    # ============================================================
    # 4. Load Resources as Context (APPLICATION-CONTROLLED)
    # ============================================================
    # We (the host) decide to provide these resources as context
    # The model doesn't request them - we expose them proactively

    print("\nLoading context from MCP resources...")
    try:
        # Read user preferences
        preferences = await toolset.read_resource("travel://preferences/europe")

        # Read past trip data
        past_trips = await toolset.read_resource("travel://past-trips/Spain-2023")

        # Build system instruction from resources
        system_instruction = f"""You are a travel planning assistant with access to tools and user context.

USER TRAVEL PREFERENCES:
{preferences}

PAST TRIP EXPERIENCE:
{past_trips}

Use this context to personalize recommendations. For example:
- User prefers boutique hotels
- User enjoyed tapas tours in Barcelona previously
- User is vegetarian

IMPORTANT GUIDELINES:
1. Use available tools to search for options (flights, hotels, weather)
2. Present multiple options with clear comparisons
3. Show prices and explain tradeoffs
4. Get explicit approval before booking
5. Never book without user confirmation
6. Be enthusiastic but practical"""

        print("✓ Resources loaded as context")
    except Exception as e:
        print(f"⚠ Could not load resources: {e}")
        system_instruction = "You are a helpful travel planning assistant."

    print("\n" + "=" * 80)

    return client, toolset, system_instruction


# =============================================================================
# Run Travel Planning Task
# =============================================================================


async def plan_barcelona_trip(client, toolset, system_instruction):
    """
    Use Gemini agent to plan a Barcelona trip.

    This demonstrates:
    - Using a prompt to initialize the workflow (USER-CONTROLLED)
    - Gemini autonomously calling tools (MODEL-CONTROLLED)
    - Function calling loop
    """

    print("\n" + "=" * 80)
    print("TASK: Plan Barcelona Trip")
    print("=" * 80)

    # ============================================================
    # Option 1: Use MCP Prompt for Workflow Initialization
    # ============================================================
    # PROMPTS are USER-CONTROLLED: we explicitly invoke the workflow

    print("\nInitializing with MCP prompt 'plan_vacation'...")
    try:
        prompt_messages = await toolset.get_prompt("plan_vacation", arguments={
            "destination": "Barcelona",
            "duration": 7,
            "budget": 3000,
            "interests": ["art", "food", "architecture"]
        })

        print("✓ Prompt loaded")
        print(f"  System message: {len(prompt_messages[0]['content'])} chars")
        print(f"  User message: {prompt_messages[1]['content'][:80]}...")
        print()

        # Convert to Gemini history
        history = []
        for msg in prompt_messages[1:]:  # Skip system (it's in instruction)
            role = "user" if msg["role"] == "user" else "model"
            history.append(types.Content(
                role=role,
                parts=[types.Part(text=msg["content"])]
            ))

    except Exception as e:
        print(f"⚠ Could not load prompt: {e}")
        print("  Using direct message instead")

        # Fallback: direct user message
        history = [
            types.Content(
                role="user",
                parts=[types.Part(text="""Plan a Barcelona trip from 2024-06-15 to 2024-06-22 for two travelers under $3000.

Please:
1. Check the weather forecast
2. Search for flights from SFO to BCN
3. Search for hotels (we prefer boutique style)
4. Build a day-by-day itinerary focusing on art, food, and architecture

Show me options before booking anything.""")]
            )
        ]

    # ============================================================
    # Gemini Agent Execution (MODEL-CONTROLLED)
    # ============================================================
    # Gemini decides which tools to call and when (function calling)

    print("=" * 80)
    print("Gemini is working (tools are MODEL-CONTROLLED via function calling)...")
    print("=" * 80)
    print()

    tool_call_count = 0
    max_iterations = 10  # Prevent infinite loops

    for iteration in range(max_iterations):
        try:
            # Generate response with function calling
            response = client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=history,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=toolset.tools,
                    temperature=0.3,
                )
            )

            # Process response
            candidate = response.candidates[0]
            assistant_parts = []
            has_function_calls = False

            for part in candidate.content.parts:
                if part.text:
                    # Text response from Gemini
                    print("─" * 80)
                    print("GEMINI RESPONSE:")
                    print("─" * 80)
                    print(part.text)
                    print()
                    assistant_parts.append(part)

                elif part.function_call:
                    # Function call - Gemini wants to use a tool
                    has_function_calls = True
                    func_call = part.function_call
                    tool_call_count += 1

                    print(f"[Tool Call #{tool_call_count}] {func_call.name}")
                    print(f"  Arguments: {dict(func_call.args)}")

                    # Execute tool via MCP
                    tool_result = await toolset.execute_tool(
                        func_call.name,
                        dict(func_call.args)
                    )

                    # Parse and pretty-print if JSON
                    try:
                        result_json = json.loads(tool_result)
                        print(f"  Result: {json.dumps(result_json, indent=2)[:200]}...")
                    except:
                        print(f"  Result: {tool_result[:200]}...")
                    print()

                    # Add function call to history
                    assistant_parts.append(part)

                    # Add function response to history
                    history.append(types.Content(
                        role="model",
                        parts=assistant_parts
                    ))
                    history.append(types.Content(
                        role="function",
                        parts=[types.Part(
                            function_response=types.FunctionResponse(
                                name=func_call.name,
                                response={"result": tool_result}
                            )
                        )]
                    ))

                    # Break to generate follow-up response
                    break

            # If no function calls, we're done
            if not has_function_calls:
                # Add final response to history
                history.append(types.Content(
                    role="model",
                    parts=assistant_parts
                ))
                break

        except Exception as e:
            print(f"\nError during generation: {e}")
            import traceback
            traceback.print_exc()
            break

    print("\n" + "=" * 80)
    print("Task Complete")
    print("=" * 80)


# =============================================================================
# Educational Comments on Advanced Concepts
# =============================================================================


def explain_advanced_concepts():
    """
    Educational explanation of where advanced MCP concepts fit
    in a Google ADK host.
    """
    print("\n" + "=" * 80)
    print("ADVANCED MCP CONCEPTS IN GOOGLE ADK")
    print("=" * 80)
    print()

    print("1. SAMPLING (Server-Requested, Client-Approved LLM Generation)")
    print("   " + "─" * 76)
    print("""
   If the MCP server requests sampling, the Google ADK host would:

   async def handle_sampling_request(request):
       # Server asks: "Please use your LLM to summarize this data"

       # Host decides whether to allow
       if not sampling_policy.allow(request):
           return {"error": "Sampling not allowed"}

       # Host calls Gemini with server's prompt
       response = client.models.generate_content(
           model="gemini-2.0-flash-exp",
           contents=[types.Content(
               role="user",
               parts=[types.Part(text=request.prompt)]
           )],
           config=types.GenerateContentConfig(
               max_output_tokens=request.max_tokens,
               temperature=request.temperature
           )
       )

       # Return generated text to server
       return {"generated_text": response.text}

   Control: Google ADK host controls costs, model choice, approval
""")

    print("\n2. ELICITATION (Server-Requested, User-Mediated Input)")
    print("   " + "─" * 76)
    print("""
   If the MCP server requests user input, the Google ADK host would:

   async def handle_elicitation_request(request):
       # Server asks: "I need hotel_style and dietary_restrictions"

       # Host presents to user (web UI, CLI, etc.)
       print(f"\\nThe server needs: {request.message}\\n")

       user_input = {}
       for field in request.fields:
           print(f"{field.label}:")
           if field.type == "select":
               for i, option in enumerate(field.options, 1):
                   print(f"  {i}. {option}")
               choice = int(input("Choose: ")) - 1
               user_input[field.name] = field.options[choice]

           elif field.type == "multi_select":
               print("  (enter comma-separated numbers)")
               for i, option in enumerate(field.options, 1):
                   print(f"  {i}. {option}")
               choices = input("Choose: ").split(",")
               user_input[field.name] = [
                   field.options[int(c.strip())-1] for c in choices
               ]

       # Return validated input to server
       return user_input

   Control: Google ADK host controls UI/UX, validation, privacy
""")

    print("\n3. ROOTS (Client-Provided File Boundaries)")
    print("   " + "─" * 76)
    print("""
   The Google ADK host would declare roots during connection:

   client_roots = {
       "travel": "/Users/demo/Documents/Travel",
       "receipts": "/Users/demo/Documents/Receipts",
       "photos": "/Users/demo/Pictures/Vacation"
   }

   # Connect to server with roots
   session = await ClientSession(
       read,
       write,
       roots=client_roots  # Declare accessible areas
   )

   # Server can then reference:
   #   root://travel/Barcelona-Itinerary.json
   #   root://receipts/hotel-confirmation.pdf
   #   root://photos/sagrada-familia.jpg

   # When server requests file operations:
   async def handle_file_operation(request):
       # Validate root exists
       if request.root not in client_roots:
           return {"error": "Root not found"}

       # Resolve to actual path
       actual_path = resolve_root_path(
           client_roots[request.root],
           request.filename
       )

       # Validate path safety (no ../..)
       if not is_safe_path(actual_path):
           return {"error": "Unsafe path"}

       # Ask user for approval (for writes)
       if request.operation == "write":
           if not user_approves_write(actual_path):
               return {"error": "User denied"}

       # Perform operation
       if request.operation == "write":
           write_file(actual_path, request.content)
       elif request.operation == "read":
           content = read_file(actual_path)
           return {"content": content}

   Control: Google ADK host controls directories, permissions, approval
""")

    print("\n4. RESOURCES (in Google ADK)")
    print("   " + "─" * 76)
    print("""
   Resources are APPLICATION-CONTROLLED.
   In this example, we:
   1. Read resources from MCP server
   2. Include them in Gemini's system_instruction
   3. Gemini uses them to personalize responses

   The model doesn't "call" resources - we provide them as context.

   This is similar to LangGraph, but resources go in system_instruction
   rather than a state_modifier.
""")

    print("\n5. PROMPTS (in Google ADK)")
    print("   " + "─" * 76)
    print("""
   Prompts are USER-CONTROLLED.
   In this example, we:
   1. User decides to invoke "plan_vacation" prompt
   2. Host retrieves prompt from MCP server
   3. Host converts prompt messages to Gemini Content format
   4. Host initializes conversation with prompt
   5. Gemini executes the workflow with function calling

   Gemini doesn't decide to use prompts - the user does.
""")

    print("\n" + "=" * 80)


# =============================================================================
# Main Entry Point
# =============================================================================


async def main():
    """Main entry point."""

    # Check for API key
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY environment variable not set")
        print("\nGet an API key from: https://aistudio.google.com/apikey")
        print("Then set it:")
        print("  export GOOGLE_API_KEY='your-key-here'")
        sys.exit(1)

    try:
        # Create agent with MCP tools
        client, toolset, system_instruction = await create_gemini_agent()

        # Run the Barcelona trip planning task
        await plan_barcelona_trip(client, toolset, system_instruction)

        # Educational explanation
        explain_advanced_concepts()

        print("\nKey Takeaways:")
        print("  • Google ADK is the AI APPLICATION HOST")
        print("  • MCP Server provides tools, resources, prompts")
        print("  • They work together: ADK has Gemini, server has capabilities")
        print("  • Tools: Model-controlled (Gemini decides via function calling)")
        print("  • Resources: Application-controlled (we provide context)")
        print("  • Prompts: User-controlled (we explicitly invoke)")
        print()

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
