# 📄 COMPLETE LIST OF FILES TO MODIFY

**Total Files**: 60+  
**Categories**: Backend (40), Frontend (15), Build System (5)  
**Estimated Effort**: 20-24 hours

---

## 🔴 CRITICAL FILES (Must Modify)

### 1. Backend Database Layer (5 files)

#### File 1: `backend/database.py`
**Priority**: CRITICAL  
**Effort**: 3-4 hours  
**Changes**: 
- Add PostgreSQL support
- Maintain SQLite fallback
- Update all 21 table schemas
- Update connection handling
- Update all query methods

**Lines Affected**: ~1000+ lines  
**Backup**: YES

---

#### File 2: `backend/migrations/001_create_schema.sql` (NEW)
**Priority**: CRITICAL  
**Effort**: 1 hour  
**Changes**:
- Create PostgreSQL schema
- Convert all SQLite syntax
- Add indexes
- Add constraints

**Lines**: ~500 lines  
**Type**: New file

---

#### File 3: `backend/migrations/002_migrate_data.py` (NEW)
**Priority**: CRITICAL  
**Effort**: 1.5 hours  
**Changes**:
- Migrate data from SQLite to PostgreSQL
- Handle data type conversions
- Verify data integrity
- Rollback on error

**Lines**: ~300 lines  
**Type**: New file

---

#### File 4: `build/windows-exe/shared/config.py`
**Priority**: CRITICAL  
**Effort**: 30 minutes  
**Changes**:
- Add NETWORK_MODE variable
- Add SERVER_IP variable
- Add DATABASE_URL variable
- Add UPLOAD_DIR variable
- Conditional configuration

**Lines Affected**: ~20 lines  
**Backup**: YES

---

#### File 5: `backend/server.py`
**Priority**: CRITICAL  
**Effort**: 1.5 hours  
**Changes**:
- Update CORS middleware
- Update database initialization
- Update file serving paths
- Update error handling

**Lines Affected**: ~50 lines  
**Backup**: YES

---

### 2. Backend Authentication (3 files)

#### File 6: `backend/local_auth_routes.py`
**Priority**: HIGH  
**Effort**: 1 hour  
**Changes**:
- Update file upload paths
- Update photo URL construction
- Update database operations

**Lines Affected**: ~30 lines  
**Backup**: YES

---

#### File 7: `backend/local_auth_service.py`
**Priority**: HIGH  
**Effort**: 1 hour  
**Changes**:
- Update database operations
- Update session handling
- Update error handling

**Lines Affected**: ~40 lines  
**Backup**: YES

---

#### File 8: `backend/teacher_auth_routes.py`
**Priority**: HIGH  
**Effort**: 1 hour  
**Changes**:
- Update database operations
- Update session handling
- Update error handling

**Lines Affected**: ~40 lines  
**Backup**: YES

---

### 3. Backend Teacher Management (2 files)

#### File 9: `backend/admin_teacher_routes.py`
**Priority**: HIGH  
**Effort**: 1 hour  
**Changes**:
- Update file upload paths
- Update photo URL construction
- Update database operations

**Lines Affected**: ~30 lines  
**Backup**: YES

---

#### File 10: `backend/teacher_auth_service.py`
**Priority**: HIGH  
**Effort**: 1 hour  
**Changes**:
- Update database operations
- Update session handling

**Lines Affected**: ~40 lines  
**Backup**: YES

---

### 4. Backend File Storage (3 files)

#### File 11: `backend/exam_image_service.py`
**Priority**: HIGH  
**Effort**: 1 hour  
**Changes**:
- Update file storage paths
- Update path resolution
- Update error handling

**Lines Affected**: ~30 lines  
**Backup**: YES

---

#### File 12: `backend/server.py` (File serving section)
**Priority**: HIGH  
**Effort**: 1 hour  
**Changes**:
- Update mount paths
- Update file serving endpoints
- Update CORS headers

**Lines Affected**: ~50 lines  
**Backup**: YES

---

#### File 13: `backend/track_service.py`
**Priority**: HIGH  
**Effort**: 1 hour  
**Changes**:
- Update audio file paths
- Update database operations

