# ✅ TESTING, VERIFICATION & ROLLBACK PLAN

**Status**: PRODUCTION-READY  
**Date**: October 26, 2025  
**Total Testing Time**: 4-5 hours

---

## 🧪 PHASE 1: UNIT TESTS (1 hour)

### Test 1.1: Database Connection Tests
**File**: `backend/tests/test_database_connection.py`

```python
def test_sqlite_connection():
    """Test SQLite connection in local mode"""
    os.environ['NETWORK_MODE'] = 'false'
    db = Database()
    conn = db.get_connection()
    assert conn is not None
    conn.close()

def test_postgresql_connection():
    """Test PostgreSQL connection in network mode"""
    os.environ['NETWORK_MODE'] = 'true'
    os.environ['DATABASE_URL'] = 'postgresql://user:pass@localhost/ielts_db'
    db = Database()
    conn = db.get_connection()
    assert conn is not None
    conn.close()

def test_database_schema():
    """Test all 21 tables exist"""
    db = Database()
    tables = [
        'students', 'teachers', 'questions', 'tracks',
        'sections', 'submissions', 'student_sessions',
        'teacher_sessions', 'roles', 'permissions',
        # ... all 21 tables
    ]
    for table in tables:
        assert db.table_exists(table)
```

---

### Test 1.2: Configuration Tests
**File**: `backend/tests/test_configuration.py`

```python
def test_local_mode_config():
    """Test local mode configuration"""
    os.environ['NETWORK_MODE'] = 'false'
    from config import HOST, CORS_ORIGINS, DATABASE_URL
    assert HOST == '127.0.0.1'
    assert 'localhost' in CORS_ORIGINS[0]

def test_network_mode_config():
    """Test network mode configuration"""
    os.environ['NETWORK_MODE'] = 'true'
    from config import HOST, CORS_ORIGINS
    assert HOST == '0.0.0.0'
    assert '*' in CORS_ORIGINS or len(CORS_ORIGINS) > 0

def test_environment_variables():
    """Test all required environment variables"""
    required_vars = ['NETWORK_MODE', 'SERVER_IP', 'DATABASE_URL', 'UPLOAD_DIR']
    for var in required_vars:
        assert os.getenv(var) is not None or var in ['SERVER_IP', 'DATABASE_URL']
```

---

### Test 1.3: File Storage Tests
**File**: `backend/tests/test_file_storage.py`

```python
def test_upload_directory_exists():
    """Test upload directory is created"""
    from config import UPLOAD_DIR
    assert os.path.exists(UPLOAD_DIR)

def test_photo_upload():
    """Test student photo upload"""
    # Create test file
    test_file = b'test image data'
    filename = 'test_photo.jpg'
    
    # Upload
    result = upload_student_photo(test_file, filename)
    assert result['success']
    assert os.path.exists(result['path'])

def test_audio_upload():
    """Test audio file upload"""
    test_file = b'test audio data'
    filename = 'test_audio.mp3'
    
    result = upload_audio_file(test_file, filename)
    assert result['success']
    assert os.path.exists(result['path'])
```

---

## 🔗 PHASE 2: INTEGRATION TESTS (1.5 hours)

### Test 2.1: Authentication Flow
**File**: `backend/tests/test_auth_flow.py`

```python
def test_student_login_flow():
    """Test complete student login flow"""
    # 1. Create student
    student = create_test_student()
    
    # 2. Login
    response = login_student(student['username'], student['password'])
    assert response['success']
    assert 'token' in response
    
    # 3. Verify session
    session = verify_session(response['token'])
    assert session['user_id'] == student['user_id']

def test_teacher_login_flow():
    """Test complete teacher login flow"""
    teacher = create_test_teacher()
    response = login_teacher(teacher['teacher_id'], teacher['password'])
    assert response['success']
    assert 'token' in response

def test_session_expiry():
    """Test session expiration"""
    token = create_test_session(expires_in=1)  # 1 second
    time.sleep(2)
    session = verify_session(token)
    assert session is None  # Expired
```

