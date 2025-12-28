"""
Simple AI Agent for intelligent user management using OpenAI directly
"""

import os
import json
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from .database import user_collection
from .models import validate_user_data
from bson import ObjectId

# Pydantic models for structured data
class User(BaseModel):
    id: str = Field(description="Unique user identifier")
    name: str = Field(description="User's full name")
    email: str = Field(description="User's email address")
    age: Optional[int] = Field(description="User's age", default=None)

class UserCreate(BaseModel):
    name: str = Field(description="User's full name")
    email: str = Field(description="User's email address")
    age: Optional[int] = Field(description="User's age", default=None)

class UserUpdate(BaseModel):
    name: Optional[str] = Field(description="Updated name", default=None)
    email: Optional[str] = Field(description="Updated email", default=None)
    age: Optional[int] = Field(description="Updated age", default=None)

class UserQuery(BaseModel):
    search_term: str = Field(description="Search term for finding users")
    field: Optional[str] = Field(description="Specific field to search in", default="name")

# Simple AI Assistant using OpenAI
class SimpleAIAssistant:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.has_openai = bool(self.api_key)
        
    def user_to_dict(self, user_doc) -> Dict[str, Any]:
        """Convert MongoDB document to dictionary"""
        if user_doc:
            user_doc["id"] = str(user_doc["_id"])
            del user_doc["_id"]
            return user_doc
        return None
    
    def get_ai_response(self, prompt: str, context: str = "") -> str:
        """Get AI response using OpenAI or fallback to rule-based responses"""
        if not self.has_openai:
            return self._fallback_response(prompt, context)
        
        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key)
            
            system_prompt = f"""
            You are an intelligent user management assistant. You help manage a user database with CRUD operations.
            
            Current context: {context}
            
            You can help with:
            - Creating users with validation
            - Finding and retrieving user information
            - Updating user details intelligently
            - Deleting users safely
            - Searching and filtering users
            - Providing insights about user data
            
            Always be helpful and provide clear, actionable responses.
            """
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"AI Assistant temporarily unavailable: {str(e)}. Using basic response."
    
    def _fallback_response(self, prompt: str, context: str) -> str:
        """Fallback responses when OpenAI is not available"""
        prompt_lower = prompt.lower()
        
        if "create" in prompt_lower and "user" in prompt_lower:
            return "To create a user, I need a name and email address. Age is optional. I'll check for duplicates and validate the data."
        
        elif "show" in prompt_lower or "list" in prompt_lower or "all users" in prompt_lower:
            return "I'll retrieve all users from the database and show you their details including names, emails, and ages."
        
        elif "search" in prompt_lower or "find" in prompt_lower:
            return "I can search for users by name, email, or age. Just tell me what you're looking for."
        
        elif "update" in prompt_lower:
            return "To update a user, I need their ID and the fields you want to change. I'll validate the changes and check for conflicts."
        
        elif "delete" in prompt_lower:
            return "I can delete a user by their ID. I'll confirm the user exists before deletion."
        
        elif "insight" in prompt_lower or "analyz" in prompt_lower:
            return "I can analyze your user database to provide insights about demographics, age distribution, and patterns."
        
        else:
            return f"I understand you want help with: {prompt}. I can assist with user management tasks like creating, reading, updating, deleting, and searching users."

# Global assistant instance
ai_assistant = SimpleAIAssistant()

def create_user_intelligent(name: str, email: str, age: Optional[int] = None) -> str:
    """Create a new user with AI validation and suggestions"""
    try:
        # Validate the data
        validated_data = validate_user_data(name, email, age)
        
        # Check for duplicates
        existing = user_collection.find_one({"email": email})
        if existing:
            return f"❌ User with email {email} already exists: {existing['name']}. Consider updating instead."
        
        # Create the user
        result = user_collection.insert_one(validated_data)
        new_user = user_collection.find_one({"_id": result.inserted_id})
        user_dict = ai_assistant.user_to_dict(new_user)
        
        context = f"Successfully created user: {user_dict}"
        ai_response = ai_assistant.get_ai_response(f"User {name} was created successfully", context)
        
        return f"✅ {ai_response}\n📋 User details: {user_dict['name']} ({user_dict['email']}) - Age: {user_dict.get('age', 'N/A')} - ID: {user_dict['id']}"
        
    except Exception as e:
        return f"❌ Error creating user: {str(e)}"

