# PydanticAI Agent with RAG for Basic CRUD Operations

A comprehensive full-stack AI-powered user management system featuring:
- **MCP Server**: FastMCP server with PydanticAI integration for intelligent CRUD operations
- **WebSocket Server**: Real-time communication bridge for MCP servers with web clients

## 🌟 Key Features

### MCP Server (`mcp_server/`)
- **AI-Powered CRUD Operations**: Natural language user management
- **Smart Validation**: PydanticAI-based duplicate detection and data validation
- **MongoDB Integration**: Persistent data storage
- **Multiple Transport Modes**: Stdio and HTTP/SSE support
- **Intelligent Search**: Context-aware user search with AI suggestions
- **Analytics & Insights**: AI-powered database analytics

### WebSocket Server (`websocket/`)
- **Real-Time Communication**: WebSocket server for live client connections
- **RAG (Retrieval Augmented Generation)**: LlamaIndex-based document Q&A system
- **Image Processing**: Vision-capable AI for extracting user info from images
- **FastAPI Backend**: High-performance async API server
- **Web Interface**: Interactive HTML clients for testing

## 📋 Prerequisites

- **Python**: 3.8 or higher
- **Node.js**: 14.x or higher (for WebSocket server)
- **MongoDB**: Running instance on localhost:27017
- **API Keys**: OpenRouter or OpenAI API key (instructions below)

## 🔑 API Key Setup

