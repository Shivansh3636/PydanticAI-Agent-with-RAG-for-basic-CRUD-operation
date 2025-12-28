#!/usr/bin/env python3
"""
FastMCP User CRUD Server with Pydantic AI Agent
Standalone server script
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.routes import get_mcp_server

def main():
    """Main entry point for the MCP server"""
    print("[INFO] Starting FastMCP User CRUD Server with Pydantic AI...")
    print("[INFO] Available tools:")
    print("  Basic CRUD:")
    print("    - create_user(name, email, age?)")
    print("    - get_all_users()")
    print("    - get_user_by_id(user_id)")
    print("    - update_user(user_id, name?, email?, age?)")
    print("    - delete_user(user_id)")
    print("    - search_users_by_name(name)")
    print("  AI-Powered:")
    print("    - ai_user_assistant(prompt) - Natural language user management")
    print("    - ai_create_user_smart(name, email, age?) - Smart user creation")
    print("    - ai_update_user_smart(user_id, name?, email?, age?) - Smart updates")
    print("    - ai_search_users_smart(search_term, field?) - Intelligent search")
    print("    - ai_get_user_insights() - Database analytics and insights")
    print("")
    print("[INFO] Make sure MongoDB is running on localhost:27017")
    print("[INFO] Server ready for MCP connections...")
    print("")
    
    try:
        mcp = get_mcp_server()
        mcp.run()
    except KeyboardInterrupt:
        print("")
        print("[INFO] Server stopped by user")
    except Exception as e:
        print(f"[ERROR] Server error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()