# Network Deployment - Quick Start Guide

## ⚡ 5-Minute Overview

### Current State
- ❌ Single machine only
- ❌ SQLite (local file)
- ❌ localhost:8000 only
- ❌ No network support

### After Implementation
- ✅ Multiple machines on WiFi
- ✅ PostgreSQL (network database)
- ✅ 0.0.0.0:8000 (network accessible)
- ✅ Real-time synchronization

---

## 🎯 What Needs to Change

### 1. Database (SQLite → PostgreSQL)
```
BEFORE: %APPDATA%\IELTS-Platform\ielts.db (local file)
AFTER:  postgresql://192.168.1.100:5432/ielts_platform (network)
```

### 2. Server Binding
```
BEFORE: HOST = '127.0.0.1' (localhost only)
AFTER:  HOST = '0.0.0.0' (all interfaces)
```

### 3. CORS Configuration
```
BEFORE: ['http://localhost:8000', 'http://127.0.0.1:8000']
AFTER:  ['*'] or specific network IPs
```

### 4. Client Configuration
```
BEFORE: Hardcoded localhost:8000
AFTER:  Configurable server IP (192.168.1.100:8000)
```

### 5. Real-time Updates
```
BEFORE: Database polling (slow)
AFTER:  WebSocket + polling (fast)
```

---

## 📋 Implementation Phases

### Phase 1: Database Migration
**Time**: 2-3 days
**Files**: 
- `backend/migrate_to_postgresql.py` (NEW)
- `backend/database_config.py` (NEW)
- `backend/database.py` (MODIFY)

**Steps**:
1. Install PostgreSQL
2. Create database and user
3. Run migration script
4. Test data integrity

### Phase 2: Network Configuration
**Time**: 1-2 days
**Files**:
- `build/windows-exe/shared/config.py` (MODIFY)
- `backend/server.py` (MODIFY)
- `backend/server_discovery.py` (NEW)

**Steps**:
1. Update config for network mode
2. Change server binding to 0.0.0.0
3. Update CORS configuration
4. Test network accessibility

### Phase 3: Client Configuration
**Time**: 2-3 days
**Files**:
- `frontend/src/components/ServerConfig.jsx` (NEW)
- `frontend/src/api/client.js` (NEW)

**Steps**:
1. Create server configuration UI
2. Implement API client with server config
3. Add connection validation
4. Test on multiple machines

### Phase 4: Real-time Sync
**Time**: 2-3 days
**Files**:
- `backend/websocket_manager.py` (NEW)
- `backend/server.py` (ADD WebSocket endpoint)
- `frontend/src/hooks/useWebSocket.js` (NEW)

**Steps**:
1. Implement WebSocket manager
2. Add WebSocket endpoint
3. Implement client-side WebSocket
4. Add polling fallback

### Phase 5: Testing & Deployment
**Time**: 3-5 days
**Activities**:
1. Multi-device testing
2. Load testing (50+ users)
3. Network failure scenarios
4. Production deployment

---

## 🚀 Quick Deployment Steps

### Server Setup (Admin Machine)

```bash
# 1. Install PostgreSQL
choco install postgresql

# 2. Create database
psql -U postgres
CREATE DATABASE ielts_platform;
CREATE USER ielts_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE ielts_platform TO ielts_user;

# 3. Migrate data
cd backend
python migrate_to_postgresql.py

# 4. Update .env
set NETWORK_MODE=true
set USE_POSTGRESQL=true
set DB_HOST=192.168.1.100
set DB_USER=ielts_user
set DB_PASSWORD=secure_password

# 5. Start server
python server.py
# Server now accessible at: http://192.168.1.100:8000
```

### Client Setup (Student/Teacher Machines)

```bash
# 1. Configure server IP
# Option A: Edit .env
set SERVER_IP=192.168.1.100
set SERVER_PORT=8000

# Option B: Use UI
# Launch app → Settings → Server Configuration
# Enter: 192.168.1.100:8000
# Click: Test Connection

# 2. Launch application
IELTS-Student.exe
# or
IELTS-Teacher.exe

# 3. Verify connection
# Check browser console for connection status
# Should see: "Connected to server 192.168.1.100:8000"
```

---

## 🔍 Verification Checklist

### Server
- [ ] PostgreSQL running: `psql -U ielts_user -d ielts_platform`
- [ ] Database migrated: `SELECT COUNT(*) FROM exams;`
- [ ] Server running: `http://192.168.1.100:8000`
- [ ] Admin interface accessible: `http://192.168.1.100:8000/admin`

