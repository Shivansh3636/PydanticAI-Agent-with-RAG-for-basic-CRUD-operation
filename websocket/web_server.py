#!/usr/bin/env python3
"""
FastAPI Web Server with PydanticAI for Natural Language CRUD Operations
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import sys
import json

# Add the new folder to Python path to access the MCP server components
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../new folder"))

try:
    from app.database import user_collection
    from app.pydantic_agent import (
        run_user_agent, 
        create_user_intelligent,
        get_all_users_intelligent,
        search_users_intelligent,
        get_user_insights,
        ai_assistant
    )
    print("✅ Successfully imported MCP server components")
except ImportError as e:
    print(f"❌ Error importing MCP components: {e}")
    print("Make sure MongoDB is running and the 'new folder' exists")

# FastAPI app
app = FastAPI(
    title="AI-Powered User Management System",
    description="Natural language interface for user CRUD operations using PydanticAI",
    version="1.0.0"
)

# Pydantic models for API
class NaturalLanguageRequest(BaseModel):
    prompt: str
    
class UserCreateRequest(BaseModel):
    name: str
    email: str
    age: Optional[int] = None

class UserSearchRequest(BaseModel):
    search_term: str
    field: Optional[str] = "name"

class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None

# CORS middleware
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def get_frontend():
    """Serve the frontend HTML page"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI User Management System</title>
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container { 
                max-width: 1000px; 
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
            .content { padding: 30px; }
            .input-section {
                background: #f8f9fa;
                padding: 25px;
                border-radius: 10px;
                margin-bottom: 25px;
                border-left: 5px solid #4facfe;
            }
            .input-section h3 { margin-top: 0; color: #333; }
            .input-group { margin-bottom: 15px; }
            input[type="text"], textarea { 
                width: 100%; 
                padding: 12px; 
                border: 2px solid #e9ecef; 
                border-radius: 8px; 
                font-size: 16px;
                transition: border-color 0.3s;
            }
            input[type="text"]:focus, textarea:focus { 
                outline: none; 
                border-color: #4facfe; 
            }
            textarea { 
                height: 80px; 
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
                font-weight: 600;
                transition: transform 0.2s, box-shadow 0.2s;
                margin-right: 10px;
                margin-bottom: 10px;
            }
            button:hover { 
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(79, 172, 254, 0.4);
            }
            button:disabled { 
                background: #6c757d; 
                cursor: not-allowed; 
                transform: none;
                box-shadow: none;
            }
            .response-section {
                background: #f8f9fa;
                border: 2px solid #e9ecef;
                border-radius: 10px;
                padding: 20px;
                margin-top: 20px;
                min-height: 200px;
                max-height: 400px;
                overflow-y: auto;
            }
            .response-section h3 { margin-top: 0; color: #333; }
            .response { 
                background: white;
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 10px;
                border-left: 4px solid #28a745;
                white-space: pre-wrap;
                font-family: 'Courier New', monospace;
            }
            .response.error { border-left-color: #dc3545; }
            .loading { 
                color: #6c757d; 
                font-style: italic; 
            }
            .examples {
                background: #e7f3ff;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 20px;
            }
            .examples h4 { margin-top: 0; color: #0066cc; }
            .example-item {
                background: white;
                padding: 10px;
                margin: 5px 0;
                border-radius: 5px;
                cursor: pointer;
                transition: background-color 0.2s;
            }
            .example-item:hover { background: #f0f8ff; }
            .stats {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-bottom: 20px;
            }
            .stat-card {
                background: white;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            .stat-number { font-size: 2em; font-weight: bold; color: #4facfe; }
            .stat-label { color: #666; margin-top: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🤖 AI User Management System</h1>
                <p>Natural Language Interface powered by PydanticAI & FastAPI</p>
            </div>
            
            <div class="content">
                <div class="stats" id="stats">
                    <div class="stat-card">
                        <div class="stat-number" id="totalUsers">-</div>
                        <div class="stat-label">Total Users</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number" id="avgAge">-</div>
                        <div class="stat-label">Average Age</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number" id="topDomain">-</div>
                        <div class="stat-label">Top Email Domain</div>
                    </div>
                </div>

                <div class="examples">
                    <h4>💡 Try these natural language commands:</h4>
                    <div class="example-item" onclick="setPrompt('Show me all users')">
                        "Show me all users"
                    </div>
                    <div class="example-item" onclick="setPrompt('Create user John Doe john@gmail.com 25')">
                        "Create user John Doe john@gmail.com 25"
                    </div>
                    <div class="example-item" onclick="setPrompt('Search for gmail users')">
                        "Search for gmail users"
                    </div>
                    <div class="example-item" onclick="setPrompt('Find users named Alice')">
                        "Find users named Alice"
                    </div>
                    <div class="example-item" onclick="setPrompt('Get insights about the database')">
                        "Get insights about the database"
                    </div>
                </div>
                
                <div class="input-section">
                    <h3>🗣️ Natural Language Input</h3>
                    <div class="input-group">
                        <textarea id="promptInput" placeholder="Ask me anything about users... e.g., 'Show all users', 'Create user John Doe john@example.com 30', 'Search for gmail users'"></textarea>
                    </div>
                    <button onclick="processNaturalLanguage()" id="processBtn">
                        🚀 Process Request
                    </button>
                    <button onclick="clearResponses()">
                        🗑️ Clear
                    </button>
                    <button onclick="loadStats()">
                        📊 Refresh Stats
                    </button>
                </div>
                
                <div class="response-section">
                    <h3>📋 AI Response</h3>
                    <div id="responses"></div>
                </div>
            </div>
        </div>

        <script>
            const API_BASE = '';

            function setPrompt(text) {
                document.getElementById('promptInput').value = text;
            }

            function addResponse(message, isError = false) {
                const responsesDiv = document.getElementById('responses');
                const responseDiv = document.createElement('div');
                responseDiv.className = `response ${isError ? 'error' : ''}`;
                responseDiv.textContent = message;
                responsesDiv.appendChild(responseDiv);
                responsesDiv.scrollTop = responsesDiv.scrollHeight;
            }

            function clearResponses() {
                document.getElementById('responses').innerHTML = '';
            }

            function setLoading(loading) {
                const btn = document.getElementById('processBtn');
                btn.disabled = loading;
                btn.textContent = loading ? '⏳ Processing...' : '🚀 Process Request';
            }

            async function processNaturalLanguage() {
                const prompt = document.getElementById('promptInput').value.trim();
                if (!prompt) {
                    addResponse('Please enter a command', true);
                    return;
                }

                setLoading(true);
                addResponse(`🗣️ You: ${prompt}`);

                try {
                    const response = await fetch('/api/natural-language', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ prompt })
                    });

                    const data = await response.json();
                    
                    if (data.success) {
                        addResponse(`🤖 AI: ${data.message}`);
                        if (data.data) {
                            addResponse(`📊 Data: ${JSON.stringify(data.data, null, 2)}`);
                        }
                    } else {
                        addResponse(`❌ Error: ${data.message}`, true);
                    }
                } catch (error) {
                    addResponse(`❌ Network Error: ${error.message}`, true);
                } finally {
                    setLoading(false);
                    loadStats(); // Refresh stats after operation
                }
            }

            async function loadStats() {
                try {
                    const response = await fetch('/api/stats');
                    const data = await response.json();
                    
                    if (data.success && data.data) {
                        document.getElementById('totalUsers').textContent = data.data.total_users || 0;
                        document.getElementById('avgAge').textContent = 
                            data.data.avg_age ? data.data.avg_age.toFixed(1) : 'N/A';
                        document.getElementById('topDomain').textContent = data.data.top_domain || 'N/A';
                    }
                } catch (error) {
                    console.error('Failed to load stats:', error);
                }
            }

            // Allow Enter key to process
            document.getElementById('promptInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    processNaturalLanguage();
                }
            });

            // Load initial stats
            loadStats();
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.post("/api/natural-language", response_model=APIResponse)
async def process_natural_language(request: NaturalLanguageRequest):
    """Process natural language input using PydanticAI"""
    try:
        # Use the AI agent to process the natural language request
        result = run_user_agent(request.prompt)
        
        return APIResponse(
            success=True,
            message=result,
            data={"prompt": request.prompt}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI processing error: {str(e)}")

@app.get("/api/stats", response_model=APIResponse)
async def get_database_stats():
    """Get database statistics"""
    try:
        users = list(user_collection.find())
        total_users = len(users)
        
        ages = [u.get('age') for u in users if u.get('age')]
        avg_age = sum(ages) / len(ages) if ages else 0
        
        domains = {}
        for user in users:
            domain = user['email'].split('@')[1] if '@' in user['email'] else 'unknown'
            domains[domain] = domains.get(domain, 0) + 1
        
        top_domain = max(domains.items(), key=lambda x: x[1])[0] if domains else 'none'
        
        stats = {
            'total_users': total_users,
            'avg_age': avg_age,
            'top_domain': top_domain,
            'users_with_age': len(ages)
        }
        
        return APIResponse(
            success=True,
            message="Statistics retrieved successfully",
            data=stats
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stats error: {str(e)}")

@app.post("/api/users", response_model=APIResponse)
async def create_user_api(request: UserCreateRequest):
    """Create a new user via API"""
    try:
        result = create_user_intelligent(request.name, request.email, request.age)
        return APIResponse(
            success=True,
            message=result,
            data={"name": request.name, "email": request.email, "age": request.age}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"User creation error: {str(e)}")

@app.get("/api/users", response_model=APIResponse)
async def get_all_users_api():
    """Get all users via API"""
    try:
        result = get_all_users_intelligent()
        return APIResponse(
            success=True,
            message=result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"User retrieval error: {str(e)}")

@app.post("/api/users/search", response_model=APIResponse)
async def search_users_api(request: UserSearchRequest):
    """Search users via API"""
    try:
        result = search_users_intelligent(request.search_term, request.field)
        return APIResponse(
            success=True,
            message=result,
            data={"search_term": request.search_term, "field": request.field}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"User search error: {str(e)}")

@app.get("/api/insights", response_model=APIResponse)
async def get_insights_api():
    """Get AI insights about the database"""
    try:
        result = get_user_insights()
        return APIResponse(
            success=True,
            message=result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Insights error: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        user_count = user_collection.count_documents({})
        return {
            "status": "healthy",
            "database": "connected",
            "user_count": user_count,
            "ai_assistant": "available" if ai_assistant else "unavailable"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting AI-Powered User Management Web Server...")
    print("📱 Frontend: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    uvicorn.run(app, host="0.0.0.0", port=8000)