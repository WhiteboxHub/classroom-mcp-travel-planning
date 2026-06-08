# Roots: Client-Provided File System Boundaries

**Roots** are client-declared file system areas that an MCP server can reference. They establish safe boundaries for file operations while maintaining client control.

## The Core Concept

The server might need to work with files, but:
- The server has no direct file system access
- The client controls which areas are accessible
- The user decides what to expose
- All file operations are mediated by the client

Roots provide a way for servers to reference client-side files within explicitly allowed boundaries.

```
┌─────────────────────────┐
│  CLIENT                 │
│  /Users/demo/           │
│    ├─ Documents/        │
│    │   ├─ Travel/    ←─┼─ Root: "travel"
│    │   └─ Receipts/ ←─┼─ Root: "receipts"
│    ├─ Pictures/        │
│    │   └─ Vacation/ ←─┼─ Root: "photos"
│    └─ .ssh/            │ ✗ NOT a root (private)
└────────────┬────────────┘
             │
             │ MCP Protocol
             │
┌────────────▼────────────┐
│  SERVER                 │
│  Can reference:         │
│  ✓ root://travel/...    │
│  ✓ root://receipts/...  │
│  ✓ root://photos/...    │
│  ✗ /Users/demo/.ssh/... │
└─────────────────────────┘
```

**The client declares boundaries (roots).**
**The server references files within those boundaries.**
**The client validates and executes all file operations.**

## Key Principle: Server Has No Direct File Access

```
┌─────────────────────────┐
│  FILE SYSTEM            │
│  - User's documents     │
│  - Private files        │
│  - System files         │
└────────────┬────────────┘
             │
             │ Client controls
             │
┌────────────▼────────────┐
│  CLIENT                 │
│  - Declares roots       │ ← Exposes specific areas
│  - Validates paths      │ ← Checks safety
│  - Mediates access      │ ← Controls operations
└────────────┬────────────┘
             │
             │ MCP Protocol
             │
┌────────────▼────────────┐
│  SERVER                 │
│  - NO file system       │ ← Can't access directly
│  - References roots     │ ← Uses root:// URIs
│  - Requests operations  │ ← Asks client
└─────────────────────────┘
```

**The server should not assume file system access.**
**Everything goes through the client.**

## Why Roots Exist

### Problem: Server Needs File Operations

A server might want to:
- Save generated content to user's file system
- Read uploaded documents
- List files in a directory
- Attach local files to records

But the server shouldn't:
- Have arbitrary file system access (security risk)
- Know the user's directory structure (privacy)
- Bypass user approval (control issue)

### Solution: Client-Declared Boundaries

The client declares specific directories as "roots" that the server can reference.

The server uses root URIs: `root://travel/itinerary.json`

The client:
- Validates the root exists
- Resolves to actual file path
- Checks path safety (no `../..` traversal)
- May ask user approval
- Executes the operation

## Travel Planning Example

### Scenario: Saving and Accessing Travel Documents

The user wants the travel server to save itineraries and access receipts:

**Step 1: Client Declares Roots**

```python
# During connection, client declares allowed areas
client_roots = {
    "travel": {
        "path": "/Users/demo/Documents/Travel",
        "permissions": ["read", "write", "list"],
        "description": "Travel planning documents and itineraries"
    },
    "receipts": {
        "path": "/Users/demo/Documents/Receipts",
        "permissions": ["read", "list"],  # Read-only
        "description": "Travel receipts and confirmations"
    },
    "photos": {
        "path": "/Users/demo/Pictures/Vacation",
        "permissions": ["read", "list"],  # Read-only
        "description": "Vacation photos"
    }
}

# Connect to server with roots
session = await ClientSession(read, write, roots=client_roots)
```

**Step 2: Server Saves Itinerary**

```python
@mcp.tool()
def save_itinerary(destination: str, dates: dict, activities: list) -> dict:
    """Save trip itinerary to user's travel folder."""
    
    itinerary = {
        "destination": destination,
        "dates": dates,
        "activities": activities,
        "created_at": datetime.now().isoformat()
    }
    
    # Server references root, not absolute path
    file_uri = f"root://travel/{destination}-{dates['start']}-Itinerary.json"
    
    try:
        # Request client to write file
        result = mcp.write_file(
            uri=file_uri,
            content=json.dumps(itinerary, indent=2),
            content_type="application/json"
        )
        
        # Client validates, asks user if needed, writes file
        
        return {
            "status": "saved",
            "uri": file_uri,
            "local_path": result.local_path,
            "message": "Itinerary saved to your Travel folder"
        }
        
    except RootNotFoundError:
        return {"error": "Travel folder root not available"}
    
    except PermissionDeniedError:
        return {"error": "Write permission denied"}
```

