# WiFi Deployment Setup Guide - Complete ✅

## 🎯 Overview

This guide walks you through setting up the IELTS Platform for WiFi deployment with:
- ✅ 100% local SQLite database (no PostgreSQL needed)
- ✅ Admin server on one machine
- ✅ Multiple student/teacher devices on same WiFi
- ✅ Automatic server IP detection
- ✅ Enterprise-grade security

---

## 📋 Prerequisites

### Hardware Required
- [ ] 1 Server Machine (Admin device) - will run Admin.exe
- [ ] WiFi Router (can be offline, no internet needed)
- [ ] 1+ Client Machines (Student/Teacher devices)
- [ ] All machines have WiFi capability

### Software Already Installed
- ✅ Admin.exe (rebuilt with security updates)
- ✅ Student.exe (with dynamic server URL detection)
- ✅ Teacher.exe (with dynamic server URL detection)
- ✅ SQLite database (100% local, no setup needed)

---

## 🚀 STEP 1: Prepare Admin Server Machine

### 1.1 Set Static IP Address

**On Admin Machine (Windows)**:

```powershell
# Run as Administrator
# Open Command Prompt as Admin

# Set static IP to 192.168.1.100
netsh interface ip set address name="WiFi" static 192.168.1.100 255.255.255.0 192.168.1.1

# Verify the IP was set
ipconfig /all
```

**Expected Output**:
```
WiFi adapter WiFi:
   IPv4 Address. . . . . . . . . . : 192.168.1.100
   Subnet Mask . . . . . . . . . . : 255.255.255.0
   Default Gateway . . . . . . . . : 192.168.1.1
```

### 1.2 Configure Windows Firewall

**Allow port 8000 for IELTS Platform**:

```powershell
# Run as Administrator

# Add firewall rule for IELTS Platform
netsh advfirewall firewall add rule name="IELTS-Platform" dir=in action=allow protocol=tcp localport=8000 remoteip=192.168.1.0/24

# Verify the rule was added
netsh advfirewall firewall show rule name="IELTS-Platform"
```

### 1.3 Verify Network Configuration

```powershell
# Check network status
ipconfig /all

# Test connectivity (should work after WiFi setup)
ping 192.168.1.100
```

---

## 🌐 STEP 2: Configure WiFi Router

### 2.1 Router Settings

**Configure your WiFi router**:

| Setting | Value |
|---------|-------|
| SSID (Network Name) | `IELTS-Network` |
| Password | `secure_password` |
| IP Range | `192.168.1.0/24` |
| Gateway | `192.168.1.1` |
| DHCP Range | `192.168.1.101 - 192.168.1.200` |
| Internet | **DISCONNECTED** (offline) |

### 2.2 IP Assignment Strategy

```
Server Machine: 192.168.1.100 (Static - set in Step 1.1)
Student Devices: 192.168.1.101-150 (DHCP)
Teacher Devices: 192.168.1.151-200 (DHCP)
```

### 2.3 Verify Router Configuration

1. Connect admin machine to WiFi
2. Open browser: `http://192.168.1.1` (router admin panel)
3. Verify:
   - [ ] SSID is `IELTS-Network`
   - [ ] WiFi password is set
   - [ ] DHCP is enabled
   - [ ] Internet is disconnected

---

## 💻 STEP 3: Deploy Admin Application

### 3.1 Install Admin.exe

**On Admin Machine**:

1. Navigate to: `installer\admin_installer\Output\`
2. Double-click: `IELTS_Platform_Admin_Setup.exe`
3. Follow installation wizard:
   - Click "Next"
   - Accept license
   - Choose installation folder (default OK)
   - Click "Install"
   - Check "Launch Admin Server"
   - Click "Finish"

### 3.2 Verify Admin Server Started

**Expected behavior**:
- [ ] Admin.exe starts automatically
- [ ] Browser opens to: `http://localhost:8000`
- [ ] You see IELTS Platform login page
- [ ] Terminal shows: `INFO: Uvicorn running on http://0.0.0.0:8000`

### 3.3 Login to Admin Panel

1. Click "Admin Login"
2. Enter credentials:
   - Username: `admin`
   - Password: `admin123`
3. Click "Login"
4. You should see admin dashboard

### 3.4 Change Default Password

⚠️ **IMPORTANT**: Change the default password immediately!

1. Go to Settings (if available)
2. Change password from `admin123` to something secure
3. Save changes
4. Logout and login with new password

---

## 📱 STEP 4: Deploy Client Applications

### 4.1 On Student/Teacher Devices

**For Each Client Device**:

1. **Connect to WiFi**:
   - WiFi Network: `IELTS-Network`
   - Password: `secure_password`

2. **Verify Connection**:
   ```powershell
   # Open Command Prompt
   ping 192.168.1.100
   # Should see: Reply from 192.168.1.100
   ```