**Lines Affected**: ~30 lines  
**Backup**: YES

---

### 5. Backend API Routes (8 files)

#### Files 14-21: All Route Files
**Files**:
- `backend/submission_routes.py`
- `backend/teacher_dashboard_routes.py`
- `backend/rbac_routes.py`
- `backend/question_routes_v2.py`
- `backend/html_question_routes.py`
- `backend/listening_fill_gaps_routes.py`
- `backend/exam_scheduler_routes.py`
- `backend/track_service.py`

**Priority**: HIGH  
**Effort**: 2-3 hours total  
**Changes**:
- Update database operations
- Update error handling
- Update logging

**Lines Affected**: ~200 lines total  
**Backup**: YES

---

### 6. Backend Services (12 files)

#### Files 22-33: All Service Files
**Files**:
- `backend/submission_service.py`
- `backend/question_service_v2.py`
- `backend/track_creation_service.py`
- `backend/auto_grader_v2.py`
- `backend/html_question_service.py`
- `backend/listening_fill_gaps_service.py`
- `backend/rbac_service.py`
- `backend/ai_import_service.py`
- `backend/question_type_detector.py`
- `backend/json_upload_service.py`
- `backend/notification_service.py`
- `backend/plagiarism_detector.py`

**Priority**: HIGH  
**Effort**: 3-4 hours total  
**Changes**:
- Update database operations
- Update error handling

**Lines Affected**: ~300 lines total  
**Backup**: YES

---

## 🟡 IMPORTANT FILES (Should Modify)

### 7. Frontend Components (8 files)

#### File 34: `frontend/src/components/student/StudentDashboard.jsx`
**Priority**: HIGH  
**Effort**: 30 minutes  
**Changes**:
- Line 82: Fix hardcoded localhost
- Line 129: Fix hardcoded localhost
- Use environment variable

**Lines Affected**: 2 lines  
**Backup**: YES

---

#### File 35: `frontend/src/components/admin/TeacherManagement.jsx`
**Priority**: HIGH  
**Effort**: 30 minutes  
**Changes**:
- Line 36: Fix hardcoded localhost
- Line 72: Fix hardcoded localhost
- Use environment variable

**Lines Affected**: 2 lines  
**Backup**: YES

---

#### File 36: `frontend/src/components/admin/LocalStudentManagement.jsx`
**Priority**: HIGH  
**Effort**: 30 minutes  
**Changes**:
- Line 16: Fix photo URL construction
- Use environment variable

**Lines Affected**: 5 lines  
**Backup**: YES

---

#### Files 37-40: Other Components
**Files**:
- `frontend/src/components/admin/Dashboard.jsx`
- `frontend/src/components/admin/QuestionManagerV3.jsx`
- `frontend/src/components/teacher/TeacherDashboard.jsx`
- `frontend/src/components/student/StudentHome.jsx`

**Priority**: MEDIUM  
**Effort**: 1 hour total  
**Changes**:
- Ensure using BackendService
- No hardcoded URLs

**Lines Affected**: ~10 lines total  
**Backup**: YES

---

### 8. Frontend Services (3 files)

#### File 41: `frontend/src/services/BackendService.js`
**Priority**: HIGH  
**Effort**: 30 minutes  
**Changes**:
- Line 4: Already uses environment variable
- Verify all endpoints use this

**Lines Affected**: 0 lines (already correct)  
**Backup**: NO

---

#### File 42: `frontend/src/services/teacherService.js`
**Priority**: HIGH  
**Effort**: 30 minutes  
**Changes**:
- Line 7: Use environment variable
- Update all fetch calls

**Lines Affected**: 5 lines  
**Backup**: YES

---

#### File 43: `frontend/src/services/AuthService.js`
**Priority**: MEDIUM  
**Effort**: 30 minutes  
**Changes**:
- Line 1: Use environment variable
- Update all API calls

**Lines Affected**: 5 lines  
**Backup**: YES

---

### 9. Environment Configuration (5 files)

