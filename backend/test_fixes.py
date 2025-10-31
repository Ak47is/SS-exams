"""
Test script to verify teacher endpoint routing fix and Firebase file removal
"""

import requests
import json
import time
import os

BASE_URL = "http://localhost:8000"

def test_teacher_endpoints():
    """Test all teacher endpoints"""
    print("\n" + "="*70)
    print("TESTING TEACHER ENDPOINTS")
    print("="*70)
    
    endpoints = [
        ("POST", "/api/teacher/login", "Teacher Login"),
        ("GET", "/api/teacher/profile", "Teacher Profile"),
        ("POST", "/api/teacher/logout", "Teacher Logout"),
        ("POST", "/api/teacher/change-password", "Teacher Change Password"),
    ]
    
    results = []
    
    for method, path, name in endpoints:
        try:
            url = f"{BASE_URL}{path}"
            if method == "GET":
                response = requests.get(url, timeout=3)
            else:
                response = requests.post(url, timeout=3)
            
            status = response.status_code
            
            # Expected status codes
            if status == 401:  # Unauthorized (auth required)
                result = "✅ PASS"
                details = f"Status {status} - Endpoint exists, auth required"
            elif status == 422:  # Validation error (endpoint exists)
                result = "✅ PASS"
                details = f"Status {status} - Endpoint exists, validation error"
            elif status == 405:  # Method not allowed
                result = "✅ PASS"
                details = f"Status {status} - Endpoint exists"
            elif status == 404:  # Not found
                result = "❌ FAIL"
                details = f"Status {status} - Endpoint not found"
            else:
                result = "✅ PASS"
                details = f"Status {status}"
            
            results.append((name, result, details))
            print(f"{result} {name:30} {details}")
            
        except requests.exceptions.Timeout:
            results.append((name, "❌ FAIL", "Timeout"))
            print(f"❌ FAIL {name:30} Timeout")
        except Exception as e:
            results.append((name, "❌ FAIL", str(e)))
            print(f"❌ FAIL {name:30} {str(e)}")
    
    return results

def test_firebase_files_removed():
    """Test that Firebase files have been removed"""
    print("\n" + "="*70)
    print("TESTING FIREBASE FILES REMOVAL")
    print("="*70)
    
    firebase_files = [
        "backend/firebase-key.json",
        "backend/firebase_service.py.bak",
        "frontend/src/config/firebase.js",
        "frontend/src/services/FirebaseAuthService.js",
        "frontend/src/services/FirebaseService.js",
        "frontend/src/components/admin/FirebaseSubmissionReview.jsx",
    ]
    
    results = []
    
    for file_path in firebase_files:
        if os.path.exists(file_path):
            result = "❌ FAIL"
            details = "File still exists"
            print(f"{result} {file_path:50} {details}")
        else:
            result = "✅ PASS"
            details = "File removed"
            print(f"{result} {file_path:50} {details}")
        
        results.append((file_path, result, details))
    
    return results

def test_api_endpoints():
    """Test general API endpoints"""
    print("\n" + "="*70)
    print("TESTING GENERAL API ENDPOINTS")
    print("="*70)
    
    endpoints = [
        ("GET", "/", "Frontend"),
        ("GET", "/api", "API Root"),
        ("GET", "/api/exams", "List Exams"),
        ("GET", "/api/exams/published", "Published Exams"),
        ("GET", "/api/auth/admin/students", "List Students"),
    ]
    
    results = []
    
    for method, path, name in endpoints:
        try:
            url = f"{BASE_URL}{path}"
            if method == "GET":
                response = requests.get(url, timeout=3)
            else:
                response = requests.post(url, timeout=3)
            
            status = response.status_code
            
            if status == 200:
                result = "✅ PASS"
                details = f"Status {status}"
            else:
                result = "⚠️  WARN"
                details = f"Status {status}"
            
            results.append((name, result, details))
            print(f"{result} {name:30} {details}")
            
        except Exception as e:
            results.append((name, "❌ FAIL", str(e)))
            print(f"❌ FAIL {name:30} {str(e)}")
    
    return results

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("IELTS PLATFORM - FIXES VERIFICATION TEST")
    print("="*70)
    print(f"Testing at: {BASE_URL}")
    print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test teacher endpoints
    teacher_results = test_teacher_endpoints()
    
    # Test Firebase files removal
    firebase_results = test_firebase_files_removed()
    
    # Test general API endpoints
    api_results = test_api_endpoints()
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    all_results = teacher_results + firebase_results + api_results
    passed = sum(1 for _, result, _ in all_results if "✅" in result)
    failed = sum(1 for _, result, _ in all_results if "❌" in result)
    warned = sum(1 for _, result, _ in all_results if "⚠️" in result)
    
    print(f"Total Tests: {len(all_results)}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"⚠️  Warned: {warned}")
    
    if failed == 0:
        print("\n✅ ALL FIXES VERIFIED SUCCESSFULLY!")
    else:
        print(f"\n❌ {failed} test(s) failed")
    
    print("="*70)

if __name__ == "__main__":
    main()

