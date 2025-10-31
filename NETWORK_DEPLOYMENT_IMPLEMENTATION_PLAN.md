# Network Deployment Implementation Plan

## 📋 Complete Implementation Roadmap

### Phase 1: Database Migration (SQLite → PostgreSQL)

#### Step 1.1: Install PostgreSQL
```bash
# Windows
# Download from: https://www.postgresql.org/download/windows/
# Or use chocolatey:
choco install postgresql

# Linux/Mac
brew install postgresql
```

#### Step 1.2: Create Migration Script
**File**: `backend/migrate_to_postgresql.py`

```python
import sqlite3
import psycopg2
from psycopg2.extras import execute_values
import os

def migrate_sqlite_to_postgresql():
    """Migrate data from SQLite to PostgreSQL"""
    
    # Connect to SQLite
    sqlite_conn = sqlite3.connect('backend/data/ielts.db')
    sqlite_cursor = sqlite_conn.cursor()
    
    # Connect to PostgreSQL
    pg_conn = psycopg2.connect(
        host='localhost',
        database='ielts_platform',
        user='ielts_user',
        password='your_secure_password'
    )
    pg_cursor = pg_conn.cursor()
    
    # Get all tables from SQLite
    sqlite_cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )
    tables = sqlite_cursor.fetchall()
    
    for table_name in tables:
        table = table_name[0]
        print(f"Migrating table: {table}")
        
        # Get data from SQLite
        sqlite_cursor.execute(f"SELECT * FROM {table}")
        rows = sqlite_cursor.fetchall()
        
        # Get column names
        sqlite_cursor.execute(f"PRAGMA table_info({table})")
        columns = [col[1] for col in sqlite_cursor.fetchall()]
        
        # Insert into PostgreSQL
        if rows:
            placeholders = ','.join(['%s'] * len(columns))
            insert_query = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})"
            execute_values(pg_cursor, insert_query, rows)
    
    pg_conn.commit()
    pg_cursor.close()
    pg_conn.close()
    sqlite_conn.close()
    print("Migration complete!")

if __name__ == '__main__':
    migrate_sqlite_to_postgresql()
```

#### Step 1.3: Update Database Configuration
**File**: `backend/database_config.py` (NEW)

```python
import os
from typing import Optional

class DatabaseConfig:
    """Database configuration for both SQLite and PostgreSQL"""
    
    # Determine which database to use
    USE_POSTGRESQL = os.environ.get('USE_POSTGRESQL', 'false').lower() == 'true'
    
    if USE_POSTGRESQL:
        # PostgreSQL Configuration
        DB_HOST = os.environ.get('DB_HOST', 'localhost')
        DB_PORT = os.environ.get('DB_PORT', '5432')
        DB_NAME = os.environ.get('DB_NAME', 'ielts_platform')
        DB_USER = os.environ.get('DB_USER', 'ielts_user')
        DB_PASSWORD = os.environ.get('DB_PASSWORD', 'secure_password')
        
        DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    else:
        # SQLite Configuration (local)
        DATABASE_PATH = os.environ.get('DATABASE_PATH', 'backend/data/ielts.db')
        DATABASE_URL = f"sqlite:///{DATABASE_PATH}"
    
    # Connection pool settings
    POOL_SIZE = 20
    MAX_OVERFLOW = 40
    POOL_TIMEOUT = 30
    POOL_RECYCLE = 3600
```

#### Step 1.4: Update database.py
**File**: `backend/database.py` (MODIFY)

Replace SQLite connection with SQLAlchemy for database abstraction:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database_config import DatabaseConfig

