#!/usr/bin/env python3
"""
Improve the search logic in run_user_agent function
"""

def get_improved_run_user_agent():
    """Return the improved run_user_agent function"""
    return '''def run_user_agent(prompt: str) -> str:
    """Run the AI assistant with a user prompt - FIXED: Now synchronous with improved parsing"""
    try:
        # Simple routing based on prompt content
        prompt_lower = prompt.lower()

        # Parse natural language commands
        if any(word in prompt_lower for word in ["create", "add", "new"]) and "user" in prompt_lower:
            # Try to extract user details from natural language
            words = prompt.split()
            name_parts = []
            email = None
            age = None
            
            # Look for email pattern
            for word in words:
                if "@" in word:
                    email = word
                    break
            
            # Look for age (number)
            for word in words:
                if word.isdigit():
                    age = int(word)
                    break
            
            # If we have email, try to create user
            if email:
                # Extract name (words before email or after "create"/"add"/"new")
                try:
                    email_index = words.index(email)
                    name_parts = words[1:email_index]  # Skip first word (create/add/new)
                    name = " ".join(name_parts).strip()
                    
                    if name:
                        return create_user_intelligent(name, email, age)
                    else:
                        return "❌ I need a name to create the user. Try: 'Create user John Doe john@example.com 25'"
                except:
                    return "❌ I couldn't parse the user details. Try: 'Create user [name] [email] [age]'"
            else:
                return "❌ I need an email address to create a user. Try: 'Create user John Doe john@example.com 25'"

        elif any(word in prompt_lower for word in ["show", "list", "all", "get"]) and "user" in prompt_lower:
            return get_all_users_intelligent()

        elif any(word in prompt_lower for word in ["search", "find", "look"]):
            # Improved search parsing
            words = prompt.split()
            search_term = None
            field = "name"  # default field
            
            # Look for specific patterns
            if "gmail" in prompt_lower:
                search_term = "gmail.com"
                field = "email"
            elif "yahoo" in prompt_lower:
                search_term = "yahoo.com"
                field = "email"
            elif "hotmail" in prompt_lower:
                search_term = "hotmail.com"
                field = "email"
            elif "@" in prompt:
                # Looking for specific email domain
                for word in words:
                    if "@" in word:
                        search_term = word.split("@")[1] if "@" in word else word
                        field = "email"
                        break
            else:
                # Extract search term after keywords
                for i, word in enumerate(words):
                    if word.lower() in ["search", "find", "look", "for"]:
                        if i + 1 < len(words):
                            search_term = " ".join(words[i+1:])
                            break
                
                # If no search term found, try to get the last few words
                if not search_term:
                    # Remove common words and take the rest
                    filtered_words = [w for w in words if w.lower() not in ["search", "find", "look", "for", "users", "user", "me", "all"]]
                    if filtered_words:
                        search_term = " ".join(filtered_words)
            
            if search_term:
                return search_users_intelligent(search_term, field)
            else:
                return "❌ What would you like to search for? Try: 'Search for John' or 'Find gmail users'"

        elif any(word in prompt_lower for word in ["insight", "analyz", "stats", "report"]):
            return get_user_insights()

        elif any(word in prompt_lower for word in ["delete", "remove"]) and "user" in prompt_lower:
            return "❌ For safety, user deletion requires the specific delete_user function with a user ID."

        elif any(word in prompt_lower for word in ["update", "edit", "modify"]) and "user" in prompt_lower:
            return "❌ For safety, user updates require the specific update_user function with a user ID and new values."

        else:
            # General AI response
            context = f"User database with {user_collection.count_documents({})} users"
            ai_response = ai_assistant.get_ai_response(prompt, context)
            
            # Add helpful suggestions
            suggestions = "\\n\\n💡 You can ask me to:\\n"
            suggestions += "• 'Show all users' or 'List users'\\n"
            suggestions += "• 'Create user John Doe john@example.com 25'\\n"
            suggestions += "• 'Search for gmail users' or 'Find John'\\n"
            suggestions += "• 'Get insights' or 'Analyze database'\\n"
            
            return ai_response + suggestions

    except Exception as e:
        return f"❌ Agent error: {str(e)}"'''

def apply_search_fix():
    """Apply the improved search logic"""
    import os
    
    file_path = "../new folder/app/pydantic_agent.py"
    
    print("🔧 Improving search logic in run_user_agent function...")
    
    # Read the current file
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the start and end of the run_user_agent function
    start_marker = "def run_user_agent(prompt: str) -> str:"
    end_marker = "def "  # Next function definition
    
    start_index = content.find(start_marker)
    if start_index == -1:
        print("❌ Could not find run_user_agent function")
        return
    
    # Find the end of the function (next function definition or end of file)
    temp_content = content[start_index:]
    lines = temp_content.split('\n')
    
    function_lines = [lines[0]]  # Include the def line
    indent_level = None
    
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "":
            function_lines.append(line)
            continue
            
        # Determine indent level from first non-empty line
        if indent_level is None and line.strip():
            indent_level = len(line) - len(line.lstrip())
        
        # If we hit a line with same or less indentation that starts with def/class, we're done
        if (line.strip().startswith('def ') or line.strip().startswith('class ')) and len(line) - len(line.lstrip()) <= 0:
            break
            
        function_lines.append(line)
    
    # Replace the old function with the new one
    old_function = '\n'.join(function_lines)
    new_function = get_improved_run_user_agent()
    
    new_content = content.replace(old_function, new_function)
    
    # Write the updated content
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Improved search logic applied successfully!")
    print("✅ Now supports: 'search for gmail users', 'find yahoo users', etc.")
    print("🔄 Please restart your WebSocket server to apply changes")

if __name__ == "__main__":
    apply_search_fix()