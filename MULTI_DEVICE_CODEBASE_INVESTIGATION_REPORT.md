# 🔍 IELTS Platform - Multi-Device WiFi Setup Investigation Report

**Date**: October 26, 2025  
**Status**: COMPREHENSIVE INVESTIGATION COMPLETE  
**Objective**: Understand all existing functionality and identify breaking changes for multi-device WiFi setup

---

## 📊 EXECUTIVE SUMMARY

### Current Architecture
- **Database**: SQLite (local file at `%APPDATA%\IELTS-Platform\ielts.db`)
- **Server**: FastAPI binding to `127.0.0.1:8000` (localhost only)
- **Frontend**: React with hardcoded `http://localhost:8000` URLs
- **File Storage**: Local directories (photos, audio, documents)
- **Authentication**: Local username/password with session tokens
- **Deployment**: Windows .exe executables (Admin, Student, Teacher)

### Proposed Architecture
- **Database**: PostgreSQL (network-capable)
- **Server**: FastAPI binding to `0.0.0.0:8000` (accessible from network)
- **Frontend**: Configurable server IP via environment variables
- **File Storage**: Centralized on server with network access
- **Authentication**: Same local auth, but network-accessible
- **Deployment**: Same .exe files with network configuration

---

## 🗄️ DATABASE ANALYSIS

### Current SQLite Schema (21 Tables)
1. **Authentication**: `students`, `teachers`, `student_sessions`, `teacher_sessions`
2. **Questions**: `questions`, `mcq_questions`, `text_input_questions`, `true_false_questions`, `matching_questions`, `writing_questions`, `map_questions`
3. **Exams**: `tracks`, `sections`, `passages`
4. **Submissions**: `submissions`, `submission_answers`
5. **RBAC**: `roles`, `permissions`
6. **Audit**: `admin_logs`

### SQLite-Specific Syntax Found
- `AUTOINCREMENT` in primary keys
- `CURRENT_TIMESTAMP` for default timestamps
- `FOREIGN KEY` constraints with `ON DELETE CASCADE`
- `PRAGMA` statements for database optimization
- `LIKE` operator for text search
- `CAST()` for type conversion
- `COALESCE()` for null handling

### Breaking Changes for PostgreSQL
1. **AUTOINCREMENT** → Use `SERIAL` or `BIGSERIAL`
2. **CURRENT_TIMESTAMP** → Same in PostgreSQL (compatible)
3. **FOREIGN KEY** → Same syntax (compatible)
4. **PRAGMA** → Not applicable in PostgreSQL
5. **LIKE** → Same syntax (compatible)
6. **CAST()** → Same syntax (compatible)
7. **COALESCE()** → Same syntax (compatible)

### Data Migration Strategy
- Export all data from SQLite
- Create PostgreSQL schema
- Import data with type conversions
- Verify data integrity
- Maintain backward compatibility with SQLite for local mode

---

## 🔌 API ENDPOINTS ANALYSIS

### Total Endpoints: 50+

#### Authentication (8 endpoints)
- `POST /api/auth/student-login` - Student login
- `POST /api/auth/admin-login` - Admin login
- `POST /api/teacher/login` - Teacher login
- `GET /api/auth/verify` - Verify token
- `POST /api/auth/logout` - Logout
- `GET /api/auth/student/profile` - Get profile
- `POST /api/auth/student/logout` - Student logout
- `POST /api/teacher/logout` - Teacher logout

#### Student Management (6 endpoints)
- `POST /api/auth/admin/students/add` - Add student
- `GET /api/auth/admin/students` - Get all students
- `GET /api/auth/admin/students/{id}` - Get student
- `PUT /api/auth/admin/students/{id}` - Update student
- `DELETE /api/auth/admin/students/{id}` - Delete student
- `POST /api/students/{user_id}/upload-photo` - Upload photo

#### Teacher Management (8 endpoints)
- `POST /api/admin/teachers` - Create teacher
- `GET /api/admin/teachers` - Get all teachers
- `GET /api/admin/teachers/{id}` - Get teacher
- `PUT /api/admin/teachers/{id}` - Update teacher
- `DELETE /api/admin/teachers/{id}` - Delete teacher
- `POST /api/teacher/change-password` - Change password
- `GET /api/teacher/profile` - Get profile
- `POST /api/teacher/logout` - Logout

#### Exam/Track Management (12 endpoints)
- `GET /api/tracks` - Get all tracks
- `POST /api/tracks` - Create track
- `GET /api/tracks/{id}` - Get track
- `PUT /api/tracks/{id}` - Update track
- `DELETE /api/tracks/{id}` - Delete track
- `GET /api/exams/{id}/full` - Get exam with sections
- `POST /api/exams/{id}/publish` - Publish exam
- `GET /api/exams/{id}/sections` - Get sections
- `POST /api/exams/{id}/sections` - Create section
- `POST /api/exams/{id}/upload-image` - Upload image
- `POST /api/admin/import-test-file` - Import test
- `POST /api/tracks/{id}/upload-audio` - Upload audio

#### Submission Management (8 endpoints)
- `POST /api/submissions/start` - Start submission
- `POST /api/submissions/{id}/save-answer` - Save answer
- `POST /api/submissions/{id}/submit` - Submit exam
- `GET /api/submissions/{id}` - Get submission
- `GET /api/submissions/student/{id}` - Get student submissions
- `GET /api/students/me/submissions` - Get my submissions
- `GET /api/submissions/{id}/results` - Get results
- `POST /api/submissions/{id}/grade` - Grade submission

