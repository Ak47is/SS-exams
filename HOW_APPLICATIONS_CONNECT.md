# How Admin, Student, and Teacher Applications Connect

## 🎯 Overview

The three applications (Admin, Student, Teacher) are **completely separate .exe files** but they connect through:
1. **Shared SQLite Database** - All access the same database
2. **Environment Variables** - Each launcher sets APP_TYPE
3. **Single Backend Server** - FastAPI routes based on APP_TYPE
4. **Bundled Frontend** - React app routes to correct interface

## 🔗 Connection Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Windows Machine                             │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐  ┌──────────────────┐  ┌────────────┐ │
│  │ IELTS-Admin.exe  │  │IELTS-Student.exe │  │IELTS-      │ │
│  │                  │  │                  │  │Teacher.exe │ │
│  │ APP_TYPE=admin   │  │APP_TYPE=student  │  │APP_TYPE=   │ │
│  │                  │  │                  │  │teacher     │ │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬────┘ │
│           │                     │                     │       │
│           └─────────────────────┼─────────────────────┘       │
│                                 │                             │
│                    ┌────────────▼────────────┐                │
│                    │   FastAPI Server       │                │
│                    │  (localhost:8000)      │                │
│                    │                        │                │
│                    │ Checks APP_TYPE env    │                │
│                    │ Routes to correct      │                │
│                    │ frontend interface     │                │
│                    └────────────┬───────────┘                │
│                                 │                             │
│                    ┌────────────▼────────────┐                │
│                    │   React Frontend       │                │
│                    │   (Bundled in .exe)    │                │
│                    │                        │                │
│                    │ /admin  (Admin UI)     │                │
│                    │ /student (Student UI)  │                │
│                    │ /teacher (Teacher UI)  │                │
│                    └────────────┬───────────┘                │
│                                 │                             │
│                    ┌────────────▼────────────┐                │
│                    │   Web Browser          │                │
│                    │  (Chrome/Edge/Firefox) │                │
│                    └────────────┬───────────┘                │
│                                 │                             │
│  ┌──────────────────────────────▼──────────────────────────┐ │
│  │  %APPDATA%\IELTS-Platform\ielts.db                      │ │
│  │  (Shared SQLite Database)                              │ │
│  │                                                         │ │
│  │  All three apps read/write to same database            │ │
│  │  Data is synchronized in real-time                     │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 How They Connect - Step by Step

### Step 1: User Launches Application

**Admin Application**:
```
User clicks IELTS-Admin.exe
    ↓
admin_launcher.py starts
    ↓
Sets: os.environ['APP_TYPE'] = 'admin'
```

**Student Application**:
```
User clicks IELTS-Student.exe
    ↓
student_launcher.py starts
    ↓
Sets: os.environ['APP_TYPE'] = 'student'
```

**Teacher Application**:
```
User clicks IELTS-Teacher.exe
    ↓
teacher_launcher.py starts
    ↓
Sets: os.environ['APP_TYPE'] = 'teacher'
```

### Step 2: Environment Variable Set

Each launcher sets the APP_TYPE environment variable **BEFORE** importing the backend:

<augment_code_snippet path="build/windows-exe/admin/admin_launcher.py" mode="EXCERPT">
````python
# Set application type BEFORE importing config
os.environ['APP_TYPE'] = 'admin'

# Add shared directory to path
SHARED_DIR = Path(__file__).parent.parent / 'shared'
sys.path.insert(0, str(SHARED_DIR))

from config import setup_environment, get_app_config
````
</augment_code_snippet>

### Step 3: Backend Reads APP_TYPE

The shared config module reads the APP_TYPE:

<augment_code_snippet path="build/windows-exe/shared/config.py" mode="EXCERPT">
````python
APP_TYPE = os.environ.get('APP_TYPE', 'admin')

# Configuration based on APP_TYPE
if APP_TYPE == 'admin':
    FRONTEND_ROUTE = '/admin'
    TITLE = 'IELTS Platform - Admin'
elif APP_TYPE == 'student':
    FRONTEND_ROUTE = '/student'
    TITLE = 'IELTS Platform - Student'
elif APP_TYPE == 'teacher':
    FRONTEND_ROUTE = '/teacher'
    TITLE = 'IELTS Platform - Teacher'
````
</augment_code_snippet>

### Step 4: FastAPI Server Starts

The same FastAPI server starts for all three applications:

```python
# server.py - Same for all three apps
from fastapi import FastAPI

app = FastAPI(title="IELTS Platform API")

# All routes are available
# But frontend routing determines what user sees
```

### Step 5: Browser Opens Correct URL

Each launcher opens the browser to the correct route:

**Admin**:
```python
admin_url = f'http://{HOST}:{PORT}/admin'
webbrowser.open(admin_url)
```

**Student**:
```python
student_url = f'http://{HOST}:{PORT}/student'
webbrowser.open(student_url)
```

**Teacher**:
```python
teacher_url = f'http://{HOST}:{PORT}/teacher'
webbrowser.open(teacher_url)
```

### Step 6: React Frontend Routes

The React app routes to the correct interface based on URL:

```javascript
// App.jsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/admin/*" element={<AdminInterface />} />
        <Route path="/student/*" element={<StudentInterface />} />
        <Route path="/teacher/*" element={<TeacherInterface />} />
      </Routes>
    </BrowserRouter>
  );
}
```

### Step 7: All Access Same Database

All three applications access the same SQLite database:

```python
# config.py
DATABASE_PATH = str(APP_DATA_DIR / 'ielts.db')

# All three apps use this same path
# %APPDATA%\IELTS-Platform\ielts.db
```

## 📊 Data Flow Example

### Admin Creates an Exam

```
1. Admin opens IELTS-Admin.exe
2. APP_TYPE = 'admin'
3. Browser opens http://localhost:8000/admin
4. Admin creates exam via React UI
5. React sends POST /api/exams
6. FastAPI receives request
7. Backend writes to SQLite database
8. Database updated at %APPDATA%\IELTS-Platform\ielts.db
```

### Student Takes the Exam

```
1. Student opens IELTS-Student.exe
2. APP_TYPE = 'student'
3. Browser opens http://localhost:8000/student
4. Student sees exam created by admin
5. React fetches GET /api/exams
6. FastAPI queries SQLite database
7. Returns exam data to student
8. Student takes exam
9. React sends POST /api/submissions
10. Backend writes submission to database
```

### Teacher Grades the Exam

```
1. Teacher opens IELTS-Teacher.exe
2. APP_TYPE = 'teacher'
3. Browser opens http://localhost:8000/teacher
4. Teacher sees student submissions
5. React fetches GET /api/submissions
6. FastAPI queries SQLite database
7. Returns submissions to teacher
8. Teacher grades submission
9. React sends PUT /api/submissions/{id}
10. Backend updates database
```

## 🔐 Key Points

### ✅ Completely Separate Applications
- Each .exe is independent
- Can be installed separately
- Can be uninstalled separately
- Can run on different machines

### ✅ Shared Database
- All three apps use same database
- Data is synchronized in real-time
- No data duplication
- Single source of truth

### ✅ No Network Communication
- No inter-app communication needed
- All communication through database
- 100% local architecture
- No external services

### ✅ Environment Variable Routing
- APP_TYPE determines which interface loads
- No code duplication
- Same backend serves all three apps
- Clean separation of concerns

## 🎯 Connection Summary

| Aspect | How It Works |
|--------|-------------|
| **Separation** | Three separate .exe files |
| **Communication** | Shared SQLite database |
| **Routing** | APP_TYPE environment variable |
| **Frontend** | React routes based on URL |
| **Backend** | Single FastAPI server |
| **Database** | %APPDATA%\IELTS-Platform\ielts.db |
| **Data Sync** | Real-time through database |

## 🚀 Example Workflow

```
Admin creates exam
    ↓
Data saved to database
    ↓
Student opens app
    ↓
Fetches exam from database
    ↓
Takes exam
    ↓
Submission saved to database
    ↓
Teacher opens app
    ↓
Fetches submission from database
    ↓
Grades exam
    ↓
Result saved to database
    ↓
Student opens app
    ↓
Sees result from database
```

## 💡 Why This Architecture?

1. **Simplicity** - No complex inter-process communication
2. **Reliability** - Database is single source of truth
3. **Scalability** - Easy to add more applications
4. **Maintainability** - Clear separation of concerns
5. **Performance** - Direct database access
6. **Offline** - Works completely offline
7. **Local** - 100% local architecture

---

**Summary**: The three applications are completely separate but connected through a shared SQLite database. Each launcher sets an environment variable that determines which interface the user sees, but they all use the same backend and database.