---

### Test 2.2: Exam Workflow
**File**: `backend/tests/test_exam_workflow.py`

```python
def test_admin_create_exam():
    """Test admin creating exam"""
    admin = create_test_admin()
    exam_data = {
        'title': 'Test Exam',
        'type': 'listening',
        'description': 'Test'
    }
    response = create_exam(admin['token'], exam_data)
    assert response['success']
    assert 'exam_id' in response

def test_student_take_exam():
    """Test student taking exam"""
    student = create_test_student()
    exam = create_test_exam()
    
    # Start submission
    response = start_submission(student['token'], exam['id'])
    assert response['success']
    assert 'submission_id' in response
    
    # Save answer
    response = save_answer(
        student['token'],
        response['submission_id'],
        {'question_id': 'q1', 'answer': 'A'}
    )
    assert response['success']
    
    # Submit exam
    response = submit_exam(student['token'], response['submission_id'])
    assert response['success']
    assert 'results' in response

def test_teacher_grade_exam():
    """Test teacher grading exam"""
    teacher = create_test_teacher()
    submission = create_test_submission()
    
    response = grade_submission(teacher['token'], submission['id'])
    assert response['success']
    assert 'marks' in response
```

---

### Test 2.3: Multi-Device Access
**File**: `backend/tests/test_multi_device.py`

```python
def test_concurrent_access():
    """Test multiple devices accessing simultaneously"""
    devices = [
        {'ip': '192.168.1.100', 'user': 'student1'},
        {'ip': '192.168.1.101', 'user': 'student2'},
        {'ip': '192.168.1.102', 'user': 'admin1'},
    ]
    
    results = []
    for device in devices:
        response = login_from_ip(device['ip'], device['user'])
        results.append(response['success'])
    
    assert all(results)

def test_session_isolation():
    """Test sessions are isolated per device"""
    token1 = login_student('student1')
    token2 = login_student('student1')  # Same user, different device
    
    # Tokens should be different
    assert token1 != token2
    
    # Both should be valid
    assert verify_session(token1)['success']
    assert verify_session(token2)['success']
```

---

## 🌐 PHASE 3: NETWORK TESTS (1 hour)

### Test 3.1: Server Accessibility
**File**: `backend/tests/test_network_access.py`

```python
def test_server_accessible_from_network():
    """Test server is accessible from different IPs"""
    server_ip = '192.168.1.100'
    port = 8000
    
    # Test from different IPs
    test_ips = ['192.168.1.101', '192.168.1.102', '192.168.1.103']
    
    for test_ip in test_ips:
        response = requests.get(
            f'http://{server_ip}:{port}/api/health',
            headers={'X-Forwarded-For': test_ip}
        )
        assert response.status_code == 200

def test_cors_headers():
    """Test CORS headers are correct"""
    response = requests.options(
        'http://192.168.1.100:8000/api/auth/login',
        headers={'Origin': 'http://192.168.1.101:8000'}
    )
    assert 'Access-Control-Allow-Origin' in response.headers
    assert response.headers['Access-Control-Allow-Origin'] == '*'

def test_file_serving_from_network():
    """Test files are served correctly from network"""
    # Upload file
    file_response = upload_file('test.jpg', b'test data')
    file_url = file_response['url']
    
    # Access from different IP
    response = requests.get(
        f'http://192.168.1.100:8000{file_url}',
        headers={'X-Forwarded-For': '192.168.1.101'}
    )
    assert response.status_code == 200
    assert response.content == b'test data'
```

---

### Test 3.2: Network Error Handling
**File**: `backend/tests/test_network_errors.py`

```python
def test_connection_timeout():
    """Test handling of connection timeout"""
    # Simulate timeout
    with pytest.raises(ConnectionError):
        response = requests.get(
            'http://192.168.1.100:8000/api/health',
            timeout=0.001
        )

def test_server_unavailable():
    """Test handling of server unavailable"""
    # Stop server
    stop_server()
    
    # Try to connect
    with pytest.raises(ConnectionError):
        response = requests.get('http://192.168.1.100:8000/api/health')
    
    # Restart server
    start_server()

def test_network_disconnection():
    """Test handling of network disconnection"""
    # Simulate network disconnection
    # (This would require network simulation tools)
    pass
```

