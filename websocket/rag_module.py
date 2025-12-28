#!/usr/bin/env python3
"""
RAG (Retrieval Augmented Generation) Module using LlamaIndex
This module creates embeddings from user documents and performs semantic search
"""

from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class RAGEngine:
    """RAG Engine for document indexing and retrieval"""
    
    def __init__(self, document_path: str = "user_documents.txt"):
        """
        Initialize the RAG engine
        
        Args:
            document_path: Path to the document containing user information
        """
        self.document_path = document_path
        self.index = None
        self.query_engine = None
        self._initialized = False
        
    async def initialize(self):
        """Initialize the RAG engine by creating embeddings and index"""
        try:
            # Check if document exists
            if not os.path.exists(self.document_path):
                logger.error(f"Document not found: {self.document_path}")
                raise FileNotFoundError(f"Document not found: {self.document_path}")
            
            logger.info("🔄 Initializing RAG Engine...")
            
            # Configure LlamaIndex settings
            # Use OpenRouter API key for OpenAI-compatible endpoints
            api_key = os.getenv('OPENROUTER_API_KEY') or os.getenv('OPENAI_API_KEY')
            if not api_key:
                logger.error("No API key found for embeddings")
                raise ValueError("OPENROUTER_API_KEY or OPENAI_API_KEY required")
            
            # Configure OpenAI settings (works with OpenRouter too)
            base_url = os.getenv('OPENAI_BASE_URL', 'https://openrouter.ai/api/v1')
            
            # Set up embeddings
            # For embeddings, use OpenAI's text-embedding-3-small (works via OpenRouter)
            embed_model = OpenAIEmbedding(
                api_key=api_key,
                api_base=base_url,
                model="text-embedding-3-small"
            )
            
            # Set up LLM for RAG responses
            # Use gpt-4o-mini as it's a valid OpenAI model name recognized by LlamaIndex
            # and also supported by OpenRouter
            llm = OpenAI(
                api_key=api_key,
                api_base=base_url,
                model="gpt-4o-mini"  # Changed from deepseek - valid OpenAI model
            )
            
            # Configure global settings
            Settings.embed_model = embed_model
            Settings.llm = llm
            Settings.chunk_size = 512
            Settings.chunk_overlap = 50
            
            logger.info("✅ LlamaIndex settings configured")
            
            # Load documents
            logger.info(f"📖 Loading document: {self.document_path}")
            
            # Create a temporary directory with the document
            documents = SimpleDirectoryReader(
                input_files=[self.document_path]
            ).load_data()
            
            logger.info(f"✅ Loaded {len(documents)} document(s)")
            
            # Create node parser for chunking
            node_parser = SentenceSplitter(
                chunk_size=512,
                chunk_overlap=50
            )
            
            # Create vector index
            logger.info("🔄 Creating vector embeddings...")
            self.index = VectorStoreIndex.from_documents(
                documents,
                transformations=[node_parser],
                show_progress=True
            )
            
            logger.info("✅ Vector index created successfully")
            
            # Create query engine
            self.query_engine = self.index.as_query_engine(
                similarity_top_k=3,
                response_mode="tree_summarize"
            )
            
            logger.info("✅ Query engine ready")
            
            self._initialized = True
            logger.info("🎉 RAG Engine initialized successfully!")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize RAG Engine: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    async def query(self, question: str) -> dict:
        """
        Query the RAG engine
        
        Args:
            question: The question to ask about the documents
            
        Returns:
            dict with success status, answer, and source nodes
        """
        try:
            if not self._initialized:
                logger.warning("RAG Engine not initialized, initializing now...")
                success = await self.initialize()
                if not success:
                    return {
                        "success": False,
                        "error": "Failed to initialize RAG Engine"
                    }
            
            logger.info(f"🔍 Querying RAG Engine: {question}")
            
            # Query the engine
            response = self.query_engine.query(question)
            
            # Extract source information
            source_nodes = []
            if hasattr(response, 'source_nodes'):
                for node in response.source_nodes:
                    source_nodes.append({
                        "text": node.node.text[:200] + "..." if len(node.node.text) > 200 else node.node.text,
                        "score": node.score
                    })
            
            result = {
                "success": True,
                "answer": str(response),
                "source_nodes": source_nodes,
                "query": question
            }
            
            logger.info("✅ RAG query completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"❌ RAG query error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e),
                "query": question
            }
    
    def get_stats(self) -> dict:
        """Get statistics about the RAG engine"""
        return {
            "initialized": self._initialized,
            "document_path": self.document_path,
            "has_index": self.index is not None,
            "has_query_engine": self.query_engine is not None
        }

# Global RAG engine instance
rag_engine = None

def get_rag_engine(document_path: str = "user_documents.txt") -> RAGEngine:
    """Get or create the global RAG engine instance"""
    global rag_engine
    if rag_engine is None:
        rag_engine = RAGEngine(document_path)
    return rag_engine