**Step 3: Client Validates and Executes**

```python
# Client receives write request
file_request = {
    "uri": "root://travel/Barcelona-2024-06-15-Itinerary.json",
    "content": "{...}",
    "content_type": "application/json"
}

# 1. Validate root exists
if "travel" not in declared_roots:
    raise RootNotFoundError("Root 'travel' not declared")

# 2. Check permissions
if "write" not in declared_roots["travel"]["permissions"]:
    raise PermissionDeniedError("Root 'travel' is read-only")

# 3. Resolve to actual path
actual_path = os.path.join(
    declared_roots["travel"]["path"],
    "Barcelona-2024-06-15-Itinerary.json"
)
# -> /Users/demo/Documents/Travel/Barcelona-2024-06-15-Itinerary.json

# 4. Validate path safety (no ../..)
if not is_safe_path(actual_path, declared_roots["travel"]["path"]):
    raise SecurityError("Unsafe path - traversal attempt")

# 5. Ask user approval (for writes)
if not user_approves_write(actual_path):
    raise PermissionDeniedError("User declined write")

# 6. Execute operation
write_file(actual_path, file_request["content"])

return {"local_path": actual_path, "success": True}
```

**Step 4: Server Reads Receipt**

```python
@mcp.tool()
def attach_hotel_receipt(trip_id: str, receipt_filename: str) -> dict:
    """Attach hotel receipt to trip record."""
    
    # Server references receipts root
    receipt_uri = f"root://receipts/{receipt_filename}"
    
    try:
        # Request client to read file
        file_data = mcp.read_file(uri=receipt_uri)
        
        # Process receipt data
        receipt_info = parse_receipt(file_data)
        
        return {
            "trip_id": trip_id,
            "receipt_attached": True,
            "filename": receipt_filename,
            "amount": receipt_info["total"],
            "currency": receipt_info["currency"]
        }
        
    except FileNotFoundError:
        return {"error": f"Receipt not found: {receipt_filename}"}
    
    except PermissionDeniedError:
        return {"error": "Read permission denied"}
```

### Why This Matters

**For the user:**
- Controls which directories are accessible
- Approves file operations
- Data stays on local machine
- Clear boundaries prevent accidents

**For the server:**
- Can work with user's files
- Doesn't need to know actual paths
- Works across different user setups
- Focused on logic, not file management

**For the client:**
- Protects user's file system
- Validates all operations
- Mediates security
- Maintains user trust

## Root Operations

### Write File

```python
# Server requests write
mcp.write_file(
    uri="root://travel/Barcelona-Itinerary.json",
    content=itinerary_json,
    content_type="application/json"
)

# Client:
# 1. Validates "travel" root exists
# 2. Checks write permission
# 3. Resolves to actual path
# 4. Validates path safety
# 5. May ask user approval
# 6. Writes file
# 7. Returns confirmation
```

### Read File

```python
# Server requests read
content = mcp.read_file(
    uri="root://receipts/hotel-confirmation.pdf"
)

# Client:
# 1. Validates "receipts" root exists
# 2. Checks read permission
# 3. Resolves to actual path
# 4. Validates file exists
# 5. Validates path safety
# 6. Reads file
# 7. Returns content
```

### List Files

```python
# Server requests directory listing
files = mcp.list_files(
    uri="root://photos/Barcelona-2024/",
    pattern="*.jpg"
)

# Client:
# 1. Validates "photos" root exists
# 2. Checks list permission
# 3. Resolves to actual directory
# 4. Validates path safety
# 5. Lists matching files
# 6. Returns file list
```

### Delete File

```python
# Server requests deletion
mcp.delete_file(
    uri="root://travel/old-itinerary.json"
)

# Client:
# 1. Validates "travel" root exists
# 2. Checks delete permission (often requires approval)
# 3. Resolves to actual path
# 4. Asks user approval
# 5. Deletes file if approved
# 6. Returns confirmation
```

## Security: Path Traversal Prevention

Roots protect against path traversal attacks:

### Attack Attempt

```python
# Server tries to access outside root
malicious_uri = "root://travel/../../../.ssh/id_rsa"

# Client validates:
root_base = "/Users/demo/Documents/Travel"
filename = "../../../.ssh/id_rsa"
resolved_path = os.path.join(root_base, filename)
# -> /Users/demo/.ssh/id_rsa

# Check if resolved path is within root
if not resolved_path.startswith(root_base):
    raise SecurityError("Path traversal attempt detected")
    # BLOCKED ✓
```

