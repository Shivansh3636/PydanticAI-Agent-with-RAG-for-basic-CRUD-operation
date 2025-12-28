const { spawn } = require('child_process');
const WebSocket = require('ws');

// Test if we can connect to the Python MCP server directly
function testPythonMcpServer() {
    console.log('Testing direct connection to Python MCP server...');
    
    const mcpProcess = spawn('python', ['../new folder/server.py'], {
        stdio: ['pipe', 'pipe', 'pipe'],
        cwd: process.cwd()
    });
    
    mcpProcess.stdout.on('data', (data) => {
        console.log('MCP Server Output:', data.toString());
    });
    
    mcpProcess.stderr.on('data', (data) => {
        console.log('MCP Server Error:', data.toString());
    });
    
    mcpProcess.on('close', (code) => {
        console.log(`MCP server process exited with code ${code}`);
    });
    
    // Send initialize request after a short delay
    setTimeout(() => {
        console.log('Sending initialize request to MCP server...');
        const initRequest = {
            jsonrpc: '2.0',
            id: 1,
            method: 'initialize',
            params: {
                protocolVersion: '2024-11-05',
                capabilities: {},
                clientInfo: {
                    name: 'test-client',
                    version: '1.0.0'
                }
            }
        };
        
        mcpProcess.stdin.write(JSON.stringify(initRequest) + '\n');
    }, 2000);
    
    // Clean up after 10 seconds
    setTimeout(() => {
        console.log('Stopping test...');
        mcpProcess.kill();
    }, 10000);
}

// Test WebSocket server connection
function testWebSocketServer() {
    console.log('Testing WebSocket server connection...');
    
    const ws = new WebSocket('ws://localhost:8080');
    
    ws.on('open', () => {
        console.log('✅ WebSocket server is running and accessible');
        ws.close();
    });
    
    ws.on('error', (error) => {
        console.log('❌ WebSocket server connection failed:', error.message);
    });
}

// Run tests
console.log('=== MCP Connection Tests ===\n');

testWebSocketServer();

setTimeout(() => {
    testPythonMcpServer();
}, 1000);