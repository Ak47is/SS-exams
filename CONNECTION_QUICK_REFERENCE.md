# How Applications Connect - Quick Reference

## 🎯 The Simple Answer

**The three applications connect through a shared SQLite database.**

Each application:
1. Is a separate .exe file
2. Sets an environment variable (APP_TYPE)
3. Starts the same FastAPI backend
4. Opens browser to different URL (/admin, /student, /teacher)
5. Accesses the same SQLite database

## 🔗 Connection Points

### 1. Environment Variable (APP_TYPE)

```
IELTS-Admin.exe    → os.environ['APP_TYPE'] = 'admin'
IELTS-Student.exe  → os.environ['APP_TYPE'] = 'student'
IELTS-Teacher.exe  → os.environ['APP_TYPE'] = 'teacher'
```

### 2. Backend Server

```
All three apps start the same FastAPI server
Server runs on: localhost:8000
Server reads APP_TYPE from environment
```

### 3. Frontend Routing

```
Admin:   http://localhost:8000/admin    → Admin Interface
Student: http://localhost:8000/student  → Student Interface
Teacher: http://localhost:8000/teacher  → Teacher Interface
```

### 4. Shared Database

```
Location: %APPDATA%\IELTS-Platform\ielts.db
All three apps read/write to same database
Data synchronized in real-time
```

## 📊 Connection Diagram

```
┌─────────────────────────────────────────────────────────┐
│                                                           │
│  Admin.exe      Student.exe      Teacher.exe            │
│  APP_TYPE=      APP_TYPE=        APP_TYPE=              │
│  admin          student          teacher                │
│     │               │                │                   │
│     └───────────────┼────────────────┘                   │
│                     │                                    │
│          FastAPI Server (localhost:8000)                │
│                     │                                    │
│     ┌───────────────┼────────────────┐                   │
│     │               │                │                   │
│  /admin         /student          /teacher              │
│     │               │                │                   │
│     └───────────────┼────────────────┘                   │
│                     │                                    │
│        SQLite Database (ielts.db)                        │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

## 🔄 How Data Flows

### Admin Creates Exam
```
1. Admin opens IELTS-Admin.exe
2. Browser opens http://localhost:8000/admin
3. Admin creates exam in UI
4. React sends: POST /api/exams
5. FastAPI receives request
6. Backend writes to SQLite database
7. Exam saved in database
```

### Student Takes Exam
```
1. Student opens IELTS-Student.exe
2. Browser opens http://localhost:8000/student
3. Student sees exam (from database)
4. React sends: GET /api/exams
5. FastAPI queries database
6. Returns exam to student
7. Student takes exam
8. React sends: POST /api/submissions
9. Backend writes submission to database
```

### Teacher Grades Exam
```
1. Teacher opens IELTS-Teacher.exe
2. Browser opens http://localhost:8000/teacher
3. Teacher sees submissions (from database)
4. React sends: GET /api/submissions
5. FastAPI queries database
6. Returns submissions to teacher
7. Teacher grades submission
8. React sends: PUT /api/submissions/{id}
9. Backend updates database
```

## 🎯 Key Points

| Point | Details |
|-------|---------|
| **Separate Apps** | Three independent .exe files |
| **Same Backend** | All use same FastAPI server |
| **Same Database** | All access %APPDATA%\IELTS-Platform\ielts.db |
| **Different URLs** | /admin, /student, /teacher |
| **Real-time Sync** | Changes visible immediately |
| **No Network** | All local, no internet needed |
| **No Communication** | Apps don't talk to each other |

## 🚀 Workflow Example

```
Admin creates exam
    ↓ (saved to database)
Student opens app
    ↓ (reads from database)
Student sees exam
    ↓ (takes exam)
Student submits
    ↓ (saved to database)
Teacher opens app
    ↓ (reads from database)
Teacher sees submission
    ↓ (grades it)
Teacher publishes result
    ↓ (saved to database)
Student opens app
    ↓ (reads from database)
Student sees result
```

## 💡 Why This Design?

✅ **Simple** - No complex inter-process communication
✅ **Reliable** - Database is single source of truth
✅ **Scalable** - Easy to add more applications
✅ **Offline** - Works completely offline
✅ **Local** - 100% local architecture
✅ **Fast** - Direct database access
✅ **Maintainable** - Clear separation of concerns

## 🔐 Security Considerations

- All apps access same database
- Database is local (not on network)
- No authentication between apps
- Authentication is at database level
- Each app has its own interface
- Users can't access other interfaces

## 📝 Technical Details

### Launcher Scripts
```
admin_launcher.py    → Sets APP_TYPE='admin'
student_launcher.py  → Sets APP_TYPE='student'
teacher_launcher.py  → Sets APP_TYPE='teacher'
```

### Configuration
```
config.py reads APP_TYPE
Sets frontend route based on APP_TYPE
Sets database path (same for all)
```

### Backend
```
server.py (same for all apps)
Reads APP_TYPE from environment
Routes to correct frontend
Serves API endpoints
```

### Frontend
```
React app (same for all apps)
Routes based on URL path
Shows correct interface
Communicates with backend via API
```

### Database
```
SQLite database (same for all apps)
Located at: %APPDATA%\IELTS-Platform\ielts.db
Contains all data
Accessed by all three apps
```

## 🎓 Understanding the Connection

Think of it like this:

```
Three separate doors (Admin, Student, Teacher)
↓
All lead to same building (FastAPI server)
↓
All access same storage room (SQLite database)
↓
But each door shows different view (different interface)
```

## ✨ Summary

**The three applications are completely separate but connected through:**

1. **Shared Database** - All read/write to same SQLite database
2. **Environment Variable** - APP_TYPE determines which interface
3. **Same Backend** - FastAPI server serves all three
4. **Different URLs** - Each opens to different route
5. **Real-time Sync** - Changes visible immediately

---

**For detailed information**: See `HOW_APPLICATIONS_CONNECT.md`

