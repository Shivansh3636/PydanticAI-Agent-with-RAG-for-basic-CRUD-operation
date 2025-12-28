#!/usr/bin/env python3
"""
Fix for the async event loop issue in the MCP server
Run this script to patch the pydantic_agent.py file
"""

import os
import shutil

def fix_async_issue():
    """Fix the async event loop issue in pydantic_agent.py"""
    
    # Path to the file that needs fixing
    file_path = "../new folder/app/pydantic_agent.py"
    backup_path = "../new folder/app/pydantic_agent.py.backup"
    
    print("🔧 Fixing async event loop issue in MCP server...")
    
    # Create backup if it doesn't exist
    if not os.path.exists(backup_path):
        shutil.copy2(file_path, backup_path)
        print(f"✅ Created backup: {backup_path}")
    
    # Read the current file
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix 1: Remove 'async' from run_user_agent function definition
    content = content.replace(
        'async def run_user_agent(prompt: str) -> str:',
        'def run_user_agent(prompt: str) -> str:'
    )
    
    # Fix 2: Update the docstring
    content = content.replace(
        '"""Run the AI assistant with a user prompt"""',
        '"""Run the AI assistant with a user prompt - FIXED: Now synchronous"""'
    )
    
    # Write the fixed content back
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Fixed async issue in pydantic_agent.py")
    print("✅ The run_user_agent function is now synchronous")
    
    # Also fix the routes.py file to remove the asyncio event loop handling
    routes_path = "../new folder/app/routes.py"
    routes_backup = "../new folder/app/routes.py.backup"
    
    # Create backup
    if not os.path.exists(routes_backup):
        shutil.copy2(routes_path, routes_backup)
        print(f"✅ Created backup: {routes_backup}")
    
    # Read routes file
    with open(routes_path, 'r', encoding='utf-8') as f:
        routes_content = f.read()
    
    # Fix the ai_user_assistant function to call run_user_agent directly
    old_function = '''    @mcp.tool()
    def ai_user_assistant(prompt: str) -> str:
        """AI-powered user management assistant - ask anything about users in natural language"""
        try:
            # Run the async function in a sync context
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(run_user_agent(prompt))
                return result
            finally:
                loop.close()
        except Exception as e:
            return f"❌ AI Assistant error: {str(e)}"'''
    
    new_function = '''    @mcp.tool()
    def ai_user_assistant(prompt: str) -> str:
        """AI-powered user management assistant - ask anything about users in natural language"""
        try:
            # Call the synchronous function directly
            result = run_user_agent(prompt)
            return result
        except Exception as e:
            return f"❌ AI Assistant error: {str(e)}"'''
    
    routes_content = routes_content.replace(old_function, new_function)
    
    # Remove the asyncio import since we don't need it anymore
    routes_content = routes_content.replace('import asyncio\n', '')
    
    # Write the fixed routes file
    with open(routes_path, 'w', encoding='utf-8') as f:
        f.write(routes_content)
    
    print("✅ Fixed routes.py to call synchronous function")
    print("✅ Removed asyncio event loop handling")
    
    print("\n🎉 All fixes applied successfully!")
    print("🔄 Please restart your MCP server to apply the changes")
    print("💡 The AI assistant should now work without async errors")

if __name__ == "__main__":
    fix_async_issue()