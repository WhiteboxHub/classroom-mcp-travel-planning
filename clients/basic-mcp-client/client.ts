/**
 * Basic MCP Client Example
 *
 * This example demonstrates how to use the official MCP TypeScript SDK
 * to connect to an MCP server and use its capabilities.
 *
 * Flow:
 * 1. Create and connect client
 * 2. List available tools, resources, and prompts
 * 3. Call a tool (search_flights)
 * 4. Read a resource (weather forecast)
 * 5. Get a prompt (plan_vacation)
 * 6. Close connection
 */

import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

async function main() {
  console.log("=== MCP Basic Client Example ===\n");

  // Step 1: Create the MCP client
  console.log("Step 1: Creating MCP client...");
  const client = new Client(
    {
      name: "travel-planner-client",
      version: "1.0.0",
    },
    {
      capabilities: {
        // Declare what capabilities this client supports
        roots: {
          listChanged: true, // Can notify when root list changes
        },
        sampling: {}, // Can participate in sampling requests
      },
    }
  );

  // Step 2: Connect to the MCP server via stdio
  console.log("Step 2: Connecting to travel MCP server...");

  // The server runs as a separate process
  // We communicate via stdin/stdout
  const transport = new StdioClientTransport({
    command: "python",
    args: ["../server/server.py"],
  });

  // Connect client to transport
  await client.connect(transport);
  console.log("✓ Connected to MCP server\n");

  // Step 3: List available tools
  console.log("Step 3: Discovering tools...");
  const toolsResult = await client.listTools();

  console.log(`Found ${toolsResult.tools.length} tools:`);
  toolsResult.tools.forEach((tool) => {
    console.log(`  - ${tool.name}: ${tool.description}`);
  });
  console.log();

  // Step 4: List available resources
  console.log("Step 4: Discovering resources...");

  // List direct resources
  const resourcesResult = await client.listResources();
  console.log(`Found ${resourcesResult.resources.length} direct resources:`);
  resourcesResult.resources.forEach((resource) => {
    console.log(`  - ${resource.uri}: ${resource.name}`);
  });

  // List resource templates (parameterized resources)
  const templatesResult = await client.listResourceTemplates();
  console.log(`Found ${templatesResult.resourceTemplates.length} resource templates:`);
  templatesResult.resourceTemplates.forEach((template) => {
    console.log(`  - ${template.uriTemplate}: ${template.name}`);
  });
  console.log();

  // Step 5: List available prompts
  console.log("Step 5: Discovering prompts...");
  const promptsResult = await client.listPrompts();

  console.log(`Found ${promptsResult.prompts.length} prompts:`);
  promptsResult.prompts.forEach((prompt) => {
    console.log(`  - ${prompt.name}: ${prompt.description}`);
  });
  console.log();

  // Step 6: Call a tool (search_flights)
  console.log("Step 6: Calling tool: search_flights");
  const flightSearchArgs = {
    origin: "SFO",
    destination: "BCN",
    date: "2024-06-15",
    passengers: 2,
  };
  console.log(`Arguments: ${JSON.stringify(flightSearchArgs, null, 2)}`);

  const flightResults = await client.callTool({
    name: "search_flights",
    arguments: flightSearchArgs,
  });

  console.log("Tool result:");
  flightResults.content.forEach((content) => {
    if (content.type === "text") {
      console.log(content.text);
    }
  });
  console.log();

  // Step 7: Read a resource (weather forecast)
  console.log("Step 7: Reading resource: weather://forecast/Barcelona/2024-06-15");

  const weatherResource = await client.readResource({
    uri: "weather://forecast/Barcelona/2024-06-15",
  });

  console.log("Resource content:");
  weatherResource.contents.forEach((content) => {
    if (content.type === "text") {
      const weather = JSON.parse(content.text);
      console.log(`  City: ${weather.city}`);
      console.log(`  Date: ${weather.date}`);
      console.log(`  Temperature: ${weather.temperature.low}-${weather.temperature.high}°C`);
      console.log(`  Conditions: ${weather.conditions}`);
    }
  });
  console.log();

  // Step 8: Get a prompt (plan_vacation)
  console.log("Step 8: Getting prompt: plan_vacation");
  const promptArgs = {
    destination: "Barcelona",
    duration: "7",
    budget: "3000",
    interests: ["art", "food", "architecture"],
  };
  console.log(`Arguments: ${JSON.stringify(promptArgs, null, 2)}`);

  const promptResult = await client.getPrompt({
    name: "plan_vacation",
    arguments: promptArgs,
  });

  console.log("Prompt messages:");
  promptResult.messages.forEach((message, index) => {
    console.log(`  Message ${index + 1} (${message.role}):`);
    message.content.text && console.log(`    ${message.content.text.substring(0, 100)}...`);
  });
  console.log();

  // Step 9: Close connection
  console.log("Step 9: Closing connection...");
  await client.close();
  console.log("✓ Connection closed\n");

  console.log("=== Example Complete ===");
  console.log("\nWhat happened:");
  console.log("1. ✓ Connected to travel MCP server");
  console.log("2. ✓ Discovered 6 tools, 3 resource templates, 1 prompt");
  console.log("3. ✓ Called search_flights tool");
  console.log("4. ✓ Read weather resource");
  console.log("5. ✓ Retrieved plan_vacation prompt template");
  console.log("6. ✓ Disconnected cleanly");
  console.log("\nIn a real application:");
  console.log("- Tool results would go to an AI model for analysis");
  console.log("- Resources would provide context to the model");
  console.log("- Prompts would structure multi-step conversations");
  console.log("- User approval would gate sensitive operations");
}