3. **Install Student.exe** (for students):
   - Navigate to: `installer\client_installer\Output\`
   - Double-click: `IELTS_Platform_Student_Setup.exe`
   - Follow wizard and click "Finish"

4. **Install Teacher.exe** (for teachers):
   - Navigate to: `installer\client_installer\Output\`
   - Double-click: `IELTS_Platform_Teacher_Setup.exe`
   - Follow wizard and click "Finish"

### 4.2 Launch Client Application

**On Client Device**:

1. Click Start Menu
2. Find "IELTS Platform - Student" or "IELTS Platform - Teacher"
3. Click to launch
4. Browser opens to: `http://192.168.1.100:8000`
5. You see login page

---

## ✅ STEP 5: Test Multi-Device Connection

### 5.1 Test Student Login

**On Client Device**:

1. Click "Student Login"
2. Enter credentials:
   - Email: `student@example.com`
   - Password: `password123`
3. Click "Login"
4. Verify:
   - [ ] Dashboard loads
   - [ ] Exams are visible
   - [ ] No "Failed to load data" errors
   - [ ] Browser console shows server URL: `192.168.1.100:8000`

### 5.2 Test Teacher Login

**On Client Device**:

1. Go back to login page
2. Click "Teacher Login"
3. Enter credentials:
   - Email: `teacher@example.com`
   - Password: `password123`
4. Click "Login"
5. Verify:
   - [ ] Dashboard loads
   - [ ] Student submissions visible
   - [ ] No errors

### 5.3 Test Database Operations

**On Client Device**:

1. **Student**: Take an exam and submit answers
2. **Teacher**: View the submission and grade it
3. **Admin**: Verify submission appears in admin panel
4. Verify:
   - [ ] Data saves to database
   - [ ] Data syncs across devices
   - [ ] No connection errors

---

## 🔍 STEP 6: Verify Server URL Detection

### 6.1 Check Browser Console

**On Client Device**:

1. Open browser DevTools (F12)
2. Go to "Console" tab
3. Should see logs like:
   ```
   [ServerConfig] Using window.location: http://192.168.1.100:8000
   [BackendService] Initialized with server URL: http://192.168.1.100:8000
   ```

### 6.2 Check Network Requests

**On Client Device**:

1. Open browser DevTools (F12)
2. Go to "Network" tab
3. Perform an action (login, load data, etc.)
4. Verify all API calls go to: `http://192.168.1.100:8000/api/...`
5. All requests should return: `200 OK`

---

## 🔒 STEP 7: Security Verification

### 7.1 Admin Panel Security

- [ ] Admin panel requires login
- [ ] Teachers cannot access `/admin`
- [ ] Students cannot access `/admin`
- [ ] Default password changed
- [ ] Admin panel lock working

### 7.2 Network Security

- [ ] Firewall allows only port 8000
- [ ] WiFi password is set
- [ ] Internet is disconnected
- [ ] Only authorized devices on network

---

## 📊 Testing Checklist

- [ ] Admin machine has static IP 192.168.1.100
- [ ] Firewall allows port 8000
- [ ] WiFi router configured (offline)
- [ ] Admin.exe installed and running
- [ ] Student.exe installed on client device
- [ ] Teacher.exe installed on client device
- [ ] Client device connects to WiFi
- [ ] Client device can ping 192.168.1.100
- [ ] Student login works from client device
- [ ] Teacher login works from client device
- [ ] Database operations work from client device
- [ ] Server URL detected correctly (192.168.1.100)
- [ ] All API calls go to correct server
- [ ] No "Failed to load data" errors
- [ ] Admin panel security working

---

## 🚨 Troubleshooting

### Client Cannot Connect to Server

```powershell
# On client device:
ping 192.168.1.100
# Should see: Reply from 192.168.1.100

# If fails:
# 1. Check WiFi connection
# 2. Verify admin machine IP is 192.168.1.100
# 3. Check firewall on admin machine
```

### "Failed to load data" Error

1. Check browser console (F12)
2. Verify server URL is `192.168.1.100:8000` (not `localhost`)
3. Check Network tab for failed requests
4. Verify admin server is running

### Admin Server Not Starting

1. Check if port 8000 is already in use
2. Restart Admin.exe
3. Check Windows Firewall settings
4. Check backend logs

---

## 🎯 Performance Expectations

```
Concurrent Users: 50+
API Response Time: < 100ms
Network Latency: < 5ms (local WiFi)
Bandwidth per User: ~4KB/sec
Database: SQLite (100% local)
```

---

## ✅ Deployment Complete!

When all steps are done:
- ✅ Admin server running on 192.168.1.100
- ✅ Multiple clients connected via WiFi
- ✅ All devices accessing shared SQLite database
- ✅ Security features active
- ✅ Multi-device synchronization working

---

## 📞 Quick Reference

### Important IPs
```
Server: 192.168.1.100
Gateway: 192.168.1.1
Students: 192.168.1.101-150
Teachers: 192.168.1.151-200
```

### Important Ports
```
IELTS Platform: 8000
SQLite Database: Local (no port)
```

### Default Credentials
```
Admin: admin / admin123 (CHANGE IMMEDIATELY!)
Student: student@example.com / password123
Teacher: teacher@example.com / password123
```

---

**Status**: 🟢 **READY FOR DEPLOYMENT**