### Legitimate Access

```python
# Server accesses within root
legitimate_uri = "root://travel/subfolder/itinerary.json"

# Client validates:
root_base = "/Users/demo/Documents/Travel"
filename = "subfolder/itinerary.json"
resolved_path = os.path.join(root_base, filename)
# -> /Users/demo/Documents/Travel/subfolder/itinerary.json

# Check if within root
if resolved_path.startswith(root_base):
    # ALLOWED ✓
    proceed_with_operation()
```

### Validation Algorithm

```python
def is_safe_path(requested_path: str, root_base: str) -> bool:
    """Check if path is within root boundaries."""
    
    # Resolve to absolute path
    absolute_requested = os.path.abspath(
        os.path.join(root_base, requested_path)
    )
    absolute_root = os.path.abspath(root_base)
    
    # Check if requested path is within root
    return absolute_requested.startswith(absolute_root)

# Examples:
is_safe_path("itinerary.json", "/Users/demo/Documents/Travel")
# -> True

is_safe_path("../../../.ssh/id_rsa", "/Users/demo/Documents/Travel")
# -> False

is_safe_path("subfolder/data.json", "/Users/demo/Documents/Travel")
# -> True
```

## Permission Models

### Read-Only Root

```python
{
    "receipts": {
        "path": "/Users/demo/Documents/Receipts",
        "permissions": ["read", "list"],  # No write/delete
        "description": "Read-only access to receipts"
    }
}

# Server can:
✓ read_file("root://receipts/hotel.pdf")
✓ list_files("root://receipts/")

# Server cannot:
✗ write_file("root://receipts/new.pdf", ...)  # PermissionDeniedError
✗ delete_file("root://receipts/old.pdf")      # PermissionDeniedError
```

### Read-Write Root

```python
{
    "travel": {
        "path": "/Users/demo/Documents/Travel",
        "permissions": ["read", "write", "list"],
        "description": "Full access to travel documents"
    }
}

# Server can:
✓ read_file("root://travel/itinerary.json")
✓ write_file("root://travel/new-plan.json", ...)
✓ list_files("root://travel/")

# Server still cannot:
✗ delete_file("root://travel/important.json")  # Delete requires explicit permission
```

### Full Access Root (Dangerous)

```python
{
    "workspace": {
        "path": "/Users/demo/Workspace",
        "permissions": ["read", "write", "delete", "list"],
        "description": "Full workspace access",
        "require_approval": True  # Recommend approval for writes/deletes
    }
}

# Server can do everything (with approval)
```

## Client Implementation Example

