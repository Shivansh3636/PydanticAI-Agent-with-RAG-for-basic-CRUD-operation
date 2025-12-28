#!/usr/bin/env python3
"""
MCP Server with SSE (Server-Sent Events) transport
This provides an alternative to stdio transport for web-based clients.
Exposes both MCP tools and PydanticAI agent via HTTP endpoints.
"""
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.routes import get_mcp_server

def main():
    """Main entry point for the MCP SSE server"""
    print("=" * 60)
    print("🚀 Starting MCP Server with SSE Transport")
    print("=" * 60)
    print("\n📡 Server Information:")
    print(f"  Base URL: http://localhost:8000")
    print(f"  MCP SSE Endpoint: http://localhost:8000/sse")
    print(f"  Health Check: Use HTTP GET to /sse")
    print("\n🔧 Available MCP Tools:")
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
    print("    - ai_get_all_users_smart() - Get users with AI insights")
    print("    - ai_search_users_smart(search_term, field?) - Intelligent search")
    print("    - ai_get_user_insights() - Database analytics")
    print("\n⚠️  Make sure MongoDB is running on localhost:27017")
    print("=" * 60)
    print("\n🌐 Starting server...\n")
    
    try:
        mcp = get_mcp_server()
        # Run with SSE transport on port 8000
        mcp.run(transport="sse", host="0.0.0.0", port=8000)
    except KeyboardInterrupt:
        print("")
        print("[INFO] Server stopped by user")
    except Exception as e:
        print(f"[ERROR] Server error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
