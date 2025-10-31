# ⚡ WiFi Deployment - QUICK START (5 Minutes)

**Status**: ✅ READY NOW  
**Time**: 5 minutes  
**Database**: SQLite (Local)

---

## 🚀 QUICK START COMMANDS

### Admin Machine (PowerShell as Admin)

```powershell
# 1. Set Static IP
netsh interface ip set address name="WiFi" static 192.168.1.100 255.255.255.0 192.168.1.1

# 2. Add Firewall Rule
netsh advfirewall firewall add rule name="IELTS-Platform" dir=in action=allow protocol=tcp localport=8000 remoteip=192.168.1.0/24

# 3. Verify IP
ipconfig

# 4. Run Admin Application
cd "installer\admin_installer\Output"
.\IELTS_Platform_Admin_Setup.exe

# 5. Open Browser
start http://localhost:8000
```

### Client Device

```powershell
# 1. Connect to WiFi
# SSID: IELTS-Network
# Password: secure_password

# 2. Run Student/Teacher Installer
cd "installer\client_installer\Output"
.\IELTS_Platform_Student_Setup.exe

# 3. Open Browser
start http://192.168.1.100:8000
```

---

## 📊 NETWORK INFO

| Item | Value |
|------|-------|
| **Server IP** | 192.168.1.100 |
| **Port** | 8000 |
| **WiFi SSID** | IELTS-Network |
| **WiFi Password** | secure_password |
| **Database** | SQLite (Local) |
| **Admin URL** | http://localhost:8000 |
| **Client URL** | http://192.168.1.100:8000 |

---

## 🔐 DEFAULT CREDENTIALS

| Role | ID | Password |
|------|----|----|
| **Admin** | admin | admin123 |
| **Student** | STU-2025-001 | password123 |
| **Teacher** | TCH-000001 | (auto-generated) |

⚠️ **CHANGE ADMIN PASSWORD IMMEDIATELY!**

---

## ✅ VERIFICATION CHECKLIST

```powershell
# 1. Check IP Address
ipconfig
# Should show: 192.168.1.100

# 2. Ping Router
ping 192.168.1.1
# Should respond

# 3. Check Firewall Rule
netsh advfirewall firewall show rule name="IELTS-Platform"
# Should show: Enabled

# 4. Check Database
dir backend\data\ielts.db
# Should exist

# 5. Test Admin URL
start http://localhost:8000
# Should load admin panel

# 6. Test Client URL
start http://192.168.1.100:8000
# Should load student/teacher interface
```

---

## 🎯 DEPLOYMENT TIMELINE

| Step | Time | Action |
|------|------|--------|
| 1 | 1 min | Set static IP |
| 2 | 1 min | Add firewall rule |
| 3 | 1 min | Run admin installer |
| 4 | 1 min | Connect client to WiFi |
| 5 | 1 min | Run client installer |
| **Total** | **5 min** | **Ready!** |

---

## 🔧 QUICK FIXES

### Cannot Connect?
```powershell
# Restart Admin.exe
taskkill /IM Admin.exe /F
cd "installer\admin_installer\Output"
.\IELTS_Platform_Admin_Setup.exe
```

### Slow Performance?
```powershell
# Restart WiFi Router
# Move closer to router
# Reduce concurrent users
```

### Database Error?
```powershell
# Check database exists
dir backend\data\ielts.db

# Verify tables
sqlite3 backend\data\ielts.db ".tables"
```

---

## 📱 SUPPORTED DEVICES

✅ Windows PC  
✅ Mac  
✅ Linux  
✅ Android  
✅ iOS  
✅ Tablets  

---

## 🎓 WHAT'S INCLUDED

✅ Admin Panel (Create exams, manage students)  
✅ Student Interface (Take exams, view results)  
✅ Teacher Interface (Grade submissions, publish results)  
✅ SQLite Database (100% local, no external dependencies)  
✅ Multi-device Support (Automatic server detection)  
✅ Security Features (Admin authentication, session management)  

---

## 🚀 YOU'RE READY!

**Everything is built and ready to deploy.**

Just follow the Quick Start Commands above and you'll be running in 5 minutes!

---

**Status**: 🟢 READY FOR DEPLOYMENT ✅