// Run the example
main().catch((error) => {
  console.error("Error:", error);
  process.exit(1);
});

/**
 * Expected Output:
 *
 * === MCP Basic Client Example ===
 *
 * Step 1: Creating MCP client...
 * Step 2: Connecting to travel MCP server...
 * ✓ Connected to MCP server
 *
 * Step 3: Discovering tools...
 * Found 6 tools:
 *   - search_flights: Search for available flights
 *   - search_hotels: Search for hotel accommodations
 *   - book_flight: Book a selected flight
 *   - book_hotel: Book a selected hotel
 *   - convert_currency: Convert between currencies
 *   - get_exchange_rate: Get current exchange rates
 *
 * Step 4: Discovering resources...
 * Found 0 direct resources:
 * Found 3 resource templates:
 *   - weather://forecast/{city}/{date}: Weather forecast
 *   - travel://flights/{origin}/{destination}: Flight options
 *   - travel://preferences/{user_id}: User preferences
 *
 * Step 5: Discovering prompts...
 * Found 1 prompts:
 *   - plan_vacation: Plan a complete vacation
 *
 * Step 6: Calling tool: search_flights
 * Arguments: {
 *   "origin": "SFO",
 *   "destination": "BCN",
 *   "date": "2024-06-15",
 *   "passengers": 2
 * }
 * Tool result:
 * Found 3 flights from SFO to BCN on 2024-06-15...
 *
 * Step 7: Reading resource: weather://forecast/Barcelona/2024-06-15
 * Resource content:
 *   City: Barcelona
 *   Date: 2024-06-15
 *   Temperature: 19-26°C
 *   Conditions: Partly cloudy
 *
 * Step 8: Getting prompt: plan_vacation
 * Arguments: {
 *   "destination": "Barcelona",
 *   "duration": "7",
 *   "budget": "3000",
 *   "interests": ["art", "food", "architecture"]
 * }
 * Prompt messages:
 *   Message 1 (system):
 *     You are a helpful travel planning assistant...
 *   Message 2 (user):
 *     I want to plan a 7-day trip to Barcelona...
 *   Message 3 (assistant):
 *     I'll help you plan a 7-day trip to Barcelona...
 *
 * Step 9: Closing connection...
 * ✓ Connection closed
 *
 * === Example Complete ===
 *
 * What happened:
 * 1. ✓ Connected to travel MCP server
 * 2. ✓ Discovered 6 tools, 3 resource templates, 1 prompt
 * 3. ✓ Called search_flights tool
 * 4. ✓ Read weather resource
 * 5. ✓ Retrieved plan_vacation prompt template
 * 6. ✓ Disconnected cleanly
 *
 * In a real application:
 * - Tool results would go to an AI model for analysis
 * - Resources would provide context to the model
 * - Prompts would structure multi-step conversations
 * - User approval would gate sensitive operations
 */
