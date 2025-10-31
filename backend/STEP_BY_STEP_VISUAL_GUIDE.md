# Step-by-Step Visual Testing Guide

## 🎯 Complete Walkthrough with Screenshots

---

## STEP 1️⃣: Find Your Computer's IP Address

### On Your Main Computer:

**Open PowerShell:**
```
Windows Key + R
Type: powershell
Press Enter
```

**Type this command:**
```powershell
ipconfig
```

**You'll see output like this:**
```
Ethernet adapter Ethernet:
   Connection-specific DNS Suffix  . : 
   Link-local IPv6 Address . . . . . : fe80::1234:5678:9abc:def0%5
   IPv4 Address. . . . . . . . . . . : 192.168.1.100  ← THIS IS YOUR IP!
   Subnet Mask . . . . . . . . . . . : 255.255.255.0
   Default Gateway . . . . . . . . . : 192.168.1.1
```

**📝 Write down your IP:**
```
My IP Address: 192.168.1.100
```

---

## STEP 2️⃣: Verify Backend is Running

### Check Your Backend Terminal:

**You should see this message:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**If you see this, backend is running! ✅**

**If NOT running, start it:**
```powershell
cd "c:\Users\Aminul\Downloads\Final Exam Interface\Final Exam interface"
python backend/server.py
```

---

## STEP 3️⃣: Test on Your Main Computer First

### On Your Main Computer Browser:

**Open any browser (Chrome, Edge, Firefox)**

**Type in address bar:**
```
http://localhost:8000
```

**Press Enter**

**You should see:**
```
┌─────────────────────────────────────┐
│   IELTS PLATFORM LOGIN PAGE         │
│                                     │
│  [ Student Login ]  [ Admin Login ] │
│                                     │
└─────────────────────────────────────┘
```

**If you see this, everything is working! ✅**

---

## STEP 4️⃣: Test on Another Device (Phone/Tablet/Laptop)

### Make Sure:
- [ ] Other device is on **SAME WiFi** as your computer
- [ ] You have the IP address from Step 1

### On the Other Device:

**Open browser (Chrome, Safari, Firefox, Edge)**

**Type in address bar:**
```
http://192.168.1.100:8000
```

**Replace 192.168.1.100 with YOUR IP from Step 1**

**Press Enter**

**You should see:**
```
┌─────────────────────────────────────┐
│   IELTS PLATFORM LOGIN PAGE         │
│                                     │
│  [ Student Login ]  [ Admin Login ] │
│                                     │
└─────────────────────────────────────┘
```

**If you see this, multi-device access works! ✅**

---

## STEP 5️⃣: Test Student Login

### On the Other Device:

**Click "Student Login"**

**Enter:**
```
Email: student@example.com
Password: password123
```

**Click Login**

**You should see:**
```
┌──────────────────────────────────────┐
│   STUDENT DASHBOARD                  │
│                                      │
│   Available Exams:                   │
│   ✓ IELTS Listening Test             │
│   ✓ IELTS Reading Test               │
│   ✓ IELTS Writing Test               │
│                                      │
└──────────────────────────────────────┘
```

**If you see this, student login works! ✅**

---

## STEP 6️⃣: Test Admin Login

### On the Other Device:

**Go back to login page:**
```
http://192.168.1.100:8000
```

**Click "Admin Login"**

**Enter:**
```
Email: admin@example.com
Password: admin123
```

**Click Login**

**You should see:**
```
┌──────────────────────────────────────┐
│   ADMIN DASHBOARD                    │
│                                      │
│   [ Create Exam ]  [ Manage Exams ]  │
│   [ View Results ] [ Manage Users ]  │
│                                      │
└──────────────────────────────────────┘
```

**If you see this, admin login works! ✅**

---

## STEP 7️⃣: Test API Endpoints

### On the Other Device:

**Open a new browser tab**

**Test URL 1 - Get All Exams:**
```
http://192.168.1.100:8000/api/exams
```

**You should see JSON data:**
```json
[
  {
    "id": "d0ae2f75-dde7-4bf1-9d0e-23b8d7575a69",
    "title": "IELTS Listening Test",
    "description": "Full IELTS Listening Exam",
    "published": true,
    "created_at": "2025-01-26T12:58:56.454586"
  }
]
```

**Test URL 2 - Get Published Exams:**
```
http://192.168.1.100:8000/api/exams/published
```

**Test URL 3 - Get Tracks:**
```
http://192.168.1.100:8000/api/tracks
```

**If you see JSON data, API works! ✅**

---

## ✅ Complete Testing Checklist

- [ ] Found computer IP address
- [ ] Backend running on main computer
- [ ] Accessed http://localhost:8000 on main computer
- [ ] Accessed http://IP:8000 from other device
- [ ] Student login works
- [ ] Admin login works
- [ ] /api/exams returns data
- [ ] /api/exams/published returns data
- [ ] /api/tracks returns data

---

## 🎯 Testing Summary

| Test | Status | Notes |
|------|--------|-------|
| Backend Running | ✅ | Should see "Uvicorn running" |
| Local Access | ✅ | http://localhost:8000 works |
| Remote Access | ✅ | http://IP:8000 works |
| Student Login | ✅ | Can login with student credentials |
| Admin Login | ✅ | Can login with admin credentials |
| API Endpoints | ✅ | Returns JSON data |

---

## 🆘 If Something Doesn't Work

### "Cannot reach server"
```
1. Check backend terminal - is it running?
2. Verify IP address is correct
3. Check both devices on same WiFi
4. Try: ping 192.168.1.100 from other device
```

### "Connection refused"
```
1. Restart backend: Ctrl+C then python backend/server.py
2. Check Windows Firewall
3. Make sure port 8000 is not blocked
```

### "Login fails"
```
1. Check credentials are correct
2. Verify PostgreSQL is running
3. Check backend terminal for error messages
```

### "Page loads but no styling"
```
This is normal - frontend assets may not load properly
But API endpoints should still work
Check browser console (F12) for errors
```

---

## 🚀 Success!

If all tests pass, you have successfully:
- ✅ Set up PostgreSQL
- ✅ Migrated from SQLite
- ✅ Configured multi-device WiFi access
- ✅ Verified all endpoints working

**Your IELTS Platform is now accessible from any device on your network!**

---

## 📝 Next Steps

1. **Test from multiple devices** (phone, tablet, laptop)
2. **Test on mobile** - check responsive design
3. **Test with slow internet** - check performance
4. **Test student exam workflow** - complete exam taking
5. **Test admin workflow** - create and manage exams

---

**Happy Testing! 🎉**

