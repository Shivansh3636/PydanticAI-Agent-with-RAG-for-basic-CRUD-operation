const WebSocket = require('ws');
const express = require('express');
const cors = require('cors');
const { spawn } = require('child_process');

const app = express();
app.use(cors());
app.use(express.json());

// WebSocket server configuration
const WS_PORT = 8080;
const HTTP_PORT = 3000;

// Store active connections and MCP processes
const connections = new Map();
const mcpProcesses = new Map();

// Create WebSocket server
const wss = new WebSocket.Server({ port: WS_PORT });

console.log(`WebSocket server starting on port ${WS_PORT}`);

// WebSocket connection handler
wss.on('connection', (ws, req) => {
    const connectionId = generateConnectionId();
    connections.set(connectionId, ws);

    console.log(`New WebSocket connection: ${connectionId}`);

    // Send welcome message
    ws.send(JSON.stringify({
        type: 'connection',
        status: 'connected',
        connectionId: connectionId,
        timestamp: new Date().toISOString()
    }));

    // Handle incoming messages
    ws.on('message', async (data) => {
        try {
            const message = JSON.parse(data.toString());
            console.log(`Received message from ${connectionId}:`, message);

            await handleMessage(connectionId, message, ws);
        } catch (error) {
            console.error('Error processing message:', error);
            ws.send(JSON.stringify({
                type: 'error',
                message: 'Invalid JSON message',
                timestamp: new Date().toISOString()
            }));
        }
    });

    // Handle connection close
    ws.on('close', () => {
        console.log(`Connection closed: ${connectionId}`);
        connections.delete(connectionId);

        // Clean up any associated MCP process
        if (mcpProcesses.has(connectionId)) {
            const process = mcpProcesses.get(connectionId);
            process.kill();
            mcpProcesses.delete(connectionId);
        }
    });

    // Handle errors
    ws.on('error', (error) => {
        console.error(`WebSocket error for ${connectionId}:`, error);
    });
});

// Message handler
async function handleMessage(connectionId, message, ws) {
    const { type, payload } = message;

    switch (type) {
        case 'mcp_connect':
            await handleMcpConnect(connectionId, payload, ws);
            break;

        case 'mcp_request':
            await handleMcpRequest(connectionId, payload, ws);
            break;

        case 'ping':
            ws.send(JSON.stringify({
                type: 'pong',
                timestamp: new Date().toISOString()
            }));
            break;

        default:
            ws.send(JSON.stringify({
                type: 'error',
                message: `Unknown message type: ${type}`,
                timestamp: new Date().toISOString()
            }));
    }
}

// Handle MCP connection
async function handleMcpConnect(connectionId, payload, ws) {
    try {
        const { serverPath, args = [] } = payload;

        console.log(`Starting MCP server for ${connectionId}: ${serverPath}`);

        // Determine if this is a Python script
        let command, commandArgs;
        if (serverPath.endsWith('.py')) {
            command = 'python';
            commandArgs = [serverPath, ...args];
        } else {
            command = serverPath;
            commandArgs = args;
        }

        // Spawn MCP server process
        const mcpProcess = spawn(command, commandArgs, {
            stdio: ['pipe', 'pipe', 'pipe']
        });

        mcpProcesses.set(connectionId, mcpProcess);

        // Handle MCP process output
        mcpProcess.stdout.on('data', (data) => {
            try {
                const response = JSON.parse(data.toString());
                ws.send(JSON.stringify({
                    type: 'mcp_response',
                    payload: response,
                    timestamp: new Date().toISOString()
                }));
            } catch (error) {
                // If not JSON, send as raw data
                ws.send(JSON.stringify({
                    type: 'mcp_output',
                    payload: { data: data.toString() },
                    timestamp: new Date().toISOString()
                }));
            }
        });

        mcpProcess.stderr.on('data', (data) => {
            ws.send(JSON.stringify({
                type: 'mcp_error',
                payload: { error: data.toString() },
                timestamp: new Date().toISOString()
            }));
        });

        mcpProcess.on('close', (code) => {
            console.log(`MCP process for ${connectionId} exited with code ${code}`);
            mcpProcesses.delete(connectionId);
            ws.send(JSON.stringify({
                type: 'mcp_disconnected',
                payload: { exitCode: code },
                timestamp: new Date().toISOString()
            }));
        });

        // Send success response
        ws.send(JSON.stringify({
            type: 'mcp_connected',
            payload: { serverPath, pid: mcpProcess.pid },
            timestamp: new Date().toISOString()
        }));

    } catch (error) {
        console.error('Error connecting to MCP server:', error);
        ws.send(JSON.stringify({
            type: 'error',
            message: `Failed to connect to MCP server: ${error.message}`,
            timestamp: new Date().toISOString()
        }));
    }
}

// Handle MCP requests
async function handleMcpRequest(connectionId, payload, ws) {
    const mcpProcess = mcpProcesses.get(connectionId);

    if (!mcpProcess) {
        ws.send(JSON.stringify({
            type: 'error',
            message: 'No MCP server connected',
            timestamp: new Date().toISOString()
        }));
        return;
    }

    try {
        // Send request to MCP server
        mcpProcess.stdin.write(JSON.stringify(payload) + '\n');
    } catch (error) {
        console.error('Error sending request to MCP server:', error);
        ws.send(JSON.stringify({
            type: 'error',
            message: `Failed to send request to MCP server: ${error.message}`,
            timestamp: new Date().toISOString()
        }));
    }
}

// Generate unique connection ID
function generateConnectionId() {
    return `conn_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

// HTTP server for health checks and info
app.get('/health', (req, res) => {
    res.json({
        status: 'healthy',
        connections: connections.size,
        mcpProcesses: mcpProcesses.size,
        timestamp: new Date().toISOString()
    });
});

app.get('/connections', (req, res) => {
    const connectionList = Array.from(connections.keys()).map(id => ({
        id,
        hasMcpProcess: mcpProcesses.has(id)
    }));

    res.json({
        connections: connectionList,
        total: connections.size
    });
});

// Start HTTP server
app.listen(HTTP_PORT, () => {
    console.log(`HTTP server running on port ${HTTP_PORT}`);
    console.log(`Health check: http://localhost:${HTTP_PORT}/health`);
    console.log(`Connections info: http://localhost:${HTTP_PORT}/connections`);
});

// Graceful shutdown
process.on('SIGINT', () => {
    console.log('Shutting down servers...');

    // Close all WebSocket connections
    connections.forEach((ws) => {
        ws.close();
    });

    // Kill all MCP processes
    mcpProcesses.forEach((process) => {
        process.kill();
    });

    wss.close(() => {
        console.log('WebSocket server closed');
        process.exit(0);
    });
});

console.log('WebSocket server for MCP communication started');
console.log(`WebSocket URL: ws://localhost:${WS_PORT}`);