# Network Deployment - Technical Specification

## 🏗️ Architecture Overview

### Current (Single Machine)
```
IELTS-Admin.exe ─┐
IELTS-Student.exe├─→ FastAPI (localhost:8000) ─→ SQLite (local)
IELTS-Teacher.exe┘
```

### New (Network Deployment)
```
┌─────────────────────────────────────────────────────────┐
│ SERVER MACHINE (192.168.1.100)                          │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ FastAPI Server (0.0.0.0:8000)                       │ │
│ │ • Admin Interface (/admin)                          │ │
│ │ • WebSocket Server (/ws/updates)                    │ │
│ │ • API Endpoints (/api/*)                            │ │
│ └─────────────────────────────────────────────────────┘ │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ PostgreSQL Database (localhost:5432)                │ │
│ │ • Concurrent access support                         │ │
│ │ • Connection pooling                                │ │
│ │ • Automatic backups                                 │ │
│ └─────────────────────────────────────────────────────┘ │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ File Storage (/var/ielts-platform/uploads)         │ │
│ │ • Student photos                                    │ │
│ │ • Audio files                                       │ │
│ │ • Exam documents                                    │ │
│ └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
         ▲                    ▲                    ▲
         │                    │                    │
    ┌────┴────┐          ┌────┴────┐         ┌────┴────┐
    │ Student │          │ Student │         │ Teacher │
    │ Device1 │          │ Device2 │         │ Device1 │
    │ (HTTP)  │          │ (HTTP)  │         │ (HTTP)  │
    └─────────┘          └─────────┘         └─────────┘
```

---

## 🔌 Network Communication Protocol

### HTTP/REST API
```
Client Request:
GET http://192.168.1.100:8000/api/exams
Host: 192.168.1.100:8000
Content-Type: application/json

Server Response:
HTTP/1.1 200 OK
Content-Type: application/json
[
  {
    "id": "exam-123",
    "title": "IELTS Listening Test",
    "published": true
  }
]
```

### WebSocket Real-time Updates
```
Client Connection:
ws://192.168.1.100:8000/ws/updates

Server Broadcast (when exam published):
{
  "type": "exam_published",
  "exam_id": "exam-123",
  "timestamp": "2025-10-26T10:30:00Z"
}

Client Receives:
→ Immediately updates UI
→ Shows new exam to students
```

### Polling Fallback
```
If WebSocket unavailable:
- Poll /api/exams every 5 seconds
- Check for new submissions every 3 seconds
- Check for graded results every 2 seconds
```

---

## 📊 Database Schema Changes

### PostgreSQL Connection String
```
postgresql://ielts_user:password@192.168.1.100:5432/ielts_platform
```

### Connection Pool Configuration
```python
POOL_SIZE = 20              # Base connections
MAX_OVERFLOW = 40           # Additional connections
POOL_TIMEOUT = 30           # Wait time for connection
POOL_RECYCLE = 3600         # Recycle connections every hour
```

### Concurrent Access Handling
```
Multiple Students taking exam simultaneously:
- Connection 1: Student A submitting answer
- Connection 2: Student B fetching question
- Connection 3: Teacher viewing submissions
- Connection 4: Admin publishing results

PostgreSQL handles all concurrently with ACID guarantees
```

---

## 🔐 Security Considerations

### Network Security
```
1. Firewall Rules
   - Allow port 8000 (FastAPI) from local network only
   - Allow port 5432 (PostgreSQL) from server only
   - Block external access

2. Authentication
   - Username/password for admin
   - Session tokens for students/teachers
   - Token expiration: 24 hours

3. Data Encryption
   - HTTPS for production (self-signed cert for local network)
   - Database password hashing (bcrypt)
   - Sensitive data encryption at rest
```

### Access Control
```
Admin:
- Full access to all endpoints
- Can create/edit/delete exams
- Can manage users

Teacher:
- Read submissions
- Grade submissions
- Publish results
- Cannot create exams

Student:
- View published exams
- Take exams
- View results
- Cannot access admin/teacher functions
```

---

## 🚀 Performance Specifications

### Expected Performance
```
Concurrent Users: 50+ (1 Admin + 5 Teachers + 44+ Students)

Response Times:
- GET /api/exams: < 100ms
- POST /api/submissions: < 200ms
- GET /api/submissions: < 150ms
- WebSocket update: < 50ms

Database:
- Queries per second: 100+
- Connection pool: 20 active + 40 overflow
- Query timeout: 30 seconds
```

