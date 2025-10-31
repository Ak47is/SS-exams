#!/usr/bin/env python3
"""
Phase 4: Comprehensive API Endpoint Testing
Tests all major endpoints with PostgreSQL backend
"""

import requests
import json
import time
from datetime import datetime
import uuid

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 10

# Test data
test_exam_id = str(uuid.uuid4())
test_section_id = str(uuid.uuid4())
test_question_id = str(uuid.uuid4())
test_submission_id = str(uuid.uuid4())

# Test results
results = {
    "passed": 0,
    "failed": 0,
    "errors": []
}


def test_endpoint(method, endpoint, data=None, expected_status=200, description=""):
    """Test a single endpoint"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=TIMEOUT)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=TIMEOUT)
        elif method == "PUT":
            response = requests.put(url, json=data, timeout=TIMEOUT)
        elif method == "DELETE":
            response = requests.delete(url, timeout=TIMEOUT)
        else:
            raise ValueError(f"Unknown method: {method}")
        
        status = "✓" if response.status_code == expected_status else "✗"
        
        if response.status_code == expected_status:
            results["passed"] += 1
            print(f"{status} {method} {endpoint} - {description}")
            return response
        else:
            results["failed"] += 1
            error_msg = f"{method} {endpoint} - Expected {expected_status}, got {response.status_code}"
            results["errors"].append(error_msg)
            print(f"{status} {error_msg}")
            return None
    
    except Exception as e:
        results["failed"] += 1
        error_msg = f"{method} {endpoint} - {str(e)}"
        results["errors"].append(error_msg)
        print(f"✗ {error_msg}")
        return None


def main():
    """Run all tests"""
    
    print("=" * 80)
    print("PHASE 4: API ENDPOINT TESTING")
    print("=" * 80)
    print()
    
    # Wait for server to be ready
    print("Waiting for server to be ready...")
    for i in range(10):
        try:
            response = requests.get(f"{BASE_URL}/api/exams", timeout=5)
            if response.status_code == 200:
                print("✓ Server is ready\n")
                break
        except:
            if i < 9:
                time.sleep(1)
    
    # ==================== EXAM ENDPOINTS ====================
    print("Testing Exam Endpoints:")
    print("-" * 80)
    
    test_endpoint("GET", "/api/exams", description="Get all exams")
    test_endpoint("GET", "/api/exams/published", description="Get published exams")
    test_endpoint("GET", "/api/exams/d0ae2f75-dde7-4bf1-9d0e-23b8d7575a69/status", 
                  description="Get exam status")
    
    # ==================== TRACK ENDPOINTS ====================
    print("\nTesting Track Endpoints:")
    print("-" * 80)
    
    test_endpoint("GET", "/api/tracks", description="Get all tracks")
    
    # ==================== SECTION ENDPOINTS ====================
    print("\nTesting Section Endpoints:")
    print("-" * 80)
    
    test_endpoint("GET", "/api/exams/d0ae2f75-dde7-4bf1-9d0e-23b8d7575a69/sections",
                  description="Get sections for exam")
    
    # ==================== ADDITIONAL ENDPOINTS ====================
    print("\nTesting Additional Endpoints:")
    print("-" * 80)

    test_endpoint("GET", "/api/exams/d0ae2f75-dde7-4bf1-9d0e-23b8d7575a69",
                  description="Get exam details", expected_status=200)
    
    # ==================== HEALTH CHECK ====================
    print("\nTesting Health Check:")
    print("-" * 80)
    
    test_endpoint("GET", "/", description="Root endpoint")
    
    # ==================== SUMMARY ====================
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"✓ Passed: {results['passed']}")
    print(f"✗ Failed: {results['failed']}")
    print(f"Total: {results['passed'] + results['failed']}")
    
    if results['errors']:
        print("\nErrors:")
        for error in results['errors']:
            print(f"  - {error}")
    
    success_rate = (results['passed'] / (results['passed'] + results['failed']) * 100) if (results['passed'] + results['failed']) > 0 else 0
    print(f"\nSuccess Rate: {success_rate:.1f}%")
    print("=" * 80)
    
    return results['failed'] == 0


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

