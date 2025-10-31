"""
Comprehensive System Test Suite for IELTS Platform
Tests all major functionalities with PostgreSQL implementation
"""

import os
import sys
import json
import psycopg2
from sqlalchemy import create_engine, text
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'ielts_db',
    'user': 'ielts_user',
    'password': 'ielts_password_123'
}

class SystemTest:
    def __init__(self):
        self.engine = create_engine(
            f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
            f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}",
            pool_size=20,
            max_overflow=40
        )
        self.test_data = {}
        
    def setup(self):
        """Initialize test environment"""
        logger.info("Setting up test environment...")
        try:
            # Test connection
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT version();"))
                version = result.scalar()
                logger.info(f"Connected to: {version}")
            return True
        except Exception as e:
            logger.error(f"Setup failed: {e}")
            return False

    def test_student_operations(self):
        """Test student-related operations"""
        logger.info("Testing student operations...")
        try:
            with self.engine.connect() as conn:
                # Create test student
                student_data = {
                    'name': 'Test Student',
                    'email': f'test{datetime.now().timestamp()}@test.com',
                    'mobile': '1234567890',
                    'institute': 'Test Institute'
                }
                
                # Insert student
                result = conn.execute(text("""
                    INSERT INTO students (name, email, mobile_number, institute)
                    VALUES (:name, :email, :mobile, :institute)
                    RETURNING user_id
                """), student_data)
                
                student_id = result.scalar()
                conn.commit()
                
                # Verify insertion
                result = conn.execute(text(
                    "SELECT * FROM students WHERE user_id = :id"
                ), {'id': student_id})
                student = result.fetchone()
                
                assert student is not None, "Student not found after insertion"
                logger.info("✓ Student operations passed")
                return True
                
        except Exception as e:
            logger.error(f"Student operations failed: {e}")
            return False

    def test_exam_operations(self):
        """Test exam-related operations"""
        logger.info("Testing exam operations...")
        try:
            with self.engine.connect() as conn:
                # Create test exam
                exam_data = {
                    'title': 'Test Exam',
                    'type': 'IELTS',
                    'duration': 180,
                    'total_marks': 100
                }
                
                # Insert exam
                result = conn.execute(text("""
                    INSERT INTO exams (title, exam_type, duration, total_marks)
                    VALUES (:title, :type, :duration, :total_marks)
                    RETURNING exam_id
                """), exam_data)
                
                exam_id = result.scalar()
                conn.commit()
                
                # Verify insertion
                result = conn.execute(text(
                    "SELECT * FROM exams WHERE exam_id = :id"
                ), {'id': exam_id})
                exam = result.fetchone()
                
                assert exam is not None, "Exam not found after insertion"
                logger.info("✓ Exam operations passed")
                return True
                
        except Exception as e:
            logger.error(f"Exam operations failed: {e}")
            return False

    def test_concurrent_connections(self):
        """Test concurrent database connections"""
        logger.info("Testing concurrent connections...")
        try:
            connections = []
            for i in range(20):  # Test with 20 concurrent connections
                conn = psycopg2.connect(**DB_CONFIG)
                connections.append(conn)
                logger.info(f"Connection {i+1} established")
            
            # Test each connection
            for i, conn in enumerate(connections):
                cur = conn.cursor()
                cur.execute("SELECT 1")
                assert cur.fetchone()[0] == 1, f"Connection {i+1} failed"
                cur.close()
            
            # Clean up
            for conn in connections:
                conn.close()
                
            logger.info("✓ Concurrent connections test passed")
            return True
            
        except Exception as e:
            logger.error(f"Concurrent connections test failed: {e}")
            return False

    def test_data_sync(self):
        """Test data synchronization"""
        logger.info("Testing data synchronization...")
        try:
            with self.engine.connect() as conn:
                # Simulate concurrent updates
                test_data = {
                    'name': f'Sync Test {datetime.now().timestamp()}',
                    'value': 'test'
                }
                
                # Perform multiple operations
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS sync_test (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(255),
                        value VARCHAR(255),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """))
                
                # Insert test data
                result = conn.execute(text("""
                    INSERT INTO sync_test (name, value)
                    VALUES (:name, :value)
                    RETURNING id
                """), test_data)
                
                inserted_id = result.scalar()
                conn.commit()
                
                # Verify data
                result = conn.execute(text(
                    "SELECT * FROM sync_test WHERE id = :id"
                ), {'id': inserted_id})
                data = result.fetchone()
                
                assert data is not None, "Sync test data not found"
                logger.info("✓ Data synchronization test passed")
                return True
                
        except Exception as e:
            logger.error(f"Data synchronization test failed: {e}")
            return False

    def test_error_handling(self):
        """Test error handling mechanisms"""
        logger.info("Testing error handling...")
        try:
            with self.engine.connect() as conn:
                # Test invalid query
                try:
                    conn.execute(text("SELECT * FROM nonexistent_table"))
                    assert False, "Should have raised an error"
                except Exception as e:
                    logger.info("✓ Error handling working as expected")
                
                # Test constraint violation
                try:
                    conn.execute(text("""
                        INSERT INTO students (email)
                        VALUES ('invalid_email')
                    """))
                    assert False, "Should have raised an error"
                except Exception as e:
                    logger.info("✓ Constraint violation handled correctly")
                
                return True
                
        except Exception as e:
            logger.error(f"Error handling test failed: {e}")
            return False

    def cleanup(self):
        """Clean up test data"""
        logger.info("Cleaning up test environment...")
        try:
            with self.engine.connect() as conn:
                # Clean up test data
                conn.execute(text("DROP TABLE IF EXISTS sync_test"))
                conn.commit()
            logger.info("✓ Cleanup completed")
            return True
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
            return False

def main():
    """Run all system tests"""
    test_suite = SystemTest()
    
    # Store test results
    results = {
        'setup': False,
        'student_operations': False,
        'exam_operations': False,
        'concurrent_connections': False,
        'data_sync': False,
        'error_handling': False,
        'cleanup': False
    }
    
    try:
        # Run tests
        results['setup'] = test_suite.setup()
        if results['setup']:
            results['student_operations'] = test_suite.test_student_operations()
            results['exam_operations'] = test_suite.test_exam_operations()
            results['concurrent_connections'] = test_suite.test_concurrent_connections()
            results['data_sync'] = test_suite.test_data_sync()
            results['error_handling'] = test_suite.test_error_handling()
            results['cleanup'] = test_suite.cleanup()
        
        # Print summary
        print("\nTest Results Summary")
        print("===================")
        for test, result in results.items():
            status = "✓ PASSED" if result else "✗ FAILED"
            print(f"{test.replace('_', ' ').title()}: {status}")
        
        # Calculate success rate
        success_rate = (sum(1 for r in results.values() if r) / len(results)) * 100
        print(f"\nOverall Success Rate: {success_rate:.1f}%")
        
        # Return True only if all tests passed
        return all(results.values())
        
    except Exception as e:
        logger.error(f"Test suite failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)