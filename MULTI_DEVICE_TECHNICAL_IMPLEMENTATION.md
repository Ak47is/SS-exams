# Multi-Device WiFi - Technical Implementation Guide

## 🎯 Overview

This guide shows **exactly what code changes** are needed to support multiple devices on same WiFi.

---

## 📋 Files That Need Changes

### 1. **build/windows-exe/shared/config.py** (MODIFY)

**Current Code (Lines 44-49)**:
```python
# Server configuration
HOST = '127.0.0.1'
PORT = 8000
DEBUG = False

# CORS configuration
CORS_ORIGINS = ['http://localhost:8000', 'http://127.0.0.1:8000']
```

**New Code (Multi-Device)**:
```python
# Detect if running in network mode
NETWORK_MODE = os.environ.get('NETWORK_MODE', 'false').lower() == 'true'

if NETWORK_MODE:
    # Network mode - accessible from other machines
    HOST = '0.0.0.0'  # Listen on all interfaces
    PORT = 8000
    CORS_ORIGINS = ['*']  # Accept all network IPs
    
    # PostgreSQL configuration
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '5432')
    DB_NAME = os.environ.get('DB_NAME', 'ielts_platform')
    DB_USER = os.environ.get('DB_USER', 'ielts_user')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'secure_password')
    DATABASE_URL = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    USE_POSTGRESQL = True
else:
    # Local mode - single machine only
    HOST = '127.0.0.1'
    PORT = 8000
    CORS_ORIGINS = ['http://localhost:8000', 'http://127.0.0.1:8000']
    DATABASE_PATH = str(APP_DATA_DIR / 'ielts.db')
    USE_POSTGRESQL = False
```

---

### 2. **backend/server.py** (MODIFY)

**Current Code (Lines 86-90)**:
```python
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**New Code**:
```python
# Get CORS origins from config
from config import CORS_ORIGINS

# Handle CORS origins
if CORS_ORIGINS == ['*']:
    cors_origins = ['*']
else:
    cors_origins = CORS_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### 3. **frontend/src/api/client.js** (MODIFY or CREATE)

**New Code**:
```javascript
import axios from 'axios';

// Get server configuration from environment or config
const SERVER_IP = process.env.REACT_APP_SERVER_IP || 'localhost';
const SERVER_PORT = process.env.REACT_APP_SERVER_PORT || '8000';
const API_BASE_URL = `http://${SERVER_IP}:${SERVER_PORT}`;

console.log(`[API] Connecting to: ${API_BASE_URL}`);

// Create API client
export const api = axios.create({
    baseURL: API_BASE_URL,
    timeout: 10000,
    headers: {
        'Content-Type': 'application/json'
    }
});

// Add request interceptor for logging
api.interceptors.request.use(
    config => {
        console.log(`[API] ${config.method.toUpperCase()} ${config.url}`);
        return config;
    },
    error => Promise.reject(error)
);

// Add response interceptor for error handling
api.interceptors.response.use(
    response => response,
    error => {
        if (error.response) {
            console.error(`[API] Error: ${error.response.status} ${error.response.statusText}`);
        } else if (error.request) {
            console.error(`[API] No response from server: ${API_BASE_URL}`);
        } else {
            console.error(`[API] Error: ${error.message}`);
        }
        return Promise.reject(error);
    }
);

export default api;
```

---

### 4. **frontend/.env.local** (CREATE for Development)

```
REACT_APP_SERVER_IP=localhost
REACT_APP_SERVER_PORT=8000
```

---

### 5. **frontend/.env.network** (CREATE for Network Mode)

```
REACT_APP_SERVER_IP=192.168.1.100
REACT_APP_SERVER_PORT=8000
```

---

### 6. **.env.server** (CREATE on Server Machine)

```
NETWORK_MODE=true
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ielts_platform
DB_USER=ielts_user
DB_PASSWORD=secure_password
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=*
```

---

### 7. **.env.client** (CREATE on Client Machines)

```
NETWORK_MODE=true
SERVER_IP=192.168.1.100
SERVER_PORT=8000
API_BASE_URL=http://192.168.1.100:8000
```

---

## 🔧 Configuration Steps

### Step 1: Server Machine Setup

**1. Install PostgreSQL**:
```powershell
choco install postgresql
```

**2. Create Database**:
```powershell
psql -U postgres