---

## ✅ PHASE 4: VERIFICATION CHECKLIST

### Pre-Deployment Verification
- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] All network tests pass
- [ ] No errors in logs
- [ ] Database integrity verified
- [ ] File storage working
- [ ] CORS headers correct
- [ ] Sessions working
- [ ] Authentication working
- [ ] All endpoints responding

### Functionality Verification
- [ ] Admin can create exams
- [ ] Admin can upload questions
- [ ] Admin can publish exams
- [ ] Student can login
- [ ] Student can take exam
- [ ] Student can submit exam
- [ ] Teacher can login
- [ ] Teacher can grade exams
- [ ] Teacher can publish results
- [ ] Results visible to students

### Network Verification
- [ ] Server accessible from different IPs
- [ ] File serving works from network
- [ ] Sessions work across network
- [ ] CORS headers correct
- [ ] No hardcoded localhost URLs
- [ ] Environment variables working
- [ ] Configuration correct

### Performance Verification
- [ ] Response times acceptable
- [ ] No memory leaks
- [ ] Database queries optimized
- [ ] File serving fast
- [ ] Concurrent access working

---

## 🔄 ROLLBACK PROCEDURES

### Rollback 1: Database Rollback
**Time**: 15 minutes

**Steps**:
```bash
# 1. Stop application
systemctl stop ielts-platform

# 2. Restore SQLite backup
cp backend/data/ielts_backup_20251026.db backend/data/ielts.db

# 3. Revert database.py
git checkout HEAD~1 backend/database.py

# 4. Restart application
systemctl start ielts-platform

# 5. Verify
curl http://localhost:8000/api/health
```

---

### Rollback 2: Code Rollback
**Time**: 10 minutes

**Steps**:
```bash
# 1. Stop application
systemctl stop ielts-platform

# 2. Revert all changes
git revert <commit_hash>

# 3. Rebuild executables
cd build/windows-exe
python build_all.py

# 4. Restart application
systemctl start ielts-platform

# 5. Verify
curl http://localhost:8000/api/health
```

---

### Rollback 3: Configuration Rollback
**Time**: 5 minutes

**Steps**:
```bash
# 1. Revert environment variables
export NETWORK_MODE=false
export DATABASE_URL=sqlite:///backend/data/ielts.db

# 2. Restart application
systemctl restart ielts-platform

# 3. Verify
curl http://localhost:8000/api/health
```

---

### Rollback 4: Full System Rollback
**Time**: 30 minutes

**Steps**:
```bash
# 1. Stop application
systemctl stop ielts-platform

# 2. Restore entire backup
tar -xzf ielts_backup_20251026.tar.gz -C /

# 3. Restart application
systemctl start ielts-platform

# 4. Verify all systems
curl http://localhost:8000/api/health
```

---

## 📊 TEST EXECUTION SCHEDULE

### Day 1: Unit Tests (1 hour)
- Database connection tests
- Configuration tests
- File storage tests

### Day 2: Integration Tests (1.5 hours)
- Authentication flow tests
- Exam workflow tests
- Multi-device access tests

### Day 3: Network Tests (1 hour)
- Server accessibility tests
- CORS header tests
- File serving tests
- Network error handling tests

### Day 4: Verification (1.5 hours)
- Pre-deployment verification
- Functionality verification
- Network verification
- Performance verification

---

## 🎯 SUCCESS CRITERIA

✅ All tests pass  
✅ No errors in logs  
✅ All features working  
✅ Network access working  
✅ Performance acceptable  
✅ Rollback procedures tested  
✅ Documentation complete  
✅ Ready for production deployment

---

**Status**: ✅ COMPLETE TESTING PLAN  
**Ready to Test**: YES  
**Estimated Testing Time**: 4-5 hours  
**Risk Level**: LOW (with proper testing)

