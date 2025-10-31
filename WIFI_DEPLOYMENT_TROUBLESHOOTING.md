# WiFi Deployment Troubleshooting Guide

## 🔍 Diagnostic Commands

### On Admin Server Machine

```powershell
# Check IP configuration
ipconfig /all

# Check if port 8000 is listening
netstat -ano | findstr :8000

# Check firewall rules
netsh advfirewall firewall show rule name="IELTS-Platform"

# Test local connectivity
curl http://localhost:8000
curl http://192.168.1.100:8000

# Check running processes
tasklist | findstr Admin.exe
```

### On Client Device

```powershell
# Check WiFi connection
ipconfig /all

# Ping server
ping 192.168.1.100

# Test port connectivity
telnet 192.168.1.100 8000

# Test API endpoint
curl http://192.168.1.100:8000/api/health
```

---

## ❌ Problem 1: Client Cannot Ping Server

### Symptoms
```
Pinging 192.168.1.100 with 32 bytes of data:
Request timed out.
```

### Diagnosis

**Step 1: Verify Admin Machine IP**
```powershell
# On admin machine
ipconfig /all
# Look for: IPv4 Address . . . . . . . . . . : 192.168.1.100
```

**Step 2: Verify WiFi Connection**
```powershell
# On client device
ipconfig /all
# Look for: IPv4 Address in WiFi adapter section
```

**Step 3: Check WiFi Network**
```
On client device:
- Settings → Network & Internet → WiFi
- Verify connected to: IELTS-Network
- Verify signal strength is good
```

### Solutions

**Solution 1: Reconnect to WiFi**
1. On client device, disconnect from WiFi
2. Wait 10 seconds
3. Reconnect to IELTS-Network
4. Try ping again

**Solution 2: Restart Admin Machine**
1. On admin machine, restart
2. Wait for Admin.exe to start
3. Verify IP is 192.168.1.100
4. Try ping from client

**Solution 3: Check Router**
1. Verify router is powered on
2. Check WiFi is enabled
3. Verify SSID is broadcasting
4. Check WiFi password is correct

---

## ❌ Problem 2: Port 8000 Not Responding

### Symptoms
```
telnet 192.168.1.100 8000
Connecting to 192.168.1.100...
Could not open connection to the host, on port 8000: Connect failed
```

### Diagnosis

**Step 1: Check if Admin.exe is Running**
```powershell
# On admin machine
tasklist | findstr Admin.exe
# Should show: Admin.exe

# If not running, start it:
# Click Start Menu → IELTS Platform - Admin Server
```

**Step 2: Check if Port 8000 is Listening**
```powershell
# On admin machine
netstat -ano | findstr :8000
# Should show: LISTENING
```

**Step 3: Check Firewall**
```powershell
# On admin machine
netsh advfirewall firewall show rule name="IELTS-Platform"
# Should show: Enabled
```

### Solutions

**Solution 1: Start Admin.exe**
1. On admin machine, click Start Menu
2. Find "IELTS Platform - Admin Server"
3. Click to launch
4. Wait 5 seconds for server to start
5. Try telnet again

**Solution 2: Check Firewall Rule**
```powershell
# On admin machine, run as Administrator
netsh advfirewall firewall delete rule name="IELTS-Platform"
netsh advfirewall firewall add rule name="IELTS-Platform" dir=in action=allow protocol=tcp localport=8000 remoteip=192.168.1.0/24
```

**Solution 3: Check Port Conflict**
```powershell
# On admin machine
netstat -ano | findstr :8000
# If shows LISTENING, port is in use
# If shows CLOSE_WAIT, restart Admin.exe
```

---

## ❌ Problem 3: "Failed to Load Data" Error

### Symptoms
- Client connects to server
- Login works
- Dashboard shows "Failed to load data"
- Browser console shows API errors

### Diagnosis

**Step 1: Check Browser Console**
```
On client device:
1. Press F12 to open DevTools
2. Go to Console tab
3. Look for error messages
4. Check if server URL is correct (192.168.1.100, not localhost)
```

**Step 2: Check Network Requests**
```
On client device:
1. Press F12 to open DevTools
2. Go to Network tab
3. Perform an action (login, load data)
4. Check if requests go to 192.168.1.100:8000
5. Check response status (should be 200)
```

**Step 3: Check Server URL Detection**
```javascript
// In browser console:
import { getServerInfo } from './utils/serverConfig.js';
console.log(getServerInfo());

// Should show:
{
  serverUrl: "http://192.168.1.100:8000",
  apiUrl: "http://192.168.1.100:8000/api",
  hostname: "192.168.1.100",
  port: "8000"
}
```

### Solutions

**Solution 1: Clear Browser Cache**
1. Press Ctrl+Shift+Delete
2. Select "All time"
3. Check "Cookies and other site data"
4. Click "Clear data"
5. Refresh page

**Solution 2: Check API Endpoint**
```
On client device, open new tab:
http://192.168.1.100:8000/api/health

Should return: {"status": "ok"}
If fails, admin server is not responding
```