# In PostgreSQL prompt:
CREATE DATABASE ielts_platform;
CREATE USER ielts_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE ielts_platform TO ielts_user;
\q
```

**3. Update config.py**:
```python
# Set NETWORK_MODE = True
NETWORK_MODE = True
```

**4. Create .env.server**:
```
NETWORK_MODE=true
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ielts_platform
DB_USER=ielts_user
DB_PASSWORD=secure_password
```

**5. Load environment**:
```powershell
# In PowerShell
$env:NETWORK_MODE = "true"
$env:DB_HOST = "localhost"
$env:DB_PORT = "5432"
$env:DB_NAME = "ielts_platform"
$env:DB_USER = "ielts_user"
$env:DB_PASSWORD = "secure_password"
```

**6. Start Server**:
```powershell
python admin_launcher.py
```

---

### Step 2: Client Machine Setup

**1. Update config.py**:
```python
# Set NETWORK_MODE = True
# Set SERVER_IP = '192.168.1.100'
NETWORK_MODE = True
SERVER_IP = '192.168.1.100'
```

**2. Create .env.client**:
```
NETWORK_MODE=true
SERVER_IP=192.168.1.100
SERVER_PORT=8000
```

**3. Load environment**:
```powershell
# In PowerShell
$env:NETWORK_MODE = "true"
$env:SERVER_IP = "192.168.1.100"
$env:SERVER_PORT = "8000"
```

**4. Test Connectivity**:
```powershell
ping 192.168.1.100
telnet 192.168.1.100 8000
curl http://192.168.1.100:8000/api/health
```

**5. Start Client**:
```powershell
python student_launcher.py
```

---

## 🧪 Testing Checklist

### Server Machine
- [ ] PostgreSQL installed and running
- [ ] Database created
- [ ] User created with correct password
- [ ] config.py updated (NETWORK_MODE = True)
- [ ] .env.server created
- [ ] Server starts without errors
- [ ] API responds to health check
- [ ] Firewall allows port 8000

### Client Machine
- [ ] WiFi connected to same network
- [ ] config.py updated (SERVER_IP = '192.168.1.100')
- [ ] .env.client created
- [ ] Can ping server
- [ ] Can telnet to port 8000
- [ ] Can access API health check
- [ ] Client starts without errors
- [ ] Can login successfully

### Integration
- [ ] Admin can login from server
- [ ] Student can login from client
- [ ] Teacher can login from client
- [ ] Data visible on all machines
- [ ] Exam submissions sync
- [ ] Results visible on all machines
- [ ] No connection errors
- [ ] Performance acceptable

---

## 🔍 Verification Commands

### Server Machine
```powershell
# Check PostgreSQL
psql -U ielts_user -d ielts_platform -c "SELECT 1;"

# Check server listening
netstat -ano | findstr :8000

# Check API
curl http://192.168.1.100:8000/api/health

# Check database connection
curl http://192.168.1.100:8000/api/admin/dashboard
```

### Client Machine
```powershell
# Check network connectivity
ping 192.168.1.100

# Check port accessibility
telnet 192.168.1.100 8000

# Check API
curl http://192.168.1.100:8000/api/health

# Check login
curl -X POST http://192.168.1.100:8000/api/student/login `
  -H "Content-Type: application/json" `
  -d '{"username":"student1","password":"pass123"}'
```

---

## 🚀 Deployment Steps

### Phase 1: Server Setup (1 hour)
1. Install PostgreSQL
2. Create database and user
3. Update config.py
4. Create .env.server
5. Test server connectivity
6. Start server

### Phase 2: Client Setup (30 minutes per client)
1. Update config.py
2. Create .env.client
3. Test connectivity to server
4. Start client
5. Test login and functionality

### Phase 3: Integration Testing (1 hour)
1. Test admin login
2. Test student login
3. Test teacher login
4. Test data sync
5. Test exam submission
6. Test results viewing

### Phase 4: Production Deployment (30 minutes)
1. Configure firewall
2. Set up automatic startup
3. Monitor logs
4. Test failover
5. Document setup

---

## 📊 Network Configuration Summary

```
Server Machine (Admin):
├── IP: 192.168.1.100
├── FastAPI: 0.0.0.0:8000
├── PostgreSQL: localhost:5432
└── NETWORK_MODE: true

Client Machine 1 (Student):
├── IP: 192.168.1.101
├── Connects to: 192.168.1.100:8000
└── NETWORK_MODE: true

Client Machine 2 (Teacher):
├── IP: 192.168.1.102
├── Connects to: 192.168.1.100:8000
└── NETWORK_MODE: true
```

---

## ✅ Success Indicators

- ✅ Server accessible from all clients
- ✅ All clients can login
- ✅ Data syncs between machines
- ✅ No connection errors
- ✅ Performance acceptable
- ✅ Firewall configured
- ✅ PostgreSQL running
- ✅ API responding

---

**Timeline**: 2-3 hours for complete setup

**Complexity**: Medium

**Production Ready**: YES