def get_all_users_intelligent() -> str:
    """Get all users with intelligent formatting and insights"""
    try:
        users = list(user_collection.find())
        if not users:
            return "📭 No users found in the database. Consider creating some users first."
        
        user_list = []
        total_age = 0
        age_count = 0
        
        for i, user in enumerate(users, 1):
            user_dict = ai_assistant.user_to_dict(user)
            user_list.append(f"{i}. {user_dict['name']} ({user_dict['email']}) - Age: {user_dict.get('age', 'N/A')}")
            
            if user_dict.get('age'):
                total_age += user_dict['age']
                age_count += 1
        
        result = f"👥 Found {len(users)} users:\n" + "\n".join(user_list)
        
        if age_count > 0:
            avg_age = total_age / age_count
            result += f"\n\n📊 Insights: Average age is {avg_age:.1f} years"
        
        context = f"Database has {len(users)} users, average age: {avg_age:.1f}" if age_count > 0 else f"Database has {len(users)} users"
        ai_response = ai_assistant.get_ai_response("Analyze the user database", context)
        
        return result + f"\n\n🤖 AI Insight: {ai_response}"
        
    except Exception as e:
        return f"❌ Error retrieving users: {str(e)}"

def search_users_intelligent(search_term: str, field: str = "name") -> str:
    """Search users with intelligent matching and suggestions"""
    try:
        search_term_lower = search_term.lower()
        
        # Build search query
        if field == "name":
            mongo_query = {"name": {"$regex": search_term, "$options": "i"}}
        elif field == "email":
            mongo_query = {"email": {"$regex": search_term, "$options": "i"}}
        elif field == "age":
            try:
                age_value = int(search_term)
                mongo_query = {"age": age_value}
            except ValueError:
                return f"❌ Invalid age value: {search_term}. Please provide a number."
        else:
            # Search across all fields
            mongo_query = {
                "$or": [
                    {"name": {"$regex": search_term, "$options": "i"}},
                    {"email": {"$regex": search_term, "$options": "i"}}
                ]
            }
        
        users = list(user_collection.find(mongo_query))
        
        if not users:
            # Suggest alternatives
            all_users = list(user_collection.find().limit(5))
            suggestions = [u['name'] for u in all_users]
            return f"🔍 No users found matching '{search_term}' in {field}\n💡 Try searching for: {', '.join(suggestions)}"
        
        result_list = []
        for i, user in enumerate(users, 1):
            user_dict = ai_assistant.user_to_dict(user)
            result_list.append(f"{i}. {user_dict['name']} ({user_dict['email']}) - Age: {user_dict.get('age', 'N/A')}")
        
        context = f"Found {len(users)} users matching '{search_term}'"
        ai_response = ai_assistant.get_ai_response(f"Search results for {search_term}", context)
        
        return f"🔍 Found {len(users)} user(s) matching '{search_term}':\n" + "\n".join(result_list) + f"\n\n🤖 AI Analysis: {ai_response}"
        
    except Exception as e:
        return f"❌ Error searching users: {str(e)}"

def get_user_insights() -> str:
    """Get AI-powered insights about the user database"""
    try:
        users = list(user_collection.find())
        
        if not users:
            return "📭 No users in database to analyze."
        
        # Gather statistics
        total_users = len(users)
        ages = [u.get('age') for u in users if u.get('age')]
        avg_age = sum(ages) / len(ages) if ages else 0
        
        domains = {}
        for user in users:
            domain = user['email'].split('@')[1] if '@' in user['email'] else 'unknown'
            domains[domain] = domains.get(domain, 0) + 1
        
        top_domain = max(domains.items(), key=lambda x: x[1]) if domains else ('none', 0)
        
        stats = {
            'total_users': total_users,
            'avg_age': avg_age,
            'users_with_age': len(ages),
            'top_domain': top_domain[0],
            'domain_count': top_domain[1]
        }
        
        context = f"Database statistics: {json.dumps(stats)}"
        ai_response = ai_assistant.get_ai_response("Provide insights about this user database", context)
        
        result = f"📊 Database Analytics:\n"
        result += f"👥 Total Users: {total_users}\n"
        result += f"🎂 Average Age: {avg_age:.1f} years ({len(ages)} users have age data)\n"
        result += f"📧 Most Common Domain: {top_domain[0]} ({top_domain[1]} users)\n"
        result += f"\n🤖 AI Insights: {ai_response}"
        
        return result
        
    except Exception as e:
        return f"❌ Error analyzing database: {str(e)}"

def run_user_agent(prompt: str) -> str:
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
            suggestions = "\n\n💡 You can ask me to:\n"
            suggestions += "• 'Show all users' or 'List users'\n"
            suggestions += "• 'Create user John Doe john@example.com 25'\n"
            suggestions += "• 'Search for gmail users' or 'Find John'\n"
            suggestions += "• 'Get insights' or 'Analyze database'\n"
            
            return ai_response + suggestions

    except Exception as e:
        return f"❌ Agent error: {str(e)}"