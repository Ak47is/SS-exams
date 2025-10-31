# 🐘 PostgreSQL Setup Guide for Windows - IELTS Platform

**Date**: October 26, 2025  
**Platform**: Windows 10/11  
**PostgreSQL Version**: 15.x or higher  
**Status**: READY TO FOLLOW

---

## 📋 STEP-BY-STEP INSTALLATION

### Step 1: Download PostgreSQL Installer

1. Go to: https://www.postgresql.org/download/windows/
2. Click "Download the installer"
3. Choose **PostgreSQL 15** (or latest stable version)
4. Download the Windows installer (.exe file)

### Step 2: Run the Installer

1. Double-click the downloaded `.exe` file
2. Click "Next" on the welcome screen
3. Choose installation directory (default is fine):
   ```
   C:\Program Files\PostgreSQL\15
   ```
4. Click "Next"

### Step 3: Select Components

**Make sure these are CHECKED:**
- ✅ PostgreSQL Server
- ✅ pgAdmin 4 (GUI tool - optional but helpful)
- ✅ Command Line Tools
- ✅ Development Libraries

**Click "Next"**

### Step 4: Data Directory

1. Default location is fine:
   ```
   C:\Program Files\PostgreSQL\15\data
   ```
2. Click "Next"

### Step 5: Set Superuser Password

**IMPORTANT**: Set a strong password for the `postgres` user

**Recommended for development**:
```
Password: postgres123
```

**For production**: Use a strong password!

**Confirm password and click "Next"**

### Step 6: Port Configuration

1. Default port is: **5432**
2. Keep this as default
3. Click "Next"

### Step 7: Locale

1. Select your locale (e.g., English, United States)
2. Click "Next"

### Step 8: Ready to Install

1. Review all settings
2. Click "Install"
3. Wait for installation to complete (5-10 minutes)

### Step 9: Stack Builder (Optional)

1. You may see "Stack Builder" prompt
2. Click "Skip" (we don't need additional tools)

### Step 10: Finish

1. Click "Finish"
2. PostgreSQL is now installed!

---

## ✅ VERIFY INSTALLATION

### Open Command Prompt and run:

```powershell
# Check PostgreSQL version
"C:\Program Files\PostgreSQL\15\bin\psql" --version
```

**Expected output:**
```
psql (PostgreSQL) 15.x
```

---

## 🔧 CONFIGURE ENVIRONMENT VARIABLES

### Add PostgreSQL to Windows PATH

1. **Open Environment Variables**:
   - Press `Win + X` → Select "System"
   - Click "Advanced system settings"
   - Click "Environment Variables" button

2. **Edit PATH variable**:
   - Under "System variables", find "Path"
   - Click "Edit"
   - Click "New"
   - Add: `C:\Program Files\PostgreSQL\15\bin`
   - Click "OK" on all dialogs

3. **Verify PATH is set**:
   ```powershell
   psql --version
   ```

---

## 🗄️ CREATE IELTS DATABASE

### Step 1: Connect to PostgreSQL

```powershell
psql -U postgres
```

**When prompted for password, enter**: `postgres123` (or your password)

### Step 2: Create Database User

```sql
CREATE USER ielts_user WITH PASSWORD 'ielts_password_123';
ALTER USER ielts_user CREATEDB;
```

### Step 3: Create Database

```sql
CREATE DATABASE ielts_db OWNER ielts_user;
```

### Step 4: Grant Privileges

```sql
GRANT ALL PRIVILEGES ON DATABASE ielts_db TO ielts_user;
```

### Step 5: Exit PostgreSQL

```sql
\q
```

---

## 🔐 VERIFY DATABASE CREATION

```powershell
psql -U ielts_user -d ielts_db -h localhost
```

**Expected output**: You should see the `ielts_db=#` prompt

**If successful**, type `\q` to exit

---

## 📝 CONNECTION STRING

Use this connection string in your application:

```
postgresql://ielts_user:ielts_password_123@localhost:5432/ielts_db
```

Or in Python:

```python
DATABASE_URL = "postgresql://ielts_user:ielts_password_123@localhost:5432/ielts_db"
```

---

## 🛠️ USEFUL COMMANDS

### Connect to database:
```powershell
psql -U ielts_user -d ielts_db
```

### List all databases:
```sql
\l
```

### List all tables:
```sql
\dt
```

### Describe a table:
```sql
\d table_name
```

### Exit PostgreSQL:
```sql
\q
```

---

## 🆘 TROUBLESHOOTING

### Issue: "psql: command not found"
**Solution**: Add PostgreSQL to PATH (see Configure Environment Variables section)

### Issue: "password authentication failed"
**Solution**: Check your password is correct, or reset it:
```sql
ALTER USER ielts_user WITH PASSWORD 'new_password';
```

### Issue: "database does not exist"
**Solution**: Create the database (see Create IELTS Database section)

### Issue: "connection refused"
**Solution**: Make sure PostgreSQL service is running:
```powershell
Get-Service postgresql-x64-15
```

If not running, start it:
```powershell
Start-Service postgresql-x64-15
```

---

## ✨ NEXT STEPS

After PostgreSQL is set up:

1. ✅ Verify database connection works
2. ✅ Create database schema (we'll do this next)
3. ✅ Migrate data from SQLite (we'll do this next)
4. ✅ Test all connections

---

## 📊 SETUP CHECKLIST

- [ ] PostgreSQL installed
- [ ] PostgreSQL service running
- [ ] PATH environment variable set
- [ ] `psql --version` works
- [ ] Database user `ielts_user` created
- [ ] Database `ielts_db` created
- [ ] Can connect with: `psql -U ielts_user -d ielts_db`

---

**Status**: READY FOR SETUP  
**Difficulty**: EASY  
**Time**: 15-20 minutes  
**Next**: Database Schema Creation

---

**Questions?** Check the troubleshooting section above!

