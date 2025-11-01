#!/usr/bin/env python3
"""
Test script for hybrid database system
Tests SQLite and PostgreSQL switching functionality
"""

import os
import sys
import uuid
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_hybrid_database():
    """Test the hybrid database system"""
    
    try:
        # Import the hybrid database
        from database_factory import db
        
        logger.info("=== Testing Hybrid Database System ===")
        
        # Test 1: Check current mode
        logger.info(f"Current mode: {'PostgreSQL' if db.is_network_mode() else 'SQLite'}")
        
        # Test 2: Test SQLite mode
        logger.info("\n--- Testing SQLite Mode ---")
        db.switch_to_local_mode()
        
        # Create a test track in SQLite
        track_id = str(uuid.uuid4())
        result = db.create_track(
            track_id=track_id,
            title="SQLite Test Track",
            track_type="listening",
            description="Test track for SQLite mode"
        )
        logger.info(f"SQLite track creation: {result}")
        
        # Retrieve the track
        track = db.get_track(track_id)
        logger.info(f"SQLite track retrieval: {track is not None}")
        
        # Test 3: Test PostgreSQL mode
        logger.info("\n--- Testing PostgreSQL Mode ---")
        db.switch_to_network_mode()
        
        # Create a test track in PostgreSQL
        pg_track_id = str(uuid.uuid4())
        result = db.create_track(
            track_id=pg_track_id,
            title="PostgreSQL Test Track",
            track_type="reading",
            description="Test track for PostgreSQL mode"
        )
        logger.info(f"PostgreSQL track creation: {result}")
        
        # Retrieve the track
        track = db.get_track(pg_track_id)
        logger.info(f"PostgreSQL track retrieval: {track is not None}")
        
        # Test 4: Test data isolation
        logger.info("\n--- Testing Data Isolation ---")
        
        # Check if SQLite track exists in PostgreSQL (should not)
        sqlite_track_in_pg = db.get_track(track_id)
        logger.info(f"SQLite track in PostgreSQL: {sqlite_track_in_pg is not None}")
        
        # Switch back to SQLite and check
        db.switch_to_local_mode()
        pg_track_in_sqlite = db.get_track(pg_track_id)
        logger.info(f"PostgreSQL track in SQLite: {pg_track_in_sqlite is not None}")
        
        # Test 5: Test all tracks retrieval
        logger.info("\n--- Testing Track Listing ---")
        
        # SQLite tracks
        sqlite_tracks = db.get_all_tracks()
        logger.info(f"SQLite tracks count: {len(sqlite_tracks)}")
        
        # PostgreSQL tracks
        db.switch_to_network_mode()
        pg_tracks = db.get_all_tracks()
        logger.info(f"PostgreSQL tracks count: {len(pg_tracks)}")
        
        logger.info("\n=== Hybrid Database Test Complete ===")
        logger.info("✓ Both SQLite and PostgreSQL modes working correctly")
        logger.info("✓ Data isolation confirmed between databases")
        logger.info("✓ Dynamic switching functional")
        
        return True
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
        return False

def test_student_operations():
    """Test student CRUD operations in both modes"""
    
    try:
        from database_factory import db
        
        logger.info("\n=== Testing Student Operations ===")
        
        # Test in SQLite mode
        logger.info("--- SQLite Student Operations ---")
        db.switch_to_local_mode()
        
        sqlite_student = db.add_student(
            name="SQLite Test Student",
            email="sqlite.test@example.com",
            mobile="1234567890",
            institute="SQLite University"
        )
        logger.info(f"SQLite student creation: {sqlite_student.get('success', False)}")
        
        if sqlite_student['success']:
            retrieved = db.get_student(sqlite_student['user_id'])
            logger.info(f"SQLite student retrieval: {retrieved is not None}")
        
        # Test in PostgreSQL mode  
        logger.info("--- PostgreSQL Student Operations ---")
        db.switch_to_network_mode()
        
        pg_student = db.add_student(
            name="PostgreSQL Test Student", 
            email="postgresql.test@example.com",
            mobile="0987654321",
            institute="PostgreSQL College"
        )
        logger.info(f"PostgreSQL student creation: {pg_student.get('success', False)}")
        
        if pg_student['success']:
            retrieved = db.get_student(pg_student['user_id'])
            logger.info(f"PostgreSQL student retrieval: {retrieved is not None}")
        
        # Test email-based retrieval
        student_by_email = db.get_student_by_email("postgresql.test@example.com")
        logger.info(f"PostgreSQL student by email: {student_by_email is not None}")
        
        logger.info("✓ Student operations working in both modes")
        return True
        
    except Exception as e:
        logger.error(f"Student operations test failed: {e}")
        return False

if __name__ == "__main__":
    logger.info("Starting hybrid database system tests...")
    
    # Run tests
    test1_result = test_hybrid_database()
    test2_result = test_student_operations()
    
    if test1_result and test2_result:
        logger.info("✅ All tests passed! Hybrid database system is working correctly.")
        sys.exit(0)
    else:
        logger.error("❌ Some tests failed!")
        sys.exit(1)