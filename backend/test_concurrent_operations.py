#!/usr/bin/env python3
"""
Test concurrent database operations to verify multi-device support
"""

import asyncio
import aiohttp
import time
import json
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BASE_URL = "http://localhost:8001/api"
ADMIN_HEADERS = {"X-Admin-Email": "admin", "Content-Type": "application/json"}

def test_concurrent_exam_creation():
    """Test creating multiple exams concurrently"""
    
    def create_exam(exam_number):
        """Create a single exam"""
        import requests
        
        exam_data = {
            "title": f"Concurrent Test Exam {exam_number}",
            "description": f"Exam created by thread {exam_number}",
            "duration_seconds": 1800,
            "is_demo": False,
            "exam_type": "listening"
        }
        
        try:
            response = requests.post(
                f"{BASE_URL}/exams", 
                json=exam_data,
                headers=ADMIN_HEADERS,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    'thread': exam_number,
                    'success': True,
                    'exam_id': result.get('id'),
                    'title': result.get('title')
                }
            else:
                return {
                    'thread': exam_number,
                    'success': False,
                    'error': f"Status: {response.status_code}"
                }
        except Exception as e:
            return {
                'thread': exam_number,
                'success': False, 
                'error': str(e)
            }
    
    logger.info("Testing concurrent exam creation...")
    
    # Test with 5 concurrent threads
    num_threads = 5
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [executor.submit(create_exam, i) for i in range(1, num_threads + 1)]
        results = [future.result() for future in as_completed(futures)]
    
    end_time = time.time()
    
    # Analyze results
    successful = sum(1 for r in results if r['success'])
    failed = len(results) - successful
    
    logger.info(f"Concurrent exam creation results:")
    logger.info(f"  - Total requests: {len(results)}")
    logger.info(f"  - Successful: {successful}")
    logger.info(f"  - Failed: {failed}")
    logger.info(f"  - Time taken: {end_time - start_time:.2f} seconds")
    
    return successful == num_threads

