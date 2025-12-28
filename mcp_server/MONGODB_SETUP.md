# MongoDB Setup Guide

## Installing MongoDB on Windows

### Option 1: MongoDB Community Server (Recommended)

1. **Download MongoDB**:
   - Go to https://www.mongodb.com/try/download/community
   - Select "Windows" and "msi" package
   - Download the installer

2. **Install MongoDB**:
   - Run the downloaded .msi file
   - Choose "Complete" installation
   - Install MongoDB as a Service (recommended)
   - Install MongoDB Compass (optional GUI tool)

3. **Verify Installation**:
   ```cmd
   mongod --version
   ```

### Option 2: Using Chocolatey

If you have Chocolatey installed:
```cmd
choco install mongodb
```

### Option 3: Using Docker

If you have Docker installed:
```cmd
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

## Starting MongoDB

### As Windows Service (if installed as service):
```cmd
net start MongoDB
```

### Manual Start:
```cmd
mongod --dbpath C:\data\db
```

### Using Docker:
```cmd
docker start mongodb
```

## Verifying MongoDB is Running

1. **Check if process is running**:
   ```cmd
   tasklist | findstr mongod
   ```

2. **Test connection**:
   ```cmd
   mongo --eval "db.adminCommand('ping')"
   ```

3. **Using Python**:
   ```python
   from pymongo import MongoClient
   client = MongoClient('mongodb://localhost:27017')
   print(client.admin.command('ping'))
   ```

## Configuration for this Project

Once MongoDB is running, update your `.env` file:
```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=userdb
USE_MOCK_DB=false
```

## Troubleshooting

### MongoDB won't start:
- Check if port 27017 is available
- Ensure data directory exists: `C:\data\db`
- Run as Administrator if needed

### Connection issues:
- Verify MongoDB is running on port 27017
- Check firewall settings
- Ensure MongoDB service is started

### Alternative: Use MongoDB Atlas (Cloud)
If local installation is problematic, use MongoDB Atlas:
1. Go to https://www.mongodb.com/atlas
2. Create free account and cluster
3. Get connection string
4. Update MONGODB_URL in .env file

## Testing the Setup

Run the demo script to test everything:
```bash
python demo_crud.py
```

This will work with or without MongoDB (uses mock database as fallback).