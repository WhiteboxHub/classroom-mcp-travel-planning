# Configuration-Based MCP Clients

Examples of MCP integration through JSON configuration files for popular applications.

## Overview

Many applications support MCP through simple configuration - no coding required. Users add MCP server details to a config file, restart the application, and immediately gain access to all MCP capabilities.

## How It Works

1. **Add Config** - Specify MCP server command and parameters in a JSON file
2. **Restart App** - Application reads config and connects to servers
3. **Use Capabilities** - Tools, resources, and prompts appear in the UI

The application handles:
- Starting MCP server processes
- Managing connections
- Discovering capabilities
- Presenting tools/resources/prompts in the UI
- Requesting user approval for sensitive operations

## Supported Applications

### Claude Desktop

**Platform:** macOS, Windows  
**Config Path:** `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)  
**Documentation:** https://claude.ai/docs

Claude Desktop is Anthropic's official desktop application. It provides a native interface for conversations with Claude, with full MCP support built in.

**Features:**
- Automatic tool discovery
- Visual tool call approval
- Resource browsing in sidebar
- Prompt quick actions (slash commands)

### Cursor

**Platform:** macOS, Windows, Linux  
**Config Path:** `.cursor/mcp_servers.json` in your home directory  
**Documentation:** https://docs.cursor.com/

Cursor is an AI-powered code editor. MCP servers provide additional context and capabilities while coding.

**Features:**
- Code-aware tool suggestions
- Project-specific resources
- Multi-server support
- Tool execution in terminal

### VS Code (with MCP Extension)

**Platform:** macOS, Windows, Linux  
**Config Path:** `.vscode/settings.json` or workspace settings  
**Extension:** Search "MCP" in VS Code marketplace

VS Code can use MCP servers through extensions, providing AI assistance with project-specific context.

**Features:**
- Workspace-scoped servers
- Tool command palette integration
- Resource explorer view
- Environment variable substitution

## Configuration Format

All clients use similar JSON structure:

```json
{
  "mcpServers": {
    "server-name": {
      "command": "command-to-start-server",
      "args": ["arg1", "arg2"],
      "env": {
        "ENV_VAR": "value"
      }
    }
  }
}
```

### Common Patterns

**Local npm Package:**
```json
{
  "travel-planner": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-travel"]
  }
}
```

**Python Module:**
```json
{
  "weather-service": {
    "command": "python",
    "args": ["-m", "mcp_weather_server"]
  }
}
```

**Local Script:**
```json
{
  "custom-server": {
    "command": "node",
    "args": ["/path/to/server/index.js"]
  }
}
```

## Configuration Files in This Directory

### 1. claude-desktop-config.json

Example configuration for Claude Desktop with a travel planning MCP server.

**Location:** `~/Library/Application Support/Claude/claude_desktop_config.json`

Shows:
- Starting an npm-based MCP server
- Passing environment variables
- Configuring client settings

### 2. cursor-config.json

Example configuration for Cursor IDE with a travel planning MCP server.

**Location:** `~/.cursor/mcp_servers.json`

Shows:
- Auto-starting servers
- Workspace-relative paths
- Tool timeout settings
- Keybinding configuration

### 3. vscode-mcp-config.json

Example configuration for VS Code with MCP extension.

**Location:** `.vscode/settings.json` (workspace)

Shows:
- Environment variable substitution
- Workspace folder variables
- Security settings
- UI customization

## Usage Examples

### In Claude Desktop

**Starting a Conversation:**
```
You: Find me flights to Barcelona
```

Claude automatically:
1. Sees `search_flights` tool is available
2. Calls the tool via MCP server
3. Shows you the tool call for transparency
4. Presents results in natural language

**Using a Resource:**
```
You: What's the weather like in Barcelona?
```

Claude automatically:
1. Identifies weather resource template
2. Reads `weather://forecast/Barcelona/{date}` via MCP
3. Uses resource content to answer

**Invoking a Prompt:**
```
You: /plan_vacation
```

Claude Desktop:
1. Shows a form with prompt arguments
2. You fill: destination, duration, budget, interests
3. Claude runs the structured workflow

### In Cursor

**Code Generation with Tools:**
```
// You're writing test data
const testFlightData = // cursor suggests...
```