```python
class RootsManager:
    """Manages root declarations and file operations."""
    
    def __init__(self):
        self.roots = {}
    
    def declare_root(
        self,
        name: str,
        path: str,
        permissions: list,
        description: str = ""
    ):
        """Declare a root for server access."""
        
        # Validate path exists
        if not os.path.exists(path):
            raise ValueError(f"Path does not exist: {path}")
        
        # Validate it's a directory
        if not os.path.isdir(path):
            raise ValueError(f"Path is not a directory: {path}")
        
        # Store root declaration
        self.roots[name] = {
            "path": os.path.abspath(path),
            "permissions": permissions,
            "description": description
        }
    
    def resolve_root_uri(self, uri: str) -> tuple:
        """
        Resolve a root:// URI to actual file path.
        
        Returns: (root_name, root_config, relative_path, absolute_path)
        Raises: RootNotFoundError if root doesn't exist
        """
        
        # Parse URI: root://rootname/path/to/file
        if not uri.startswith("root://"):
            raise ValueError("URI must start with root://")
        
        uri_parts = uri[7:].split("/", 1)
        root_name = uri_parts[0]
        relative_path = uri_parts[1] if len(uri_parts) > 1 else ""
        
        # Check root exists
        if root_name not in self.roots:
            raise RootNotFoundError(f"Root '{root_name}' not declared")
        
        root_config = self.roots[root_name]
        
        # Resolve to absolute path
        absolute_path = os.path.join(root_config["path"], relative_path)
        absolute_path = os.path.abspath(absolute_path)
        
        # Validate path is within root (security check)
        if not absolute_path.startswith(root_config["path"]):
            raise SecurityError("Path traversal attempt detected")
        
        return root_name, root_config, relative_path, absolute_path
    
    async def write_file(self, uri: str, content: bytes, ask_approval: bool = True) -> dict:
        """Write file to root location."""
        
        # Resolve URI
        root_name, root_config, rel_path, abs_path = self.resolve_root_uri(uri)
        
        # Check permission
        if "write" not in root_config["permissions"]:
            raise PermissionDeniedError(f"Root '{root_name}' is read-only")
        
        # Ask user approval
        if ask_approval:
            approved = await self.ask_user_approval(
                f"Allow server to write file:\n{abs_path}?"
            )
            if not approved:
                raise PermissionDeniedError("User declined")
        
        # Create directory if needed
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        
        # Write file
        with open(abs_path, "wb") as f:
            f.write(content)
        
        return {
            "uri": uri,
            "local_path": abs_path,
            "size_bytes": len(content),
            "success": True
        }
    
    async def read_file(self, uri: str) -> bytes:
        """Read file from root location."""
        
        # Resolve URI
        root_name, root_config, rel_path, abs_path = self.resolve_root_uri(uri)
        
        # Check permission
        if "read" not in root_config["permissions"]:
            raise PermissionDeniedError(f"Root '{root_name}' does not allow reads")
        
        # Check file exists
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"File not found: {rel_path}")
        
        # Read file
        with open(abs_path, "rb") as f:
            return f.read()
    
    async def list_files(
        self,
        uri: str,
        pattern: str = "*",
        recursive: bool = False
    ) -> list:
        """List files in root directory."""
        
        # Resolve URI
        root_name, root_config, rel_path, abs_path = self.resolve_root_uri(uri)
        
        # Check permission
        if "list" not in root_config["permissions"]:
            raise PermissionDeniedError(f"Root '{root_name}' does not allow listing")
        
        # Check directory exists
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"Directory not found: {rel_path}")
        
        # List files
        import glob
        pattern_path = os.path.join(abs_path, "**" if recursive else "", pattern)
        files = glob.glob(pattern_path, recursive=recursive)
        
        # Return relative to root
        return [
            {
                "name": os.path.relpath(f, abs_path),
                "size": os.path.getsize(f),
                "modified": datetime.fromtimestamp(os.path.getmtime(f)).isoformat(),
                "is_directory": os.path.isdir(f)
            }
            for f in files
        ]
```

## Best Practices

### For Server Developers

✅ **Always use root:// URIs** - Never assume file paths
✅ **Handle missing roots gracefully** - Provide alternatives
✅ **Request minimal permissions** - Only what you need
✅ **Document root requirements** - Tell users what roots you expect
✅ **Provide clear descriptions** - Explain why you need file access

### For Client Developers

✅ **Validate all paths** - Prevent traversal attacks
✅ **Ask user approval for writes** - Especially destructive operations
✅ **Show clear messages** - Explain what file operations do
✅ **Implement permission model** - Read/write/delete granularity
✅ **Log all operations** - Audit trail for user review
✅ **Make roots optional** - Servers should work without them

### For Users

✅ **Only expose necessary directories** - Principle of least privilege
✅ **Review root declarations** - Understand what's accessible
✅ **Use read-only when possible** - Limit to read-only for most roots
✅ **Check file operations** - Review what servers are doing
✅ **Revoke if concerned** - Can remove root declarations anytime

## Key Takeaways

1. **Roots are client-provided boundaries**
   - Client declares accessible areas
   - Server references within those areas
   - Client controls all operations

2. **Server has no direct file access**
   - Everything goes through client
   - Client validates and mediates
   - Security by design

3. **Travel example: documents and receipts**
   - Client declares: `travel`, `receipts`, `photos` roots
   - Server saves: `root://travel/Barcelona-Itinerary.json`
   - Server reads: `root://receipts/hotel-confirmation.pdf`
   - Client validates and executes

4. **Security is paramount**
   - Path traversal prevention
   - Permission checking
   - User approval for writes
   - Audit logging

5. **Clear boundaries benefit everyone**
   - Users control access
   - Servers get file operations
   - Clients maintain security

## Next Steps

- [AI Application Hosts](./09-ai-application-hosts.md) - Building clients that support roots
- [Server ADVANCED_CONCEPTS.md](../server/ADVANCED_CONCEPTS.md) - Implementation details
- [Apps README](../apps/README.md) - How hosts declare roots

## Further Reading

- [MCP Specification - Roots](https://spec.modelcontextprotocol.io/)
- [File System Security Best Practices](https://owasp.org/www-community/vulnerabilities/Path_Traversal)
- [Building Secure MCP Clients](https://modelcontextprotocol.io/docs/building-clients)
