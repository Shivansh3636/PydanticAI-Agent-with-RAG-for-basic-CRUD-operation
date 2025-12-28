#!/usr/bin/env python3
"""
FastMCP User CRUD Server
Run this script to start the MCP server
"""

import asyncio
from app.routes import mcp

def main():
    """Main entry point for the MCP server"""
    print("Starting FastMCP User CRUD Server...")
    try:
        mcp.run()
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Server error: {e}")

if __name__ == "__main__":
    main()