Cursor:
1. Detects you need flight data
2. Calls `search_flights` tool
3. Generates realistic test data from results

**Project Context Resources:**
```
// You ask: "How should I structure this component?"
```

Cursor:
1. Reads project structure via MCP resources
2. Suggests structure matching conventions
3. Uses past patterns from resources

### In VS Code

**Command Palette:**
```
Cmd+Shift+P → "MCP: Search Flights"
```

VS Code:
1. Shows input form for tool parameters
2. Executes tool call
3. Displays results in output panel

**Resource Explorer:**

Sidebar shows:
```
MCP Resources
├─ weather://forecast/Barcelona/2024-06-15
├─ travel://preferences/user-123
└─ travel://itineraries/*
```

Click to view resource contents.

## Multi-Server Example

All three clients support multiple MCP servers:

```json
{
  "mcpServers": {
    "travel": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-travel"]
    },
    "weather": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-weather"]
    },
    "calendar": {
      "command": "node",
      "args": ["/path/to/calendar-server/index.js"]
    }
  }
}
```

The application:
- Starts all three servers
- Combines their capabilities
- Routes tool calls to the correct server
- Presents unified interface to user

## Security Considerations

⚠️ **MCP servers run with your user permissions.**

**Before adding a server:**
- ✅ Verify the source is trusted
- ✅ Review the server code if possible
- ✅ Check what permissions it needs
- ✅ Understand what tools it exposes

**Credentials:**
- ❌ Don't hardcode API keys in config
- ✅ Use environment variables
- ✅ Use credential managers
- ✅ Restrict file permissions

**Tool Approval:**
- Most clients show tool calls before execution
- Sensitive operations require approval
- Review parameters before approving
- Decline if anything looks wrong

## Troubleshooting

### Server Won't Start

**Symptom:** MCP server not appearing in client

**Check:**
1. Is the command path correct?
2. Are arguments properly formatted?
3. Check application logs for errors
4. Try starting server manually in terminal

**Example fix:**
```bash
# Test manually first
npx -y @modelcontextprotocol/server-travel

# If it works, config should work too
```

### Tools Not Appearing

**Symptom:** Client connected but no tools visible

**Check:**
1. Did you restart the application?
2. Is server responding to `tools/list`?
3. Check JSON syntax is valid
4. Look for error messages in logs

**Example fix:**
```bash
# Validate JSON
python3 -m json.tool claude_desktop_config.json
```

### Permission Errors

**Symptom:** Server starts but operations fail

**Check:**
1. Does server need API keys?
2. Are environment variables set?
3. Does server have file access it needs?
4. Check server logs for specifics

**Example fix:**
```json
{
  "travel-planner": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-travel"],
    "env": {
      "TRAVEL_API_KEY": "${TRAVEL_API_KEY}"
    }
  }
}
```

## Config Version Notes

⚠️ **Configuration formats may evolve.**

These examples follow current patterns (as of documentation date), but:
- Field names might change
- New options may be added
- Different clients may have variations

**Always check official documentation:**
- Claude Desktop: https://claude.ai/docs
- Cursor: https://docs.cursor.com/
- VS Code MCP: Extension documentation in marketplace

## Benefits of Config-Based Integration

| Benefit | Description |
|---------|-------------|
| **No Coding** | Just edit JSON, no programming needed |
| **Fast Setup** | Add config, restart, done |
| **Easy Updates** | Change config to update servers |
| **Multi-Server** | Simple to add multiple servers |
| **User-Friendly** | UI handles all complexity |
| **Shareable** | Team members can use same config |

## When to Use Config vs Code

**Use Config-Based (these examples):**
- End-user applications
- Quick prototyping
- Team collaboration
- No custom logic needed

**Use Code-Based (other examples):**
- Custom agent workflows
- Complex orchestration
- Production services
- Programmatic control needed

Both approaches consume the same MCP servers - the difference is how the client is built.

## Further Reading

- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [MCP Server Registry](https://github.com/modelcontextprotocol/servers)
- [Claude Desktop Documentation](https://claude.ai/docs)
- [Cursor Documentation](https://docs.cursor.com/)
- [VS Code MCP Extension](https://marketplace.visualstudio.com/)