**Solution 3: Verify Server URL**
```javascript
// In browser console:
localStorage.getItem('serverUrl')
// Should return: null (auto-detect) or "http://192.168.1.100:8000"

// If wrong, clear it:
localStorage.removeItem('serverUrl')
// Refresh page
```

---

## ❌ Problem 4: Admin Panel Shows "Admin Panel is Locked"

### Symptoms
- Admin login works
- Admin panel shows "Admin panel is locked"
- Cannot access admin features

### Diagnosis

**Step 1: Check Admin Panel Lock Status**
```bash
# On admin machine, open terminal
curl http://localhost:8000/api/admin/panel-lock
# Should return: {"locked": false}
```

### Solutions

**Solution 1: Unlock Admin Panel**
```bash
# On admin machine
curl -X PUT http://localhost:8000/api/admin/panel-lock?locked=false \
  -H "X-Admin-User: admin"
```

**Solution 2: Check Admin Credentials**
1. Verify you're logged in as admin
2. Check credentials are correct
3. Try logging out and back in

---

## ❌ Problem 5: Database Connection Error

### Symptoms
- "Database connection failed"
- "Cannot save data"
- "Error loading submissions"

### Diagnosis

**Step 1: Check SQLite Database**
```powershell
# On admin machine
# Navigate to: C:\Program Files\IELTS Platform Admin\data\
# Should see: ielts.db

# If missing, database needs to be recreated
```

**Step 2: Check Database Permissions**
```powershell
# On admin machine
# Right-click ielts.db
# Properties → Security
# Verify current user has Read/Write permissions
```

### Solutions

**Solution 1: Restart Admin.exe**
1. Stop Admin.exe (Ctrl+C in terminal)
2. Wait 5 seconds
3. Start Admin.exe again
4. Wait for database to initialize

**Solution 2: Check Database File**
```powershell
# On admin machine
# Navigate to: C:\Program Files\IELTS Platform Admin\data\
# Verify ielts.db exists and is not corrupted
# File size should be > 1MB
```

---

## ❌ Problem 6: Slow Performance

### Symptoms
- API responses take > 1 second
- Page loads slowly
- Exams take long to load

### Diagnosis

**Step 1: Check Network Latency**
```powershell
# On client device
ping 192.168.1.100
# Look for: time=X ms
# Should be < 5ms on local WiFi
```

**Step 2: Check WiFi Signal**
```
On client device:
- Settings → Network & Internet → WiFi
- Check signal strength (should be 3-4 bars)
- Check frequency (2.4GHz or 5GHz)
```

**Step 3: Check Server Load**
```powershell
# On admin machine
# Open Task Manager
# Check CPU usage (should be < 50%)
# Check Memory usage (should be < 1GB)
```

### Solutions

**Solution 1: Move Closer to Router**
- Move client device closer to WiFi router
- Reduce distance and obstacles
- Check signal strength improves

**Solution 2: Reduce Concurrent Users**
- Limit number of devices connected
- Stagger exam times
- Reduce background network activity

**Solution 3: Restart Admin Server**
1. Stop Admin.exe
2. Wait 10 seconds
3. Start Admin.exe again
4. Test performance

---

## ✅ Verification Checklist

### Network Connectivity
- [ ] Admin machine has static IP 192.168.1.100
- [ ] Client device can ping 192.168.1.100
- [ ] Client device can telnet to 192.168.1.100:8000
- [ ] WiFi signal is strong (3-4 bars)
- [ ] Network latency < 5ms

### Server Status
- [ ] Admin.exe is running
- [ ] Port 8000 is listening
- [ ] Firewall allows port 8000
- [ ] API health check returns 200 OK
- [ ] Database file exists and is valid

### Client Connection
- [ ] Client can access http://192.168.1.100:8000
- [ ] Login page loads
- [ ] Student login works
- [ ] Teacher login works
- [ ] Admin login works

### Data Operations
- [ ] Can load exam list
- [ ] Can start exam
- [ ] Can submit answers
- [ ] Can view results
- [ ] Data saves to database

### Security
- [ ] Admin panel requires login
- [ ] Teachers cannot access /admin
- [ ] Students cannot access /admin
- [ ] Default password changed
- [ ] Firewall restricts access

---

## 📞 Quick Fixes

| Problem | Quick Fix |
|---------|-----------|
| Cannot ping server | Restart WiFi on client device |
| Port not responding | Restart Admin.exe |
| Failed to load data | Clear browser cache |
| Slow performance | Move closer to router |
| Database error | Restart Admin.exe |
| Admin panel locked | Unlock via API |

---

## 🆘 If All Else Fails

1. **Restart Everything**:
   - Restart admin machine
   - Restart client device
   - Restart WiFi router
   - Wait 2 minutes
   - Try again

2. **Check Logs**:
   - On admin machine, check terminal output
   - Look for error messages
   - Note any stack traces

3. **Verify Installation**:
   - Uninstall Admin.exe
   - Delete installation folder
   - Reinstall from scratch
   - Test again

4. **Contact Support**:
   - Document the issue
   - Include error messages
   - Include network configuration
   - Include steps to reproduce

---

**Status**: 🟢 **TROUBLESHOOTING GUIDE COMPLETE**

