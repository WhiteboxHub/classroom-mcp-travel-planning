#!/usr/bin/env python3
"""
LangGraph MCP Host - Travel Planning Agent

Demonstrates a LangGraph ReAct agent that consumes the travel MCP server.
This is an AI APPLICATION HOST that orchestrates the model loop.

Key Concepts:
- The MCP SERVER provides tools, resources, and prompts
- The LANGGRAPH HOST provides the LLM and agent orchestration
- They work together: host has the model, server has the capabilities

Architecture:
  User Input → LangGraph Agent (LLM + ReAct Loop) → MCP Tools → Server
                      ↓
            Agent uses resources for context
            Agent can invoke prompts
            [Agent could handle sampling/elicitation requests]
            [Agent could provide roots for file access]

Usage:
    export ANTHROPIC_API_KEY='your-key-here'
    python app.py

Dependencies:
    pip install langgraph langchain-anthropic mcp langchain-mcp-adapters
"""

import asyncio
import sys
import os
from pathlib import Path
from typing import Annotated, Literal

try:
    from langchain_anthropic import ChatAnthropic
    from langgraph.prebuilt import create_react_agent
    from langgraph.checkpoint.memory import MemorySaver
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    # Note: langchain-mcp-adapters may not exist yet
    # This is pseudocode showing the pattern
    # In practice, you'd adapt MCP tools manually (see adapter below)
except ImportError as e:
    print(f"Error: Missing required package - {e}")
    print("\nInstall dependencies with:")
    print("  pip install langgraph langchain-anthropic mcp")
    sys.exit(1)


# =============================================================================
# MCP to LangChain Adapter
# =============================================================================
# This adapter converts MCP tools to LangChain-compatible format
# In a real implementation, langchain-mcp-adapters would handle this


class MCPToolAdapter:
    """
    Adapter that converts MCP tools to LangChain tools.

    This is the bridge between:
    - MCP SERVER (provides tools, resources, prompts)
    - LANGGRAPH HOST (provides LLM and agent orchestration)
    """

    def __init__(self, session: ClientSession):
        self.session = session
        self.tools = []
        self.resources = {}
        self.prompts = {}

    async def initialize(self):
        """Load capabilities from MCP server and adapt them."""
        from langchain_core.tools import StructuredTool
        from pydantic import BaseModel, create_model, Field

        # ============================================================
        # TOOLS: Load and adapt for LangChain
        # ============================================================
        # Tools are MODEL-CONTROLLED: LangGraph's LLM decides when to call

        print("Loading MCP tools...")
        tools_result = await self.session.list_tools()

        for mcp_tool in tools_result.tools:
            # Create Pydantic model for tool input schema
            input_schema = mcp_tool.inputSchema or {}
            properties = input_schema.get("properties", {})
            required = input_schema.get("required", [])

            # Build Pydantic field definitions
            fields = {}
            for prop_name, prop_info in properties.items():
                prop_type = prop_info.get("type", "string")
                prop_desc = prop_info.get("description", "")

                # Map JSON Schema types to Python types
                python_type = {
                    "string": str,
                    "integer": int,
                    "number": float,
                    "boolean": bool,
                    "array": list,
                    "object": dict,
                }.get(prop_type, str)

                # Create field with description
                if prop_name in required:
                    fields[prop_name] = (python_type, Field(description=prop_desc))
                else:
                    fields[prop_name] = (python_type, Field(default=None, description=prop_desc))

            # Create dynamic Pydantic model
            InputModel = create_model(
                f"{mcp_tool.name}Input",
                **fields
            )

            # Create async tool function
            async def tool_func(**kwargs):
                tool_name = mcp_tool.name  # Capture in closure
                result = await self.session.call_tool(tool_name, arguments=kwargs)
                # Extract text content from result
                content_texts = []
                for content in result.content:
                    if hasattr(content, 'text'):
                        content_texts.append(content.text)
                return "\n".join(content_texts)

            # Wrap in sync function for LangChain (LangChain expects sync)
            def sync_tool_func(**kwargs):
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    return loop.run_until_complete(tool_func(**kwargs))
                finally:
                    loop.close()

            # Create LangChain StructuredTool
            lc_tool = StructuredTool(
                name=mcp_tool.name,
                description=mcp_tool.description or f"Tool: {mcp_tool.name}",
                func=sync_tool_func,
                args_schema=InputModel,
            )

            self.tools.append(lc_tool)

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
# Create LangGraph Agent with MCP Tools
# =============================================================================