### Network
- [ ] Ping server: `ping 192.168.1.100`
- [ ] Port open: `telnet 192.168.1.100 8000`
- [ ] Firewall allows: `netsh advfirewall show allprofiles`

### Client
- [ ] Can reach server: `http://192.168.1.100:8000/api/health`
- [ ] Student app connects: Launch IELTS-Student.exe
- [ ] Teacher app connects: Launch IELTS-Teacher.exe
- [ ] Real-time updates work: Publish exam, see on all clients

---

## 📊 Network Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│              WiFi Network (192.168.1.x)                 │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌──────────────────────────────────────────────────┐   │
│  │ SERVER (192.168.1.100)                           │   │
│  │ • FastAPI: 0.0.0.0:8000                          │   │
│  │ • PostgreSQL: localhost:5432                     │   │
│  │ • IELTS-Admin.exe (local)                        │   │
│  └──────────────────────────────────────────────────┘   │
│           ▲                    ▲                         │
│           │                    │                         │
│  ┌────────┴────────┐  ┌────────┴────────┐              │
│  │ STUDENT DEVICES │  │ TEACHER DEVICES │              │
│  │                 │  │                 │              │
│  │ • Device 1      │  │ • Device 1      │              │
│  │ • Device 2      │  │ • Device 2      │              │
│  │ • Device 3      │  │ • Device 3      │              │
│  │ • ...           │  │ • ...           │              │
│  │ • Device 44     │  │ • Device 5      │              │
│  │                 │  │                 │              │
│  │ IELTS-Student   │  │ IELTS-Teacher   │              │
│  │ .exe            │  │ .exe            │              │
│  └─────────────────┘  └─────────────────┘              │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

---

## 🔧 Configuration Files

### Server: `.env.network`
```
NETWORK_MODE=true
USE_POSTGRESQL=true
DB_HOST=192.168.1.100
DB_PORT=5432
DB_NAME=ielts_platform
DB_USER=ielts_user
DB_PASSWORD=secure_password
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=*
```

### Client: `.env.network`
```
NETWORK_MODE=true
SERVER_IP=192.168.1.100
SERVER_PORT=8000
```

---

## 📞 Troubleshooting

### Client Cannot Connect
```
1. Verify server IP: ping 192.168.1.100
2. Check port: telnet 192.168.1.100 8000
3. Check firewall: netsh advfirewall show allprofiles
4. Restart client application
```

### Database Connection Error
```
1. Check PostgreSQL: psql -U ielts_user
2. Verify credentials in .env
3. Check network: ping database server
4. Restart PostgreSQL service
```

### Real-time Updates Not Working
```
1. Check WebSocket: browser DevTools → Network → WS
2. Check server logs for errors
3. Verify firewall allows WebSocket
4. Fall back to polling (automatic)
```

---

## 📈 Performance Targets

| Metric | Target |
|--------|--------|
| Concurrent Users | 50+ |
| API Response Time | < 200ms |
| WebSocket Update | < 50ms |
| Database Queries/sec | 100+ |
| Connection Pool | 20 active + 40 overflow |

---

## 🎓 Key Concepts

### Centralized Server Architecture
- One server machine (Admin device)
- Multiple client machines (Students/Teachers)
- All access same PostgreSQL database
- Real-time synchronization via WebSocket

### Network Communication
- HTTP/REST for API calls
- WebSocket for real-time updates
- Polling fallback if WebSocket unavailable

### Database
- PostgreSQL (network-capable)
- Connection pooling for performance
- ACID transactions for data integrity

### Security
- Firewall rules (port 8000 from local network only)
- Authentication (username/password)
- Session tokens (24-hour expiration)

---

## 📚 Documentation Files

1. **NETWORK_DEPLOYMENT_ANALYSIS.md** - Current state analysis
2. **NETWORK_DEPLOYMENT_IMPLEMENTATION_PLAN.md** - Detailed implementation
3. **NETWORK_DEPLOYMENT_TECHNICAL_SPEC.md** - Technical specifications
4. **NETWORK_DEPLOYMENT_QUICK_START.md** - This file

---

## ✅ Next Steps

1. **Review** all documentation
2. **Decide** on implementation timeline
3. **Prepare** server machine (install PostgreSQL)
4. **Execute** Phase 1 (database migration)
5. **Test** thoroughly before Phase 2

---

**Status**: Ready for Implementation
**Estimated Timeline**: 2-3 weeks
**Complexity**: Medium
**Risk Level**: Low (backward compatible)

Start with Phase 1: Database Migration