### Scalability
```
Current Setup (Single Server):
- 50 concurrent users
- 1000 exams
- 10,000 submissions

Future Scaling:
- Add read replicas for reporting
- Implement caching layer (Redis)
- Separate file storage (NAS/S3)
- Load balancer for multiple servers
```

---

## 🔄 Data Synchronization

### Real-time Update Flow
```
1. Admin publishes exam
   ↓
2. Server broadcasts WebSocket message
   ↓
3. All connected students receive update
   ↓
4. Student UI refreshes immediately
   ↓
5. Student sees new exam

Latency: < 100ms
```

### Polling Fallback Flow
```
1. Student app polls /api/exams every 5 seconds
   ↓
2. Server returns updated exam list
   ↓
3. Student UI compares with cached data
   ↓
4. If different, refresh UI

Latency: 0-5 seconds
```

### Conflict Resolution
```
Scenario: Two teachers grade same submission simultaneously

Solution:
1. First teacher saves grade
2. Second teacher's save fails (version conflict)
3. Second teacher sees "Submission already graded"
4. Second teacher can view final grade

Database: Optimistic locking with version numbers
```

---

## 🛠️ Configuration Management

### Environment Variables
```
# Network Mode
NETWORK_MODE=true|false

# Database
USE_POSTGRESQL=true|false
DB_HOST=192.168.1.100
DB_PORT=5432
DB_NAME=ielts_platform
DB_USER=ielts_user
DB_PASSWORD=secure_password

# Server
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=*

# Client
SERVER_IP=192.168.1.100
SERVER_PORT=8000
```

### Configuration Files
```
.env.local          → Single machine mode
.env.network        → Network deployment mode
.env.production     → Production deployment
```

---

## 📈 Monitoring & Logging

### Server Logs
```
Location: /var/log/ielts-platform/server.log

Sample:
2025-10-26 10:30:00 - INFO - Student 123 connected
2025-10-26 10:30:05 - INFO - Exam published: exam-456
2025-10-26 10:30:06 - INFO - WebSocket broadcast to 45 clients
2025-10-26 10:30:10 - ERROR - Database connection timeout
```

### Database Logs
```
Location: /var/log/postgresql/ielts_platform.log

Monitoring:
- Connection count
- Query performance
- Lock contention
- Disk usage
```

### Client Logs
```
Location: %APPDATA%\IELTS-Platform\logs\

Files:
- admin.log
- student.log
- teacher.log
```

---

## 🔧 Troubleshooting Guide

### Issue: Client Cannot Connect to Server
```
Diagnosis:
1. Check server IP: ping 192.168.1.100
2. Check port: telnet 192.168.1.100 8000
3. Check firewall: netsh advfirewall show allprofiles
4. Check CORS: browser console for CORS errors

Solution:
- Verify server is running
- Check firewall allows port 8000
- Verify client has correct server IP
- Check network connectivity
```

### Issue: Database Connection Timeout
```
Diagnosis:
1. Check PostgreSQL running: psql -U ielts_user
2. Check connection pool: SELECT count(*) FROM pg_stat_activity
3. Check network: ping database server

Solution:
- Restart PostgreSQL
- Increase connection pool size
- Check network latency
- Verify database credentials
```

### Issue: Real-time Updates Not Working
```
Diagnosis:
1. Check WebSocket: browser DevTools → Network → WS
2. Check server logs for WebSocket errors
3. Check firewall allows WebSocket

Solution:
- Restart server
- Check firewall rules
- Fall back to polling
- Check browser console for errors
```

---

## ✅ Deployment Checklist

- [ ] PostgreSQL installed and running
- [ ] Database created and migrated
- [ ] Server configured for network mode
- [ ] Firewall rules configured
- [ ] CORS configured for network IPs
- [ ] Client configuration UI working
- [ ] WebSocket connection working
- [ ] Polling fallback working
- [ ] Load testing passed (50+ users)
- [ ] Network failure recovery tested
- [ ] Backups configured
- [ ] Monitoring configured
- [ ] Documentation updated
- [ ] Team trained

---

**Status**: Technical Specification Complete
**Next**: Begin Phase 1 Implementation

