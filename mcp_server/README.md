# PydanticAI Agent with RAG for User CRUD Operations

A FastMCP (Model Context Protocol) server providing intelligent user management with MongoDB backend and PydanticAI integration. Features AI-powered assistance, natural language processing, and comprehensive CRUD operations.

## 🌟 Features

### Basic CRUD Operations
- **Create User**: Add new users with name, email, and optional age
- **Read Users**: Get all users or find by ID
- **Update User**: Modify user information with validation
- **Delete User**: Safely remove users from database
- **Search Users**: Find users by name, email, or other fields (case-insensitive)

### AI-Powered Features (PydanticAI Integration)
- **Natural Language Commands**: Use plain English to manage users
- **Smart User Creation**: AI-validated user creation with duplicate detection
- **Intelligent Search**: Context-aware user search with suggestions
- **Database Insights**: AI-powered analytics and reporting
- **Smart Updates**: Intelligent user data updates with conflict resolution

## 📋 Requirements

- **Python**: 3.8 or higher
- **MongoDB**: Running on localhost:27017
- **OpenAI API Key**: Required for AI features (optional for basic CRUD)
- **Dependencies**: See `requirements.txt`

## 🚀 Installation

1. **Clone the repository**:
```bash
git clone https://github.com/Shivansh3636/PydanticAI-Agent-with-RAG-for-basic-CRUD-operation.git
cd PydanticAI-Agent-with-RAG-for-basic-CRUD-operation
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**:
Create a `.env` file in the root directory:
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=userdb
OPENAI_API_KEY=your_openai_api_key_here
```

4. **Start MongoDB**:
```bash
# Windows
mongod

# Linux/Mac
sudo systemctl start mongod
```

## 🖥️ Running the Server

### Option 1: Stdio Mode (for MCP clients like Kiro)
```bash
python server.py
```
- Best for: Desktop MCP clients, CLI integration
- Transport: Standard input/output (stdio)
- Connection: Direct process communication

### Option 2: HTTP/SSE Mode (for web clients)
```bash
python mcp_sse_server.py
```
- Best for: Web applications, REST API clients
- Transport: Server-Sent Events (SSE) over HTTP
- URL: `http://localhost:8000`
- MCP Endpoint: `http://localhost:8000/sse`

## 🔧 Available MCP Tools

### Basic CRUD Tools
| Tool | Description | Parameters |
|------|-------------|------------|
| `create_user` | Create a new user | `name: str, email: str, age?: int` |
| `get_all_users` | Retrieve all users | None |
| `get_user_by_id` | Get specific user by ID | `user_id: str` |
| `update_user` | Update user information | `user_id: str, name?: str, email?: str, age?: int` |
| `delete_user` | Delete user | `user_id: str` |
| `search_users_by_name` | Search users by name | `name: str` |

### AI-Powered Tools (PydanticAI)
| Tool | Description | Parameters |
|------|-------------|------------|
| `ai_user_assistant` | Natural language user management | `prompt: str` |
| `ai_create_user_smart` | Smart user creation with AI validation | `name: str, email: str, age?: int` |
| `ai_get_all_users_smart` | Get users with AI insights | None |
| `ai_search_users_smart` | Intelligent search with suggestions | `search_term: str, field?: str` |
| `ai_get_user_insights` | Database analytics and insights | None |

## 💡 Usage Examples

### Stdio Mode (server.py)
When running `server.py`, the MCP server connects to clients via stdio. Use with MCP-compatible clients like Kiro.

### HTTP/SSE Mode (mcp_sse_server.py)
When running `mcp_sse_server.py`, you can access the server via HTTP:

**Connect MCP client to SSE endpoint**:
```
http://localhost:8000/sse
```

**Note**: The FastMCP SSE endpoint provides MCP protocol communication over HTTP Server-Sent Events.

### Natural Language Examples (AI Assistant)

```python
# Example prompts for ai_user_assistant:
"Create a new user John Doe with email john@example.com age 30"
"Show me all users"
"Search for users with gmail"
"Find user named Sarah"
"Get insights about the database"
"Analyze user demographics"
```

## 📁 Project Structure

```
├── app/
│   ├── main.py              # FastMCP app entry point
│   ├── models.py            # User validation functions
│   ├── database.py          # MongoDB connection
│   ├── routes.py            # MCP tools definition
│   └── pydantic_agent.py    # PydanticAI agent implementation
├── server.py                # Stdio MCP server
├── mcp_sse_server.py        # HTTP/SSE MCP server
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables (create this)
└── README.md               # This file
```

## 🤖 PydanticAI Integration

This project uses **PydanticAI** to provide intelligent, AI-powered user management capabilities:

- **Smart Validation**: AI validates user data before creation
- **Duplicate Detection**: Automatically detects and prevents duplicate entries
- **Natural Language Processing**: Understands commands in plain  English
- **Context-Aware Responses**: Provides helpful suggestions and insights
- **Analytics**: Generates database insights and statistics

### How It Works

1. **User sends natural language prompt** → `ai_user_assistant("create user...")`
2. **PydanticAI parses the intent** → Identifies action and extracts parameters
3. **Agent performs action** → Calls appropriate CRUD function
4. **AI enhances response** → Adds insights, suggestions, and validation
5. **Structured output** → Returns formatted, user-friendly results

## 🔐 Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `MONGODB_URL` | MongoDB connection URL | Yes | `mongodb://localhost:27017` |
| `DATABASE_NAME` | Database name | Yes | `userdb` |
| `OPENAI_API_KEY` | OpenAI API key for AI features | No* | None |

*Required for AI-powered features, optional for basic CRUD

## 🧪 Testing

The server includes validation and tests for all CRUD operations. MongoDB connection and basic operations are validated on startup.

## 🌐 Use Cases

- **AI Chatbots**: Integrate with chatbots for natural language user management
- **Admin Dashboards**: Provide intelligent user administration interfaces
- **Data Analysis**: Get AI-powered insights about your user base
- **Automation**: Automate user management tasks with natural language
- **CLI Tools**: Build command-line tools with MCP integration

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.

## 📧 Contact

For questions or support, please open an issue on GitHub.