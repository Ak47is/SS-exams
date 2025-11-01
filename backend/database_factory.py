"""
Enhanced Database factory module - handles switching between SQLite and PostgreSQL
with full method compatibility and network mode support
"""

import os
import logging
from typing import Any, Dict, List, Optional, Union
import sqlite3
import psycopg2
from datetime import datetime
import json

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)

class HybridDatabase:
    """Hybrid database implementation supporting both SQLite and PostgreSQL"""
    
    def __init__(self):
        """Initialize database based on NETWORK_MODE"""
        self.network_mode = os.environ.get('NETWORK_MODE', 'false').lower() == 'true'
        self.db_mode = os.environ.get('DATABASE_MODE', 'sqlite').lower()
        
        # Database paths and configurations
        self.sqlite_path = '/app/backend/data/ielts.db'
        self.postgres_config = {
            'host': os.environ.get('POSTGRES_HOST', 'localhost'),
            'port': int(os.environ.get('POSTGRES_PORT', 5432)),
            'user': os.environ.get('POSTGRES_USER', 'ielts_user'),
            'password': os.environ.get('POSTGRES_PASSWORD', 'ielts_password_123'),
            'database': os.environ.get('POSTGRES_DB', 'ielts_db')
        }
        
        # Ensure SQLite data directory exists
        os.makedirs('/app/backend/data', exist_ok=True)
        
        # Test connections
        self._test_connections()
        
        logger.info(f"✓ Hybrid database initialized - Network Mode: {self.network_mode}")
        logger.info(f"✓ Primary database: {'PostgreSQL' if self.network_mode else 'SQLite'}")
    
    def _test_connections(self):
        """Test both database connections"""
        # Test SQLite
        try:
            conn = sqlite3.connect(self.sqlite_path)
            conn.execute("SELECT 1")
            conn.close()
            logger.info("✓ SQLite connection successful")
        except Exception as e:
            logger.warning(f"SQLite connection failed: {e}")
        
        # Test PostgreSQL
        try:
            conn = psycopg2.connect(**self.postgres_config)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            conn.close()
            logger.info("✓ PostgreSQL connection successful")
        except Exception as e:
            logger.warning(f"PostgreSQL connection failed: {e}")
    
    def get_connection(self):
        """Get database connection based on current mode"""
        if self.network_mode:
            return psycopg2.connect(**self.postgres_config)
        else:
            conn = sqlite3.connect(self.sqlite_path)
            conn.row_factory = sqlite3.Row
            return conn
    
    def execute(self, query: str, params: tuple = ()):
        """Execute query with automatic connection management"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Adapt query for database type
        if self.network_mode:
            # PostgreSQL uses %s placeholders
            query = query.replace('?', '%s')
        
        cursor.execute(query, params)
        return cursor
    
    def commit(self):
        """Commit is handled by individual methods"""
        pass
    
    def switch_to_network_mode(self):
        """Switch to PostgreSQL (network mode)"""
        logger.info("Switching to PostgreSQL (network mode)")
        self.network_mode = True
    
    def switch_to_local_mode(self):
        """Switch to SQLite (local mode)"""
        logger.info("Switching to SQLite (local mode)")
        self.network_mode = False
    
    def is_network_mode(self) -> bool:
        """Check if currently in network mode"""
        return self.network_mode
    
    # SQLite-compatible methods for existing codebase
    def get_next_user_id(self) -> str:
        """Generate next User ID (STU-2025-001, STU-2025-002, etc.)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT COUNT(*) FROM students')
            count = cursor.fetchone()[0]
            year = datetime.now().year
            next_id = f"STU-{year}-{str(count + 1).zfill(3)}"
            return next_id
        finally:
            conn.close()
    
    def get_next_registration_number(self) -> str:
        """Generate next Registration Number (REG-2025-001, REG-2025-002, etc.)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT COUNT(*) FROM students')
            count = cursor.fetchone()[0]
            year = datetime.now().year
            next_reg = f"REG-{year}-{str(count + 1).zfill(3)}"
            return next_reg
        finally:
            conn.close()
    
    def add_student(self, name: str, email: str, mobile: str, institute: str,
                   department: str = '', roll_number: str = '', photo_path: str = '',
                   created_by: str = 'admin') -> Dict[str, Any]:
        """Add new student and generate credentials"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            user_id = self.get_next_user_id()
            registration_number = self.get_next_registration_number()
            now = datetime.now().isoformat()
            
            placeholder = '%s' if self.network_mode else '?'
            query = f'''
                INSERT INTO students 
                (user_id, registration_number, name, email, mobile_number, institute, 
                 department, roll_number, photo_path, created_by, created_at, updated_at)
                VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, 
                        {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})
            '''
            
            cursor.execute(query, (user_id, registration_number, name, email, mobile, institute,
                          department, roll_number, photo_path, created_by, now, now))
            
            conn.commit()
            
            return {
                'success': True,
                'user_id': user_id,
                'registration_number': registration_number,
                'name': name,
                'email': email,
                'mobile': mobile,
                'institute': institute
            }
        except Exception as e:
            logger.error(f"Error adding student: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()
    
    def get_student(self, user_id: str) -> Optional[Dict]:
        """Get student by User ID"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            placeholder = '%s' if self.network_mode else '?'
            cursor.execute(f'SELECT * FROM students WHERE user_id = {placeholder}', (user_id,))
            row = cursor.fetchone()
            
            if row:
                if self.network_mode:
                    # PostgreSQL returns tuple, convert to dict
                    columns = [desc[0] for desc in cursor.description]
                    return dict(zip(columns, row))
                else:
                    # SQLite with row_factory returns Row object
                    return dict(row)
            return None
        finally:
            conn.close()

    def get_student_by_email(self, email: str) -> Optional[Dict]:
        """Get student by email"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            placeholder = '%s' if self.network_mode else '?'
            cursor.execute(f'SELECT * FROM students WHERE email = {placeholder}', (email,))
            row = cursor.fetchone()
            
            if row:
                if self.network_mode:
                    columns = [desc[0] for desc in cursor.description]
                    return dict(zip(columns, row))
                else:
                    return dict(row)
            return None
        finally:
            conn.close()
    
    def get_all_students(self, status: str = None) -> List[Dict]:
        """Get all students, optionally filtered by status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            placeholder = '%s' if self.network_mode else '?'
            if status:
                cursor.execute(f'SELECT * FROM students WHERE status = {placeholder} ORDER BY created_at DESC', (status,))
            else:
                cursor.execute('SELECT * FROM students ORDER BY created_at DESC')
            
            rows = cursor.fetchall()
            
            if self.network_mode:
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in rows]
            else:
                return [dict(row) for row in rows]
        finally:
            conn.close()
    
    def create_track(self, track_id: str, title: str, track_type: str = None,
                    description: str = '', created_by: str = 'admin', metadata: str = '') -> Dict[str, Any]:
        """Create a new track"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            now = datetime.now().isoformat()
            placeholder = '%s' if self.network_mode else '?'
            query = f'''
                INSERT INTO tracks (id, title, type, description, created_by, created_at, updated_at, metadata)
                VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})
            '''
            cursor.execute(query, (track_id, title, track_type, description, created_by, now, now, metadata))
            conn.commit()
            return {'success': True, 'track_id': track_id}
        except Exception as e:
            logger.error(f"Error creating track: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()

    def get_track(self, track_id: str) -> Optional[Dict]:
        """Get track by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            placeholder = '%s' if self.network_mode else '?'
            cursor.execute(f'SELECT * FROM tracks WHERE id = {placeholder}', (track_id,))
            row = cursor.fetchone()
            
            if row:
                if self.network_mode:
                    columns = [desc[0] for desc in cursor.description]
                    return dict(zip(columns, row))
                else:
                    return dict(row)
            return None
        finally:
            conn.close()
    
    def get_all_tracks(self, status: str = None) -> List[Dict]:
        """Get all tracks, optionally filtered by status"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            placeholder = '%s' if self.network_mode else '?'
            if status:
                cursor.execute(f'SELECT * FROM tracks WHERE status = {placeholder} ORDER BY created_at DESC', (status,))
            else:
                cursor.execute('SELECT * FROM tracks ORDER BY created_at DESC')

            rows = cursor.fetchall()
            
            if self.network_mode:
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in rows]
            else:
                return [dict(row) for row in rows]
        finally:
            conn.close()

# Create global database instance
try:
    db = HybridDatabase()
    logger.info(f"✓ Hybrid database system initialized successfully")
except Exception as e:
    logger.error(f"✗ Failed to initialize hybrid database: {e}")
    raise

# Export database instance  
__all__ = ['db', 'HybridDatabase']

