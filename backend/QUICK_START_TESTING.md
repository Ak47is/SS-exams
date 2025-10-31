# Quick Start - Multi-Device Testing (5 Minutes)

## 🚀 Super Quick Guide

### Step 1: Get Your Computer's IP (30 seconds)

**On your main computer, open PowerShell and type:**
```powershell
ipconfig
```

**Find this line:**
```
IPv4 Address. . . . . . . . . . : 192.168.1.100
```

**Copy that IP address** (yours will be different)

---

### Step 2: Make Sure Backend is Running (30 seconds)

**Check your backend terminal - you should see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**If not running:**
```powershell
cd "c:\Users\Aminul\Downloads\Final Exam Interface\Final Exam interface"
python backend/server.py
```

---

### Step 3: Test on Another Device (2 minutes)

**On your phone/tablet/laptop (same WiFi):**

1. Open browser
2. Type: `http://192.168.1.100:8000` (use YOUR IP from Step 1)
3. Press Enter

**You should see the IELTS login page!**

---

### Step 4: Test Login (1 minute)

**Student Login:**
- Email: `student@example.com`
- Password: `password123`

**Admin Login:**
- Email: `admin@example.com`
- Password: `admin123`

---

### Step 5: Test API (1 minute)

**Open new tab and try these URLs:**

```
http://192.168.1.100:8000/api/exams
http://192.168.1.100:8000/api/tracks
http://192.168.1.100:8000/api/exams/published
```

**You should see JSON data!**

---

## ✅ Success Checklist

- [ ] Found your IP address
- [ ] Backend is running
- [ ] Accessed platform from other device
- [ ] Student login works
- [ ] Admin login works
- [ ] API endpoints return data

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "Cannot reach server" | Check backend is running, verify IP address |
| "Connection refused" | Restart backend, check firewall |
| "Login fails" | Check credentials, verify PostgreSQL running |
| "No styling on page" | Normal - API should still work |

---

## 📱 Testing from Phone

1. Make sure phone is on same WiFi
2. Open browser
3. Type: `http://192.168.1.100:8000`
4. Test login and features

---

## 🎯 What to Test

- [ ] Can access platform from other device
- [ ] Student login works
- [ ] Admin login works
- [ ] Can view exams
- [ ] API endpoints work
- [ ] No errors in browser console

---

**That's it! You're testing multi-device access! 🎉**

For detailed guide, see: `MULTI_DEVICE_TESTING_GUIDE.md`

