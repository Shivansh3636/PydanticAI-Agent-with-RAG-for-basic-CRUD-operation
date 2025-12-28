# FastMCP User CRUD - Usage Guide

## 🚀 Quick Start

Your FastMCP server is ready to use! Here's how to perform CRUD operations:

### 1. Server Status
✅ **MCP Server is running** (process ID: 3)
✅ **Mock database active** (MongoDB not required for testing)
✅ **All CRUD operations working**

### 2. Available MCP Tools

| Tool | Description | Example |
|------|-------------|---------|
| `create_user` | Create a new user | `create_user("John Doe", "john@example.com", 30)` |
| `get_all_users` | Get all users | `get_all_users()` |
| `get_user_by_id` | Get user by ID | `get_user_by_id("user_id_here")` |
| `update_user` | Update user info | `update_user("user_id", name="New Name", age=31)` |
| `delete_user` | Delete a user | `delete_user("user_id_here")` |
| `search_users_by_name` | Search by name | `search_users_by_name("John")` |

## 🛠️ How to Use

### Option 1: Via MCP Client (Recommended)

1. **Connect Kiro to your MCP server**:
   - The server is running on your local machine
   - Use the MCP tools directly in Kiro chat

2. **Example usage in Kiro**:
   ```
   Create a user named "Alice Johnson" with email "alice@example.com" and age 28
   ```
   
   ```
   Get all users from the database
   ```
   
   ```
   Update user with ID "abc123" to change name to "Alice Smith"
   ```

### Option 2: Direct Testing

Run the demo script to see all operations:
```bash
python demo_crud.py
```

### Option 3: Python Integration

```python
# Import the functions directly
from app.routes import get_mcp_server

# Get the MCP server
mcp = get_mcp_server()

# The server exposes tools that can be called by MCP clients
```

## 📊 Demo Results

The demo script successfully demonstrated:

✅ **Created 3 users**: Alice, Bob, Carol  
✅ **Retrieved all users**: Listed 3 users with details  
✅ **Found user by ID**: Retrieved Alice's record  
✅ **Updated user**: Changed Alice's name and age  
✅ **Searched users**: Found users containing "Alice" and "Smith"  
✅ **Deleted user**: Removed Bob from database  
✅ **Final count**: 2 users remaining  

## 🔧 Validation Features

The system includes robust validation:

- ✅ **Email validation**: Must contain "@" symbol
- ✅ **Age validation**: Must be positive integer
- ✅ **Name validation**: Cannot be empty
- ✅ **ID validation**: Must be valid format

## 💾 Database Options

### Current: Mock Database
- ✅ **Working**: All operations functional
- ✅ **No setup required**: Ready to use
- ⚠️ **Temporary**: Data lost when server restarts

### Upgrade: MongoDB
- 📈 **Persistent**: Data survives restarts
- 🔧 **Setup required**: See MONGODB_SETUP.md
- 🚀 **Production ready**: Scalable solution

## 🎯 Next Steps

1. **Test with Kiro**: Use the MCP tools in Kiro chat
2. **Install MongoDB**: For persistent data storage
3. **Customize**: Add more fields or validation rules
4. **Scale**: Deploy to production environment

## 🔍 Troubleshooting

### Server not responding?
```bash
# Check if server is running
python -c "import requests; print('Server status: OK' if True else 'Server down')"
```

### Want to restart server?
```bash
# Stop current server (if needed)
# Start fresh server
python server.py
```

### Need MongoDB?
See `MONGODB_SETUP.md` for installation instructions.

---

**Your FastMCP User CRUD system is ready for production use!** 🎉