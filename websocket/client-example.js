const WebSocket = require('ws');

// WebSocket client example for connecting to the MCP WebSocket server
class McpWebSocketClient {
    constructor(url = 'ws://localhost:8080') {
        this.url = url;
        this.ws = null;
        this.connectionId = null;
    }

    connect() {
        return new Promise((resolve, reject) => {
            this.ws = new WebSocket(this.url);

            this.ws.on('open', () => {
                console.log('Connected to WebSocket server');
                resolve();
            });

            this.ws.on('message', (data) => {
                try {
                    const message = JSON.parse(data.toString());
                    this.handleMessage(message);
                } catch (error) {
                    console.error('Error parsing message:', error);
                }
            });

            this.ws.on('error', (error) => {
                console.error('WebSocket error:', error);
                reject(error);
            });

            this.ws.on('close', () => {
                console.log('WebSocket connection closed');
            });
        });
    }

    handleMessage(message) {
        console.log('Received message:', message);

        switch (message.type) {
            case 'connection':
                this.connectionId = message.connectionId;
                console.log(`Connection established with ID: ${this.connectionId}`);
                break;

            case 'mcp_connected':
                console.log('MCP server connected:', message.payload);
                break;

            case 'mcp_response':
                console.log('MCP response:', message.payload);
                break;

            case 'mcp_error':
                console.error('MCP error:', message.payload);
                break;

            case 'error':
                console.error('Server error:', message.message);
                break;

            case 'pong':
                console.log('Pong received');
                break;
        }
    }

    // Connect to an MCP server
    connectToMcpServer(serverPath, args = []) {
        const message = {
            type: 'mcp_connect',
            payload: {
                serverPath,
                args
            }
        };

        this.send(message);
    }

    // Send a request to the MCP server
    sendMcpRequest(request) {
        const message = {
            type: 'mcp_request',
            payload: request
        };

        this.send(message);
    }

    // Send ping
    ping() {
        this.send({ type: 'ping' });
    }

    // Send message to server
    send(message) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(message));
        } else {
            console.error('WebSocket is not connected');
        }
    }

    // Close connection
    close() {
        if (this.ws) {
            this.ws.close();
        }
    }
}

// Example usage
async function example() {
    const client = new McpWebSocketClient();

    try {
        await client.connect();

        // Send a ping
        client.ping();

        // Connect to an MCP server (replace with actual path)
        // client.connectToMcpServer('../new folder/mcp-server.js');

        // Example MCP request (after connecting to MCP server)
        // client.sendMcpRequest({
        //     jsonrpc: '2.0',
        //     id: 1,
        //     method: 'initialize',
        //     params: {
        //         protocolVersion: '2024-11-05',
        //         capabilities: {},
        //         clientInfo: {
        //             name: 'websocket-client',
        //             version: '1.0.0'
        //         }
        //     }
        // });

    } catch (error) {
        console.error('Failed to connect:', error);
    }
}

// Run example if this file is executed directly
if (require.main === module) {
    example();
}

module.exports = McpWebSocketClient;