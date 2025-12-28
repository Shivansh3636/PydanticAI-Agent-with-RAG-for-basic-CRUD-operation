# Connecting Third-Party Agents to MCP Server

## 🎯 Quick Start

Your MCP server now supports **three connection methods**:

### 1. **MCP via SSE (Recommended for Third-Party Agents)**
- **URL:** `http://localhost:8001/sse`
- **Protocol:** Model Context Protocol over SSE
- **Use:** For MCP-compatible clients like Claude Desktop, Cursor, Cline, etc.

### 2. **MCP via stdio (Original)**
- **Command:** `python server.py`
- **Protocol:** Model Context Protocol over stdio
- **Use:** For local MCP clients configured via JSON

### 3. **REST API (Alternative)**
- **URL:** `http://localhost:8000`
- **Protocol:** Standard HTTP REST
- **Use:** For any HTTP client or custom integrations

## 🚀 Running the Servers

### Start MCP SSE Server (For Third-Party Agents)
```bash
python mcp_sse_server.py
```
**Connection URL:** `http://localhost:8001/sse`

### Start REST API Server (For HTTP Clients)
```bash
python web_server.py
```
**Connection URL:** `http://localhost:8000`

### Start stdio MCP Server (For Local Configuration)
```bash
python server.py
```
**Connection:** via stdin/stdout

## 🔌 Connecting Different Agents

### Claude Desktop / Claude.ai
1. Open Claude Desktop settings
2. Go to "Developer" → "MCP Servers"
3. Add new server:
   ```json
   {
     "user-crud-server": {
       "url": "http://localhost:8001/sse",
       "name": "User Management Server"
     }
   }
   ```

### Cursor IDE
1. Open Cursor settings (Ctrl+,)
2. Search for "MCP"
3. Add server configuration:
   ```json
   {
     "mcpServers": {
       "user-crud": {
         "url": "http://localhost:8001/sse"
       }
     }
   }
   ```

### Cline (VSCode Extension)
1. Open VSCode settings
2. Search for "Cline MCP"
3. Add server:
   ```json
   {
     "user-crud": {
       "url": "http://localhost:8001/sse",
       "transport": "sse"
     }
   }
   ```

### Continue.dev
1. Open Continue config file
2. Add MCP server:
   ```json
   {
     "mcpServers": [
       {
         "name": "user-crud",
         "url": "http://localhost:8001/sse"
       }
     ]
   }
   ```

### Generic MCP Client
Any MCP client can connect using:
```
Endpoint: http://localhost:8001/sse
Protocol: SSE (Server-Sent Events)
```

### Custom Application (HTTP)
For custom apps, use the REST API:
```python
import requests

BASE_URL = "http://localhost:8000"

# Get all users
response = requests.get(f"{BASE_URL}/api/users")
users = response.json()

# Use AI assistant
ai_response = requests.post(
    f"{BASE_URL}/api/ai/assistant",
    json={"prompt": "Show me all users"}
)
result = ai_response.json()["response"]
```

## 📋 Available MCP Tools

All connection methods provide these tools:

### Basic CRUD
1. **create_user(name, email, age?)** - Create a new user
2. **get_all_users()** - Get all users
3. **get_user_by_id(user_id)** - Get specific user
4. **update_user(user_id, name?, email?, age?)** - Update user
5. **delete_user(user_id)** - Delete user
6. **search_users_by_name(name)** - Search by name

### AI-Powered
1. **ai_user_assistant(prompt)** - Natural language user management
2. **ai_create_user_smart(name, email, age?)** - Smart user creation
3. **ai_get_all_users_smart()** - Get users with AI insights
4. **ai_search_users_smart(search_term, field?)** - Intelligent search
5. **ai_get_user_insights()** - Database analytics

## 🧪 Testing the Connection

### Test MCP SSE Server
```bash
# Check if server is running
curl http://localhost:8001/health

# Test SSE endpoint
curl http://localhost:8001/sse
```

### Test from MCP Client
Once connected, try these natural language commands:
- "Show me all users"
- "Create a user named John with email john@test.com"
- "Search for users named Alice"
- "Give me insights about the user database"

## 🛠️ Configuration Examples

### For AI Frameworks

#### LangChain
```python
from langchain.tools import StructuredTool
import requests

def create_user_tool(name: str, email: str, age: int = None):
    """Create a new user"""
    response = requests.post(
        "http://localhost:8000/api/users",
        json={"name": name, "email": email, "age": age}
    )
    return response.json()

tool = StructuredTool.from_function(
    func=create_user_tool,
    name="CreateUser",
    description="Create a new user in the database"
)
```

#### AutoGen
```python
from autogen import AssistantAgent, UserProxyAgent
import requests

def get_all_users():
    response = requests.get("http://localhost:8000/api/users")
    return response.json()

assistant = AssistantAgent(
    name="assistant",
    llm_config=llm_config,
    function_map={
        "get_all_users": get_all_users
    }
)
```

## 🔐 Security Considerations

### Development (Current Setup)
- CORS enabled for all origins
- No authentication required
- Accessible from local network

### Production Recommendations
1. **Add Authentication:**
   ```python
   from fastapi.security import HTTPBearer
   
   security = HTTPBearer()
   
   @app.get("/api/users")
   async def get_users(credentials = Depends(security)):
       # Verify token
       pass
   ```

2. **Restrict CORS:**
   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://your-domain.com"],
       allow_credentials=True,
   )
   ```

3. **Use HTTPS:**
   - Deploy behind a reverse proxy (nginx)
   - Use SSL certificates

## 📊 Monitoring

### Check Server Status
```bash
# MCP SSE Server
curl http://localhost:8001/health

# REST API Server
curl http://localhost:8000/health
```

### View Logs
Both servers output logs to console. Monitor for:
- Connection attempts
- Tool calls
- Errors
- Performance metrics

## 🆘 Troubleshooting

### "Connection refused"
- Ensure the server is running
- Check if the port is correct (8001 for MCP, 8000 for REST)
- Verify firewall settings

### "Tools not appearing"
- Check server logs for errors
- Verify MongoDB is running
- Restart the client application

### "Invalid response"
- Ensure you're using the correct endpoint
- For MCP clients, use: `http://localhost:8001/sse`
- For REST clients, use: `http://localhost:8000/api/*`

### "Database errors"
- Verify MongoDB is running: `mongod`
- Check connection in `.env` file
- Ensure database permissions

## 🎯 Recommended Setup

**For Third-Party MCP Agents (Claude, Cursor, Cline):**
```bash
python mcp_sse_server.py
# Use: http://localhost:8001/sse
```

**For Custom Applications or Web Integrations:**
```bash
python web_server.py
# Use: http://localhost:8000
```

**For Local MCP Clients (via config file):**
```bash
python server.py
# Configure via .kiro/settings/mcp.json
```

## 📝 Next Steps

1. ✅ Choose your connection method
2. ✅ Start the appropriate server
3. ✅ Configure your agent with the connection URL
4. ✅ Test the connection
5. ✅ Start using the tools!

---

**Need help?** Check the server logs or test the endpoints manually first.
