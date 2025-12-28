#!/usr/bin/env python3
"""
Quick test to verify RAG module installation and functionality
"""

import sys
import os

print("=" * 60)
print("RAG Module Installation Test")
print("=" * 60)

# Test 1: Import LlamaIndex
print("\n1. Testing LlamaIndex imports...")
try:
    from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
    from llama_index.core.node_parser import SentenceSplitter
    from llama_index.embeddings.openai import OpenAIEmbedding
    from llama_index.llms.openai import OpenAI
    print("   ✅ All LlamaIndex imports successful!")
except ImportError as e:
    print(f"   ❌ Import failed: {e}")
    sys.exit(1)

# Test 2: Check document exists
print("\n2. Checking user_documents.txt...")
if os.path.exists("user_documents.txt"):
    with open("user_documents.txt", "r") as f:
        content = f.read()
        print(f"   ✅ Document found! Size: {len(content)} characters")
        print(f"   📄 Preview: {content[:100]}...")
else:
    print("   ❌ user_documents.txt not found!")
    sys.exit(1)

# Test 3: Import RAG module
print("\n3. Testing RAG module import...")
try:
    from rag_module import get_rag_engine, RAGEngine
    print("   ✅ RAG module imported successfully!")
except ImportError as e:
    print(f"   ❌ RAG module import failed: {e}")
    sys.exit(1)

# Test 4: Check environment variables
print("\n4. Checking environment variables...")
try:
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv('OPENROUTER_API_KEY') or os.getenv('OPENAI_API_KEY')
    if api_key:
        print(f"   ✅ API key found! (length: {len(api_key)})")
    else:
        print("   ⚠️  No API key found in environment")
except Exception as e:
    print(f"   ⚠️  Environment check failed: {e}")

# Test 5: Create RAG engine instance
print("\n5. Testing RAG engine creation...")
try:
    rag = get_rag_engine()
    stats = rag.get_stats()
    print(f"   ✅ RAG engine created!")
    print(f"   📊 Stats: {stats}")
except Exception as e:
    print(f"   ❌ RAG engine creation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ ALL TESTS PASSED!")
print("=" * 60)
print("\nThe RAG feature is ready to use!")
print("\nNext steps:")
print("1. Restart the server: python proper_pydantic_ai_mcp.py")
print("2. Open http://localhost:8007")
print("3. Scroll to the RAG section")
print("4. Click 'Initialize RAG Engine'")
print("5. Ask questions about David Martinez or Sarah Chen!")
print("\n" + "=" * 60)