#### Teacher Dashboard (6 endpoints)
- `GET /api/teachers/{id}/dashboard` - Get dashboard
- `GET /api/teachers/{id}/students` - Get students
- `GET /api/teachers/{id}/pending-submissions` - Get pending
- `POST /api/teachers/{id}/grade-submission` - Grade
- `GET /api/teachers/{id}/statistics` - Get stats
- `POST /api/teachers/{id}/publish-results` - Publish results

#### RBAC (4 endpoints)
- `GET /api/roles` - Get roles
- `GET /api/permissions` - Get permissions
- `POST /api/roles` - Create role
- `POST /api/permissions` - Create permission

---

## 🌐 FRONTEND API CALLS ANALYSIS

### Hardcoded Localhost References Found

**File**: `frontend/src/components/student/StudentDashboard.jsx`
- Line 82: `'http://localhost:8000/api/students/me/submissions'`
- Line 129: `'http://localhost:8000/api/students/me/submissions'`

**File**: `frontend/src/components/admin/TeacherManagement.jsx`
- Line 36: `'http://localhost:8000/api/admin/teachers'`
- Line 72: `'http://localhost:8000/api/admin/teachers'`

**File**: `frontend/src/components/admin/LocalStudentManagement.jsx`
- Line 16: `http://localhost:8000${photoPath}`

**File**: `frontend/src/services/BackendService.js`
- Line 4: `const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8000'`

**File**: `frontend/src/services/teacherService.js`
- Line 7: `const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api'`

### Configuration Pattern
- Uses environment variables: `REACT_APP_BACKEND_URL`, `REACT_APP_API_URL`
- Falls back to `http://localhost:8000`
- Some components hardcode localhost directly (needs fixing)

---

## 📁 FILE STORAGE ANALYSIS

### Storage Locations
1. **Student Photos**: `backend/uploads/student_photos/`
2. **Teacher Photos**: `backend/uploads/teacher_photos/`
3. **Audio Files**: `backend/static/audio/`
4. **Listening Tracks**: `backend/listening_tracks/`
5. **Exam Images**: `backend/data/exams/{exam_id}/images/`
6. **Database**: `%APPDATA%\IELTS-Platform\ielts.db`

### File Serving Endpoints
- `/uploads/student_photos/{filename}` - Student photos
- `/uploads/teacher_photos/{filename}` - Teacher photos
- `/static/audio/{filename}` - Audio files
- `/listening_tracks/{filename}` - Listening tracks
- `/diagram-uploads/{filename}` - Diagram uploads

### Breaking Changes
- File paths are relative to server
- Need centralized storage for network access
- Photo URLs need to be network-accessible
- Audio files need to be served from central location

---

## 🔐 AUTHENTICATION & SESSION ANALYSIS

### Current Implementation
- **Student Auth**: Username/password → session token (24 hours)
- **Teacher Auth**: Teacher ID/password → session token (24 hours)
- **Admin Auth**: Username/password → session token
- **Session Storage**: SQLite `student_sessions`, `teacher_sessions` tables
- **Session Token**: URL-safe random string (32 bytes)
- **Cookie**: `httponly`, `secure`, `samesite=none`

### Breaking Changes
- Session tokens stored in database (compatible with PostgreSQL)
- Cookie settings need to work across network (already set to `samesite=none`)
- IP address tracking in sessions (will change with network)
- Device info tracking (will change with network)

---

## ⚠️ CRITICAL BREAKING CHANGES SUMMARY

### HIGH PRIORITY (Must Fix)
1. **Database**: SQLite → PostgreSQL migration
2. **Server Binding**: `127.0.0.1` → `0.0.0.0`
3. **CORS**: `localhost` → `*` or specific IPs
4. **Frontend URLs**: Hardcoded `localhost` → configurable
5. **File Storage**: Local → centralized network storage

### MEDIUM PRIORITY (Should Fix)
1. **Environment Variables**: Add network mode detection
2. **Configuration**: Add server IP configuration
3. **Error Handling**: Add network error handling
4. **Logging**: Add network request logging

### LOW PRIORITY (Nice to Have)
1. **Performance**: Add caching for network mode
2. **Security**: Add SSL/TLS support
3. **Monitoring**: Add network monitoring

---

## ✅ COMPATIBILITY ANALYSIS

### What Will Work Without Changes
- Authentication logic (same)
- Session management (same)
- RBAC system (same)
- Question types (same)
- Grading logic (same)
- Submission workflow (same)

### What Needs Changes
- Database connection string
- Server binding address
- CORS configuration
- Frontend API URLs
- File storage paths
- Environment variables

### What Needs New Implementation
- Network mode detection
- Server IP configuration
- Database migration scripts
- Backward compatibility layer
- Network error handling

---

## 📋 NEXT STEPS

1. **Phase 2**: Identify all specific breaking changes
2. **Phase 3**: Create detailed implementation plan
3. **Phase 4**: Create migration scripts
4. **Phase 5**: Create testing procedures
5. **Phase 6**: Create rollback procedures

---

**Investigation Status**: ✅ COMPLETE  
**Ready for Phase 2**: YES  
**Estimated Implementation Time**: 8-12 hours  
**Risk Level**: MEDIUM (requires careful testing)

