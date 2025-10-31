# 100% Local WiFi - Quick Configuration Guide

## ⚡ 5-Minute Quick Start

### What You Need
- 1 Server Machine (Admin device) - 192.168.1.100
- WiFi Router (offline, no internet)
- Multiple Client Machines (Student/Teacher devices)
- All on same WiFi network

---

## 🚀 Quick Setup (Copy-Paste Commands)

### SERVER MACHINE (Admin Device)

#### 1. Set Static IP (Run as Administrator)
```powershell
netsh interface ip set address name="WiFi" static 192.168.1.100 255.255.255.0 192.168.1.1
ipconfig /all
```

#### 2. Install PostgreSQL
```bash
choco install postgresql
# During installation:
# - Port: 5432
# - Password: secure_password
```

#### 3. Create Database
```bash
psql -U postgres
CREATE DATABASE ielts_platform;
CREATE USER ielts_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE ielts_platform TO ielts_user;
\q
```

#### 4. Configure Firewall
```powershell
netsh advfirewall firewall add rule name="IELTS-Server" dir=in action=allow protocol=tcp localport=8000 remoteip=192.168.1.0/24
netsh advfirewall firewall add rule name="PostgreSQL" dir=in action=allow protocol=tcp localport=5432 remoteip=192.168.1.0/24
```

#### 5. Start Backend Server
```bash
cd backend
pip install -r requirements.txt
python migrate_to_postgresql.py

set NETWORK_MODE=true
set SERVER_IP=0.0.0.0
set DB_HOST=localhost
set DB_USER=ielts_user
set DB_PASSWORD=secure_password

python server.py
# Server running at http://192.168.1.100:8000
```

#### 6. Launch Admin App
```bash
IELTS-Admin.exe
# Opens http://192.168.1.100:8000/admin
```

---

### CLIENT MACHINES (Student/Teacher Devices)

#### 1. Connect to WiFi
```
WiFi Network: "IELTS-Network"
Password: "secure_password"
```

#### 2. Verify Connection
```powershell
ping 192.168.1.100
# Should see: Reply from 192.168.1.100
```

#### 3. Create .env File
```
Create file: .env

Content:
NETWORK_MODE=true
SERVER_IP=192.168.1.100
SERVER_PORT=8000
```

#### 4. Launch Application
```bash
# For Student
IELTS-Student.exe

# For Teacher
IELTS-Teacher.exe
```

---

## ✅ Verification (Copy-Paste Commands)

### On Server Machine
```bash
# Check PostgreSQL
psql -U ielts_user -d ielts_platform
SELECT COUNT(*) FROM exams;
\q

# Check FastAPI
curl http://192.168.1.100:8000/api/health

# Check Firewall
netsh advfirewall show allprofiles
```

### On Client Machine
```powershell
# Check WiFi
ipconfig /all

# Check Server Connectivity
ping 192.168.1.100

# Check Port 8000
telnet 192.168.1.100 8000

# Check API
curl http://192.168.1.100:8000/api/health
```

---

## 🔧 Configuration Files

### Server: `.env`
```
NETWORK_MODE=true
SERVER_IP=0.0.0.0
SERVER_PORT=8000
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ielts_platform
DB_USER=ielts_user
DB_PASSWORD=secure_password
CORS_ORIGINS=*
```

### Client: `.env`
```
NETWORK_MODE=true
SERVER_IP=192.168.1.100
SERVER_PORT=8000
```

---

## 📊 Network Configuration

### WiFi Router Settings
```
SSID: IELTS-Network
Password: secure_password
IP Range: 192.168.1.0/24
Gateway: 192.168.1.1
DHCP: 192.168.1.100 - 192.168.1.200
DNS: 192.168.1.100 (server machine)
Internet: DISCONNECTED (offline)
```

### IP Assignments
```
Server Machine: 192.168.1.100 (Static)
Student Devices: 192.168.1.101-150 (DHCP)
Teacher Devices: 192.168.1.151-200 (DHCP)
```

---

## 🔒 Security Checklist

- [ ] WiFi password set: "secure_password"
- [ ] Database password set: "secure_password"
- [ ] Firewall allows port 8000 from 192.168.1.0/24 only
- [ ] Firewall allows port 5432 from 192.168.1.0/24 only
- [ ] Internet disconnected from router
- [ ] All devices on same WiFi network
- [ ] Server machine has static IP 192.168.1.100

---

## 🚨 Troubleshooting

### Client Cannot Connect
```powershell
# 1. Check WiFi connection
ipconfig /all

# 2. Check server IP
ping 192.168.1.100

# 3. Check port 8000
telnet 192.168.1.100 8000

# 4. Check firewall
netsh advfirewall show allprofiles
```