### OpenRouter API Key (Recommended for `websocket/`)
1. Visit [OpenRouter](https://openrouter.ai/)
2. Sign up for a free account
3. Navigate to **API Keys** section
4. Create a new API key
5. Copy the key (starts with `sk-or-v1-...`)
6. Add to your `.env` file in the `websocket/` folder

### OpenAI API Key (For `mcp_server/`)
1. Visit [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Go to **API Keys** section
4. Create a new secret key
5. Copy the key (starts with `sk-...`)
6. Add to your `.env` file in the `mcp_server/` folder

## 🚀 Installation

1. **Clone the repository**:
```bash
git clone https://github.com/Shivansh3636/PydanticAI-Agent-with-RAG-for-basic-CRUD-operation.git
cd PydanticAI-Agent-with-RAG-for-basic-CRUD-operation
```

2. **Install dependencies**:
```bash
# Install all Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies for WebSocket server
cd websocket
npm install
cd ..
```

3. **Configure environment variables**:

**For `mcp_server/.env`**:
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=userdb
OPENAI_API_KEY=your_openai_api_key_here
```

**For `websocket/.env`**:
```env
# OpenRouter API Key for DeepSeek V3.1 or other models
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Model to use
MODEL_NAME=DeepSeek V3.1
```

4. **Start MongoDB**:
```bash
# Windows
mongod

# Linux/Mac
sudo systemctl start mongod
```

## 🖥️ Running the Servers

### MCP Server

**Option 1: Stdio Mode** (for MCP clients like Kiro)
```bash
cd mcp_server
python server.py
```

**Option 2: HTTP/SSE Mode** (for web clients)
```bash
cd mcp_server
python mcp_sse_server.py
```
- Access at: `http://localhost:8000`
- MCP Endpoint: `http://localhost:8000/sse`

### WebSocket Server

**Start the WebSocket bridge**:
```bash
cd websocket
npm start
```
- WebSocket: `ws://localhost:8080`
- HTTP Health Check: `http://localhost:3000`

**Start the Python FastAPI server**:
```bash
cd websocket
python fastapi_websocket_server.py
# or
python web_server.py
```
- Access at: `http://localhost:8000`

**Test the interface**:
- Open `test-client.html` in your browser for chat interface
- Open `upload_image.html` for image-based user creation

## 🔧 Available Tools & Features

### MCP Server Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `create_user` | Create a new user | `name: str, email: str, age?: int` |
| `get_all_users` | Retrieve all users | None |
| `get_user_by_id` | Get specific user by ID | `user_id: str` |
| `update_user` | Update user information | `user_id: str, name?: str, email?: str, age?: int` |
| `delete_user` | Delete user | `user_id: str` |
| `search_users_by_name` | Search users by name | `name: str` |
| `ai_user_assistant` | Natural language user management | `prompt: str` |
| `ai_create_user_smart` | Smart user creation with AI validation | `name: str, email: str, age?: int` |
| `ai_search_users_smart` | Intelligent search with suggestions | `search_term: str, field?: str` |
| `ai_get_user_insights` | Database analytics and insights | None |

### WebSocket Server Features

- **Real-time Chat**: Interactive chat interface with AI assistant
- **RAG System**: Document-based Q&A using LlamaIndex
- **Image Upload**: Extract user info from images using GPT-4 Vision
- **CRUD Operations**: Full user management via WebSocket
- **Health Monitoring**: Real-time server status and connection monitoring

## 💡 Usage Examples

### Natural Language Commands (MCP Server)
```
"Create a new user John Doe with email john@example.com age 30"
"Show me all users"
"Search for users with gmail"
"Get insights about the database"
```

### WebSocket Chat Interface
1. Open `websocket/test-client.html`
2. Type natural language commands:
   - "Create user Alice with email alice@test.com"
   - "Show all users"
   - "Delete user with ID 123abc"

### RAG Feature
1. Initialize RAG: Click "Initialize RAG" button
2. Query documents: Ask questions about indexed documents
3. Example: "What is Alice's email?" or "Tell me about the users"

### Image-Based User Creation
1. Open `websocket/upload_image.html`
2. Upload an image containing user information
3. AI extracts name, email, and age automatically
4. User is created in the database

## 📁 Project Structure

```
├── mcp_server/                  # FastMCP Server
│   ├── app/
│   │   ├── main.py             # FastMCP app entry
│   │   ├── models.py           # User validation
│   │   ├── database.py         # MongoDB connection
│   │   ├── routes.py           # MCP tools
│   │   └── pydantic_agent.py   # PydanticAI agent
│   ├── server.py               # Stdio server
│   ├── mcp_sse_server.py       # HTTP/SSE server
│   └── README.md               # MCP server docs
│
├── websocket/                   # WebSocket Server
│   ├── server.js               # WebSocket bridge
│   ├── fastapi_websocket_server.py  # Main FastAPI server
│   ├── web_server.py           # Alternative server
│   ├── rag_module.py           # RAG implementation
│   ├── test-client.html        # Chat interface
│   ├── upload_image.html       # Image upload UI
│   ├── user_documents.txt      # Sample documents for RAG
│   └── README.md               # WebSocket server docs
│
├── README.md                    # This file
└── requirements.txt             # Combined Python dependencies
```

## 🤖 AI Integration

### PydanticAI (MCP Server)
- Smart validation and duplicate detection
- Natural language processing for commands
- Context-aware responses and suggestions
- Analytics and database insights

### LlamaIndex RAG (WebSocket Server)
- Document indexing and embedding
- Semantic search capabilities
- Question-answering over documents
- Integration with OpenAI embeddings

### Vision AI (WebSocket Server)
- Image-to-text extraction
- Structured data parsing from images
- Automatic user creation from image data

## 🔐 Environment Variables Reference

### MCP Server (`.env` in `mcp_server/`)
| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `MONGODB_URL` | MongoDB connection URL | Yes | `mongodb://localhost:27017` |
| `DATABASE_NAME` | Database name | Yes | `userdb` |
| `OPENAI_API_KEY` | OpenAI API key | Yes | None |

### WebSocket Server (`.env` in `websocket/`)
| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `OPENROUTER_API_KEY` | OpenRouter API key | Yes | None |
| `MODEL_NAME` | AI model to use | No | `DeepSeek V3.1` |

## 🧪 Testing

1. **Test MCP Server**:
   - Run `server.py` and connect with an MCP client
   - Use Kiro or similar MCP-compatible applications

2. **Test WebSocket Server**:
   - Open `test-client.html` in browser
   - Try chat commands and RAG queries
   - Test image upload feature

3. **Test Database Connection**:
   - Both servers validate MongoDB connection on startup
   - Check console logs for connection status

## 🌐 Use Cases

- **AI Chatbots**: Natural language user management
- **Admin Dashboards**: Intelligent user administration
- **Data Analysis**: AI-powered insights and analytics
- **Document Q&A**: RAG-based knowledge retrieval
- **Image Processing**: Extract user data from images
- **Real-time Applications**: WebSocket-based live updates

## 📚 Additional Documentation

- `mcp_server/README.md` - Detailed MCP server documentation
- `mcp_server/QUICK_START.md` - Quick start guide for MCP server
- `websocket/README.md` - WebSocket server documentation
- `websocket/RAG_FEATURE_README.md` - RAG feature guide
- `websocket/QUICK_START.md` - WebSocket quick start

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

## 🚀 Quick Start Commands

```bash
# Clone and install
git clone https://github.com/Shivansh3636/PydanticAI-Agent-with-RAG-for-basic-CRUD-operation.git
cd PydanticAI-Agent-with-RAG-for-basic-CRUD-operation
pip install -r requirements.txt
cd websocket && npm install && cd ..

# Configure .env files in both mcp_server/ and websocket/

# Start MongoDB
mongod

# Terminal 1: MCP Server
cd mcp_server && python server.py

# Terminal 2: WebSocket Server (Node.js)
cd websocket && npm start

# Terminal 3: FastAPI Server
cd websocket && python fastapi_websocket_server.py

# Open browser: http://localhost:8000 or websocket/test-client.html
```
