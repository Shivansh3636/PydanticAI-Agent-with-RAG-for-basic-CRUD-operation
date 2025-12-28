# RAG Feature Documentation

## Overview
This implementation adds **RAG (Retrieval Augmented Generation)** capabilities to the PydanticAI + MCP system using **LlamaIndex**.

## Features Implemented

### 1. Document Indexing
- Created `user_documents.txt` containing detailed information about 2 users:
  - **David Martinez** - Senior Software Engineer
  - **Sarah Chen** - Data Scientist

### 2. Word Embeddings
- Uses **OpenAI text-embedding-3-small** model for creating vector embeddings
- Embeddings are generated from document chunks (512 tokens with 50 token overlap)
- Stored in a vector index for semantic search

### 3. RAG Query Engine
- LlamaIndex-powered query engine
- Semantic search with top-k=3 retrieval
- Tree summarize response mode for coherent answers
- Source attribution with relevance scores

## Architecture

```
User Query
    ↓
Frontend (HTML/JS)
    ↓
FastAPI Endpoint (/rag/query)
    ↓
RAG Module (rag_module.py)
    ↓
LlamaIndex Query Engine
    ↓
├─ Vector Store (Embeddings)
└─ LLM (DeepSeek via OpenRouter)
    ↓
Response with Sources
```

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements_web.txt
```

2. Make sure your `.env` file contains:
```env
OPENROUTER_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://openrouter.ai/api/v1
```

## Usage

### Step 1: Start the Server
The server should already be running. If not:
```bash
python proper_pydantic_ai_mcp.py
```

### Step 2: Initialize RAG Engine
1. Open http://localhost:8007 in your browser
2. Scroll to the **RAG (Retrieval Augmented Generation)** section
3. Click **"Initialize RAG Engine"** button
4. Wait for the embeddings to be created (this may take a few seconds)

### Step 3: Query the RAG System
Example queries you can try:
- "What is David Martinez's occupation?"
- "Tell me about Sarah Chen's education"
- "What skills does David have?"
- "What projects has Sarah worked on?"
- "Compare David and Sarah's experience"
- "Who has more experience in Python?"

## API Endpoints

### POST /rag/initialize
Initialize the RAG engine and create embeddings.

**Response:**
```json
{
  "success": true,
  "message": "✅ RAG Engine initialized successfully",
  "stats": {
    "initialized": true,
    "document_path": "user_documents.txt",
    "has_index": true,
    "has_query_engine": true
  }
}
```

### POST /rag/query
Query the RAG engine with a question.

**Request:**
```json
{
  "question": "What is David Martinez's occupation?"
}
```

**Response:**
```json
{
  "success": true,
  "answer": "David Martinez is a Senior Software Engineer...",
  "source_nodes": [
    {
      "text": "David Martinez ... Senior Software Engineer...",
      "score": 0.892
    }
  ],
  "query": "What is David Martinez's occupation?"
}
```

### GET /rag/stats
Get RAG engine statistics.

**Response:**
```json
{
  "available": true,
  "initialized": true,
  "document_path": "user_documents.txt",
  "has_index": true,
  "has_query_engine": true
}
```

## Files Created

1. **user_documents.txt** - Document containing information about 2 users
2. **rag_module.py** - RAG engine implementation using LlamaIndex
3. **Updated proper_pydantic_ai_mcp.py** - Added RAG endpoints and UI

## Technical Details

### Embedding Model
- Model: `text-embedding-3-small` (OpenAI)
- Dimension: 1536
- API: OpenRouter (compatible with OpenAI API)

### LLM for RAG
- Model: `deepseek/deepseek-chat`
- Used for response generation
- API: OpenRouter

### Chunking Strategy
- Chunk size: 512 tokens
- Overlap: 50 tokens
- Parser: SentenceSplitter

### Retrieval
- Top-k: 3 most relevant chunks
- Similarity metric: Cosine similarity
- Response mode: Tree summarize

## Testing the Feature

1. **Initialize RAG:**
   ```javascript
   // Click "Initialize RAG Engine" button in the UI
   // Or use curl:
   curl -X POST http://localhost:8007/rag/initialize
   ```

2. **Query RAG:**
   ```javascript
   // Type a question and click "Query RAG" button in the UI
   // Or use curl:
   curl -X POST http://localhost:8007/rag/query \
     -H "Content-Type: application/json" \
     -d '{"question": "What is David Martinez occupation?"}'
   ```

3. **Check Stats:**
   ```javascript
   curl http://localhost:8007/rag/stats
   ```

## Troubleshooting

### Error: "RAG module not available"
- Install LlamaIndex: `pip install llama-index llama-index-embeddings-openai llama-index-llms-openai`

### Error: "No API key found"
- Make sure `OPENROUTER_API_KEY` or `OPENAI_API_KEY` is set in `.env`

### Error: "Document not found"
- Ensure `user_documents.txt` exists in the same directory as the server

### Slow initialization
- First-time initialization creates embeddings for all document chunks
- This is normal and only happens once per server restart
- Subsequent queries are fast

## Next Steps

You can extend this RAG system by:
1. Adding more documents to `user_documents.txt`
2. Creating a database of documents instead of a single file
3. Implementing document upload functionality
4. Adding chat history for contextual conversations
5. Fine-tuning the chunking strategy for better retrieval

## Example Queries and Expected Responses

**Q: "What is David Martinez's occupation?"**
A: David Martinez is a Senior Software Engineer with 8 years of experience in software development, specializing in full-stack development and scalable web applications.

**Q: "Tell me about Sarah Chen's education"**
A: Sarah Chen has an MS in Data Science from MIT and a BS in Mathematics from UC Berkeley.

**Q: "Who has more years of experience?"**
A: David Martinez has more experience with 8 years in software development, compared to Sarah Chen's 5 years in data science and analytics.
