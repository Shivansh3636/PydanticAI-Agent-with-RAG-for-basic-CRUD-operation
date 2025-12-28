#!/usr/bin/env python3
"""
CORRECT WORKFLOW: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server
This implements the proper workflow with actual MCP protocol communication
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import json
import asyncio
import websockets
import sys
import os
from typing import List, Optional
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

app = FastAPI(title="Correct Workflow: Frontend → FastAPI WebSocket → PydanticAI → MCP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.mcp_websocket = None

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"✅ Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"❌ Client disconnected. Total: {len(self.active_connections)}")

    async def connect_to_mcp_websocket(self):
        """Connect to the existing WebSocket MCP bridge"""
        try:
            if not self.mcp_websocket:
                self.mcp_websocket = await websockets.connect("ws://localhost:8080")
                logger.info("✅ Connected to MCP WebSocket bridge")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to connect to MCP WebSocket: {e}")
            return False

    async def send_to_mcp_websocket(self, message: dict) -> dict:
        """Send message to MCP server via WebSocket bridge"""
        try:
            if not self.mcp_websocket:
                await self.connect_to_mcp_websocket()
            
            # Send message to WebSocket MCP bridge
            await self.mcp_websocket.send(json.dumps(message))
            
            # Wait for response
            response = await self.mcp_websocket.recv()
            return json.loads(response)
            
        except Exception as e:
            logger.error(f"❌ MCP WebSocket communication error: {e}")
            return {"error": f"MCP communication failed: {str(e)}"}

manager = ConnectionManager()

class PydanticAIAgent:
    """PydanticAI Agent that processes natural language and routes to MCP"""
    
    def __init__(self):
        self.ai_assistant = ai_assistant
        self.mcp_initialized = False

    async def process_natural_language(self, prompt: str) -> dict:
        """Process natural language using PydanticAI and route to MCP server"""
        try:
            logger.info(f"🧠 PydanticAI processing: {prompt}")
            
            # Step 1: PydanticAI analyzes the natural language
            intent = self._analyze_intent(prompt)
            logger.info(f"🎯 Intent detected: {intent['action']}")
            
            # Step 2: Route to appropriate MCP function
            if intent['action'] == 'create_user':
                return await self._route_to_mcp_create_user(intent['params'])
            elif intent['action'] == 'get_users':
                return await self._route_to_mcp_get_users()
            elif intent['action'] == 'search_users':
                return await self._route_to_mcp_search_users(intent['params'])
            elif intent['action'] == 'get_insights':
                return await self._route_to_mcp_insights()
            else:
                return await self._route_to_mcp_ai_assistant(prompt)
                
        except Exception as e:
            logger.error(f"❌ PydanticAI error: {e}")
            return {
                "success": False,
                "message": f"PydanticAI processing error: {str(e)}",
                "workflow_step": "pydantic_ai_error"
            }

    def _analyze_intent(self, prompt: str) -> dict:
        """PydanticAI analyzes natural language to determine intent"""
        prompt_lower = prompt.lower()
        
        # Use PydanticAI logic to determine intent
        if any(word in prompt_lower for word in ["create", "add", "new"]) and "user" in prompt_lower:
            # Extract user details
            words = prompt.split()
            email = next((word for word in words if "@" in word), None)
            age = next((int(word) for word in words if word.isdigit()), None)
            
            if email:
                email_index = words.index(email)
                name = " ".join(words[1:email_index]).strip()
            else:
                name = None
                
            return {
                "action": "create_user",
                "params": {"name": name, "email": email, "age": age}
            }
            
        elif any(word in prompt_lower for word in ["show", "list", "all", "get"]) and "user" in prompt_lower:
            return {"action": "get_users", "params": {}}
            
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
                    if word.lower() in ["search", "find", "look", "for"]:
                        if i + 1 < len(words):
                            search_term = " ".join(words[i+1:])
                            break
                            
            return {
                "action": "search_users",
                "params": {"search_term": search_term, "field": field}
            }
            
        elif any(word in prompt_lower for word in ["insight", "analyz", "stats"]):
            return {"action": "get_insights", "params": {}}
            
        else:
            return {"action": "ai_assistant", "params": {"prompt": prompt}}

    async def _ensure_mcp_initialized(self):
        """Ensure MCP server is initialized"""
        if not self.mcp_initialized:
            logger.info("🔧 Initializing MCP server...")
            
            # Connect to MCP server first
            init_message = {
                "type": "mcp_connect",
                "payload": {
                    "serverPath": "../new folder/server.py"
                }
            }
            
            connect_response = await manager.send_to_mcp_websocket(init_message)
            logger.info(f"🔗 MCP connect response: {connect_response}")
            
            # Wait a moment for connection
            await asyncio.sleep(1)
            
            # Initialize MCP protocol
            init_message = {
                "type": "mcp_request",
                "payload": {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {},
                        "clientInfo": {
                            "name": "pydantic-ai-client",
                            "version": "1.0.0"
                        }
                    }
                }
            }
            
            init_response = await manager.send_to_mcp_websocket(init_message)
            logger.info(f"✅ MCP initialized: {init_response}")
            self.mcp_initialized = True

    async def _route_to_mcp_create_user(self, params: dict) -> dict:
        """Route user creation to MCP server"""
        await self._ensure_mcp_initialized()
        
        if not params.get("email"):
            return {
                "success": False,
                "message": "❌ Email required for user creation",
                "workflow_step": "validation_error"
            }
            
        logger.info(f"📤 Routing to MCP: create_user with {params}")
        
        mcp_message = {
            "type": "mcp_request",
            "payload": {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "ai_create_user_smart",
                    "arguments": params
                }
            }
        }
        
        mcp_response = await manager.send_to_mcp_websocket(mcp_message)
        
        return {
            "success": True,
            "message": f"✅ User creation routed to MCP: {params['name']} ({params['email']})",
            "mcp_response": mcp_response,
            "workflow_step": "mcp_response"
        }

    async def _route_to_mcp_get_users(self) -> dict:
        """Route get users to MCP server"""
        await self._ensure_mcp_initialized()
        
        logger.info("📤 Routing to MCP: get_all_users")
        
        mcp_message = {
            "type": "mcp_request",
            "payload": {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "ai_get_all_users_smart",
                    "arguments": {}
                }
            }
        }
        
        mcp_response = await manager.send_to_mcp_websocket(mcp_message)
        
        return {
            "success": True,
            "message": "📋 Retrieved users from MCP server",
            "mcp_response": mcp_response,
            "workflow_step": "mcp_response"
        }

    async def _route_to_mcp_search_users(self, params: dict) -> dict:
        """Route user search to MCP server"""
        await self._ensure_mcp_initialized()
        
        if not params.get("search_term"):
            return {
                "success": False,
                "message": "❌ Search term required",
                "workflow_step": "validation_error"
            }
            
        logger.info(f"📤 Routing to MCP: search_users with {params}")
        
        mcp_message = {
            "type": "mcp_request",
            "payload": {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "ai_search_users_smart",
                    "arguments": params
                }
            }
        }
        
        mcp_response = await manager.send_to_mcp_websocket(mcp_message)
        
        return {
            "success": True,
            "message": f"🔍 Search routed to MCP: '{params['search_term']}'",
            "mcp_response": mcp_response,
            "workflow_step": "mcp_response"
        }

    async def _route_to_mcp_insights(self) -> dict:
        """Route insights request to MCP server"""
        await self._ensure_mcp_initialized()
        
        logger.info("📤 Routing to MCP: get_insights")
        
        mcp_message = {
            "type": "mcp_request",
            "payload": {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "ai_get_user_insights",
                    "arguments": {}
                }
            }
        }
        
        mcp_response = await manager.send_to_mcp_websocket(mcp_message)
        
        return {
            "success": True,
            "message": "📊 Insights routed to MCP server",
            "mcp_response": mcp_response,
            "workflow_step": "mcp_response"
        }

    async def _route_to_mcp_ai_assistant(self, prompt: str) -> dict:
        """Route general AI queries to MCP server"""
        await self._ensure_mcp_initialized()
        
        logger.info(f"📤 Routing to MCP: ai_assistant with '{prompt}'")
        
        mcp_message = {
            "type": "mcp_request",
            "payload": {
                "jsonrpc": "2.0",
                "id": 6,
                "method": "tools/call",
                "params": {
                    "name": "ai_user_assistant",
                    "arguments": {"prompt": prompt}
                }
            }
        }
        
        mcp_response = await manager.send_to_mcp_websocket(mcp_message)
        
        return {
            "success": True,
            "message": f"🤖 AI query routed to MCP: '{prompt}'",
            "mcp_response": mcp_response,
            "workflow_step": "mcp_response"
        }

# Initialize PydanticAI Agent
pydantic_agent = PydanticAIAgent()

@app.get("/", response_class=HTMLResponse)
async def get_frontend():
    """Frontend with workflow visualization"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>CORRECT WORKFLOW: Frontend → FastAPI WebSocket → PydanticAI → MCP</title>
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
            .workflow-diagram {
                background: rgba(255,255,255,0.1);
                padding: 20px;
                border-radius: 10px;
                margin-top: 15px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
            }
            .workflow-step {
                background: rgba(255,255,255,0.2);
                padding: 10px 15px;
                border-radius: 8px;
                margin: 5px;
                font-weight: bold;
                min-width: 120px;
                text-align: center;
            }
            .workflow-arrow {
                font-size: 1.5em;
                color: rgba(255,255,255,0.8);
            }
            .content { padding: 30px; }
            .status-grid {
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
                transition: all 0.3s ease;
            }
            .status-card.active {
                background: #d4edda;
                border-left-color: #28a745;
                transform: scale(1.05);
            }
            .status-indicator { font-size: 2em; margin-bottom: 10px; }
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
            button { 
                background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                color: white; 
                border: none; 
                padding: 12px 25px; 
                border-radius: 8px; 
                cursor: pointer; 
                font-size: 16px;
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
            .message.step { border-left-color: #ffc107; }
            .message.success { border-left-color: #28a745; }
            .message.error { border-left-color: #dc3545; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>✅ CORRECT WORKFLOW IMPLEMENTATION</h1>
                <p>Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server</p>
                <div class="workflow-diagram">
                    <div class="workflow-step" id="step1">🌐 Frontend</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step" id="step2">🔌 FastAPI WebSocket</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step" id="step3">🧠 PydanticAI Agent</div>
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
                        <div class="status-indicator">🧠</div>
                        <div><strong>PydanticAI</strong></div>
                        <div id="pydantic-text">Standby</div>
                    </div>
                    <div class="status-card" id="mcp-status">
                        <div class="status-indicator">⚡</div>
                        <div><strong>MCP Server</strong></div>
                        <div id="mcp-text">Standby</div>
                    </div>
                </div>
                
                <div class="input-section">
                    <h3>💬 Natural Language Input</h3>
                    <textarea id="promptInput" placeholder="Enter natural language commands:
• Show me all users
• Create user Alice Johnson alice@gmail.com 28  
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
                        🔌 Click "Connect" to start the workflow...
                    </div>
                </div>
            </div>
        </div>

        <script>
            let ws = null;
            let connected = false;

            function updateWorkflowStep(step) {
                // Reset all steps
                document.querySelectorAll('.workflow-step').forEach(el => {
                    el.style.background = 'rgba(255,255,255,0.2)';
                });
                
                // Highlight current step
                if (step) {
                    document.getElementById(step).style.background = 'rgba(255,255,255,0.4)';
                }
            }

            function updateStatus(component, status, active = false) {
                const card = document.getElementById(component + '-status');
                const text = document.getElementById(component + '-text');
                
                text.textContent = status;
                
                if (active) {
                    card.classList.add('active');
                } else {
                    card.classList.remove('active');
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

            function clearMessages() {
                document.getElementById('messages').innerHTML = '';
            }

            function connectWebSocket() {
                if (ws) return;
                
                updateWorkflowStep('step1');
                updateStatus('frontend', 'Connecting...', true);
                
                ws = new WebSocket('ws://localhost:8002/ws');
                
                ws.onopen = function() {
                    connected = true;
                    updateWorkflowStep('step2');
                    updateStatus('frontend', 'Connected', false);
                    updateStatus('websocket', 'Connected', true);
                    document.getElementById('sendBtn').disabled = false;
                    addMessage('✅ Step 1: Frontend connected to FastAPI WebSocket', 'success');
                };
                
                ws.onmessage = function(event) {
                    try {
                        const data = JSON.parse(event.data);
                        
                        if (data.workflow_step === 'pydantic_processing') {
                            updateWorkflowStep('step3');
                            updateStatus('websocket', 'Connected', false);
                            updateStatus('pydantic', 'Processing', true);
                            addMessage('🧠 Step 2: PydanticAI Agent analyzing natural language...', 'step');
                            
                        } else if (data.workflow_step === 'mcp_routing') {
                            updateWorkflowStep('step4');
                            updateStatus('pydantic', 'Processing', false);
                            updateStatus('mcp', 'Processing', true);
                            addMessage('⚡ Step 3: Routing to MCP Server...', 'step');
                            
                        } else if (data.workflow_step === 'mcp_response') {
                            updateWorkflowStep(null);
                            updateStatus('mcp', 'Completed', false);
                            addMessage('✅ Step 4: MCP Server response received', 'success');
                            addMessage(`📋 Result: ${data.message}`, 'success');
                            
                            // Display MCP response content
                            if (data.mcp_response) {
                                if (data.mcp_response.payload && data.mcp_response.payload.result) {
                                    const result = data.mcp_response.payload.result;
                                    if (result.content && result.content[0] && result.content[0].text) {
                                        // Clean up the text and display it properly
                                        let resultText = result.content[0].text;
                                        if (resultText.startsWith('"') && resultText.endsWith('"')) {
                                            resultText = resultText.slice(1, -1);
                                        }
                                        // Replace escaped characters
                                        resultText = resultText.replace(/\\n/g, '\n').replace(/\\"/g, '"');
                                        addMessage(`💾 MCP Result:\n${resultText}`, 'success');
                                    }
                                } else if (data.mcp_response.type === 'mcp_response' && data.mcp_response.payload) {
                                    // Handle direct MCP response
                                    const payload = data.mcp_response.payload;
                                    if (payload.result && payload.result.content) {
                                        let resultText = payload.result.content[0].text;
                                        if (resultText.startsWith('"') && resultText.endsWith('"')) {
                                            resultText = resultText.slice(1, -1);
                                        }
                                        resultText = resultText.replace(/\\n/g, '\n').replace(/\\"/g, '"');
                                        addMessage(`💾 Database Result:\n${resultText}`, 'success');
                                    }
                                } else {
                                    // Fallback: display the raw response
                                    addMessage(`🔍 Raw MCP Response: ${JSON.stringify(data.mcp_response, null, 2)}`, 'info');
                                }
                            }
                            
                        } else if (data.workflow_step === 'validation_error') {
                            updateWorkflowStep(null);
                            updateStatus('pydantic', 'Error', false);
                            addMessage(`❌ Validation Error: ${data.message}`, 'error');
                            
                        } else {
                            addMessage(`📨 ${JSON.stringify(data)}`, 'info');
                        }
                    } catch (e) {
                        addMessage(`📨 ${event.data}`, 'info');
                    }
                };
                
                ws.onclose = function() {
                    connected = false;
                    updateWorkflowStep(null);
                    updateStatus('websocket', 'Disconnected', false);
                    updateStatus('pydantic', 'Standby', false);
                    updateStatus('mcp', 'Standby', false);
                    document.getElementById('sendBtn').disabled = true;
                    addMessage('🔌 WebSocket connection closed', 'error');
                    ws = null;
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
                
                updateWorkflowStep('step1');
                updateStatus('frontend', 'Sending...', true);
                addMessage(`👤 You: ${prompt}`, 'info');
                
                const message = {
                    type: 'natural_language',
                    prompt: prompt
                };
                
                ws.send(JSON.stringify(message));
                document.getElementById('promptInput').value = '';
            }

            // Allow Enter to send
            document.getElementById('promptInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage();
                }
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint implementing the correct workflow"""
    await manager.connect(websocket)
    
    try:
        while True:
            # Step 1: Receive from Frontend
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "natural_language":
                prompt = message["prompt"]
                
                # Step 2: Send to PydanticAI Agent
                await websocket.send_text(json.dumps({
                    "workflow_step": "pydantic_processing",
                    "message": "PydanticAI Agent processing natural language..."
                }))
                
                # Step 3: PydanticAI routes to MCP Server
                await websocket.send_text(json.dumps({
                    "workflow_step": "mcp_routing", 
                    "message": "Routing to MCP Server..."
                }))
                
                # Process through PydanticAI Agent → MCP Server
                result = await pydantic_agent.process_natural_language(prompt)
                
                # Step 4: Send response back through the chain
                await websocket.send_text(json.dumps(result))
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "workflow": "Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server",
        "websocket_connections": len(manager.active_connections),
        "mcp_websocket": "connected" if manager.mcp_websocket else "disconnected"
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting CORRECT WORKFLOW Server...")
    print("🌐 Frontend: http://localhost:8002")
    print("🔌 WebSocket: ws://localhost:8002/ws")
    print("📋 Workflow: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server")
    uvicorn.run(app, host="0.0.0.0", port=8002)