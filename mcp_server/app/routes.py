from fastmcp import FastMCP
from typing import List, Optional
from bson import ObjectId
from .models import validate_user_data
from .database import user_collection
from .pydantic_agent import (
    run_user_agent, UserCreate, UserUpdate, UserQuery,
    create_user_intelligent, get_all_users_intelligent, 
    search_users_intelligent, get_user_insights
)

# Initialize FastMCP server
def create_mcp_server():
    """Create and configure the FastMCP server"""
    mcp = FastMCP("User CRUD MCP Server with AI Assistant")
    
    # Helper function to convert MongoDB document to dict
    def user_helper(user) -> dict:
        if user:
            user["_id"] = str(user["_id"])
            return user
        return None

    # Original CRUD tools (kept for compatibility)
    @mcp.tool()
    def create_user(name: str, email: str, age: Optional[int] = None) -> dict:
        """Create a new user with name, email, and optional age"""
        user_data = validate_user_data(name, email, age)
        
        result = user_collection.insert_one(user_data)
        new_user = user_collection.find_one({"_id": result.inserted_id})
        return user_helper(new_user)

    @mcp.tool()
    def get_all_users() -> List[dict]:
        """Get all users from the database"""
        users = []
        for user in user_collection.find():
            users.append(user_helper(user))
        return users

    @mcp.tool()
    def get_user_by_id(user_id: str) -> dict:
        """Get a user by their ID"""
        if not ObjectId.is_valid(user_id):
            raise ValueError("Invalid user ID format")
        
        user = user_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise ValueError("User not found")
        
        return user_helper(user)

    @mcp.tool()
    def update_user(user_id: str, name: Optional[str] = None, email: Optional[str] = None, age: Optional[int] = None) -> dict:
        """Update a user's information"""
        if not ObjectId.is_valid(user_id):
            raise ValueError("Invalid user ID format")
        
        update_data = {}
        if name is not None:
            if not name or not isinstance(name, str):
                raise ValueError("Name must be a non-empty string")
            update_data["name"] = name.strip()
        if email is not None:
            if not email or not isinstance(email, str) or "@" not in email:
                raise ValueError("Email must be a valid email address")
            update_data["email"] = email.strip()
        if age is not None:
            if not isinstance(age, int) or age < 0:
                raise ValueError("Age must be a positive integer")
            update_data["age"] = age
        
        if not update_data:
            raise ValueError("No update data provided")
        
        result = user_collection.update_one(
            {"_id": ObjectId(user_id)}, 
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise ValueError("User not found")
        
        updated_user = user_collection.find_one({"_id": ObjectId(user_id)})
        return user_helper(updated_user)

    @mcp.tool()
    def delete_user(user_id: str) -> dict:
        """Delete a user by their ID"""
        if not ObjectId.is_valid(user_id):
            raise ValueError("Invalid user ID format")
        
        result = user_collection.delete_one({"_id": ObjectId(user_id)})
        
        if result.deleted_count == 0:
            raise ValueError("User not found")
        
        return {"message": "User deleted successfully", "user_id": user_id}

    @mcp.tool()
    def search_users_by_name(name: str) -> List[dict]:
        """Search users by name (case-insensitive partial match)"""
        users = []
        for user in user_collection.find({"name": {"$regex": name, "$options": "i"}}):
            users.append(user_helper(user))
        return users

    # New AI-powered tools
    @mcp.tool()
    def ai_user_assistant(prompt: str) -> str:
        """AI-powered user management assistant - ask anything about users in natural language"""
        try:
            # Call the synchronous function directly
            result = run_user_agent(prompt)
            return result
        except Exception as e:
            return f"❌ AI Assistant error: {str(e)}"

    @mcp.tool()
    def ai_create_user_smart(name: str, email: str, age: Optional[int] = None) -> str:
        """Create user with AI validation and duplicate checking"""
        try:
            result = create_user_intelligent(name, email, age)
            return result
        except Exception as e:
            return f"❌ Smart create error: {str(e)}"

    @mcp.tool()
    def ai_get_all_users_smart() -> str:
        """Get all users with AI insights and analysis"""
        try:
            result = get_all_users_intelligent()
            return result
        except Exception as e:
            return f"❌ Smart get users error: {str(e)}"

    @mcp.tool()
    def ai_search_users_smart(search_term: str, field: Optional[str] = None) -> str:
        """Search users with AI-powered matching and suggestions"""
        try:
            result = search_users_intelligent(search_term, field or "name")
            return result
        except Exception as e:
            return f"❌ Smart search error: {str(e)}"

    @mcp.tool()
    def ai_get_user_insights() -> str:
        """Get AI-powered insights about your user database"""
        try:
            result = get_user_insights()
            return result
        except Exception as e:
            return f"❌ Insights error: {str(e)}"
    
    return mcp

# Create the server instance only when needed
mcp = None

def get_mcp_server():
    """Get or create the MCP server instance"""
    global mcp
    if mcp is None:
        mcp = create_mcp_server()
    return mcp