### Database Connection Error
```bash
# 1. Check PostgreSQL running
psql -U ielts_user

# 2. Check database exists
psql -U ielts_user -d ielts_platform

# 3. Restart PostgreSQL
net stop PostgreSQL14
net start PostgreSQL14
```

### Server Not Responding
```bash
# 1. Check server running
curl http://192.168.1.100:8000/api/health

# 2. Check logs
# Look in backend/logs/

# 3. Restart server
# Stop current process
# Run: python server.py again
```

---

## 📈 Performance Expectations

```
Concurrent Users: 50+
API Response Time: < 100ms
WebSocket Update: < 50ms
Network Latency: < 5ms (local WiFi)
Bandwidth per User: ~4KB/sec
```

---

## 🎯 Data Flow Example

### Admin Creates Exam
```
1. Admin opens IELTS-Admin.exe
   ↓
2. Admin creates exam in UI
   ↓
3. POST /api/exams → FastAPI Server
   ↓
4. Server saves to PostgreSQL
   ↓
5. Server broadcasts via WebSocket
   ↓
6. All connected students see exam within 100ms
```

### Student Takes Exam
```
1. Student opens IELTS-Student.exe
   ↓
2. Student sees exam list (from database)
   ↓
3. Student clicks "Start Exam"
   ↓
4. GET /api/exams/{id}/questions → FastAPI Server
   ↓
5. Server returns questions from PostgreSQL
   ↓
6. Student answers questions
   ↓
7. POST /api/submissions → FastAPI Server
   ↓
8. Server saves submission to PostgreSQL
   ↓
9. Teacher sees submission immediately
```

### Teacher Grades Exam
```
1. Teacher opens IELTS-Teacher.exe
   ↓
2. Teacher sees submissions (from database)
   ↓
3. Teacher grades submission
   ↓
4. PUT /api/submissions/{id}/grade → FastAPI Server
   ↓
5. Server saves grade to PostgreSQL
   ↓
6. Server broadcasts via WebSocket
   ↓
7. Student sees grade within 100ms
```

---

## 📋 Pre-Deployment Checklist

### Hardware
- [ ] Server machine ready (Admin device)
- [ ] WiFi router ready (offline)
- [ ] Client machines ready (Student/Teacher devices)
- [ ] All machines have WiFi capability

### Software
- [ ] Python 3.9+ installed on server
- [ ] PostgreSQL installed on server
- [ ] Node.js installed on server (for frontend build)
- [ ] FastAPI backend ready
- [ ] React frontend built
- [ ] Windows executables created

### Network
- [ ] WiFi router configured (offline)
- [ ] Server machine has static IP 192.168.1.100
- [ ] Firewall rules configured
- [ ] All devices can ping server
- [ ] All devices can reach port 8000

### Database
- [ ] PostgreSQL running
- [ ] Database created
- [ ] User created
- [ ] Data migrated
- [ ] Backups configured

### Applications
- [ ] IELTS-Admin.exe ready
- [ ] IELTS-Student.exe ready
- [ ] IELTS-Teacher.exe ready
- [ ] .env files configured
- [ ] All apps can connect to server

---

## 🎓 Key Points

✅ **100% Offline**: No internet required
✅ **Local WiFi Only**: All communication on local network
✅ **No External Services**: No cloud, no CDN, no APIs
✅ **Complete Control**: Full control over all data
✅ **Privacy**: No data leaves the network
✅ **Fast**: Local network communication (< 5ms latency)
✅ **Secure**: Isolated from external threats
✅ **Scalable**: Supports 50+ concurrent users

---

## 📞 Quick Reference

### Common Commands
```bash
# Check network
ipconfig /all
ping 192.168.1.100

# Check PostgreSQL
psql -U ielts_user -d ielts_platform

# Check FastAPI
curl http://192.168.1.100:8000/api/health

# Check firewall
netsh advfirewall show allprofiles

# Restart services
net stop PostgreSQL14
net start PostgreSQL14
```

### Important IPs
```
Server: 192.168.1.100
Gateway: 192.168.1.1
Students: 192.168.1.101-150
Teachers: 192.168.1.151-200
```

### Important Ports
```
FastAPI: 8000
PostgreSQL: 5432
WiFi: 2.4GHz or 5GHz
```

---

## 🚀 Next Steps

1. **Setup WiFi Router** (offline, no internet)
2. **Configure Server Machine** (static IP, PostgreSQL)
3. **Configure Client Machines** (connect to WiFi)
4. **Deploy Applications** (Admin, Student, Teacher)
5. **Run Verification Checklist** (ensure everything works)
6. **Start Using** (create exams, students take exams)

---

**Status**: ✅ Ready for 100% Local WiFi Deployment

**Key**: NO INTERNET REQUIRED - Completely offline!

**Start**: Follow Quick Setup above

