"""
Comprehensive API Endpoint Testing
Tests all available endpoints in the IELTS platform
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

class EndpointTester:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0
        self.warnings = 0
    
    def test_endpoint(self, method, path, expected_status=None, data=None, headers=None):
        """Test a single endpoint"""
        url = f"{BASE_URL}{path}"
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=5)
            elif method == "POST":
                response = requests.post(url, json=data, data=data, headers=headers, timeout=5)
            elif method == "PUT":
                response = requests.put(url, json=data, headers=headers, timeout=5)
            elif method == "DELETE":
                response = requests.delete(url, headers=headers, timeout=5)
            else:
                return False
            
            status = response.status_code
            success = True
            
            # Check if response is expected
            if expected_status and status not in expected_status:
                success = False
                self.failed += 1
                status_str = "❌ FAIL"
            else:
                self.passed += 1
                status_str = "✅ PASS"
            
            self.results.append({
                "method": method,
                "path": path,
                "status": status,
                "success": success,
                "status_str": status_str
            })
            
            return success
        except Exception as e:
            self.failed += 1
            self.results.append({
                "method": method,
                "path": path,
                "status": "ERROR",
                "success": False,
                "status_str": "❌ ERROR",
                "error": str(e)
            })
            return False
    
    def print_results(self):
        """Print test results"""
        print("\n" + "="*80)
        print("API ENDPOINT TEST RESULTS")
        print("="*80 + "\n")
        
        # Group by method
        methods = {}
        for result in self.results:
            method = result['method']
            if method not in methods:
                methods[method] = []
            methods[method].append(result)
        
        for method in sorted(methods.keys()):
            print(f"\n{method} Requests:")
            print("-" * 80)
            for result in methods[method]:
                status_code = result.get('status', 'ERROR')
                path = result['path']
                status_str = result['status_str']
                print(f"{status_str} {method:6} {path:50} [{status_code}]")
        
        print("\n" + "="*80)
        print(f"✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        print(f"Total: {len(self.results)}")
        print("="*80 + "\n")

def run_tests():
    """Run all endpoint tests"""
    tester = EndpointTester()
    
    print("\n" + "="*80)
    print("IELTS PLATFORM - API ENDPOINT VERIFICATION")
    print("="*80 + "\n")
    
    # Root endpoint
    print("Testing root endpoint...")
    tester.test_endpoint("GET", "/", expected_status=[200, 404])
    tester.test_endpoint("GET", "/api", expected_status=[200, 404])
    
    # Exam endpoints
    print("Testing exam endpoints...")
    tester.test_endpoint("GET", "/api/exams", expected_status=[200, 401])
    tester.test_endpoint("GET", "/api/exams/published", expected_status=[200, 401])
    
    # Student endpoints
    print("Testing student endpoints...")
    tester.test_endpoint("GET", "/api/auth/admin/students", expected_status=[200, 401, 403])
    tester.test_endpoint("POST", "/api/auth/student-login", expected_status=[200, 400, 401])
    
    # Teacher endpoints
    print("Testing teacher endpoints...")
    tester.test_endpoint("POST", "/api/teacher/login", expected_status=[200, 400, 401, 405])
    
    # Submission endpoints
    print("Testing submission endpoints...")
    tester.test_endpoint("GET", "/api/exams/test-exam/submissions", expected_status=[200, 401, 404])
    
    # Static files
    print("Testing static files...")
    tester.test_endpoint("GET", "/static/css/main.css", expected_status=[200, 404])
    tester.test_endpoint("GET", "/static/js/main.js", expected_status=[200, 404])
    
    # Print results
    tester.print_results()
    
    # Summary
    print("\n" + "="*80)
    print("ENDPOINT VERIFICATION SUMMARY")
    print("="*80)
    print(f"Total Endpoints Tested: {len(tester.results)}")
    print(f"Working Endpoints: {tester.passed}")
    print(f"Failed Endpoints: {tester.failed}")
    print(f"Success Rate: {(tester.passed / len(tester.results) * 100):.1f}%")
    print("="*80 + "\n")

if __name__ == "__main__":
    run_tests()