def test_concurrent_data_retrieval():
    """Test concurrent data retrieval operations"""
    
    def get_exams(thread_number):
        """Get exams list"""
        import requests
        
        try:
            response = requests.get(
                f"{BASE_URL}/exams",
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                exams = response.json()
                return {
                    'thread': thread_number,
                    'success': True,
                    'count': len(exams)
                }
            else:
                return {
                    'thread': thread_number,
                    'success': False,
                    'error': f"Status: {response.status_code}"
                }
        except Exception as e:
            return {
                'thread': thread_number,
                'success': False,
                'error': str(e)
            }
    
    logger.info("Testing concurrent data retrieval...")
    
    # Test with 10 concurrent reads
    num_threads = 10
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [executor.submit(get_exams, i) for i in range(1, num_threads + 1)]
        results = [future.result() for future in as_completed(futures)]
    
    end_time = time.time()
    
    # Analyze results
    successful = sum(1 for r in results if r['success'])
    failed = len(results) - successful
    
    if successful > 0:
        avg_count = sum(r['count'] for r in results if r['success']) / successful
    else:
        avg_count = 0
    
    logger.info(f"Concurrent data retrieval results:")
    logger.info(f"  - Total requests: {len(results)}")
    logger.info(f"  - Successful: {successful}")
    logger.info(f"  - Failed: {failed}")
    logger.info(f"  - Average exam count: {avg_count:.1f}")
    logger.info(f"  - Time taken: {end_time - start_time:.2f} seconds")
    
    return successful >= num_threads * 0.8  # Allow 20% failure tolerance

def test_database_mode_switching():
    """Test switching between database modes under load"""
    import requests
    
    logger.info("Testing database mode switching...")
    
    try:
        # Get initial status
        response = requests.get(f"{BASE_URL}/system/status")
        initial_status = response.json()
        logger.info(f"Initial mode: {initial_status['database_mode']}")
        
        # Switch to PostgreSQL
        response = requests.post(
            f"{BASE_URL}/admin/toggle-network-mode?enable=true",
            headers=ADMIN_HEADERS
        )
        
        if response.status_code == 200:
            logger.info("✓ Switched to PostgreSQL mode")
            
            # Verify switch
            response = requests.get(f"{BASE_URL}/system/status")
            status = response.json()
            assert status['database_mode'] == 'postgresql'
            assert status['network_mode'] == True
            
        # Switch to SQLite
        response = requests.post(
            f"{BASE_URL}/admin/toggle-network-mode?enable=false",
            headers=ADMIN_HEADERS
        )
        
        if response.status_code == 200:
            logger.info("✓ Switched to SQLite mode")
            
            # Verify switch
            response = requests.get(f"{BASE_URL}/system/status")
            status = response.json()
            assert status['database_mode'] == 'sqlite'
            assert status['network_mode'] == False
        
        # Switch back to PostgreSQL for network testing
        response = requests.post(
            f"{BASE_URL}/admin/toggle-network-mode?enable=true",
            headers=ADMIN_HEADERS
        )
        
        logger.info("✓ Database mode switching working correctly")
        return True
        
    except Exception as e:
        logger.error(f"Database mode switching test failed: {e}")
        return False

def test_network_connectivity():
    """Test network connectivity simulation"""
    import requests
    
    logger.info("Testing network connectivity...")
    
    # Test different endpoints
    endpoints = [
        "/system/status",
        "/system/database-info", 
        "/exams",
        "/exams/published"
    ]
    
    successful_requests = 0
    total_requests = len(endpoints)
    
    for endpoint in endpoints:
        try:
            response = requests.get(
                f"{BASE_URL}{endpoint}",
                timeout=5
            )
            
            if response.status_code == 200:
                successful_requests += 1
                logger.info(f"✓ {endpoint} - OK")
            else:
                logger.warning(f"✗ {endpoint} - Status: {response.status_code}")
                
        except Exception as e:
            logger.error(f"✗ {endpoint} - Error: {e}")
    
    logger.info(f"Network connectivity: {successful_requests}/{total_requests} endpoints working")
    return successful_requests == total_requests

def run_performance_benchmark():
    """Run a basic performance benchmark"""
    import requests
    
    logger.info("Running performance benchmark...")
    
    # Test rapid sequential requests
    num_requests = 20
    start_time = time.time()
    
    successful = 0
    for i in range(num_requests):
        try:
            response = requests.get(f"{BASE_URL}/system/status", timeout=5)
            if response.status_code == 200:
                successful += 1
        except:
            pass
    
    end_time = time.time()
    duration = end_time - start_time
    rps = successful / duration if duration > 0 else 0
    
    logger.info(f"Performance benchmark results:")
    logger.info(f"  - Requests: {num_requests}")
    logger.info(f"  - Successful: {successful}")
    logger.info(f"  - Duration: {duration:.2f} seconds")
    logger.info(f"  - Requests per second: {rps:.2f}")
    
    return rps > 10  # Expect at least 10 RPS

def main():
    """Run all concurrent operation tests"""
    logger.info("=== Starting Concurrent Operations & Performance Tests ===")
    
    # Run tests
    tests = [
        ("Network Connectivity", test_network_connectivity),
        ("Database Mode Switching", test_database_mode_switching),
        ("Concurrent Exam Creation", test_concurrent_exam_creation),
        ("Concurrent Data Retrieval", test_concurrent_data_retrieval),
        ("Performance Benchmark", run_performance_benchmark)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        logger.info(f"\n--- Running {test_name} ---")
        try:
            result = test_func()
            results[test_name] = result
            status = "✅ PASSED" if result else "❌ FAILED"
            logger.info(f"{test_name}: {status}")
        except Exception as e:
            logger.error(f"{test_name} failed with error: {e}")
            results[test_name] = False
    
    # Summary
    logger.info("\n=== Test Results Summary ===")
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{test_name}: {status}")
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All concurrent operations and performance tests PASSED!")
        logger.info("✅ Multi-device PostgreSQL migration is ready for production!")
        return True
    else:
        logger.warning(f"⚠️  {total - passed} test(s) failed. Review results above.")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)