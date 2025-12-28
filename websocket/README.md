# MCP WebSocket Server

A WebSocket server that provides a bridge to communicate with MCP (Model Context Protocol) servers running in separate processes.

## Features

- WebSocket server on port 8080
- HTTP health check server on port 3000
- Multiple concurrent MCP server connections
- Real-time bidirectional communication
- Process management for MCP servers

## Installation

```bash
npm install
```

## Usage

### Start the WebSocket Server

```bash
npm start
```

The server will start:
- WebSocket server: `ws://localhost:8080`
- HTTP server: `http://localhost:3000`

### Health Check

Visit `http://localhost:3000/health` to check server status and active connections.

### Client Connection

Connect to the WebSocket server using the provided client example:

```javascript
const McpWebSocketClient = require('./client-example');

const client = new McpWebSocketClient();
await client.connect();

// Connect to your MCP server in the "new folder"
client.connectToMcpServer('../new folder/your-mcp-server.js');
```

## Message Types

### Client to Server

- `mcp_connect`: Connect to an MCP server
- `mcp_request`: Send request to connected MCP server  
- `ping`: Health check

### Server to Client

- `connection`: Connection established
- `mcp_connected`: MCP server connected successfully
- `mcp_response`: Response from MCP server
- `mcp_error`: Error from MCP server
- `error`: Server error
- `pong`: Ping response

## Configuration

You can modify the ports in `server.js`:

```javascript
const WS_PORT = 8080;  // WebSocket port
const HTTP_PORT = 3000; // HTTP server port
```

## Connecting to Your MCP Server

To connect to the MCP server in your "new folder", update the client example with the correct path:

```javascript
client.connectToMcpServer('../new folder/your-mcp-server-file.js');
```

Replace `your-mcp-server-file.js` with the actual filename of your MCP server.