# Create database engine
engine = create_engine(
    DatabaseConfig.DATABASE_URL,
    pool_size=DatabaseConfig.POOL_SIZE,
    max_overflow=DatabaseConfig.MAX_OVERFLOW,
    pool_timeout=DatabaseConfig.POOL_TIMEOUT,
    pool_recycle=DatabaseConfig.POOL_RECYCLE,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

---

### Phase 2: Network Configuration

#### Step 2.1: Update config.py for Network Mode
**File**: `build/windows-exe/shared/config.py` (MODIFY)

```python
import os
from pathlib import Path

# Network Mode Configuration
NETWORK_MODE = os.environ.get('NETWORK_MODE', 'false').lower() == 'true'

if NETWORK_MODE:
    # Network mode - connect to remote server
    SERVER_IP = os.environ.get('SERVER_IP', 'localhost')
    SERVER_PORT = int(os.environ.get('SERVER_PORT', '8000'))
    HOST = '0.0.0.0'  # Listen on all interfaces
    PORT = 8000
    
    # Database configuration
    DATABASE_URL = os.environ.get(
        'DATABASE_URL',
        f'postgresql://ielts_user:password@{SERVER_IP}:5432/ielts_platform'
    )
    
    # CORS - accept all network IPs
    CORS_ORIGINS = ['*']  # Or specify specific IPs
else:
    # Local mode - single machine
    HOST = '127.0.0.1'
    PORT = 8000
    DATABASE_PATH = str(APP_DATA_DIR / 'ielts.db')
    CORS_ORIGINS = ['http://localhost:8000', 'http://127.0.0.1:8000']
```

#### Step 2.2: Update server.py for Network Binding
**File**: `backend/server.py` (MODIFY)

```python
# Get host and port from config
from config import HOST, PORT, CORS_ORIGINS

# Update CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=CORS_ORIGINS,  # Now includes network IPs
    allow_methods=["*"],
    allow_headers=["*"],
)

# Server will bind to HOST:PORT
# In network mode: 0.0.0.0:8000 (accessible from network)
# In local mode: 127.0.0.1:8000 (localhost only)
```

#### Step 2.3: Create Server Discovery Service
**File**: `backend/server_discovery.py` (NEW)

```python
import socket
import json
from typing import Optional

class ServerDiscovery:
    """Discover IELTS server on local network"""
    
    @staticmethod
    def get_local_ip() -> str:
        """Get local machine IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    @staticmethod
    def broadcast_server_info(port: int = 8000):
        """Broadcast server availability on network"""
        ip = ServerDiscovery.get_local_ip()
        server_info = {
            'ip': ip,
            'port': port,
            'service': 'ielts-platform',
            'version': '1.0'
        }
        return server_info
    
    @staticmethod
    def discover_servers(timeout: int = 5) -> list:
        """Discover available IELTS servers on network"""
        # Implementation for network discovery
        # Can use mDNS, broadcast, or manual configuration
        pass
```

---

### Phase 3: Client Configuration

#### Step 3.1: Create Server Configuration UI
**File**: `frontend/src/components/ServerConfig.jsx` (NEW)

```jsx
import React, { useState } from 'react';

export function ServerConfig() {
  const [serverIP, setServerIP] = useState(
    localStorage.getItem('serverIP') || 'localhost'
  );
  const [serverPort, setServerPort] = useState(
    localStorage.getItem('serverPort') || '8000'
  );
  const [connectionStatus, setConnectionStatus] = useState('unknown');

  const testConnection = async () => {
    try {
      const response = await fetch(
        `http://${serverIP}:${serverPort}/api/health`
      );
      if (response.ok) {
        setConnectionStatus('connected');
        localStorage.setItem('serverIP', serverIP);
        localStorage.setItem('serverPort', serverPort);
      } else {
        setConnectionStatus('failed');
      }
    } catch (error) {
      setConnectionStatus('failed');
    }
  };

  return (
    <div className="server-config">
      <h2>Server Configuration</h2>
      <input
        type="text"
        placeholder="Server IP"
        value={serverIP}
        onChange={(e) => setServerIP(e.target.value)}
      />
      <input
        type="number"
        placeholder="Server Port"
        value={serverPort}
        onChange={(e) => setServerPort(e.target.value)}
      />
      <button onClick={testConnection}>Test Connection</button>
      <p>Status: {connectionStatus}</p>
    </div>
  );
}
```

#### Step 3.2: Create API Client with Server Configuration
**File**: `frontend/src/api/client.js` (NEW)

```javascript
export class APIClient {
  constructor() {
    this.serverIP = localStorage.getItem('serverIP') || 'localhost';
    this.serverPort = localStorage.getItem('serverPort') || '8000';
    this.baseURL = `http://${this.serverIP}:${this.serverPort}`;
  }

  setServer(ip, port) {
    this.serverIP = ip;
    this.serverPort = port;
    this.baseURL = `http://${ip}:${port}`;
    localStorage.setItem('serverIP', ip);
    localStorage.setItem('serverPort', port);
  }

  async request(endpoint, options = {}) {
    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
      });
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      
      return await response.json();
    } catch (error) {
      console.error('API Error:', error);
      throw error;
    }
  }

  async get(endpoint) {
    return this.request(endpoint, { method: 'GET' });
  }

  async post(endpoint, data) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }
}

export const apiClient = new APIClient();
```

---

### Phase 4: Real-time Synchronization

#### Step 4.1: Add WebSocket Support
**File**: `backend/websocket_manager.py` (NEW)

```python
from fastapi import WebSocket
from typing import Set
import json

class WebSocketManager:
    """Manage WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = WebSocketManager()
```

#### Step 4.2: Add WebSocket Endpoint
**File**: `backend/server.py` (ADD)

```python
from fastapi import WebSocket
from websocket_manager import manager

@app.websocket("/ws/updates")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages
    except:
        manager.disconnect(websocket)
```

---

### Phase 5: Environment Configuration

#### Step 5.1: Create .env Files

**File**: `.env.local` (Single Machine)
```
NETWORK_MODE=false
USE_POSTGRESQL=false
DATABASE_PATH=backend/data/ielts.db
HOST=127.0.0.1
PORT=8000
```

**File**: `.env.network` (Network Deployment)
```
NETWORK_MODE=true
USE_POSTGRESQL=true
DB_HOST=192.168.1.100
DB_PORT=5432
DB_NAME=ielts_platform
DB_USER=ielts_user
DB_PASSWORD=secure_password
SERVER_IP=192.168.1.100
SERVER_PORT=8000
HOST=0.0.0.0
CORS_ORIGINS=*
```

---

## 🚀 Deployment Steps

### Server Setup (Admin Machine)

```bash
# 1. Install PostgreSQL
choco install postgresql

# 2. Create database
createdb ielts_platform
createuser ielts_user

# 3. Migrate data
python backend/migrate_to_postgresql.py

# 4. Start server
set NETWORK_MODE=true
set USE_POSTGRESQL=true
python backend/server.py
```

### Client Setup (Student/Teacher Machines)

```bash
# 1. Configure server IP
# Edit .env or use UI to set SERVER_IP=192.168.1.100

# 2. Start application
IELTS-Student.exe
# or
IELTS-Teacher.exe
```

---

## ✅ Testing Checklist

- [ ] PostgreSQL migration successful
- [ ] Server accessible from network
- [ ] CORS allows cross-machine requests
- [ ] Client can connect to server
- [ ] Real-time updates working
- [ ] Concurrent access handling
- [ ] Network failure recovery
- [ ] Load testing (50+ users)

---

**Status**: Implementation Plan Complete
**Next**: Execute Phase 1-5
**Timeline**: 2-3 weeks

