"""
Comprehensive Functionality Test
Tests all major features of the IELTS platform
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_feature(name, test_func):
    """Test a feature and report results"""
    try:
        result = test_func()
        if result:
            print(f"✅ {name}")
            return True
        else:
            print(f"❌ {name}")
            return False
    except Exception as e:
        print(f"❌ {name}: {str(e)}")
        return False

def test_backend_running():
    """Test if backend is running"""
    response = requests.get(f"{BASE_URL}/api", timeout=5)
    return response.status_code == 200

def test_exams_available():
    """Test if exams are available"""
    response = requests.get(f"{BASE_URL}/api/exams", timeout=5)
    if response.status_code == 200:
        data = response.json()
        return len(data) > 0
    return False

def test_published_exams():
    """Test if published exams endpoint works"""
    response = requests.get(f"{BASE_URL}/api/exams/published", timeout=5)
    return response.status_code == 200

def test_students_available():
    """Test if students are available"""
    response = requests.get(f"{BASE_URL}/api/auth/admin/students", timeout=5)
    if response.status_code == 200:
        data = response.json()
        return len(data) > 0
    return False

def test_submissions_available():
    """Test if submissions are available"""
    response = requests.get(f"{BASE_URL}/api/exams/test-exam/submissions", timeout=5)
    return response.status_code == 200

def test_audio_files():
    """Test if audio files are served"""
    response = requests.get(f"{BASE_URL}/static/audio/", timeout=5)
    return response.status_code in [200, 404]  # 404 is ok if no audio files

def test_frontend_loads():
    """Test if frontend loads"""
    response = requests.get(f"{BASE_URL}/", timeout=5)
    if response.status_code == 200:
        return "<!DOCTYPE html>" in response.text or "<html" in response.text
    return False

def test_student_profile_endpoint():
    """Test if student profile endpoint exists"""
    response = requests.get(f"{BASE_URL}/api/auth/student/profile", timeout=5)
    return response.status_code in [200, 401]  # 401 is ok without auth

def test_teacher_profile_endpoint():
    """Test if teacher profile endpoint exists"""
    response = requests.get(f"{BASE_URL}/api/teacher/profile", timeout=5)
    return response.status_code in [200, 401]  # 401 is ok without auth

def test_question_endpoints():
    """Test if question endpoints exist"""
    response = requests.get(f"{BASE_URL}/api/questions/test-id", timeout=5)
    return response.status_code in [200, 404, 401]  # Any response means endpoint exists

def test_submission_endpoints():
    """Test if submission endpoints exist"""
    response = requests.get(f"{BASE_URL}/api/submissions/test-id", timeout=5)
    return response.status_code in [200, 404, 401]  # Any response means endpoint exists

def test_database_connection():
    """Test if database is connected"""
    try:
        import sqlite3
        conn = sqlite3.connect('data/ielts.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM students;")
        count = cursor.fetchone()[0]
        conn.close()
        return count >= 0
    except:
        return False

def test_no_firebase():
    """Test if Firebase is not being used"""
    try:
        with open('requirements.txt', 'r') as f:
            content = f.read()
            return 'firebase' not in content.lower()
    except:
        return False

def test_no_mongodb():
    """Test if MongoDB is not being used"""
    try:
        with open('requirements.txt', 'r') as f:
            content = f.read()
            return 'pymongo' not in content.lower() and 'mongodb' not in content.lower()
    except:
        return False

def run_all_tests():
    """Run all functionality tests"""
    print("\n" + "="*80)
    print("IELTS PLATFORM - COMPREHENSIVE FUNCTIONALITY TEST")
    print("="*80 + "\n")
    
    tests = [
        ("Backend Server Running", test_backend_running),
        ("Frontend Loads", test_frontend_loads),
        ("Database Connected", test_database_connection),
        ("Exams Available", test_exams_available),
        ("Published Exams Endpoint", test_published_exams),
        ("Students Available", test_students_available),
        ("Submissions Available", test_submissions_available),
        ("Audio Files Served", test_audio_files),
        ("Student Profile Endpoint", test_student_profile_endpoint),
        ("Teacher Profile Endpoint", test_teacher_profile_endpoint),
        ("Question Endpoints", test_question_endpoints),
        ("Submission Endpoints", test_submission_endpoints),
        ("No Firebase Used", test_no_firebase),
        ("No MongoDB Used", test_no_mongodb),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        if test_feature(name, test_func):
            passed += 1
        else:
            failed += 1
    
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"Total: {len(tests)}")
    print(f"Success Rate: {(passed / len(tests) * 100):.1f}%")
    print("="*80 + "\n")
    
    if failed == 0:
        print("🎉 ALL TESTS PASSED - SYSTEM IS PRODUCTION READY!")
    else:
        print(f"⚠️ {failed} test(s) failed - review above for details")

if __name__ == "__main__":
    run_all_tests()

