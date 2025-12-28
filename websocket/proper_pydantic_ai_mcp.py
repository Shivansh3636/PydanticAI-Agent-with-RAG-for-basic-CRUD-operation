#!/usr/bin/env python3
"""
PROPER PydanticAI + MCP Implementation following the official pattern:
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStreamableHTTP
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import json
import asyncio
from typing import List
import logging
import os
import base64
from io import BytesIO

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    logger.info("✅ Loaded environment variables from .env file")
except ImportError:
    logger.warning("⚠️ python-dotenv not installed, using system environment variables only")

# Import PydanticAI with MCP support
PYDANTIC_AI_MCP_AVAILABLE = False
try:
    from pydantic_ai import Agent
    from pydantic_ai.mcp import MCPServerSSE
    from pydantic_ai.models.openai import OpenAIModel
    from pydantic_ai.models.test import TestModel
    PYDANTIC_AI_MCP_AVAILABLE = True
    logger.info("✅ PydanticAI with MCP support available")
except ImportError as e:
    logger.error(f"❌ PydanticAI MCP not available: {e}")
    Agent = None
    MCPServerStreamableHTTP = None

# Import RAG module
RAG_AVAILABLE = False
try:
    from rag_module import get_rag_engine, RAGEngine
    RAG_AVAILABLE = True
    logger.info("✅ RAG module available")
except ImportError as e:
    logger.warning(f"⚠️ RAG module not available: {e}")
    get_rag_engine = None
    RAGEngine = None

app = FastAPI(title="Proper PydanticAI + MCP + RAG: Frontend → FastAPI WebSocket → PydanticAI Agent → MCP Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PydanticAIMCPAgent:
    """PydanticAI Agent with proper MCP integration following the official pattern"""
    
    def __init__(self):
        if not PYDANTIC_AI_MCP_AVAILABLE:
            self.agent = None
            logger.warning("⚠️ PydanticAI MCP not available")
            return
            
        try:
            # Create MCP server connection to FastMCP server on port 8000
            # FastMCP server is running with SSE transport
            # Use MCPServerSSE for SSE transport compatibility
            logger.info("🔗 Connecting to FastMCP SSE server at http://localhost:8000/sse...")
            self.mcp_server = MCPServerSSE('http://localhost:8000/sse')
            
            # Create PydanticAI Agent with OpenRouter (DeepSeek V3.1)
            openrouter_api_key = os.getenv('OPENROUTER_API_KEY')
            if openrouter_api_key:
                # Set environment variables for OpenRouter
                os.environ['OPENAI_API_KEY'] = openrouter_api_key
                os.environ['OPENAI_BASE_URL'] = 'https://openrouter.ai/api/v1'
                
                # DeepSeek V3 - excellent tool calling support
                model = OpenAIModel('deepseek/deepseek-chat')
                logger.info("✅ Using OpenRouter with DeepSeek V3 (deepseek-chat)")
            else:
                logger.warning("⚠️ OPENROUTER_API_KEY not found, using TestModel")
                model = TestModel()
            
            self.agent = Agent(
                model,
                toolsets=[self.mcp_server],  # This is the key part - MCP as toolset
                system_prompt="""
                You are an intelligent user management assistant powered by PydanticAI with MCP integration.
                
                You have access to MCP tools for:
                - Creating users with validation
                - Retrieving and listing users
                - Searching for users by various criteria
                - Updating user information
                - Deleting users safely
                - Providing insights about user data
                
                Use the available MCP tools to perform database operations.
                Always be helpful and provide clear, actionable responses.
                """
            )
            
            logger.info("✅ PydanticAI Agent with MCP toolsets created successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to create PydanticAI MCP Agent: {e}")
            self.agent = None
            self.mcp_server = None
    
    async def process_request(self, prompt: str) -> dict:
        """Process request using PydanticAI Agent with MCP tools"""
        try:
            if not self.agent:
                return {
                    "success": False,
                    "message": "❌ PydanticAI MCP Agent not available",
                    "workflow_step": "error"
                }
            
            logger.info(f"🤖 PydanticAI Agent processing: {prompt}")
            
            # This follows the official pattern: agent.run() with MCP tools
            result = await self.agent.run(prompt)
            
            # In newer PydanticAI versions, use .output instead of .data
            output = getattr(result, 'output', getattr(result, 'data', str(result)))
            
            return {
                "success": True,
                "message": "✅ PydanticAI Agent with MCP completed successfully",
                "result": output,
                "workflow_step": "completed"
            }
            
        except Exception as e:
            logger.error(f"❌ PydanticAI MCP Agent error: {e}")
            return {
                "success": False,
                "message": f"❌ PydanticAI MCP Agent error: {str(e)}",
                "workflow_step": "error"
            }

# Initialize the PydanticAI MCP Agent
pydantic_ai_mcp_agent = PydanticAIMCPAgent()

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
    """Frontend for Proper PydanticAI + MCP implementation"""
    mcp_status = "✅ Available" if PYDANTIC_AI_MCP_AVAILABLE else "❌ Not Available"
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Proper PydanticAI + MCP: Official Pattern Implementation</title>
        <style>
            body {{ 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #6f42c1 0%, #e83e8c 100%);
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
                background: linear-gradient(135deg, #6f42c1 0%, #e83e8c 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            .code-example {{
                background: rgba(255,255,255,0.1);
                padding: 15px;
                border-radius: 10px;
                margin-top: 15px;
                font-family: 'Courier New', monospace;
                font-size: 14px;
                text-align: left;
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
                border-left: 5px solid #6f42c1;
                transition: all 0.3s ease;
            }}
            .status-card.active {{
                background: #f3e5f5;
                border-left-color: #e83e8c;
                transform: scale(1.05);
            }}
            .status-indicator {{ font-size: 2em; margin-bottom: 10px; }}
            .input-section {{
                background: #f8f9fa;
                padding: 25px;
                border-radius: 10px;
                margin-bottom: 25px;
                border-left: 5px solid #6f42c1;
            }}
            .examples {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 10px;
                margin-bottom: 20px;
            }}
            .example {{
                background: #f3e5f5;
                padding: 10px;
                border-radius: 5px;
                cursor: pointer;
                transition: background-color 0.2s;
                text-align: center;
                font-size: 14px;
                border: 1px solid #6f42c1;
            }}
            .example:hover {{ background: #e9d5f0; }}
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
                background: linear-gradient(135deg, #6f42c1 0%, #e83e8c 100%);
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
                border-left: 4px solid #6f42c1;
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
                <h1>🤖 Proper PydanticAI + MCP Implementation</h1>
                <p>Following the Official PydanticAI MCP Pattern</p>
                
                <div class="code-example">
from pydantic_ai import Agent<br>
from pydantic_ai.mcp import MCPServerStreamableHTTP<br><br>
server = MCPServerStreamableHTTP('http://localhost:3000/mcp')<br>
agent = Agent('gateway/openai:gpt-5', toolsets=[server])<br><br>
result = await agent.run('What is 7 plus 5?')
                </div>
                
                <div>
                    <span class="badge">🤖 PydanticAI Agent</span>
                    <span class="badge">⚡ MCP Toolsets</span>
                    <span class="badge">🔗 MCPServerStreamableHTTP</span>
                    <span class="badge">📊 Official Pattern</span>
                </div>
                <div class="workflow-diagram">
                    <div class="workflow-step" id="step1">🌐 Frontend</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step" id="step2">🔌 FastAPI WebSocket</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step" id="step3">🤖 PydanticAI Agent</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step" id="step4">⚡ MCP Toolsets</div>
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
                        <div><strong>MCP Toolsets</strong></div>
                        <div id="mcp-text">Standby</div>
                    </div>
                </div>

                <div class="examples">
                    <div class="example" onclick="setPrompt('What is 7 plus 5?')">
                        "What is 7 plus 5?" (Test MCP connection)
                    </div>
                    <div class="example" onclick="setPrompt('Show me all users in the database')">
                        "Show me all users in the database"
                    </div>
                    <div class="example" onclick="setPrompt('Create a new user named Alice Johnson with email alice@gmail.com and age 28')">
                        "Create a new user named Alice Johnson with email alice@gmail.com and age 28"
                    </div>
                    <div class="example" onclick="setPrompt('Search for users with gmail email addresses')">
                        "Search for users with gmail email addresses"
                    </div>
                    <div class="example" onclick="setPrompt('Give me insights about the user database')">
                        "Give me insights about the user database"
                    </div>
                    <div class="example" onclick="setPrompt('Create user Bob Smith with email bob@yahoo.com age 35')">
                        "Create user Bob Smith with email bob@yahoo.com age 35"
                    </div>
                </div>
                
                <div class="input-section">
                    <h3>💬 Natural Language Input (Official PydanticAI + MCP Pattern)</h3>
                    <textarea id="promptInput" placeholder="Enter natural language commands for the PydanticAI Agent with MCP toolsets:
• What is 7 plus 5? (test MCP connection)
• Show me all users in the database
• Create a new user named [Name] with email [email] and age [age]
• Search for users with [gmail/yahoo] email addresses
• Give me insights about the user database"></textarea>
                    <br>
                    <div style="margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                        <strong>📸 Upload User Image:</strong>
                        <input type="file" id="imageInput" accept="image/*" style="margin: 5px 0;" />
                        <button onclick="uploadImage()" id="uploadBtn" disabled style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%);">Extract & Add User from Image</button>
                        <div id="imagePreview" style="margin-top: 10px; display: none;">
                            <img id="previewImg" style="max-width: 200px; border-radius: 8px; border: 2px solid #dee2e6;" />
                        </div>
                    </div>
                    
                    <!-- RAG Section -->
                    <div style="margin: 10px 0; padding: 15px; background: #e7f3ff; border-radius: 8px; border-left: 5px solid #007bff;">
                        <h4 style="margin-top: 0; color: #007bff;">🔍 RAG (Retrieval Augmented Generation)</h4>
                        <p style="margin: 10px 0; font-size: 14px;">Query user documents using semantic search and LlamaIndex</p>
                        <div style="margin-bottom: 10px;">
                            <button onclick="initializeRAG()" id="initRagBtn" style="background: linear-gradient(135deg, #007bff 0%, #0056b3 100%);">Initialize RAG Engine</button>
                            <button onclick="getRagStats()" style="background: linear-gradient(135deg, #17a2b8 0%, #138496 100%);">Get RAG Stats</button>
                        </div>
                        <div id="ragStatus" style="margin: 10px 0; padding: 10px; background: white; border-radius: 5px; display: none;"></div>
                        <input type="text" id="ragQueryInput" placeholder="Ask about David Martinez or Sarah Chen..." 
                               style="width: 100%; padding: 10px; margin: 5px 0; border: 2px solid #007bff; border-radius: 5px;" />
                        <button onclick="queryRAG()" id="queryRagBtn" disabled style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%);">Query RAG</button>
                        <div id="ragResult" style="margin-top: 10px; display: none; padding: 10px; background: white; border-radius: 5px; border-left: 4px solid #007bff;"></div>
                    </div>
                    
                    <button onclick="sendMessage()" id="sendBtn" disabled>Send to PydanticAI Agent</button>
                    <button onclick="connectWebSocket()">Connect</button>
                    <button onclick="disconnectWebSocket()">Disconnect</button>
                    <button onclick="clearMessages()">Clear</button>
                </div>
                
                <div class="messages" id="messages">
                    <div class="message">
                        🔌 Click "Connect" to start the Official PydanticAI + MCP workflow...
                        <br>📋 MCP Integration Status: {mcp_status}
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
                
                ws = new WebSocket('ws://localhost:8007/ws');
                
                ws.onopen = function() {{
                    connected = true;
                    updateWorkflowStep('step2');
                    updateStatus('frontend', 'Connected', false);
                    updateStatus('websocket', 'Connected', true);
                    document.getElementById('sendBtn').disabled = false;
                    addMessage('✅ Connected to FastAPI WebSocket with Official PydanticAI + MCP', 'success');
                }};
                
                ws.onmessage = function(event) {{
                    try {{
                        const data = JSON.parse(event.data);
                        
                        if (data.workflow_step === 'pydantic_processing') {{
                            updateWorkflowStep('step3');
                            updateStatus('websocket', 'Connected', false);
                            updateStatus('pydantic', 'Processing', true);
                            addMessage('🤖 PydanticAI Agent processing with MCP toolsets...', 'step');
                            
                        }} else if (data.workflow_step === 'mcp_toolsets') {{
                            updateWorkflowStep('step4');
                            updateStatus('pydantic', 'Processing', false);
                            updateStatus('mcp', 'Processing', true);
                            addMessage('⚡ MCP Toolsets executing via PydanticAI...', 'step');
                            
                        }} else if (data.workflow_step === 'completed') {{
                            updateWorkflowStep(null);
                            updateStatus('mcp', 'Completed', false);
                            addMessage('✅ Official PydanticAI + MCP workflow completed!', 'success');
                            
                            if (data.result) {{
                                addMessage(`🤖 PYDANTIC AI + MCP RESULT:\\n${{data.result}}`, 'result');
                            }}
                            
                        }} else if (data.workflow_step === 'error') {{
                            updateWorkflowStep(null);
                            updateStatus('pydantic', 'Error', false);
                            addMessage(`❌ PydanticAI + MCP Error: ${{data.message}}`, 'error');
                            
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
                    type: 'pydantic_ai_mcp_request',
                    prompt: prompt
                }};
                
                ws.send(JSON.stringify(message));
                document.getElementById('promptInput').value = '';
            }}

            // Image upload handler
            document.getElementById('imageInput').addEventListener('change', function(e) {{
                const file = e.target.files[0];
                if (file) {{
                    const reader = new FileReader();
                    reader.onload = function(event) {{
                        document.getElementById('previewImg').src = event.target.result;
                        document.getElementById('imagePreview').style.display = 'block';
                        document.getElementById('uploadBtn').disabled = false;
                    }};
                    reader.readAsDataURL(file);
                }}
            }});

            async function uploadImage() {{
                const fileInput = document.getElementById('imageInput');
                const file = fileInput.files[0];
                
                if (!file) {{
                    addMessage('❌ Please select an image first', 'error');
                    return;
                }}
                
                addMessage('📸 Uploading image and extracting user information...', 'step');
                document.getElementById('uploadBtn').disabled = true;
                
                const formData = new FormData();
                formData.append('file', file);
                
                try {{
                    const response = await fetch('http://localhost:8007/upload-user-image', {{
                        method: 'POST',
                        body: formData
                    }});
                    
                    const data = await response.json();
                    
                    if (data.success) {{
                        addMessage('✅ Image processed successfully!', 'success');
                        addMessage(`📋 Extracted Data:\\n${{JSON.stringify(data.extracted_data, null, 2)}}`, 'result');
                        addMessage(`🤖 Creation Result:\\n${{JSON.stringify(data.creation_result, null, 2)}}`, 'result');
                        
                        // Clear the file input and preview
                        fileInput.value = '';
                        document.getElementById('imagePreview').style.display = 'none';
                    }} else {{
                        addMessage(`❌ Error: ${{data.error}}`, 'error');
                    }}
                }} catch (error) {{
                    addMessage(`❌ Upload failed: ${{error.message}}`, 'error');
                }}
            }}

            // RAG Functions
            async function initializeRAG() {{
                const btn = document.getElementById('initRagBtn');
                const statusDiv = document.getElementById('ragStatus');
                
                btn.disabled = true;
                btn.textContent = 'Initializing...';
                statusDiv.style.display = 'block';
                statusDiv.innerHTML = '🔄 Initializing RAG Engine and creating embeddings...';
                
                try {{
                    const response = await fetch('http://localhost:8007/rag/initialize', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }}
                    }});
                    
                    const data = await response.json();
                    
                    if (data.success) {{
                        statusDiv.innerHTML = `✅ ${{data.message}}<br>📊 Stats: ${{JSON.stringify(data.stats, null, 2)}}`;
                        statusDiv.style.borderLeft = '4px solid #28a745';
                        document.getElementById('queryRagBtn').disabled = false;
                        addMessage('✅ RAG Engine initialized successfully!', 'success');
                    }} else {{
                        statusDiv.innerHTML = `❌ Error: ${{data.error}}`;
                        statusDiv.style.borderLeft = '4px solid #dc3545';
                        addMessage(`❌ RAG initialization failed: ${{data.error}}`, 'error');
                    }}
                }} catch (error) {{
                    statusDiv.innerHTML = `❌ Request failed: ${{error.message}}`;
                    statusDiv.style.borderLeft = '4px solid #dc3545';
                    addMessage(`❌ RAG initialization error: ${{error.message}}`, 'error');
                }} finally {{
                    btn.disabled = false;
                    btn.textContent = 'Initialize RAG Engine';
                }}
            }}

            async function getRagStats() {{
                const statusDiv = document.getElementById('ragStatus');
                statusDiv.style.display = 'block';
                statusDiv.innerHTML = '🔄 Fetching RAG stats...';
                
                try {{
                    const response = await fetch('http://localhost:8007/rag/stats');
                    const data = await response.json();
                    
                    if (data.available) {{
                        statusDiv.innerHTML = `📊 RAG Stats:<br>${{JSON.stringify(data, null, 2)}}`;
                        statusDiv.style.borderLeft = '4px solid #17a2b8';
                    }} else {{
                        statusDiv.innerHTML = `⚠️ RAG not available: ${{data.error}}`;
                        statusDiv.style.borderLeft = '4px solid #ffc107';
                    }}
                }} catch (error) {{
                    statusDiv.innerHTML = `❌ Failed to get stats: ${{error.message}}`;
                    statusDiv.style.borderLeft = '4px solid #dc3545';
                }}
            }}

            async function queryRAG() {{
                const queryInput = document.getElementById('ragQueryInput');
                const resultDiv = document.getElementById('ragResult');
                const btn = document.getElementById('queryRagBtn');
                const query = queryInput.value.trim();
                
                if (!query) {{
                    alert('Please enter a question');
                    return;
                }}
                
                btn.disabled = true;
                btn.textContent = 'Querying...';
                resultDiv.style.display = 'block';
                resultDiv.innerHTML = '🔄 Searching documents and generating answer...';
                
                addMessage(`🔍 RAG Query: ${{query}}`, 'info');
                
                try {{
                    const response = await fetch('http://localhost:8007/rag/query', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ question: query }})
                    }});
                    
                    const data = await response.json();
                    
                    if (data.success) {{
                        let resultHTML = `<strong>🤖 Answer:</strong><br>${{data.answer}}<br><br>`;
                        
                        if (data.source_nodes && data.source_nodes.length > 0) {{
                            resultHTML += '<strong>📚 Sources:</strong><br>';
                            data.source_nodes.forEach((node, idx) => {{
                                resultHTML += `${{idx + 1}}. (Score: ${{node.score.toFixed(3)}}): ${{node.text}}<br>`;
                            }});
                        }}
                        
                        resultDiv.innerHTML = resultHTML;
                        resultDiv.style.borderLeft = '4px solid #28a745';
                        addMessage(`✅ RAG Answer:\\n${{data.answer}}`, 'result');
                    }} else {{
                        resultDiv.innerHTML = `❌ Error: ${{data.error}}`;
                        resultDiv.style.borderLeft = '4px solid #dc3545';
                        addMessage(`❌ RAG query failed: ${{data.error}}`, 'error');
                    }}
                }} catch (error) {{
                    resultDiv.innerHTML = `❌ Request failed: ${{error.message}}`;
                    resultDiv.style.borderLeft = '4px solid #dc3545';
                    addMessage(`❌ RAG query error: ${{error.message}}`, 'error');
                }} finally {{
                    btn.disabled = false;
                    btn.textContent = 'Query RAG';
                }}
            }}

            // Add enter key support for RAG query
            document.addEventListener('DOMContentLoaded', function() {{
                const ragInput = document.getElementById('ragQueryInput');
                if (ragInput) {{
                    ragInput.addEventListener('keypress', function(e) {{
                        if (e.key === 'Enter') {{
                            e.preventDefault();
                            queryRAG();
                        }}
                    }});
                }}
            }});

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
    """WebSocket endpoint using Official PydanticAI + MCP Pattern"""
    await manager.connect(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "pydantic_ai_mcp_request":
                prompt = message["prompt"]
                
                # Step 1: PydanticAI processing
                await websocket.send_text(json.dumps({
                    "workflow_step": "pydantic_processing",
                    "message": "PydanticAI Agent analyzing request..."
                }))
                
                # Step 2: MCP toolsets
                await websocket.send_text(json.dumps({
                    "workflow_step": "mcp_toolsets", 
                    "message": "PydanticAI Agent using MCP toolsets..."
                }))
                
                try:
                    # Step 3: Process with Official PydanticAI + MCP Pattern
                    result = await pydantic_ai_mcp_agent.process_request(prompt)
                    
                    # Step 4: Send result
                    await websocket.send_text(json.dumps(result))
                    
                except Exception as e:
                    logger.error(f"❌ Workflow error: {e}")
                    await websocket.send_text(json.dumps({
                        "workflow_step": "error",
                        "message": f"Workflow error: {str(e)}"
                    }))
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# MCP HTTP endpoint (for MCPServerStreamableHTTP to connect to)
@app.post("/mcp")
async def mcp_endpoint(request: dict):
    """MCP HTTP endpoint for PydanticAI to connect to"""
    # This would handle MCP protocol requests
    # For now, return a simple response
    return {
        "jsonrpc": "2.0",
        "id": request.get("id", 1),
        "result": {
            "content": [{"type": "text", "text": "MCP endpoint working"}]
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "pydantic_ai_mcp": PYDANTIC_AI_MCP_AVAILABLE,
        "pattern": "Official PydanticAI + MCP",
        "websocket_connections": len(manager.active_connections)
    }

@app.post("/upload-user-image")
async def upload_user_image(file: UploadFile = File(...)):
    """Upload an image containing user information and extract it to create a user"""
    try:
        # Read the image file
        image_data = await file.read()
        base64_image = base64.b64encode(image_data).decode('utf-8')
        
        # Use OpenAI Vision to extract user information from the image
        import httpx
        openai_key = os.getenv('OPENAI_API_KEY', os.getenv('OPENROUTER_API_KEY'))
        
        if not openai_key:
            return JSONResponse(
                status_code=400,
                content={"error": "No API key available for vision analysis"}
            )
        
        # Call OpenAI Vision API (or OpenRouter with vision model)
        base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {openai_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-4o-mini",  # Use vision-capable model
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": "Extract user information from this image. Look for: name, email, and age. Return ONLY a JSON object with these fields: {\"name\": \"...\", \"email\": \"...\", \"age\": number}. If any field is missing, use reasonable defaults."
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{base64_image}"
                                    }
                                }
                            ]
                        }
                    ],
                    "max_tokens": 300
                }
            )
        
        if response.status_code != 200:
            return JSONResponse(
                status_code=response.status_code,
                content={"error": f"Vision API error: {response.text}"}
            )
        
        # Extract the user info from the response
        result = response.json()
        extracted_text = result['choices'][0]['message']['content']
        
        # Parse the JSON from the response
        import re
        json_match = re.search(r'\{[^}]+\}', extracted_text)
        if json_match:
            user_data = json.loads(json_match.group())
        else:
            user_data = json.loads(extracted_text)
        
        # Now use the MCP agent to create the user
        prompt = f"Create a new user with name: {user_data.get('name', 'Unknown')}, email: {user_data.get('email', 'unknown@example.com')}, age: {user_data.get('age', 25)}"
        
        result = await pydantic_ai_mcp_agent.process_request(prompt)
        
        return JSONResponse(content={
            "success": True,
            "extracted_data": user_data,
            "creation_result": result
        })
        
    except Exception as e:
        logger.error(f"Error processing image: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

# ============================================================================
# RAG (Retrieval Augmented Generation) Endpoints
# ============================================================================

@app.post("/rag/initialize")
async def initialize_rag():
    """Initialize the RAG engine with document embeddings"""
    try:
        if not RAG_AVAILABLE:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "RAG module not available. Install llama-index first."
                }
            )
        
        logger.info("🔄 Initializing RAG Engine...")
        rag = get_rag_engine()
        success = await rag.initialize()
        
        if success:
            stats = rag.get_stats()
            return JSONResponse(content={
                "success": True,
                "message": "✅ RAG Engine initialized successfully",
                "stats": stats
            })
        else:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": "Failed to initialize RAG Engine"
                }
            )
            
    except Exception as e:
        logger.error(f"❌ RAG initialization error: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )

@app.post("/rag/query")
async def query_rag(request: dict):
    """Query the RAG engine with a question"""
    try:
        if not RAG_AVAILABLE:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "RAG module not available. Install llama-index first."
                }
            )
        
        question = request.get("question", "")
        if not question:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Question is required"
                }
            )
        
        logger.info(f"🔍 RAG Query: {question}")
        rag = get_rag_engine()
        result = await rag.query(question)
        
        return JSONResponse(content=result)
        
    except Exception as e:
        logger.error(f"❌ RAG query error: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )

@app.get("/rag/stats")
async def rag_stats():
    """Get RAG engine statistics"""
    try:
        if not RAG_AVAILABLE:
            return JSONResponse(content={
                "available": False,
                "error": "RAG module not installed"
            })
        
        rag = get_rag_engine()
        stats = rag.get_stats()
        stats["available"] = True
        
        return JSONResponse(content=stats)
        
    except Exception as e:
        logger.error(f"❌ RAG stats error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Proper PydanticAI + MCP Server...")
    print("🌐 Frontend: http://localhost:8007")
    print("🔌 WebSocket: ws://localhost:8007/ws")
    print("⚡ MCP Endpoint: http://localhost:8007/mcp")
    print(f"🤖 PydanticAI MCP: {'✅ Available' if PYDANTIC_AI_MCP_AVAILABLE else '❌ Not Available'}")
    print("📋 Pattern: from pydantic_ai import Agent; from pydantic_ai.mcp import MCPServerStreamableHTTP")
    uvicorn.run(app, host="0.0.0.0", port=8007)