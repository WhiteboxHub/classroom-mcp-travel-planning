"""
LangGraph MCP Client Example

This example shows how to use MCP tools within a LangGraph ReAct agent.

Flow:
1. Connect to Travel MCP server
2. Load MCP tools and convert to LangChain format
3. Create a LangGraph ReAct agent with MCP tools
4. Invoke the agent with "Plan a Barcelona trip"
5. Agent uses MCP tools autonomously to complete the task

Key concept: MCP server provides capabilities (tools).
             LangGraph provides agent orchestration (workflow).
"""

from langchain_mcp import MCPToolkit
from langgraph.prebuilt import create_react_agent
from langchain_anthropic import ChatAnthropic
import asyncio


async def main():
    print("=== LangGraph MCP Client Example ===\n")

    # Step 1: Connect to Travel MCP server
    print("Step 1: Connecting to Travel MCP server...")

    # MCPToolkit connects to an MCP server and exposes its tools
    # as LangChain tools that LangGraph can use
    toolkit = MCPToolkit(
        server_command="python",
        server_args=["../server/server.py"]
    )

    print("✓ Connected to server\n")

    # Step 2: Load MCP tools as LangChain tools
    print("Step 2: Loading MCP tools...")

    # The toolkit automatically converts MCP tools to LangChain format
    # Each MCP tool becomes a LangChain tool that the agent can use
    tools = await toolkit.get_tools()

    print(f"Loaded {len(tools)} tools:")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description}")
    print()

    # Step 3: Create a LangGraph ReAct agent
    print("Step 3: Creating LangGraph ReAct agent...")

    # Initialize the language model
    # In production, use: llm = ChatAnthropic(model="claude-sonnet-4-20250514")
    llm = ChatAnthropic(
        model="claude-sonnet-4-20250514",
        api_key="your-anthropic-api-key-here"
    )

    # Create a ReAct agent with our MCP tools
    # ReAct = Reasoning + Acting
    # The agent will:
    #   1. Think about what to do (Reason)
    #   2. Use tools as needed (Act)
    #   3. Repeat until task is complete
    agent = create_react_agent(
        model=llm,
        tools=tools,
        # Optional: Add system message to guide agent behavior
        state_modifier=(
            "You are a helpful travel planning assistant. "
            "Use the available tools to search for flights, hotels, and weather. "
            "Always get user approval before booking anything."
        )
    )

    print("✓ Agent created with MCP tools\n")

    # Step 4: Invoke the agent
    print("Step 4: Invoking agent with user request...")
    user_request = (
        "Plan a 7-day trip to Barcelona for 2 people with a $3,000 budget. "
        "We love art, food, and architecture."
    )
    print(f'User: "{user_request}"\n')

    # Run the agent
    # LangGraph will orchestrate the workflow:
    # - Agent analyzes the request
    # - Agent decides which MCP tools to call
    # - Agent calls search_flights, search_hotels via MCP server
    # - Agent synthesizes results
    # - Agent presents recommendations
    result = await agent.ainvoke(
        {"messages": [("user", user_request)]}
    )

    # Step 5: Display agent's response
    print("\nAgent workflow:")
    for message in result["messages"]:
        if message.type == "ai":
            if hasattr(message, "tool_calls") and message.tool_calls:
                # Agent decided to use a tool
                for tool_call in message.tool_calls:
                    print(f"  [Tool Call] {tool_call['name']}({tool_call['args']})")
            elif message.content:
                # Agent's reasoning or final response
                print(f"  [Agent] {message.content[:200]}...")
        elif message.type == "tool":
            # Tool execution result
            print(f"  [Tool Result] {message.content[:100]}...")

    print("\n=== Example Complete ===\n")
    print("What happened:")
    print("1. ✓ Connected to Travel MCP server")
    print("2. ✓ Loaded MCP tools as LangChain tools")
    print("3. ✓ Created ReAct agent with Claude")
    print("4. ✓ Agent autonomously:")
    print("     - Analyzed the travel request")
    print("     - Called search_flights tool via MCP")
    print("     - Called search_hotels tool via MCP")
    print("     - Synthesized recommendations")
    print("     - Presented complete travel plan")
    print("\nKey insight:")
    print("- MCP server owns the tools (search_flights, search_hotels)")
    print("- LangGraph owns the agent workflow (when to call tools)")
    print("- Claude decides which tools to use and when")


if __name__ == "__main__":
    asyncio.run(main())


"""
Expected Output:

=== LangGraph MCP Client Example ===

Step 1: Connecting to Travel MCP server...
✓ Connected to server

Step 2: Loading MCP tools...
Loaded 6 tools:
  - search_flights: Search for available flights between cities
  - search_hotels: Search for hotel accommodations
  - book_flight: Book a selected flight
  - book_hotel: Book a selected hotel
  - convert_currency: Convert between currencies
  - get_exchange_rate: Get current exchange rates

Step 3: Creating LangGraph ReAct agent...
✓ Agent created with MCP tools

Step 4: Invoking agent with user request...
User: "Plan a 7-day trip to Barcelona for 2 people with a $3,000 budget.
We love art, food, and architecture."

Agent workflow:
  [Agent] I'll help you plan a trip to Barcelona. Let me search for flights...
  [Tool Call] search_flights({'origin': 'SFO', 'destination': 'BCN', 'date': '2024-06-15', 'passengers': 2})
  [Tool Result] {"flights": [{"airline": "United", "price": 650, ...}]}
  [Agent] Great! Found several flight options. Now let me search for hotels...
  [Tool Call] search_hotels({'city': 'Barcelona', 'checkin': '2024-06-15', 'checkout': '2024-06-22', 'guests': 2})
  [Tool Result] {"hotels": [{"name": "Hotel Arts", "price": 175, ...}]}
  [Agent] Based on your interests in art, food, and architecture, here's a complete plan:

  **Flights:**
  - United UA 847: $650/person ($1,300 total)
  - Nonstop, 12h 30m

  **Hotel:**
  - Hotel Arts Barcelona: $175/night ($1,225 for 7 nights)
  - Near Gothic Quarter and museums

  **Daily Itinerary:**
  Day 1-2: Gothic Quarter, Picasso Museum
  Day 3: Sagrada Familia, Park Güell
  Day 4: Beach, seafood restaurants
  Day 5: Montserrat day trip
  Day 6: Tapas tour, flamenco show
  Day 7: Shopping, departure prep

  **Total Cost:** $2,525 (within your $3,000 budget)

  Would you like me to proceed with booking?

=== Example Complete ===

What happened:
1. ✓ Connected to Travel MCP server
2. ✓ Loaded MCP tools as LangChain tools
3. ✓ Created ReAct agent with Claude
4. ✓ Agent autonomously:
     - Analyzed the travel request
     - Called search_flights tool via MCP
     - Called search_hotels tool via MCP
     - Synthesized recommendations
     - Presented complete travel plan

Key insight:
- MCP server owns the tools (search_flights, search_hotels)
- LangGraph owns the agent workflow (when to call tools)
- Claude decides which tools to use and when
"""
