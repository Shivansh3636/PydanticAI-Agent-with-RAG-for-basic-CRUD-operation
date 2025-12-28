#!/usr/bin/env python3
"""
FastAPI WebSocket Server that connects to MCP Server via PydanticAI Agent
Architecture: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import asyncio
import subprocess
import os
import sys
from typing import Dict, List, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add the new folder to Python path for PydanticAI
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../new folder"))

try:
    from app.pydantic_agent import ai_assistant
    logger.info("✅ Successfully imported PydanticAI agent")
except ImportError as e:
    logger.error(f"❌ Error importing PydanticAI agent: {e}")
    ai_assistant = None

# FastAPI app
app = FastAPI(
    title="FastAPI WebSocket → PydanticAI → MCP Server",
    description="WebSocket-based AI user management system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connection manager for WebSocket clients
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.mcp_process = None
        self.mcp_websocket = None

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove dead connections
                self.active_connections.remove(connection)

    async def start_mcp_server(self):
        """Start the MCP server process"""
        if self.mcp_process is None:
            try:
                # Start the MCP server
                self.mcp_process = subprocess.Popen(
                    ["python", "../new folder/server.py"],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=1
                )
                logger.info("✅ MCP Server started successfully")
                return True
            except Exception as e:
                logger.error(f"❌ Failed to start MCP server: {e}")
                return False
        return True

    async def send_to_mcp(self, message: dict) -> dict:
        """Send message to MCP server and get response"""
        if not self.mcp_process:
            await self.start_mcp_server()
            await asyncio.sleep(2)  # Wait for server to start

        try:
            # Send message to MCP server
            json_message = json.dumps(message) + "\n"
            self.mcp_process.stdin.write(json_message)
            self.mcp_process.stdin.flush()

            # Read response
            response_line = self.mcp_process.stdout.readline()
            if response_line:
                return json.loads(response_line.strip())
            else:
                return {"error": "No response from MCP server"}

        except Exception as e:
            logger.error(f"❌ Error communicating with MCP server: {e}")
            return {"error": f"MCP communication error: {str(e)}"}

manager = ConnectionManager()

# Pydantic models
class NaturalLanguageRequest(BaseModel):
    prompt: str
    user_id: Optional[str] = "anonymous"

class MCPRequest(BaseModel):
    method: str
    params: dict
    id: Optional[int] = 1

# PydanticAI Agent class
class PydanticAIAgent:
    def __init__(self):
        self.ai_assistant = ai_assistant

    async def process_natural_language(self, prompt: str) -> dict:
        """Process natural language using PydanticAI and route to appropriate MCP calls"""
        try:
            prompt_lower = prompt.lower()
            
            # Initialize MCP if needed
            init_response = await manager.send_to_mcp({
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {
                        "name": "fastapi-websocket-client",
                        "version": "1.0.0"
                    }
                }
            })

            # Route based on natural language intent
            if any(word in prompt_lower for word in ["create", "add", "new"]) and "user" in prompt_lower:
                return await self._handle_create_user(prompt)
            elif any(word in prompt_lower for word in ["show", "list", "all", "get"]) and "user" in prompt_lower:
                return await self._handle_get_users()
            elif any(word in prompt_lower for word in ["search", "find", "look"]):
                return await self._handle_search_users(prompt)
            elif any(word in prompt_lower for word in ["insight", "analyz", "stats"]):
                return await self._handle_insights()
            else:
                return await self._handle_ai_assistant(prompt)

        except Exception as e:
            return {
                "success": False,
                "message": f"PydanticAI processing error: {str(e)}",
                "type": "error"
            }

    async def _handle_create_user(self, prompt: str) -> dict:
        """Handle user creation through MCP"""
        # Parse user details from natural language
        words = prompt.split()
        email = None
        age = None
        name_parts = []

        for word in words:
            if "@" in word:
                email = word
            elif word.isdigit():
                age = int(word)

        # Extract name
        if email:
            try:
                email_index = words.index(email)
                name_parts = words[1:email_index]
                name = " ".join(name_parts).strip()
            except:
                name = "Unknown"
        else:
            return {
                "success": False,
                "message": "❌ I need an email address to create a user. Try: 'Create user John Doe john@example.com 25'",
                "type": "error"
            }

        if not name:
            return {
                "success": False,
                "message": "❌ I need a name to create the user.",
                "type": "error"
            }

        # Call MCP server
        mcp_response = await manager.send_to_mcp({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "ai_create_user_smart",
                "arguments": {
                    "name": name,
                    "email": email,
                    "age": age
                }
            }
        })

        return {
            "success": True,
            "message": f"✅ User creation processed: {name} ({email})",
            "mcp_response": mcp_response,
            "type": "create_user"
        }

    async def _handle_get_users(self) -> dict:
        """Handle getting all users through MCP"""
        mcp_response = await manager.send_to_mcp({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "ai_get_all_users_smart",
                "arguments": {}
            }
        })

        return {
            "success": True,
            "message": "📋 Retrieved all users from database",
            "mcp_response": mcp_response,
            "type": "get_users"
        }

    async def _handle_search_users(self, prompt: str) -> dict:
        """Handle user search through MCP"""
        words = prompt.split()
        search_term = None
        field = "name"

        # Parse search intent
        if "gmail" in prompt.lower():
            search_term = "gmail.com"
            field = "email"
        elif "yahoo" in prompt.lower():
            search_term = "yahoo.com"
            field = "email"
        else:
            # Extract search term
            for i, word in enumerate(words):
                if word.lower() in ["search", "find", "look", "for"]:
                    if i + 1 < len(words):
                        search_term = " ".join(words[i+1:])
                        break

        if not search_term:
            return {
                "success": False,
                "message": "❌ What would you like to search for?",
                "type": "error"
            }

        mcp_response = await manager.send_to_mcp({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "ai_search_users_smart",
                "arguments": {
                    "search_term": search_term,
                    "field": field
                }
            }
        })

        return {
            "success": True,
            "message": f"🔍 Searched for '{search_term}' in {field}",
            "mcp_response": mcp_response,
            "type": "search_users"
        }

    async def _handle_insights(self) -> dict:
        """Handle database insights through MCP"""
        mcp_response = await manager.send_to_mcp({
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "ai_get_user_insights",
                "arguments": {}
            }
        })

        return {
            "success": True,
            "message": "📊 Generated database insights",
            "mcp_response": mcp_response,
            "type": "insights"
        }

    async def _handle_ai_assistant(self, prompt: str) -> dict:
        """Handle general AI assistant queries through MCP"""
        mcp_response = await manager.send_to_mcp({
            "jsonrpc": "2.0",
            "id": 6,
            "method": "tools/call",
            "params": {
                "name": "ai_user_assistant",
                "arguments": {
                    "prompt": prompt
                }
            }
        })

        return {
            "success": True,
            "message": f"🤖 AI Assistant response for: {prompt}",
            "mcp_response": mcp_response,
            "type": "ai_assistant"
        }

# Initialize PydanticAI Agent
pydantic_agent = PydanticAIAgent()

@app.get("/", response_class=HTMLResponse)
async def get_frontend():
    """Serve the WebSocket frontend"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>FastAPI WebSocket → PydanticAI → MCP Server</title>
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container { 
                max-width: 1200px; 
                margin: 0 auto; 
                background: white;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                overflow: hidden;
            }
            .header {
                background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }
            .header h1 { margin: 0; font-size: 2.5em; }
            .header p { margin: 10px 0 0 0; opacity: 0.9; }
            .workflow {
                background: rgba(255,255,255,0.1);
                padding: 15px;
                border-radius: 10px;
                margin-top: 15px;
                text-align: center;
                font-size: 1.1em;
            }
            .content { padding: 30px; }
            .status {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-bottom: 25px;
            }
            .status-card {
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                border-left: 5px solid #4facfe;
            }
            .status-indicator {
                font-size: 2em;
                margin-bottom: 10px;
            }
            .connected { color: #28a745; }
            .disconnected { color: #dc3545; }
            .input-section {
                background: #f8f9fa;
                padding: 25px;
                border-radius: 10px;
                margin-bottom: 25px;
                border-left: 5px solid #4facfe;
            }
            textarea { 
                width: 100%; 
                padding: 15px; 
                border: 2px solid #e9ecef; 
                border-radius: 8px; 
                font-size: 16px;
                height: 100px;
                resize: vertical;
                font-family: inherit;
            }
            textarea:focus { 
                outline: none; 
                border-color: #4facfe; 
            }
            button { 
                background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                color: white; 
                border: none; 
                padding: 12px 25px; 
                border-radius: 8px; 
                cursor: pointer; 
                font-size: 16px;
                font-weight: 600;
                margin: 5px;
                transition: transform 0.2s;
            }
            button:hover { transform: translateY(-2px); }
            button:disabled { 
                background: #6c757d; 
                cursor: not-allowed; 
                transform: none;
            }
            .messages {
                background: #f8f9fa;
                border: 2px solid #e9ecef;
                border-radius: 10px;
                padding: 20px;
                height: 400px;
                overflow-y: auto;
            }
            .message {
                background: white;
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 10px;
                border-left: 4px solid #4facfe;
                white-space: pre-wrap;
                font-family: 'Courier New', monospace;
            }
            .message.error { border-left-color: #dc3545; }
            .message.success { border-left-color: #28a745; }
            .examples {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 10px;
                margin-bottom: 20px;
            }
            .example {
                background: #e7f3ff;
                padding: 10px;
                border-radius: 5px;
                cursor: pointer;
                transition: background-color 0.2s;
                text-align: center;
            }
            .example:hover { background: #d1ecf1; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 FastAPI WebSocket → PydanticAI → MCP Server</h1>
                <p>Real-time AI-powered user management system</p>
                <div class="workflow">
                    Frontend ↔ FastAPI WebSocket ↔ PydanticAI Agent ↔ MCP Server
                </div>
            </div>
            
            <div class="content">
                <div class="status">
                    <div class="status-card">
                        <div class="status-indicator" id="wsStatus">🔴</div>
                        <div>WebSocket</div>
                        <div id="wsText">Disconnected</div>
                    </div>
                    <div class="status-card">
                        <div class="status-indicator" id="aiStatus">🤖</div>
                        <div>PydanticAI</div>
                        <div id="aiText">Ready</div>
                    </div>
                    <div class="status-card">
                        <div class="status-indicator" id="mcpStatus">⚡</div>
                        <div>MCP Server</div>
                        <div id="mcpText">Standby</div>
                    </div>
                </div>

                <div class="examples">
                    <div class="example" onclick="setPrompt('Show me all users')">
                        "Show me all users"
                    </div>
                    <div class="example" onclick="setPrompt('Create user Alice Johnson alice@gmail.com 28')">
                        "Create user Alice Johnson alice@gmail.com 28"
                    </div>
                    <div class="example" onclick="setPrompt('Search for gmail users')">
                        "Search for gmail users"
                    </div>
                    <div class="example" onclick="setPrompt('Get insights about the database')">
                        "Get insights about the database"
                    </div>
                </div>
                
                <div class="input-section">
                    <h3>💬 Natural Language Input</h3>
                    <textarea id="promptInput" placeholder="Type your request in natural language...
Examples:
• Show me all users
• Create user John Doe john@example.com 30
• Search for gmail users
• Get database insights"></textarea>
                    <br>
                    <button onclick="sendMessage()" id="sendBtn" disabled>Send Message</button>
                    <button onclick="connectWebSocket()">Connect</button>
                    <button onclick="disconnectWebSocket()">Disconnect</button>
                    <button onclick="clearMessages()">Clear</button>
                </div>
                
                <div class="messages" id="messages">
                    <div class="message">
                        🔌 Click "Connect" to establish WebSocket connection...
                    </div>
                </div>
            </div>
        </div>

        <script>
            let ws = null;
            let connected = false;

            function updateStatus(wsConnected, aiActive, mcpActive) {
                document.getElementById('wsStatus').textContent = wsConnected ? '🟢' : '🔴';
                document.getElementById('wsText').textContent = wsConnected ? 'Connected' : 'Disconnected';
                document.getElementById('sendBtn').disabled = !wsConnected;
                
                if (aiActive) {
                    document.getElementById('aiStatus').textContent = '🧠';
                    document.getElementById('aiText').textContent = 'Processing';
                } else {
                    document.getElementById('aiStatus').textContent = '🤖';
                    document.getElementById('aiText').textContent = 'Ready';
                }
                
                if (mcpActive) {
                    document.getElementById('mcpStatus').textContent = '⚡';
                    document.getElementById('mcpText').textContent = 'Active';
                } else {
                    document.getElementById('mcpStatus').textContent = '💤';
                    document.getElementById('mcpText').textContent = 'Standby';
                }
            }

            function addMessage(content, type = 'info') {
                const messagesDiv = document.getElementById('messages');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}`;
                messageDiv.textContent = `[${new Date().toLocaleTimeString()}] ${content}`;
                messagesDiv.appendChild(messageDiv);
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }

            function setPrompt(text) {
                document.getElementById('promptInput').value = text;
            }

            function clearMessages() {
                document.getElementById('messages').innerHTML = '';
            }

            function connectWebSocket() {
                if (ws) return;
                
                ws = new WebSocket('ws://localhost:8001/ws');
                
                ws.onopen = function() {
                    connected = true;
                    updateStatus(true, false, false);
                    addMessage('✅ Connected to FastAPI WebSocket server', 'success');
                };
                
                ws.onmessage = function(event) {
                    try {
                        const data = JSON.parse(event.data);
                        
                        if (data.type === 'processing') {
                            updateStatus(true, true, true);
                            addMessage('🧠 PydanticAI processing your request...', 'info');
                        } else if (data.type === 'response') {
                            updateStatus(true, false, false);
                            addMessage(`🤖 ${data.message}`, 'success');
                            
                            if (data.mcp_response && data.mcp_response.result) {
                                const result = data.mcp_response.result;
                                if (result.content && result.content[0] && result.content[0].text) {
                                    addMessage(`📋 MCP Result: ${result.content[0].text}`, 'info');
                                }
                            }
                        } else if (data.type === 'error') {
                            updateStatus(true, false, false);
                            addMessage(`❌ ${data.message}`, 'error');
                        }
                    } catch (e) {
                        addMessage(`📨 ${event.data}`, 'info');
                    }
                };
                
                ws.onclose = function() {
                    connected = false;
                    updateStatus(false, false, false);
                    addMessage('🔌 WebSocket connection closed', 'error');
                    ws = null;
                };
                
                ws.onerror = function(error) {
                    addMessage(`❌ WebSocket error: ${error}`, 'error');
                };
            }

            function disconnectWebSocket() {
                if (ws) {
                    ws.close();
                }
            }

            function sendMessage() {
                const prompt = document.getElementById('promptInput').value.trim();
                if (!prompt || !connected) return;
                
                addMessage(`👤 You: ${prompt}`, 'info');
                
                const message = {
                    type: 'natural_language',
                    prompt: prompt
                };
                
                ws.send(JSON.stringify(message));
                document.getElementById('promptInput').value = '';
            }

            // Allow Enter to send (Shift+Enter for new line)
            document.getElementById('promptInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage();
                }
            });

            // Initialize
            updateStatus(false, false, false);
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket)
    
    # Start MCP server when first client connects
    await manager.start_mcp_server()
    
    try:
        while True:
            # Receive message from frontend
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "natural_language":
                # Send processing status
                await websocket.send_text(json.dumps({
                    "type": "processing",
                    "message": "Processing your request through PydanticAI..."
                }))
                
                # Process through PydanticAI Agent
                result = await pydantic_agent.process_natural_language(message["prompt"])
                
                # Send response back to frontend
                await websocket.send_text(json.dumps({
                    "type": "response" if result["success"] else "error",
                    "message": result["message"],
                    "mcp_response": result.get("mcp_response"),
                    "request_type": result.get("type")
                }))
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "websocket_connections": len(manager.active_connections),
        "mcp_server": "running" if manager.mcp_process else "stopped",
        "pydantic_ai": "available" if ai_assistant else "unavailable"
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting FastAPI WebSocket Server...")
    print("🌐 Frontend: http://localhost:8001")
    print("🔌 WebSocket: ws://localhost:8001/ws")
    print("📚 API Docs: http://localhost:8001/docs")
    print("🔍 Health: http://localhost:8001/health")
    print("\n📋 Architecture:")
    print("   Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server")
    uvicorn.run(app, host="0.0.0.0", port=8001)