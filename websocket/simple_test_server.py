#!/usr/bin/env python3
"""
Simple test server to verify the workflow
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import json
import sys
import os

# Add the new folder to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../new folder"))

print("🔧 Importing PydanticAI agent...")
try:
    from app.pydantic_agent import run_user_agent
    print("✅ Successfully imported PydanticAI agent")
except ImportError as e:
    print(f"❌ Error importing PydanticAI agent: {e}")
    run_user_agent = None

app = FastAPI()

@app.get("/")
async def get_home():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Simple Workflow Test</title>
        <style>
            body { font-family: Arial, sans-serif; padding: 20px; }
            .container { max-width: 800px; margin: 0 auto; }
            textarea { width: 100%; height: 100px; margin: 10px 0; }
            button { padding: 10px 20px; margin: 5px; }
            .result { background: #f0f0f0; padding: 15px; margin: 10px 0; border-radius: 5px; white-space: pre-wrap; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🧪 Simple Workflow Test</h1>
            <p>Frontend → FastAPI WebSocket → PydanticAI → MCP Server</p>
            
            <textarea id="input" placeholder="Enter natural language command...">Show me all users</textarea>
            <br>
            <button onclick="connect()">Connect</button>
            <button onclick="sendMessage()">Send Message</button>
            <button onclick="disconnect()">Disconnect</button>
            
            <div id="status">Status: Disconnected</div>
            <div id="result" class="result">Results will appear here...</div>
        </div>

        <script>
            let ws = null;

            function connect() {
                ws = new WebSocket('ws://localhost:8004/ws');
                
                ws.onopen = function() {
                    document.getElementById('status').textContent = 'Status: Connected';
                };
                
                ws.onmessage = function(event) {
                    const data = JSON.parse(event.data);
                    document.getElementById('result').textContent = JSON.stringify(data, null, 2);
                };
                
                ws.onclose = function() {
                    document.getElementById('status').textContent = 'Status: Disconnected';
                };
            }

            function sendMessage() {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    const message = {
                        type: 'test',
                        prompt: document.getElementById('input').value
                    };
                    ws.send(JSON.stringify(message));
                }
            }

            function disconnect() {
                if (ws) {
                    ws.close();
                }
            }
        </script>
    </body>
    </html>
    """)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("✅ WebSocket client connected")
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            print(f"📨 Received: {message}")
            
            if message.get("type") == "test":
                prompt = message.get("prompt", "")
                print(f"🧠 Processing: {prompt}")
                
                if run_user_agent:
                    try:
                        result = run_user_agent(prompt)
                        print(f"✅ Result: {result}")
                        
                        response = {
                            "success": True,
                            "prompt": prompt,
                            "result": result,
                            "workflow": "Frontend → FastAPI WebSocket → PydanticAI → MCP Server"
                        }
                    except Exception as e:
                        print(f"❌ Error: {e}")
                        response = {
                            "success": False,
                            "error": str(e)
                        }
                else:
                    response = {
                        "success": False,
                        "error": "PydanticAI agent not available"
                    }
                
                await websocket.send_text(json.dumps(response))
                
    except WebSocketDisconnect:
        print("❌ WebSocket client disconnected")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Simple Test Server...")
    print("🌐 Open: http://localhost:8004")
    uvicorn.run(app, host="0.0.0.0", port=8004)