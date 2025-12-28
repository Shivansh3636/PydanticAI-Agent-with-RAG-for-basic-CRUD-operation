const McpWebSocketClient = require('./client-example');

// Connect to your Python MCP server in the "new folder"
async function connectToYourMcpServer() {
    const client = new McpWebSocketClient();
    
    try {
        console.log('Connecting to WebSocket server...');
        await client.connect();
        
        console.log('Connected! Now connecting to your Python MCP server...');
        
        // Connect to your Python MCP server
        // Using the full path to the Python script
        client.connectToMcpServer('../new folder/server.py');
        
        // Wait a bit for connection to establish
        setTimeout(() => {
            console.log('Sending MCP initialize request...');
            
            // Send MCP initialize request
            client.sendMcpRequest({
                jsonrpc: '2.0',
                id: 1,
                method: 'initialize',
                params: {
                    protocolVersion: '2024-11-05',
                    capabilities: {
                        roots: {
                            listChanged: true
                        },
                        sampling: {}
                    },
                    clientInfo: {
                        name: 'websocket-mcp-client',
                        version: '1.0.0'
                    }
                }
            });
        }, 2000);
        
        // Example: List available tools after initialization
        setTimeout(() => {
            console.log('Requesting available tools...');
            client.sendMcpRequest({
                jsonrpc: '2.0',
                id: 2,
                method: 'tools/list',
                params: {}
            });
        }, 4000);
        
        // Example: Test the AI user assistant
        setTimeout(() => {
            console.log('Testing AI user assistant...');
            client.sendMcpRequest({
                jsonrpc: '2.0',
                id: 3,
                method: 'tools/call',
                params: {
                    name: 'ai_user_assistant',
                    arguments: {
                        prompt: 'Show me all users in the database'
                    }
                }
            });
        }, 6000);
        
    } catch (error) {
        console.error('Failed to connect:', error);
    }
}

// Run the connection
connectToYourMcpServer();