#### File 44: `.env.local` (NEW)
**Priority**: HIGH  
**Effort**: 15 minutes  
**Changes**:
- Add REACT_APP_BACKEND_URL
- Add REACT_APP_API_URL

**Type**: New file  
**Content**: 5 lines

---

#### File 45: `.env.production` (NEW)
**Priority**: HIGH  
**Effort**: 15 minutes  
**Changes**:
- Add REACT_APP_BACKEND_URL
- Add REACT_APP_API_URL

**Type**: New file  
**Content**: 5 lines

---

#### Files 46-48: Launcher .env files (NEW)
**Files**:
- `build/windows-exe/admin/.env`
- `build/windows-exe/student/.env`
- `build/windows-exe/teacher/.env`

**Priority**: HIGH  
**Effort**: 30 minutes total  
**Changes**:
- Add NETWORK_MODE
- Add SERVER_IP
- Add DATABASE_URL

**Type**: New files  
**Content**: 10 lines each

---

## 🟢 OPTIONAL FILES (Nice to Have)

### 10. Build System (3 files)

#### File 49: `build/windows-exe/admin/admin_launcher.py`
**Priority**: MEDIUM  
**Effort**: 30 minutes  
**Changes**:
- Add network mode detection
- Add server IP configuration
- Update environment variables

**Lines Affected**: ~20 lines  
**Backup**: YES

---

#### File 50: `build/windows-exe/student/student_launcher.py`
**Priority**: MEDIUM  
**Effort**: 30 minutes  
**Changes**:
- Add network mode detection
- Add server IP configuration

**Lines Affected**: ~20 lines  
**Backup**: YES

---

#### File 51: `build/windows-exe/teacher/teacher_launcher.py`
**Priority**: MEDIUM  
**Effort**: 30 minutes  
**Changes**:
- Add network mode detection
- Add server IP configuration

**Lines Affected**: ~20 lines  
**Backup**: YES

---

### 11. Documentation (3 files)

#### File 52: `README.md` (UPDATE)
**Priority**: LOW  
**Effort**: 30 minutes  
**Changes**:
- Add network mode setup instructions
- Add environment variable documentation

**Lines Affected**: ~30 lines  
**Backup**: NO

---

#### File 53: `DEPLOYMENT_GUIDE.md` (NEW)
**Priority**: LOW  
**Effort**: 1 hour  
**Changes**:
- Document network setup
- Document configuration
- Document troubleshooting

**Type**: New file  
**Content**: ~200 lines

---

#### File 54: `NETWORK_SETUP_GUIDE.md` (NEW)
**Priority**: LOW  
**Effort**: 1 hour  
**Changes**:
- Step-by-step network setup
- Configuration examples
- Troubleshooting

**Type**: New file  
**Content**: ~200 lines

---

## 📊 MODIFICATION SUMMARY

| Category | Files | Effort | Priority |
|----------|-------|--------|----------|
| Database | 5 | 8h | CRITICAL |
| Backend Auth | 5 | 4h | HIGH |
| Backend Storage | 3 | 3h | HIGH |
| Backend Routes | 8 | 3h | HIGH |
| Backend Services | 12 | 4h | HIGH |
| Frontend Components | 8 | 2h | HIGH |
| Frontend Services | 3 | 1.5h | HIGH |
| Configuration | 5 | 1h | HIGH |
| Build System | 3 | 1.5h | MEDIUM |
| Documentation | 3 | 2.5h | LOW |
| **TOTAL** | **54** | **30h** | - |

---

## ✅ MODIFICATION CHECKLIST

### Pre-Modification
- [ ] Backup all files
- [ ] Create git branch
- [ ] Review all changes
- [ ] Prepare rollback procedures

### During Modification
- [ ] Modify files in order
- [ ] Test after each change
- [ ] Commit changes frequently
- [ ] Document any issues

### Post-Modification
- [ ] Run all tests
- [ ] Verify all features
- [ ] Update documentation
- [ ] Prepare deployment

---

**Status**: ✅ COMPLETE FILE LIST  
**Ready to Modify**: YES  
**Estimated Total Time**: 20-24 hours  
**Risk Level**: MEDIUM