async def create_travel_agent():
    """
    Create a LangGraph ReAct agent connected to the MCP server.

    This function demonstrates:
    1. Connecting to local MCP server (stdio)
    2. Loading MCP tools into LangChain format
    3. Creating a ReAct agent with Claude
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
    print("LangGraph Travel Agent - MCP Host")
    print("=" * 80)
    print(f"\nConnecting to MCP server: {server_path}")

    # Create stdio connection
    read, write = await stdio_client(server_params).__aenter__()
    session = await ClientSession(read, write).__aenter__()
    await session.initialize()

    print("✓ Connected to travel MCP server")

    # ============================================================
    # 2. Load MCP Tools and adapt for LangChain
    # ============================================================
    adapter = MCPToolAdapter(session)
    tools = await adapter.initialize()

    # ============================================================
    # 3. Create LLM (Claude)
    # ============================================================
    print("\nInitializing Claude LLM...")
    llm = ChatAnthropic(
        model="claude-3-5-sonnet-20241022",
        temperature=0,
    )
    print("✓ Claude LLM ready")

    # ============================================================
    # 4. Load Resources as Context (APPLICATION-CONTROLLED)
    # ============================================================
    # We (the host) decide to provide these resources as context
    # The model doesn't request them - we expose them proactively

    print("\nLoading context from MCP resources...")
    try:
        # Read user preferences
        preferences = await adapter.read_resource("travel://preferences/europe")

        # Read past trip data
        past_trips = await adapter.read_resource("travel://past-trips/Spain-2023")

        # Build system context from resources
        system_context = f"""You are a travel planning assistant with access to tools and user context.

USER TRAVEL PREFERENCES:
{preferences}

PAST TRIP EXPERIENCE:
{past_trips}

Use this context to personalize recommendations. For example:
- User prefers boutique hotels
- User enjoyed tapas tours in Barcelona previously
- User is vegetarian

