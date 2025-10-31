# Multi-Device Testing Guide - Step by Step

## 🎯 Goal
Test your IELTS Platform from another device (phone, tablet, laptop) on the same WiFi network.

---

## ✅ Prerequisites

Before starting, make sure:
- [ ] PostgreSQL is running
- [ ] Backend server is running on your main computer
- [ ] Both devices are on the same WiFi network
- [ ] Firewall allows port 8000

---

## 📋 Step 1: Find Your Computer's IP Address

### On Windows (Main Computer):

**Method 1: Using Command Prompt**
```powershell
ipconfig
```

Look for this section:
```
Ethernet adapter Ethernet:
   IPv4 Address. . . . . . . . . . : 192.168.1.100
   Subnet Mask . . . . . . . . . . : 255.255.255.0
   Default Gateway . . . . . . . . : 192.168.1.1
```

**Your IP is: 192.168.1.100** (example - yours will be different)

**Method 2: Using Settings**
1. Click Windows Start
2. Type "Settings"
3. Go to Network & Internet
4. Click WiFi
5. Click "Advanced options"
6. Look for "IPv4 address"

**Write down your IP address:**
```
My Computer IP: ___________________
```

---

## 🔌 Step 2: Verify Backend is Running

### On Your Main Computer:

1. **Check if backend is running**:
   ```powershell
   # Terminal should show:
   # INFO:     Uvicorn running on http://0.0.0.0:8000
   ```

2. **Test locally first**:
   - Open browser on main computer
   - Go to: `http://localhost:8000`
   - You should see the IELTS Platform login page

3. **If not running, start it**:
   ```powershell
   cd "c:\Users\Aminul\Downloads\Final Exam Interface\Final Exam interface"
   python backend/server.py
   ```

---

## 📱 Step 3: Access from Another Device

### On Your Other Device (Phone/Tablet/Laptop):

**Important**: Make sure this device is on the **SAME WiFi network** as your main computer!

1. **Open a web browser** (Chrome, Safari, Firefox, Edge)

2. **Type in the address bar**:
   ```
   http://192.168.1.100:8000
   ```
   
   Replace `192.168.1.100` with YOUR computer's IP address from Step 1

3. **Press Enter**

4. **You should see**:
   - IELTS Platform login page
   - Student login form
   - Admin login form

---

## ✅ Step 4: Test Student Login

### On the Other Device:

1. **Click "Student Login"**

2. **Enter credentials**:
   - Email: `student@example.com`
   - Password: `password123`

3. **Click Login**

4. **You should see**:
   - Student dashboard
   - Available exams
   - Exam list

---

## ✅ Step 5: Test Admin Login

### On the Other Device:

1. **Go back to login page**:
   ```
   http://192.168.1.100:8000
   ```

2. **Click "Admin Login"**

3. **Enter credentials**:
   - Email: `admin@example.com`
   - Password: `admin123`

4. **Click Login**

5. **You should see**:
   - Admin dashboard
   - Create exam option
   - Manage questions
   - View submissions

---

## 🧪 Step 6: Test API Endpoints

### On the Other Device:

Open a new tab and test these URLs:

**Test 1: Get all exams**
```
http://192.168.1.100:8000/api/exams
```
Expected: JSON list of exams

**Test 2: Get published exams**
```
http://192.168.1.100:8000/api/exams/published
```
Expected: JSON list of published exams

**Test 3: Get all tracks**
```
http://192.168.1.100:8000/api/tracks
```
Expected: JSON list of tracks

**Test 4: Health check**
```
http://192.168.1.100:8000/
```
Expected: HTML page loads

---

## 🐛 Troubleshooting

### Problem 1: "Cannot reach server"
**Solution**:
1. Check if backend is running on main computer
2. Verify IP address is correct
3. Check if both devices on same WiFi
4. Try: `ping 192.168.1.100` from other device

### Problem 2: "Connection refused"
**Solution**:
1. Restart backend server
2. Check firewall settings
3. Make sure port 8000 is not blocked

### Problem 3: "Page loads but no styling"
**Solution**:
1. This is normal - frontend assets may not load
2. API endpoints should still work
3. Check browser console for errors

### Problem 4: "Login fails"
**Solution**:
1. Check credentials are correct
2. Verify PostgreSQL is running
3. Check backend logs for errors

---

## 📊 Testing Checklist

- [ ] Found computer IP address
- [ ] Backend running on main computer
- [ ] Accessed http://IP:8000 from other device
- [ ] Student login works
- [ ] Admin login works
- [ ] /api/exams endpoint works
- [ ] /api/exams/published endpoint works
- [ ] /api/tracks endpoint works
- [ ] Health check works

---

## 🎯 What to Test

### Student Features:
- [ ] View available exams
- [ ] Start an exam
- [ ] Answer questions
- [ ] Submit exam
- [ ] View results

### Admin Features:
- [ ] Create new exam
- [ ] Add questions
- [ ] Publish exam
- [ ] View submissions
- [ ] Grade submissions

### Teacher Features:
- [ ] Login as teacher
- [ ] View student submissions
- [ ] Grade submissions
- [ ] Publish results

---

## 📝 Test Results Template

**Date**: _______________
**Device Used**: _______________
**IP Address**: _______________

### Connectivity
- Backend accessible: [ ] Yes [ ] No
- Response time: _____ ms
- Errors: _____________________

### Student Login
- Login successful: [ ] Yes [ ] No
- Dashboard loads: [ ] Yes [ ] No
- Exams visible: [ ] Yes [ ] No

### Admin Login
- Login successful: [ ] Yes [ ] No
- Dashboard loads: [ ] Yes [ ] No
- Can create exam: [ ] Yes [ ] No

### API Endpoints
- /api/exams: [ ] Working [ ] Error
- /api/exams/published: [ ] Working [ ] Error
- /api/tracks: [ ] Working [ ] Error
- /: [ ] Working [ ] Error

### Issues Found
1. _____________________
2. _____________________
3. _____________________

---

## 🚀 Next Steps After Testing

If everything works:
1. Test from multiple devices
2. Test on mobile phone
3. Test on different WiFi networks
4. Test with slow internet
5. Proceed to production deployment

If issues found:
1. Document the issue
2. Check backend logs
3. Verify PostgreSQL connection
4. Check firewall settings
5. Report issue with details

---

## 💡 Tips

- **Slow connection?** Check WiFi signal strength
- **Want to test from outside WiFi?** You'll need to set up port forwarding or VPN
- **Multiple devices?** Test from 2-3 devices simultaneously
- **Mobile testing?** Use Chrome DevTools to simulate different screen sizes

---

**Happy Testing! 🎉**

