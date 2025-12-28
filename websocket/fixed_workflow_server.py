#!/usr/bin/env python3
"""
FIXED WORKFLOW: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server
This version properly displays results from the MCP server
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import json
import asyncio
import sys
import os
from typing import List
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add the new folder to Python path for PydanticAI
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../new folder"))

try:
    from app.pydantic_agent import run_user_agent
    logger.info("✅ Successfully imported PydanticAI agent")
except ImportError as e:
    logger.error(f"❌ Error importing PydanticAI agent: {e}")
    run_user_agent = None

app = FastAPI(title="Fixed Workflow: Frontend → FastAPI WebSocket → PydanticAI → MCP")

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

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"✅ Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"❌ Client disconnected. Total: {len(self.active_connections)}")

manager = ConnectionManager()

class PydanticAIAgent:
    """Simplified PydanticAI Agent that directly uses the fixed run_user_agent function"""
    
    async def process_natural_language(self, prompt: str) -> dict:
        """Process natural language using the fixed PydanticAI agent"""
        try:
            logger.info(f"🧠 PydanticAI processing: {prompt}")
            
            if not run_user_agent:
                return {
                    "success": False,
                    "message": "❌ PydanticAI agent not available",
                    "workflow_step": "error"
                }
            
            # Call the PydanticAI agent directly (it handles MCP internally)
            result = run_user_agent(prompt)
            
            return {
                "success": True,
                "message": "✅ PydanticAI processed successfully",
                "result": result,
                "workflow_step": "completed"
            }
                
        except Exception as e:
            logger.error(f"❌ PydanticAI error: {e}")
            return {
                "success": False,
                "message": f"❌ PydanticAI error: {str(e)}",
                "workflow_step": "error"
            }

# Initialize PydanticAI Agent
pydantic_agent = PydanticAIAgent()

@app.get("/", response_class=HTMLResponse)
async def get_frontend():
    """Frontend with proper result display"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>FIXED WORKFLOW: Frontend → FastAPI WebSocket → PydanticAI → MCP</title>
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
                transition: all 0.3s ease;
            }
            .workflow-step.active {
                background: rgba(255,255,255,0.4);
                transform: scale(1.1);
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
                font-size: 14px;
            }
            .example:hover { background: #d1ecf1; }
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
                font-size: 14px;
            }
            .message.step { border-left-color: #ffc107; }
            .message.success { border-left-color: #28a745; }
            .message.error { border-left-color: #dc3545; }
            .message.result { 
                border-left-color: #17a2b8; 
                background: #e7f9fc;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>✅ FIXED WORKFLOW - Results Display Working!</h1>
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
                    <div class="example" onclick="setPrompt('Find users named John')">
                        "Find users named John"
                    </div>
                    <div class="example" onclick="setPrompt('Get insights about the database')">
                        "Get insights about the database"
                    </div>
                    <div class="example" onclick="setPrompt('Create user Bob Smith bob@yahoo.com 35')">
                        "Create user Bob Smith bob@yahoo.com 35"
                    </div>
                </div>
                
                <div class="input-section">
                    <h3>💬 Natural Language Input</h3>
                    <textarea id="promptInput" placeholder="Enter natural language commands:
• Show me all users
• Create user [Name] [email] [age]
• Search for [gmail/yahoo] users
• Find users named [name]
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
                    el.classList.remove('active');
                });
                
                // Highlight current step
                if (step) {
                    document.getElementById(step).classList.add('active');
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

            function setPrompt(text) {
                document.getElementById('promptInput').value = text;
            }

            function clearMessages() {
                document.getElementById('messages').innerHTML = '';
            }

            function connectWebSocket() {
                if (ws) return;
                
                updateWorkflowStep('step1');
                updateStatus('frontend', 'Connecting...', true);
                
                ws = new WebSocket('ws://localhost:8003/ws');
                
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
                        
                        if (data.workflow_step === 'processing') {
                            updateWorkflowStep('step3');
                            updateStatus('websocket', 'Connected', false);
                            updateStatus('pydantic', 'Processing', true);
                            addMessage('🧠 Step 2: PydanticAI Agent processing...', 'step');
                            
                        } else if (data.workflow_step === 'mcp_routing') {
                            updateWorkflowStep('step4');
                            updateStatus('pydantic', 'Processing', false);
                            updateStatus('mcp', 'Processing', true);
                            addMessage('⚡ Step 3: Routing to MCP Server...', 'step');
                            
                        } else if (data.workflow_step === 'completed') {
                            updateWorkflowStep(null);
                            updateStatus('mcp', 'Completed', false);
                            addMessage('✅ Step 4: Workflow completed successfully!', 'success');
                            
                            // Display the actual result
                            if (data.result) {
                                addMessage(`📋 RESULT:\n${data.result}`, 'result');
                            }
                            
                        } else if (data.workflow_step === 'error') {
                            updateWorkflowStep(null);
                            updateStatus('pydantic', 'Error', false);
                            updateStatus('mcp', 'Error', false);
                            addMessage(`❌ Error: ${data.message}`, 'error');
                            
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
    """WebSocket endpoint with proper result handling"""
    await manager.connect(websocket)
    
    try:
        while True:
            # Step 1: Receive from Frontend
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "natural_language":
                prompt = message["prompt"]
                
                # Step 2: Send processing status
                await websocket.send_text(json.dumps({
                    "workflow_step": "processing",
                    "message": "PydanticAI Agent processing..."
                }))
                
                # Step 3: Send MCP routing status
                await websocket.send_text(json.dumps({
                    "workflow_step": "mcp_routing", 
                    "message": "Routing to MCP Server..."
                }))
                
                # Step 4: Process through PydanticAI Agent
                result = await pydantic_agent.process_natural_language(prompt)
                
                # Step 5: Send final result
                await websocket.send_text(json.dumps(result))
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "workflow": "Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server",
        "websocket_connections": len(manager.active_connections),
        "pydantic_ai": "available" if run_user_agent else "unavailable"
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting FIXED WORKFLOW Server...")
    print("🌐 Frontend: http://localhost:8003")
    print("🔌 WebSocket: ws://localhost:8003/ws")
    print("📋 Workflow: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server")
    print("✅ Results will be properly displayed!")
    try:
        uvicorn.run(app, host="0.0.0.0", port=8003)
    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()