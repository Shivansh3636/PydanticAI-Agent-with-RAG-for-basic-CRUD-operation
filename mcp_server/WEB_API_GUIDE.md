# Web API Server - User CRUD with AI Integration

## 🚀 Server is Running!

**Base URL:** `http://localhost:8000`

Your MCP server has been successfully converted to a REST API web server! You can now connect to it using HTTP requests.

## 📍 Server URLs

- **Main API:** http://localhost:8000
- **Interactive Docs (Swagger):** http://localhost:8000/docs
- **Alternative Docs (Redoc):** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

## 🔌 Using with AI Agents

### Connection String for AI Agents
```
http://localhost:8000
```

Most AI agents can connect to REST APIs. Here's how to configure them:

### For OpenAI Custom GPTs or Assistants
1. Go to your GPT/Assistant configuration
2. Add an "Action" with base URL: `http://localhost:8000`
3. Import the OpenAPI schema from: `http://localhost:8000/openapi.json`

### For LangChain
```python
from langchain.tools import Tool
import requests

def call_api(endpoint, method="GET", data=None):
    url = f"http://localhost:8000{endpoint}"
    if method == "GET":
        response = requests.get(url)
    elif method == "POST":
        response = requests.post(url, json=data)
    return response.json()

# Create tools
get_users_tool = Tool(
    name="GetAllUsers",
    func=lambda x: call_api("/api/users"),
    description="Get all users from the database"
)
```

### For Generic HTTP Clients
Use any HTTP client library (requests, axios, fetch, etc.)

## 📚 API Endpoints

### Basic CRUD Operations

#### 1. Create User
```http
POST http://localhost:8000/api/users
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "age": 30
}
```

#### 2. Get All Users
```http
GET http://localhost:8000/api/users
```

#### 3. Get User by ID
```http
GET http://localhost:8000/api/users/{user_id}
```

#### 4. Update User
```http
PUT http://localhost:8000/api/users/{user_id}
Content-Type: application/json

{
  "name": "Jane Doe",
  "age": 31
}
```

#### 5. Delete User
```http
DELETE http://localhost:8000/api/users/{user_id}
```

#### 6. Search Users by Name
```http
GET http://localhost:8000/api/users/search/John
```

### AI-Powered Endpoints

#### 1. AI Assistant (Natural Language)
```http
POST http://localhost:8000/api/ai/assistant
Content-Type: application/json

{
  "prompt": "Show me all users over 25 years old"
}
```

#### 2. Smart User Creation
```http
POST http://localhost:8000/api/ai/create-smart
Content-Type: application/json

{
  "name": "Alice Smith",
  "email": "alice@example.com",
  "age": 28
}
```

#### 3. Get Users with AI Insights
```http
GET http://localhost:8000/api/ai/users-smart
```

#### 4. AI-Powered Search
```http
POST http://localhost:8000/api/ai/search-smart
Content-Type: application/json

{
  "search_term": "john",
  "field": "name"
}
```

#### 5. Database Insights
```http
GET http://localhost:8000/api/ai/insights
```

## 🧪 Testing Examples

### Using cURL

```bash
# Get all users
curl http://localhost:8000/api/users

# Create a user
curl -X POST http://localhost:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@example.com","age":25}'

# AI Assistant
curl -X POST http://localhost:8000/api/ai/assistant \
  -H "Content-Type: application/json" \
  -d '{"prompt":"How many users are in the database?"}'
```

### Using Python requests

```python
import requests

BASE_URL = "http://localhost:8000"

# Get all users
response = requests.get(f"{BASE_URL}/api/users")
users = response.json()
print(users)

# Create a user
new_user = {
    "name": "Alice Johnson",
    "email": "alice@example.com",
    "age": 30
}
response = requests.post(f"{BASE_URL}/api/users", json=new_user)
created_user = response.json()
print(created_user)

# Use AI assistant
ai_response = requests.post(
    f"{BASE_URL}/api/ai/assistant",
    json={"prompt": "List all users with their emails"}
)
print(ai_response.json()["response"])
```

### Using JavaScript fetch

```javascript
const BASE_URL = "http://localhost:8000";

// Get all users
fetch(`${BASE_URL}/api/users`)
  .then(response => response.json())
  .then(data => console.log(data));

// Create a user
fetch(`${BASE_URL}/api/users`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    name: 'Bob Smith',
    email: 'bob@example.com',
    age: 35
  })
})
  .then(response => response.json())
  .then(data => console.log(data));

// AI Assistant
fetch(`${BASE_URL}/api/ai/assistant`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    prompt: 'Show me the youngest user'
  })
})
  .then(response => response.json())
  .then(data => console.log(data.response));
```

## 🤖 Connecting AI Agents

### Method 1: Using the Interactive Docs
1. Open http://localhost:8000/docs
2. Try out the API endpoints interactively
3. Get the OpenAPI schema for your AI agent

### Method 2: Direct API Integration
Configure your AI agent with these settings:
- **Base URL:** `http://localhost:8000`
- **Authentication:** None (can be added if needed)
- **Content-Type:** `application/json`

### Method 3: For LLM Function Calling
Export the OpenAPI schema:
```bash
curl http://localhost:8000/openapi.json > api_schema.json
```

Then use this schema to configure function calling in your LLM.

## 🔧 Server Management

### Starting the Server
```bash
python web_server.py
```

### Stopping the Server
Press `Ctrl+C` in the terminal

### Changing the Port
Edit `web_server.py` and change the port number:
```python
uvicorn.run(app, host="0.0.0.0", port=8000)  # Change 8000 to your desired port
```

## 🛡️ CORS Configuration

The server is configured to accept requests from any origin (`*`). For production:

1. Edit `web_server.py`
2. Change the CORS configuration:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],  # Specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📊 Response Formats

### Success Response (User)
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "name": "John Doe",
  "email": "john@example.com",
  "age": 30
}
```

### Success Response (List)
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30
  },
  {
    "_id": "507f1f77bcf86cd799439012",
    "name": "Jane Smith",
    "email": "jane@example.com",
    "age": 25
  }
]
```

### AI Response
```json
{
  "response": "I found 2 users in the database..."
}
```

### Error Response
```json
{
  "detail": "User not found"
}
```

## 🚦 Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request (invalid data)
- `404` - Not Found
- `500` - Server Error

## 🌐 Next Steps

1. **Test the API:** Visit http://localhost:8000/docs to try it out
2. **Connect your AI agent:** Use the base URL and endpoints above
3. **Check health:** Visit http://localhost:8000/health to verify MongoDB connection
4. **View examples:** Use the interactive docs at http://localhost:8000/docs

## 📝 Notes

- MongoDB must be running on `localhost:27017`
- Server runs on `0.0.0.0:8000` (accessible from network)
- All endpoints support JSON request/response format
- CORS is enabled for all origins (configure for production use)

## 🆘 Troubleshooting

### Server won't start
- Check if port 8000 is already in use
- Ensure MongoDB is running: `mongod`
- Check firewall settings

### Can't connect from AI agent
- Make sure the server is accessible from the network
- Check CORS settings
- Verify the base URL is correct

### Database errors
- Ensure MongoDB is running on localhost:27017
- Check MongoDB connection in .env file
- Verify database permissions

---

**Enjoy your REST API server!** 🎉