IMPORTANT GUIDELINES:
1. Use tools to search for options (flights, hotels, weather)
2. Present multiple options with clear comparisons
3. Show prices and explain tradeoffs
4. Get explicit approval before booking
5. Never book without user confirmation"""

        print("✓ Resources loaded as context")
    except Exception as e:
        print(f"⚠ Could not load resources: {e}")
        system_context = "You are a helpful travel planning assistant."

    # ============================================================
    # 5. Create ReAct Agent with Memory
    # ============================================================
    print("\nCreating LangGraph ReAct agent...")

    # Memory for conversation state
    memory = MemorySaver()

    # Create ReAct agent
    # This agent will:
    # - Reason about what to do
    # - Act by calling MCP tools
    # - Observe results
    # - Repeat until task is complete
    agent = create_react_agent(
        llm,
        tools,
        checkpointer=memory,
        state_modifier=system_context  # Include resource context
    )

    print("✓ Agent created")
    print("\n" + "=" * 80)

    return agent, adapter, session


# =============================================================================
# Run Travel Planning Task
# =============================================================================


async def plan_barcelona_trip(agent, adapter):
    """
    Invoke the agent to plan a Barcelona trip.

    This demonstrates:
    - Using a prompt to initialize the workflow (USER-CONTROLLED)
    - Agent autonomously using tools (MODEL-CONTROLLED)
    - Streaming agent responses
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
        prompt_messages = await adapter.get_prompt("plan_vacation", arguments={
            "destination": "Barcelona",
            "duration": 7,
            "budget": 3000,
            "interests": ["art", "food", "architecture"]
        })

        print("✓ Prompt loaded")
        print(f"  System message: {len(prompt_messages[0]['content'])} chars")
        print(f"  User message: {prompt_messages[1]['content'][:80]}...")
        print()

        # Convert to LangChain messages
        initial_messages = []
        for msg in prompt_messages:
            if msg["role"] == "user":
                initial_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                initial_messages.append(AIMessage(content=msg["content"]))
            # System message is already in state_modifier

    except Exception as e:
        print(f"⚠ Could not load prompt: {e}")
        print("  Using direct message instead")

        # Fallback: direct user message
        initial_messages = [
            HumanMessage(
                content="""Plan a Barcelona trip from 2024-06-15 to 2024-06-22 for two travelers under $3000.

Please:
1. Check the weather forecast
2. Search for flights from SFO to BCN
3. Search for hotels (we prefer boutique style)
4. Build a day-by-day itinerary focusing on art, food, and architecture

Show me options before booking anything."""
            )
        ]

    # ============================================================
    # Agent Execution (MODEL-CONTROLLED)
    # ============================================================
    # The agent (LLM) decides which tools to call and when

    print("=" * 80)
    print("Agent is working (tools are MODEL-CONTROLLED)...")
    print("=" * 80)
    print()

    config = {"configurable": {"thread_id": "barcelona-trip-planning"}}

    try:
        # Stream agent responses
        tool_call_count = 0

        async for event in agent.astream(
            {"messages": initial_messages},
            config=config
        ):
            # Process agent events
            for value in event.values():
                if "messages" in value:
                    for message in value["messages"]:
                        if isinstance(message, AIMessage):
                            # Check for tool calls
                            if hasattr(message, 'tool_calls') and message.tool_calls:
                                for tool_call in message.tool_calls:
                                    tool_call_count += 1
                                    print(f"[Tool Call #{tool_call_count}] {tool_call['name']}")
                                    print(f"  Arguments: {tool_call['args']}")
                                    print()

                            # Display AI response
                            if message.content and not message.tool_calls:
                                print("─" * 80)
                                print("AGENT RESPONSE:")
                                print("─" * 80)
                                print(message.content)
                                print()

    except Exception as e:
        print(f"\nError during agent execution: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 80)
    print("Task Complete")
    print("=" * 80)


# =============================================================================
# Educational Comments on Advanced Concepts
# =============================================================================


def explain_advanced_concepts():
    """
    Educational explanation of where advanced MCP concepts fit
    in a LangGraph host.
    """
    print("\n" + "=" * 80)
    print("ADVANCED MCP CONCEPTS IN LANGGRAPH")
    print("=" * 80)
    print()

    print("1. SAMPLING (Server-Requested, Client-Approved LLM Generation)")
    print("   " + "─" * 76)
    print("""
   If the MCP server requests sampling, the LangGraph host would:

   async def handle_sampling_request(request):
       # Server asks: "Please use your LLM to summarize this data"

       # Host decides whether to allow
       if not sampling_policy.allow(request):
           return {"error": "Sampling not allowed"}

       # Host calls its LLM (Claude in this case)
       response = await llm.ainvoke(request.prompt)

       # Return generated text to server
       return {"generated_text": response.content}

   Control: LangGraph host controls costs, model choice, approval
""")

    print("\n2. ELICITATION (Server-Requested, User-Mediated Input)")
    print("   " + "─" * 76)
    print("""
   If the MCP server requests user input, the LangGraph host would:

   async def handle_elicitation_request(request):
       # Server asks: "I need hotel_style and dietary_restrictions"

       # Host presents to user (CLI, web form, etc.)
       print(f"The server needs: {request.message}")
       for field in request.fields:
           user_input[field.name] = ask_user(field)

       # Return validated input to server
       return user_input

   Control: LangGraph host controls UI/UX, validation, privacy
""")

    print("\n3. ROOTS (Client-Provided File Boundaries)")
    print("   " + "─" * 76)
    print("""
   The LangGraph host would declare roots during connection:

   client_roots = {
       "travel": "/Users/demo/Documents/Travel",
       "receipts": "/Users/demo/Documents/Receipts"
   }

   # Connect to server with roots
   session = await ClientSession(read, write, roots=client_roots)

   # Server can then reference:
   #   root://travel/itinerary.json
   #   root://receipts/hotel-confirmation.pdf

   # Host validates and mediates all file access

   Control: LangGraph host controls which directories, permissions
""")

    print("\n4. RESOURCES (in LangGraph)")
    print("   " + "─" * 76)
    print("""
   Resources are APPLICATION-CONTROLLED.
   In this example, we:
   1. Read resources from MCP server
   2. Include them in system context
   3. Model uses them to personalize responses

   The model doesn't "call" resources - we provide them as context.
""")

    print("\n5. PROMPTS (in LangGraph)")
    print("   " + "─" * 76)
    print("""
   Prompts are USER-CONTROLLED.
   In this example, we:
   1. User decides to invoke "plan_vacation" prompt
   2. Host retrieves prompt from MCP server
   3. Host uses prompt messages to initialize conversation
   4. Agent executes the workflow

   The agent doesn't decide to use prompts - the user does.
""")

    print("\n" + "=" * 80)


# =============================================================================
# Main Entry Point
# =============================================================================


async def main():
    """Main entry point."""

    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable not set")
        print("\nSet your API key:")
        print("  export ANTHROPIC_API_KEY='your-key-here'")
        sys.exit(1)

    try:
        # Create agent with MCP tools
        agent, adapter, session = await create_travel_agent()

        # Run the Barcelona trip planning task
        await plan_barcelona_trip(agent, adapter)

        # Educational explanation
        explain_advanced_concepts()

        print("\nKey Takeaways:")
        print("  • LangGraph is the AI APPLICATION HOST")
        print("  • MCP Server provides tools, resources, prompts")
        print("  • They work together: host has LLM, server has capabilities")
        print("  • Tools: Model-controlled (agent decides when to call)")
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
