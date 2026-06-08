# MCP Visual Diagrams

Visual representations of Model Context Protocol patterns and workflows using Mermaid.

## 1. Core MCP Building Blocks

```mermaid
graph TB
    subgraph "MCP Server"
        Tools[Tools<br/>Model-Controlled Actions]
        Resources[Resources<br/>Application-Controlled Context]
        Prompts[Prompts<br/>User-Controlled Workflows]
    end
    
    subgraph "Control"
        Model[AI Model<br/>Decides when to call tools]
        App[Application<br/>Decides what data is available]
        User[User<br/>Decides when to invoke workflows]
    end
    
    Model -->|calls| Tools
    App -->|provides| Resources
    User -->|invokes| Prompts
    
    Tools -->|perform actions| External[External Systems]
    Resources -->|read data from| External
    Prompts -->|orchestrates| Tools
    Prompts -->|uses| Resources
    
    style Tools fill:#e1f5ff
    style Resources fill:#fff4e1
    style Prompts fill:#f0e1ff
```

## 2. Tools Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Client as MCP Client
    participant Model as AI Model
    participant Server as MCP Server
    participant System as External System
    
    User->>Client: "Find flights to Barcelona"
    Client->>Server: tools/list
    Server->>Client: Available tools (search_flights, book_flight, etc.)
    Client->>Model: User request + Tool definitions
    Model->>Model: Analyze intent<br/>Extract parameters
    Model->>Client: Call search_flights(origin="SFO", destination="BCN", date="2024-06-15")
    Client->>User: Request approval (optional)
    User->>Client: Approve
    Client->>Server: tools/call: search_flights
    Server->>System: Query flight database
    System->>Server: Flight results
    Server->>Client: Return flights data
    Client->>Model: Tool result
    Model->>User: "I found 3 flights: United UA 847..."
```

## 3. Resource Discovery Patterns

```mermaid
graph LR
    subgraph "Resource Discovery"
        Client[MCP Client]
        Server[MCP Server]
    end
    
    subgraph "Resource Types"
        Direct[Direct Resources<br/>travel://itineraries/barcelona-2024]
        Templates[Resource Templates<br/>weather://forecast/{city}/{date}]
    end
    
    subgraph "Operations"
        List[resources/list<br/>Get all direct resources]
        TemplateList[resources/templates/list<br/>Get all templates]
        Read[resources/read<br/>Fetch specific resource]
        Subscribe[resources/subscribe<br/>Watch for updates]
    end
    
    Client -->|1. Discover| List
    Client -->|2. Discover| TemplateList
    List --> Direct
    TemplateList --> Templates
    Client -->|3. Access| Read
    Client -->|4. Monitor| Subscribe
    
    Read --> Direct
    Read --> Templates
    Subscribe --> Direct
    Subscribe --> Templates
    
    Templates -->|Parameters| Completion[Parameter Completion<br/>city: Barcelona, Madrid, Paris<br/>date: 2024-06-15, 2024-06-16...]
    
    style Direct fill:#fff4e1
    style Templates fill:#fff4e1
```

## 4. Prompt Invocation Flow

```mermaid
sequenceDiagram
    participant User
    participant Client as MCP Client
    participant Server as MCP Server
    participant Model as AI Model
    participant Tools as Tool Handlers
    participant Res as Resource Providers
    
    User->>Client: Select "Plan Vacation" prompt
    Client->>Server: prompts/list
    Server->>Client: Available prompts
    User->>Client: Fill arguments<br/>(destination, duration, budget, interests)
    Client->>Server: prompts/get: plan_vacation
    Server->>Client: Prompt template + instructions
    Client->>Model: Initialize with prompt template
    
    loop Workflow Steps
        Model->>Res: Read resources<br/>(weather, preferences, calendar)
        Res->>Model: Context data
        Model->>Model: Analyze options
        Model->>User: Present recommendations
        User->>Model: Make selections
        Model->>Client: Call tools<br/>(search, book, create events)
        Client->>User: Request approval
        User->>Client: Approve
        Client->>Tools: Execute tools
        Tools->>Client: Results
        Client->>Model: Tool results
    end
    
    Model->>User: "Trip fully booked!"
```

## 5. Multi-Server Travel Planning Workflow

```mermaid
graph TB
    User[User:<br/>Plan Barcelona Trip]
    
    subgraph "MCP Client Application"
        Client[Unified MCP Client]
    end
    
    subgraph "Travel Server"
        T_Tools[Tools:<br/>search_flights<br/>search_hotels<br/>book_flight<br/>book_hotel]
        T_Resources[Resources:<br/>travel://preferences<br/>travel://itineraries]
        T_Prompts[Prompts:<br/>plan_vacation]
    end
    
    subgraph "Weather Server"
        W_Resources[Resources:<br/>weather://forecast/{city}/{date}]
        W_Tools[Tools:<br/>subscribe_weather_alerts]
    end
    
    subgraph "Calendar/Email Server"
        C_Tools[Tools:<br/>create_calendar_event<br/>send_email]
        C_Resources[Resources:<br/>calendar://events]
    end
    
    subgraph "External Systems"
        FlightDB[(Flight Database)]
        HotelDB[(Hotel Database)]
        WeatherAPI[Weather API]
        CalendarAPI[Calendar API]
        EmailAPI[Email API]
    end
    
    User -->|1. Invoke plan_vacation| Client
    Client -->|2. Get prompt| T_Prompts
    Client -->|3. Read weather| W_Resources
    Client -->|4. Read preferences| T_Resources
    Client -->|5. Read calendar| C_Resources
    Client -->|6. Search options| T_Tools
    Client -->|7. User approves| User
    Client -->|8. Book travel| T_Tools
    Client -->|9. Add to calendar| C_Tools
    Client -->|10. Send itinerary| C_Tools
    Client -->|11. Subscribe alerts| W_Tools
    
    T_Tools --> FlightDB
    T_Tools --> HotelDB
    W_Resources --> WeatherAPI
    C_Tools --> CalendarAPI
    C_Tools --> EmailAPI
    
    style User fill:#f9f9f9
    style Client fill:#e1f5ff
    style T_Tools fill:#e1f5ff
    style W_Resources fill:#fff4e1
    style T_Resources fill:#fff4e1
    style C_Resources fill:#fff4e1
    style T_Prompts fill:#f0e1ff
    style W_Tools fill:#e1f5ff
    style C_Tools fill:#e1f5ff
```

## Diagram Key

**Colors:**
- 🔵 Blue: Tools (Actions)
- 🟡 Yellow: Resources (Context)
- 🟣 Purple: Prompts (Workflows)
- ⚪ Gray: Users, Clients, External Systems

**Arrows:**
- Solid: Direct operations
- Dashed: Data flow
- Numbered: Workflow sequence

## Using These Diagrams

These diagrams are rendered using Mermaid syntax. To view them:

1. **GitHub:** Automatically renders in Markdown files
2. **VS Code:** Install "Markdown Preview Mermaid Support" extension
3. **Online:** Copy to [Mermaid Live Editor](https://mermaid.live)
4. **Documentation sites:** Most static site generators support Mermaid

Each diagram illustrates a key MCP concept:
- **Building Blocks:** What MCP servers provide and who controls each feature
- **Tools Lifecycle:** How models discover and call tools
- **Resource Discovery:** How applications expose data to models
- **Prompt Invocation:** How users trigger structured workflows
- **Multi-Server Workflow:** How multiple servers collaborate seamlessly
