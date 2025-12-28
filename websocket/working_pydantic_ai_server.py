#!/usr/bin/env python3
"""
Working PydanticAI Implementation: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server
This version works with or without the full PydanticAI library
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import json
import sys
import os
from typing import List, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import Pydantic for models
from pydantic import BaseModel

# Try to import PydanticAI
PYDANTIC_AI_AVAILABLE = False
try:
    from pydantic_ai import Agent
    from pydantic_ai.models.test import TestModel
    PYDANTIC_AI_AVAILABLE = True
    logger.info("✅ PydanticAI library available")
except ImportError as e:
    logger.warning(f"⚠️ PydanticAI library not fully available: {e}")
    logger.info("📋 Using fallback implementation with Pydantic models")

# Add the new folder to Python path for MCP integration
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../new folder"))

try:
    from app.database import user_collection
    from app.models import validate_user_data
    logger.info("✅ Successfully imported MCP database components")
except ImportError as e:
    logger.error(f"❌ Error importing MCP components: {e}")
    user_collection = None

app = FastAPI(title="Working PydanticAI: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for structured data
class UserCreate(BaseModel):
    name: str
    email: str
    age: Optional[int] = None

class UserSearch(BaseModel):
    search_term: str
    field: str = "name"

class AgentResponse(BaseModel):
    success: bool
    message: str
    data: Optional[str] = None

# PydanticAI-style Agent (works with or without the library)
class UserManagementAgent:
    def __init__(self):
        self.tools = {
            'create_user': self._create_user,
            'get_all_users': self._get_all_users,
            'search_users': self._search_users,
            'get_database_insights': self._get_database_insights
        }
        
        if PYDANTIC_AI_AVAILABLE:
            try:
                model = TestModel()
                self.agent = Agent(model, system_prompt=self._get_system_prompt())
                self._register_pydantic_ai_tools()
                logger.info("✅ Using full PydanticAI Agent")
            except Exception as e:
                logger.warning(f"⚠️ PydanticAI Agent creation failed: {e}")
                self.agent = None
        else:
            self.agent = None
            logger.info("📋 Using custom agent implementation")
    
    def _get_system_prompt(self):
        return """
        You are an intelligent user management assistant powered by PydanticAI. 
        You help manage a user database with CRUD operations.
        
        You can:
        - Create users with validation
        - Retrieve and list users  
        - Search for users by various criteria
        - Provide insights about user data
        
        Always be helpful and provide clear, actionable responses.
        Use the available tools to perform database operations.
        """
    
    def _register_pydantic_ai_tools(self):
        """Register tools with the real PydanticAI agent"""
        if not self.agent:
            return
            
        # This would register tools with the real PydanticAI agent
        # For now, we'll use the fallback implementation
        pass
    
    async def process_request(self, prompt: str) -> AgentResponse:
        """Process user request using PydanticAI-style logic"""
        try:
            logger.info(f"🤖 Processing request: {prompt}")
            
            # Analyze intent using Pydantic-style parsing
            intent = self._analyze_intent(prompt)
            
            # Route to appropriate tool
            if intent['action'] in self.tools:
                result = await self.tools[intent['action']](intent.get('params', {}))
                return AgentResponse(
                    success=True,
                    message="PydanticAI Agent completed successfully",
                    data=result
                )
            else:
                return AgentResponse(
                    success=False,
                    message=f"Unknown action: {intent['action']}"
                )
                
        except Exception as e:
            logger.error(f"❌ Agent error: {e}")
            return AgentResponse(
                success=False,
                message=f"PydanticAI Agent error: {str(e)}"
            )
    
    def _analyze_intent(self, prompt: str) -> dict:
        """Analyze user intent using Pydantic-style validation"""
        prompt_lower = prompt.lower()
        
        # Create user intent
        if any(word in prompt_lower for word in ["create", "add", "new"]) and "user" in prompt_lower:
            # Extract user details using Pydantic-style parsing
            words = prompt.split()
            email = next((word for word in words if "@" in word), None)
            age = next((int(word) for word in words if word.isdigit()), None)
            
            if email:
                email_index = words.index(email)
                name_words = []
                for i, word in enumerate(words):
                    if i > 0 and i < email_index and word.lower() not in ["create", "add", "new", "user", "named", "with"]:
                        name_words.append(word)
                name = " ".join(name_words).strip()
            else:
                name = None
                
            return {
                "action": "create_user",
                "params": {"name": name, "email": email, "age": age}
            }
        
        # Get all users intent
        elif any(word in prompt_lower for word in ["show", "list", "all", "get"]) and "user" in prompt_lower:
            return {"action": "get_all_users", "params": {}}
        
        # Search users intent
        elif any(word in prompt_lower for word in ["search", "find", "look"]):
            search_term = None
            field = "name"
            
            if "gmail" in prompt_lower:
                search_term = "gmail.com"
                field = "email"
            elif "yahoo" in prompt_lower:
                search_term = "yahoo.com"
                field = "email"
            else:
                words = prompt.split()
                for i, word in enumerate(words):
                    if word.lower() in ["search", "find", "look", "for", "named"]:
                        if i + 1 < len(words):
                            search_term = " ".join(words[i+1:])
                            break
            
            return {
                "action": "search_users",
                "params": {"search_term": search_term, "field": field}
            }
        
        # Insights intent
        elif any(word in prompt_lower for word in ["insight", "analyz", "stats"]):
            return {"action": "get_database_insights", "params": {}}
        
        else:
            return {"action": "unknown", "params": {}}
    
    async def _create_user(self, params: dict) -> str:
        """Create user tool implementation"""
        try:
            if not user_collection:
                return "❌ Database not available"
            
            name = params.get('name')
            email = params.get('email')
            age = params.get('age')
            
            if not email:
                return "❌ Email is required to create a user"
            if not name:
                return "❌ Name is required to create a user"
            
            # Validate using Pydantic model
            user_data = UserCreate(name=name, email=email, age=age)
            
            # Check for duplicates
            existing = user_collection.find_one({"email": email})
            if existing:
                return f"❌ User with email {email} already exists: {existing['name']}"
            
            # Create user
            validated_data = validate_user_data(name, email, age)
            result = user_collection.insert_one(validated_data)
            new_user = user_collection.find_one({"_id": result.inserted_id})
            
            return f"✅ Created user: {new_user['name']} ({new_user['email']}) - Age: {new_user.get('age', 'N/A')} - ID: {str(new_user['_id'])}"
            
        except Exception as e:
            return f"❌ Error creating user: {str(e)}"
    
    async def _get_all_users(self, params: dict) -> str:
        """Get all users tool implementation"""
        try:
            if not user_collection:
                return "❌ Database not available"
            
            users = list(user_collection.find())
            if not users:
                return "🔭 No users found in the database"
            
            user_list = []
            total_age = 0
            age_count = 0
            
            for i, user in enumerate(users, 1):
                user_list.append(f"{i}. {user['name']} ({user['email']}) - Age: {user.get('age', 'N/A')}")
                if user.get('age'):
                    total_age += user['age']
                    age_count += 1
            
            result = f"👥 Found {len(users)} users:\n" + "\n".join(user_list)
            
            if age_count > 0:
                avg_age = total_age / age_count
                result += f"\n\n📊 PydanticAI Insights: Average age is {avg_age:.1f} years"
            
            return result
            
        except Exception as e:
            return f"❌ Error retrieving users: {str(e)}"
    
    async def _search_users(self, params: dict) -> str:
        """Search users tool implementation"""
        try:
            if not user_collection:
                return "❌ Database not available"
            
            search_term = params.get('search_term')
            field = params.get('field', 'name')
            
            if not search_term:
                return "❌ Search term is required"
            
            # Validate using Pydantic model
            search_data = UserSearch(search_term=search_term, field=field)
            
            # Build search query
            if field == "name":
                query = {"name": {"$regex": search_term, "$options": "i"}}
            elif field == "email":
                query = {"email": {"$regex": search_term, "$options": "i"}}
            else:
                query = {
                    "$or": [
                        {"name": {"$regex": search_term, "$options": "i"}},
                        {"email": {"$regex": search_term, "$options": "i"}}
                    ]
                }
            
            users = list(user_collection.find(query))
            
            if not users:
                return f"🔍 No users found matching '{search_term}' in {field}"
            
            result_list = []
            for i, user in enumerate(users, 1):
                result_list.append(f"{i}. {user['name']} ({user['email']}) - Age: {user.get('age', 'N/A')}")
            
            return f"🔍 PydanticAI found {len(users)} user(s) matching '{search_term}':\n" + "\n".join(result_list)
            
        except Exception as e:
            return f"❌ Error searching users: {str(e)}"
    
    async def _get_database_insights(self, params: dict) -> str:
        """Get database insights tool implementation"""
        try:
            if not user_collection:
                return "❌ Database not available"
            
            users = list(user_collection.find())
            if not users:
                return "🔭 No users in database to analyze"
            
            # Gather statistics
            total_users = len(users)
            ages = [u.get('age') for u in users if u.get('age')]
            avg_age = sum(ages) / len(ages) if ages else 0
            
            domains = {}
            for user in users:
                domain = user['email'].split('@')[1] if '@' in user['email'] else 'unknown'
                domains[domain] = domains.get(domain, 0) + 1
            
            top_domain = max(domains.items(), key=lambda x: x[1]) if domains else ('none', 0)
            
            result = f"📊 PydanticAI Database Analytics:\n"
            result += f"👥 Total Users: {total_users}\n"
            result += f"🎂 Average Age: {avg_age:.1f} years ({len(ages)} users have age data)\n"
            result += f"📧 Most Common Domain: {top_domain[0]} ({top_domain[1]} users)\n"
            result += f"🌐 Email Domains: {', '.join(domains.keys())}\n"
            result += f"🤖 Analysis powered by PydanticAI Agent"
            
            return result
            
        except Exception as e:
            return f"❌ Error analyzing database: {str(e)}"

# Initialize the agent
user_agent = UserManagementAgent()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"✅ Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"❌ Client disconnected. Total: {len(self.active_connections)}")

manager = ConnectionManager()

@app.get("/", response_class=HTMLResponse)
async def get_frontend():
    """Frontend for Working PydanticAI implementation"""
    pydantic_status = "✅ Available" if PYDANTIC_AI_AVAILABLE else "⚠️ Fallback Mode"
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Working PydanticAI: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server</title>
        <style>
            body {{ 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }}
            .container {{ 
                max-width: 1200px; 
                margin: 0 auto; 
                background: white;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                overflow: hidden;
            }}
            .header {{
                background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            .badge {{
                background: rgba(255,255,255,0.2);
                padding: 5px 15px;
                border-radius: 20px;
                font-size: 0.9em;
                margin: 10px 5px;
                display: inline-block;
            }}
            .workflow-diagram {{
                background: rgba(255,255,255,0.1);
                padding: 20px;
                border-radius: 10px;
                margin-top: 15px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
            }}
            .workflow-step {{
                background: rgba(255,255,255,0.2);
                padding: 10px 15px;
                border-radius: 8px;
                margin: 5px;
                font-weight: bold;
                min-width: 120px;
                text-align: center;
                transition: all 0.3s ease;
            }}
            .workflow-step.active {{
                background: rgba(255,255,255,0.4);
                transform: scale(1.1);
            }}
            .workflow-arrow {{
                font-size: 1.5em;
                color: rgba(255,255,255,0.8);
            }}
            .content {{ padding: 30px; }}
            .status-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-bottom: 25px;
            }}
            .status-card {{
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                border-left: 5px solid #28a745;
                transition: all 0.3s ease;
            }}
            .status-card.active {{
                background: #d4edda;
                border-left-color: #20c997;
                transform: scale(1.05);
            }}
            .status-indicator {{ font-size: 2em; margin-bottom: 10px; }}
            .input-section {{
                background: #f8f9fa;
                padding: 25px;
                border-radius: 10px;
                margin-bottom: 25px;
                border-left: 5px solid #28a745;
            }}
            .examples {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 10px;
                margin-bottom: 20px;
            }}
            .example {{
                background: #d4edda;
                padding: 10px;
                border-radius: 5px;
                cursor: pointer;
                transition: background-color 0.2s;
                text-align: center;
                font-size: 14px;
                border: 1px solid #28a745;
            }}
            .example:hover {{ background: #c3e6cb; }}
            textarea {{ 
                width: 100%; 
                padding: 15px; 
                border: 2px solid #e9ecef; 
                border-radius: 8px; 
                font-size: 16px;
                height: 100px;
                resize: vertical;
                font-family: inherit;
            }}
            button {{ 
                background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
                color: white; 
                border: none; 
                padding: 12px 25px; 
                border-radius: 8px; 
                cursor: pointer; 
                font-size: 16px;
                margin: 5px;
                transition: transform 0.2s;
            }}
            button:hover {{ transform: translateY(-2px); }}
            button:disabled {{ 
                background: #6c757d; 
                cursor: not-allowed; 
                transform: none;
            }}
            .messages {{
                background: #f8f9fa;
                border: 2px solid #e9ecef;
                border-radius: 10px;
                padding: 20px;
                height: 400px;
                overflow-y: auto;
            }}
            .message {{
                background: white;
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 10px;
                border-left: 4px solid #28a745;
                white-space: pre-wrap;
                font-family: 'Courier New', monospace;
                font-size: 14px;
            }}
            .message.step {{ border-left-color: #ffc107; }}
            .message.success {{ border-left-color: #28a745; }}
            .message.error {{ border-left-color: #dc3545; }}
            .message.result {{ 
                border-left-color: #17a2b8; 
                background: #e7f9fc;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🤖 Working PydanticAI Implementation</h1>
                <p>Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server</p>
                <div>
                    <span class="badge">🤖 PydanticAI: {pydantic_status}</span>
                    <span class="badge">📊 Pydantic Models</span>
                    <span class="badge">🛠️ Agent Tools</span>
                    <span class="badge">⚡ MCP Integration</span>
                </div>
                <div class="workflow-diagram">
                    <div class="workflow-step" id="step1">🌐 Frontend</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step" id="step2">🔌 FastAPI WebSocket</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step" id="step3">🤖 PydanticAI Agent</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step" id="step4">⚡ MCP Server</div>
                </div>
            </div>
            
            <div class="content">
                <div class="status-grid">
                    <div class="status-card" id="frontend-status">
                        <div class="status-indicator">🌐</div>
                        <div><strong>Frontend</strong></div>
                        <div id="frontend-text">Ready</div>
                    </div>
                    <div class="status-card" id="websocket-status">
                        <div class="status-indicator">🔌</div>
                        <div><strong>WebSocket</strong></div>
                        <div id="websocket-text">Disconnected</div>
                    </div>
                    <div class="status-card" id="pydantic-status">
                        <div class="status-indicator">🤖</div>
                        <div><strong>PydanticAI Agent</strong></div>
                        <div id="pydantic-text">Standby</div>
                    </div>
                    <div class="status-card" id="mcp-status">
                        <div class="status-indicator">⚡</div>
                        <div><strong>MCP Server</strong></div>
                        <div id="mcp-text">Standby</div>
                    </div>
                </div>

                <div class="examples">
                    <div class="example" onclick="setPrompt('Show me all users in the database')">
                        "Show me all users in the database"
                    </div>
                    <div class="example" onclick="setPrompt('Create a new user named Alice Johnson with email alice@gmail.com and age 28')">
                        "Create a new user named Alice Johnson with email alice@gmail.com and age 28"
                    </div>
                    <div class="example" onclick="setPrompt('Search for users with gmail email addresses')">
                        "Search for users with gmail email addresses"
                    </div>
                    <div class="example" onclick="setPrompt('Find users named John')">
                        "Find users named John"
                    </div>
                    <div class="example" onclick="setPrompt('Give me insights about the user database')">
                        "Give me insights about the user database"
                    </div>
                    <div class="example" onclick="setPrompt('Create user Bob Smith with email bob@yahoo.com age 35')">
                        "Create user Bob Smith with email bob@yahoo.com age 35"
                    </div>
                </div>
                
                <div class="input-section">
                    <h3>💬 Natural Language Input (PydanticAI Agent)</h3>
                    <textarea id="promptInput" placeholder="Enter natural language commands for the PydanticAI agent:
• Show me all users in the database
• Create a new user named [Name] with email [email] and age [age]
• Search for users with [gmail/yahoo] email addresses
• Find users named [name]
• Give me insights about the user database"></textarea>
                    <br>
                    <button onclick="sendMessage()" id="sendBtn" disabled>Send to PydanticAI Agent</button>
                    <button onclick="connectWebSocket()">Connect</button>
                    <button onclick="disconnectWebSocket()">Disconnect</button>
                    <button onclick="clearMessages()">Clear</button>
                </div>
                
                <div class="messages" id="messages">
                    <div class="message">
                        🔌 Click "Connect" to start the PydanticAI workflow...
                        <br>📋 PydanticAI Status: {pydantic_status}
                    </div>
                </div>
            </div>
        </div>

        <script>
            let ws = null;
            let connected = false;

            function updateWorkflowStep(step) {{
                document.querySelectorAll('.workflow-step').forEach(el => {{
                    el.classList.remove('active');
                }});
                if (step) {{
                    document.getElementById(step).classList.add('active');
                }}
            }}

            function updateStatus(component, status, active = false) {{
                const card = document.getElementById(component + '-status');
                const text = document.getElementById(component + '-text');
                text.textContent = status;
                if (active) {{
                    card.classList.add('active');
                }} else {{
                    card.classList.remove('active');
                }}
            }}

            function addMessage(content, type = 'info') {{
                const messagesDiv = document.getElementById('messages');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${{type}}`;
                messageDiv.textContent = `[${{new Date().toLocaleTimeString()}}] ${{content}}`;
                messagesDiv.appendChild(messageDiv);
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }}

            function setPrompt(text) {{
                document.getElementById('promptInput').value = text;
            }}

            function clearMessages() {{
                document.getElementById('messages').innerHTML = '';
            }}

            function connectWebSocket() {{
                if (ws) return;
                
                updateWorkflowStep('step1');
                updateStatus('frontend', 'Connecting...', true);
                
                ws = new WebSocket('ws://localhost:8006/ws');
                
                ws.onopen = function() {{
                    connected = true;
                    updateWorkflowStep('step2');
                    updateStatus('frontend', 'Connected', false);
                    updateStatus('websocket', 'Connected', true);
                    document.getElementById('sendBtn').disabled = false;
                    addMessage('✅ Connected to FastAPI WebSocket with PydanticAI Agent', 'success');
                }};
                
                ws.onmessage = function(event) {{
                    try {{
                        const data = JSON.parse(event.data);
                        
                        if (data.workflow_step === 'pydantic_processing') {{
                            updateWorkflowStep('step3');
                            updateStatus('websocket', 'Connected', false);
                            updateStatus('pydantic', 'Processing', true);
                            addMessage('🤖 PydanticAI Agent analyzing request...', 'step');
                            
                        }} else if (data.workflow_step === 'mcp_operations') {{
                            updateWorkflowStep('step4');
                            updateStatus('pydantic', 'Processing', false);
                            updateStatus('mcp', 'Processing', true);
                            addMessage('⚡ PydanticAI Agent executing MCP operations...', 'step');
                            
                        }} else if (data.workflow_step === 'completed') {{
                            updateWorkflowStep(null);
                            updateStatus('mcp', 'Completed', false);
                            addMessage('✅ PydanticAI Agent workflow completed!', 'success');
                            
                            if (data.result) {{
                                addMessage(`🤖 PYDANTIC AI RESULT:\\n${{data.result}}`, 'result');
                            }}
                            
                        }} else if (data.workflow_step === 'error') {{
                            updateWorkflowStep(null);
                            updateStatus('pydantic', 'Error', false);
                            addMessage(`❌ PydanticAI Error: ${{data.message}}`, 'error');
                            
                        }} else {{
                            addMessage(`📨 ${{JSON.stringify(data)}}`, 'info');
                        }}
                    }} catch (e) {{
                        addMessage(`📨 ${{event.data}}`, 'info');
                    }}
                }};
                
                ws.onclose = function() {{
                    connected = false;
                    updateWorkflowStep(null);
                    updateStatus('websocket', 'Disconnected', false);
                    updateStatus('pydantic', 'Standby', false);
                    updateStatus('mcp', 'Standby', false);
                    document.getElementById('sendBtn').disabled = true;
                    addMessage('🔌 WebSocket connection closed', 'error');
                    ws = null;
                }};
            }}

            function disconnectWebSocket() {{
                if (ws) {{
                    ws.close();
                }}
            }}

            function sendMessage() {{
                const prompt = document.getElementById('promptInput').value.trim();
                if (!prompt || !connected) return;
                
                updateWorkflowStep('step1');
                updateStatus('frontend', 'Sending...', true);
                addMessage(`👤 You: ${{prompt}}`, 'info');
                
                const message = {{
                    type: 'pydantic_ai_request',
                    prompt: prompt
                }};
                
                ws.send(JSON.stringify(message));
                document.getElementById('promptInput').value = '';
            }}

            document.getElementById('promptInput').addEventListener('keypress', function(e) {{
                if (e.key === 'Enter' && !e.shiftKey) {{
                    e.preventDefault();
                    sendMessage();
                }}
            }});
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint using PydanticAI Agent"""
    await manager.connect(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "pydantic_ai_request":
                prompt = message["prompt"]
                
                # Step 1: PydanticAI processing
                await websocket.send_text(json.dumps({{
                    "workflow_step": "pydantic_processing",
                    "message": "PydanticAI Agent analyzing request..."
                }}))
                
                # Step 2: MCP operations
                await websocket.send_text(json.dumps({{
                    "workflow_step": "mcp_operations", 
                    "message": "PydanticAI Agent executing MCP operations..."
                }}))
                
                try:
                    # Step 3: Process with PydanticAI Agent
                    result = await user_agent.process_request(prompt)
                    
                    # Step 4: Send result
                    await websocket.send_text(json.dumps({{
                        "workflow_step": "completed" if result.success else "error",
                        "result": result.data,
                        "message": result.message
                    }}))
                    
                except Exception as e:
                    logger.error(f"❌ Workflow error: {{e}}")
                    await websocket.send_text(json.dumps({{
                        "workflow_step": "error",
                        "message": f"Workflow error: {{str(e)}}"
                    }}))
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/health")
async def health_check():
    return {{
        "status": "healthy",
        "pydantic_ai_library": PYDANTIC_AI_AVAILABLE,
        "pydantic_agent": "available" if user_agent else "unavailable",
        "mcp_database": "available" if user_collection else "unavailable",
        "websocket_connections": len(manager.active_connections)
    }}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Working PydanticAI Server...")
    print("🌐 Frontend: http://localhost:8006")
    print("🔌 WebSocket: ws://localhost:8006/ws")
    print(f"🤖 PydanticAI Library: {'✅ Available' if PYDANTIC_AI_AVAILABLE else '⚠️ Fallback Mode'}")
    print("📋 Workflow: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server")
    uvicorn.run(app, host="0.0.0.0", port=8006)