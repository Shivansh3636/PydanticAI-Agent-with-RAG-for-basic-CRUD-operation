import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "userdb")
USE_MOCK_DB = os.getenv("USE_MOCK_DB", "false").lower() == "true"

# Try to connect to MongoDB, fall back to mock if not available
try:
    if not USE_MOCK_DB:
        from pymongo import MongoClient
        client = MongoClient(MONGODB_URL, serverSelectionTimeoutMS=2000)
        # Test connection
        client.admin.command('ping')
        database = client[DATABASE_NAME]
        user_collection = database.users
        print("[SUCCESS] Connected to MongoDB")
    else:
        raise Exception("Using mock database by configuration")
        
except Exception as e:
    print(f"[WARNING] MongoDB not available ({e}), using mock database")
    from .mock_database import mock_user_collection
    user_collection = mock_user_collection