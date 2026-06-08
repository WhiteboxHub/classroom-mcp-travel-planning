#!/usr/bin/env python3
"""
Simple MCP Server Inspector

A basic client that connects to the travel MCP server and inspects
its capabilities without requiring an LLM.

This demonstrates:
- stdio connection to local MCP server
- Listing tools, resources, prompts
- Calling tools
- Reading resources
- Getting prompts
- Educational placeholders for sampling, elicitation, and roots

Usage:
    python inspect_server.py
"""

import asyncio
import json
import sys
from pathlib import Path

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    print("Error: mcp package not found. Install with: pip install mcp")
    sys.exit(1)


async def inspect_server():
    """Connect to MCP server and inspect its capabilities."""

    # Determine server path - connect to the travel MCP server
    server_path = Path(__file__).parent.parent.parent / "server" / "src" / "travel_mcp_server.py"

    # Configure stdio connection to local server
    server_params = StdioServerParameters(
        command="python",
        args=[str(server_path)],
        env=None
    )

    print("=" * 80)
    print("MCP Server Inspector - Travel Planning Server")
    print("=" * 80)
    print(f"Connecting to: python {server_path}")
    print()

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            print("✓ Connected successfully")
            print()

            # ================================================================
            # List Tools (Model-Controlled Actions)
            # ================================================================
            print("=" * 80)
            print("TOOLS (Model-Controlled Actions)")
            print("=" * 80)
            print("The LLM DECIDES when to call these based on user needs.\n")

            tools_result = await session.list_tools()
            tools = tools_result.tools

            print(f"Found {len(tools)} tools:\n")

            for i, tool in enumerate(tools, 1):
                print(f"{i}. {tool.name}")
                print(f"   Description: {tool.description}")

                if tool.inputSchema:
                    props = tool.inputSchema.get("properties", {})
                    required = tool.inputSchema.get("required", [])

                    if props:
                        print(f"   Parameters:")
                        for param_name, param_info in props.items():
                            param_type = param_info.get("type", "unknown")
                            param_desc = param_info.get("description", "")
                            required_marker = " (required)" if param_name in required else ""
                            print(f"     - {param_name}: {param_type}{required_marker}")
                            if param_desc:
                                print(f"       {param_desc}")
                print()

            # ================================================================
            # List Resources (Application-Controlled Context)
            # ================================================================
            print("=" * 80)
            print("RESOURCES (Application-Controlled Context)")
            print("=" * 80)
            print("The APPLICATION decides when to expose these to the model.\n")

            resources_result = await session.list_resources()
            resources = resources_result.resources

            print(f"Found {len(resources)} resources:\n")

            # Separate static resources and templates
            static_resources = []
            template_resources = []

            for resource in resources:
                if "{" in resource.uri and "}" in resource.uri:
                    template_resources.append(resource)
                else:
                    static_resources.append(resource)

            # Show static resources
            print("Static Resources:")
            for i, resource in enumerate(static_resources, 1):
                print(f"{i}. {resource.uri}")
                if resource.name:
                    print(f"   Name: {resource.name}")
                if resource.description:
                    print(f"   Description: {resource.description}")
                print()

            # Show resource templates
            print("Resource Templates (Dynamic):")
            for i, resource in enumerate(template_resources, 1):
                print(f"{i}. {resource.uri}")
                if resource.name:
                    print(f"   Name: {resource.name}")
                if resource.description:
                    print(f"   Description: {resource.description}")
                print()

            # ================================================================
            # List Prompts (User-Controlled Workflows)
            # ================================================================
            print("=" * 80)
            print("PROMPTS (User-Controlled Workflows)")
            print("=" * 80)
            print("Users EXPLICITLY INVOKE these to start guided workflows.\n")

            prompts_result = await session.list_prompts()
            prompts = prompts_result.prompts

            print(f"Found {len(prompts)} prompts:\n")

            for i, prompt in enumerate(prompts, 1):
                print(f"{i}. {prompt.name}")
                if prompt.description:
                    print(f"   Description: {prompt.description}")

                if prompt.arguments:
                    print(f"   Arguments:")
                    for arg in prompt.arguments:
                        required_marker = " (required)" if arg.required else ""
                        print(f"     - {arg.name}{required_marker}")
                        if arg.description:
                            print(f"       {arg.description}")
                print()

            # ================================================================
            # Demonstrate Tool Call: searchFlights
            # ================================================================
            print("=" * 80)
            print("EXAMPLE: Calling searchFlights tool")
            print("=" * 80)
            print("Tools are MODEL-CONTROLLED: the LLM decides when to call them.\n")

            tool_call_params = {
                "origin": "SFO",
                "destination": "BCN",
                "date": "2024-06-15",
                "passengers": 2,
                "max_price": 700
            }

            print(f"Parameters: {json.dumps(tool_call_params, indent=2)}")
            print()

            result = await session.call_tool("search_flights", arguments=tool_call_params)

            print("Response:")
            for content in result.content:
                if content.type == "text":
                    # Parse and pretty-print JSON
                    try:
                        data = json.loads(content.text)
                        # Show summary, not full response
                        print(json.dumps({
                            "search_metadata": data.get("search_metadata"),
                            "flights_found": len(data.get("flights", [])),
                            "flights": data.get("flights", [])[:2],  # First 2 flights
                            "note": "Showing first 2 of " + str(len(data.get("flights", []))) + " flights"
                        }, indent=2))
                    except json.JSONDecodeError:
                        print(content.text)
            print()

            # ================================================================
            # Demonstrate Resource Read: travel://preferences/europe
            # ================================================================
            print("=" * 80)
            print("EXAMPLE: Reading travel://preferences/europe resource")
            print("=" * 80)
            print("Resources are APPLICATION-CONTROLLED: the client decides what to expose.\n")

            resource_uri = "travel://preferences/europe"
            print(f"URI: {resource_uri}")
            print()

            resource_result = await session.read_resource(resource_uri)

            print("Response:")
            for content in resource_result.contents:
                if content.uri == resource_uri:
                    # Parse and pretty-print JSON
                    try:
                        data = json.loads(content.text)
                        # Show condensed version
                        print(json.dumps({
                            "resource_type": data.get("resource_type"),
                            "region": data.get("region"),
                            "user_preferences": {
                                "hotel_style": data["user_preferences"].get("hotel_style"),
                                "interests": data["user_preferences"].get("interests"),
                                "budget_style": data["user_preferences"].get("budget_style"),
                                "travel_pace": data["user_preferences"].get("travel_pace")
                            },
                            "past_destinations": data.get("past_destinations"),
                            "note": "Condensed view - full resource has more details"
                        }, indent=2))
                    except json.JSONDecodeError:
                        print(content.text[:500])
            print()

            # ================================================================
            # Demonstrate Prompt Get: planVacation
            # ================================================================
            print("=" * 80)
            print("EXAMPLE: Getting planVacation prompt")
            print("=" * 80)
            print("Prompts are USER-CONTROLLED: users explicitly invoke workflows.\n")

            prompt_args = {
                "destination": "Barcelona",
                "duration": 7,
                "budget": 3000,
                "interests": ["art", "food", "architecture"]
            }

            print(f"Arguments: {json.dumps(prompt_args, indent=2)}")
            print()

            prompt_result = await session.get_prompt("plan_vacation", arguments=prompt_args)

            print("Prompt Messages:")
            for i, message in enumerate(prompt_result.messages, 1):
                print(f"\nMessage {i} ({message.role}):")
                print("-" * 60)
                content_text = message.content.text
                # Truncate long messages
                if len(content_text) > 300:
                    print(content_text[:300] + "\n... (truncated)")
                else:
                    print(content_text)

            print()

            # ================================================================
            # Advanced Concepts: Educational Placeholders
            # ================================================================
            print("=" * 80)
            print("ADVANCED CONCEPTS (Educational Placeholders)")
            print("=" * 80)
            print()

            # SAMPLING
            print("─" * 80)
            print("SAMPLING: Server-Requested, Client-Approved LLM Generation")
            print("─" * 80)
            print("""
Sampling allows the SERVER to request that the CLIENT's LLM generate content.

Example Flow:
  1. Server: "I have flight data. Please ask your LLM to summarize it."
  2. Client: "User, the server wants to use your LLM. Approve?"
  3. User: "Yes, using my Claude API"
  4. Client: Calls LLM with server's prompt
  5. Client: Returns generated summary to server

Control: The CLIENT decides:
  - Whether to allow sampling
  - Which LLM to use (Claude, GPT, Gemini)
  - Token limits and costs
  - Content safety

Educational Placeholder:
""")
            print("  if server_requests_sampling:")
            print("      # Client receives sampling request from server")
            print("      sampling_request = server.request_sampling(prompt, max_tokens)")
            print("      ")
            print("      # Client asks user for approval")
            print("      if user_approves_sampling():")
            print("          # Client calls its LLM")
            print("          result = my_llm.generate(sampling_request.prompt)")
            print("          ")
            print("          # Client returns result to server")
            print("          return result")
            print()

            # ELICITATION
            print("─" * 80)
            print("ELICITATION: Server-Requested, User-Mediated Input")
            print("─" * 80)
            print("""
Elicitation allows the SERVER to request structured input from the USER
through the CLIENT's UI.

Example Flow:
  1. Server: "I need hotel_style and dietary_restrictions from user"
  2. Client: Displays form/prompts in its UI
  3. User: Selects "boutique" and ["vegetarian"]
  4. Client: Returns structured data to server
  5. Server: Uses preferences to search hotels

Control: The CLIENT decides:
  - How to present the request (form, chat, voice)
  - Whether to allow elicitation
  - Input validation
  - User privacy

Educational Placeholder:
""")
            print("  if server_requests_elicitation:")
            print("      # Client receives elicitation request")
            print("      elicitation = server.request_elicitation(")
            print("          message='I need preferences:',")
            print("          fields=[")
            print("              {'name': 'hotel_style', 'type': 'select', ...},")
            print("              {'name': 'dietary_restrictions', 'type': 'multi_select', ...}")
            print("          ]")
            print("      )")
            print("      ")
            print("      # Client presents UI to user")
            print("      user_input = display_form_to_user(elicitation.fields)")
            print("      ")
            print("      # Client returns validated input to server")
            print("      return {'hotel_style': 'boutique', 'dietary_restrictions': ['vegetarian']}")
            print()

            # ROOTS
            print("─" * 80)
            print("ROOTS: Client-Provided File System Boundaries")
            print("─" * 80)
            print("""
Roots are CLIENT-DECLARED file system areas that the server can reference.

Example Flow:
  1. Client: Declares roots during connection:
     - "travel": file:///Users/demo/Documents/Travel
     - "receipts": file:///Users/demo/Documents/Receipts
  2. Server: "Save itinerary to root://travel/Barcelona-2024.json"
  3. Client: Validates root, asks user approval
  4. Client: Writes file if approved
  5. Client: Returns confirmation to server

Control: The CLIENT decides:
  - Which directories to expose as roots
  - Whether to allow each file operation
  - File permissions and security
  - User approval for writes

Educational Placeholder:
""")
            print("  # Client declares roots during connection")
            print("  client_roots = {")
            print("      'travel': 'file:///Users/demo/Documents/Travel',")
            print("      'receipts': 'file:///Users/demo/Documents/Receipts',")
            print("      'photos': 'file:///Users/demo/Pictures/Vacation'")
            print("  }")
            print("  ")
            print("  # Server references files within roots")
            print("  if server_requests_file_write:")
            print("      write_request = server.write_file(")
            print("          uri='root://travel/Barcelona-Itinerary.json',")
            print("          content=itinerary_json")
            print("      )")
            print("      ")
            print("      # Client validates:")
            print("      # 1. Is 'travel' a declared root? YES")
            print("      # 2. Is path safe? (no ../.. traversal)")
            print("      # 3. User approves write? ASK USER")
            print("      ")
            print("      if user_approves_file_write():")
            print("          actual_path = resolve_root('travel', 'Barcelona-Itinerary.json')")
            print("          write_file(actual_path, content)")
            print("          return {'saved': True, 'local_path': actual_path}")
            print()

            print("=" * 80)
            print("Inspection complete!")
            print("=" * 80)
            print()
            print("Key Takeaways:")
            print("  • Tools: Model decides when to call (sampling)")
            print("  • Resources: Application decides what to expose")
            print("  • Prompts: User explicitly invokes workflows")
            print("  • Sampling: Server requests LLM, client controls")
            print("  • Elicitation: Server requests input, client mediates")
            print("  • Roots: Client provides file boundaries, controls access")
            print()
            print("This client demonstrates basic MCP operations without an LLM.")
            print("See langgraph-host/ and google-adk-host/ for AI agent examples.")


def main():
    """Main entry point."""
    try:
        asyncio.run(inspect_server())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
