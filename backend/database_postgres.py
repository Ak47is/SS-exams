"""
PostgreSQL Database initialization and management for IELTS platform
Replaces SQLite database.py for network-capable multi-device setup
"""

import psycopg2
from psycopg2 import sql
import os
import sys
from datetime import datetime
from typing import Optional, List, Dict, Any
import logging
import json

logger = logging.getLogger(__name__)

# PostgreSQL Configuration
POSTGRES_HOST = os.environ.get('POSTGRES_HOST', 'localhost')
POSTGRES_PORT = int(os.environ.get('POSTGRES_PORT', 5432))
POSTGRES_USER = os.environ.get('POSTGRES_USER', 'ielts_user')
POSTGRES_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'ielts_password_123')
POSTGRES_DB = os.environ.get('POSTGRES_DB', 'ielts_db')


class Database:
    """PostgreSQL Database manager for IELTS platform"""
    
    def __init__(self):
        self._test_connection()
        self._current_conn = None
    
    def _test_connection(self):
        """Test PostgreSQL connection on startup"""
        try:
            conn = psycopg2.connect(
                host=POSTGRES_HOST,
                port=POSTGRES_PORT,
                user=POSTGRES_USER,
                password=POSTGRES_PASSWORD,
                database=POSTGRES_DB,
                sslmode='prefer',
                ssl_min_protocol_version='TLSv1.2',
                options='-c ssl_library=openssl3'
            )
            conn.close()
            logger.info(f"✓ PostgreSQL connection successful: {POSTGRES_USER}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}")
        except Exception as e:
            logger.error(f"✗ PostgreSQL connection failed: {e}")
            raise
    
    def get_connection(self):
        """Get database connection"""
        try:
            conn = psycopg2.connect(
                host=POSTGRES_HOST,
                port=POSTGRES_PORT,
                user=POSTGRES_USER,
                password=POSTGRES_PASSWORD,
                database=POSTGRES_DB,
                sslmode='prefer',
                ssl_min_protocol_version='TLSv1.2',
                options='-c ssl_library=openssl3'
            )
            return conn
        except Exception as e:
            logger.error(f"Error connecting to PostgreSQL: {e}")
            raise
    
    def execute(self, query: str, params: tuple = ()):
        """Execute a query and return cursor for fetching results"""
        if not hasattr(self, '_current_conn') or self._current_conn is None:
            self._current_conn = self.get_connection()
        
        cursor = self._current_conn.cursor()
        cursor.execute(query, params)
        return cursor
    
    def commit(self):
        """Commit changes to database and close connection"""
        if hasattr(self, '_current_conn') and self._current_conn:
            try:
                self._current_conn.commit()
                self._current_conn.close()
                self._current_conn = None
            except Exception as e:
                logger.error(f"Error committing transaction: {e}")
                if self._current_conn:
                    try:
                        self._current_conn.close()
                    except:
                        pass
                    self._current_conn = None
                raise
    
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
            
            cursor.execute('''
                INSERT INTO students 
                (user_id, registration_number, name, email, mobile_number, institute, 
                 department, roll_number, photo_path, created_by, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (user_id, registration_number, name, email, mobile, institute,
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
            cursor.execute('SELECT * FROM students WHERE user_id = %s', (user_id,))
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, row))
            return None
        finally:
            conn.close()

    def get_student_by_email(self, email: str) -> Optional[Dict]:
        """Get student by email"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('SELECT * FROM students WHERE email = %s', (email,))
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, row))
            return None
        finally:
            conn.close()
    
    def get_all_students(self, status: str = None) -> List[Dict]:
        """Get all students, optionally filtered by status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if status:
                cursor.execute('SELECT * FROM students WHERE status = %s ORDER BY created_at DESC', (status,))
            else:
                cursor.execute('SELECT * FROM students ORDER BY created_at DESC')
            
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            conn.close()
    
    def log_admin_action(self, admin_ip: str, action: str, details: str = ''):
        """Log admin action"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO admin_logs (admin_ip, action, details)
                VALUES (%s, %s, %s)
            ''', (admin_ip, action, details))
            conn.commit()
        except Exception as e:
            logger.error(f"Error logging admin action: {e}")
        finally:
            conn.close()

    # ==================== TRACK MANAGEMENT METHODS ====================

    def create_track(self, track_id: str, title: str, track_type: str = None,
                    description: str = '', created_by: str = 'admin', metadata: str = '') -> Dict[str, Any]:
        """Create a new track"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            now = datetime.now().isoformat()
            cursor.execute('''
                INSERT INTO tracks (id, title, type, description, created_by, created_at, updated_at, metadata)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ''', (track_id, title, track_type, description, created_by, now, now, metadata))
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
            cursor.execute('SELECT * FROM tracks WHERE id = %s', (track_id,))
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, row))
            return None
        finally:
            conn.close()

    def get_all_tracks(self, status: str = None) -> List[Dict]:
        """Get all tracks, optionally filtered by status"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            if status:
                cursor.execute('SELECT * FROM tracks WHERE status = %s ORDER BY created_at DESC', (status,))
            else:
                cursor.execute('SELECT * FROM tracks ORDER BY created_at DESC')

            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            conn.close()

    def update_track(self, track_id: str, **kwargs) -> Dict[str, Any]:
        """Update track fields"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            allowed_fields = ['title', 'type', 'description', 'status', 'total_questions', 'total_sections']
            updates = {k: v for k, v in kwargs.items() if k in allowed_fields}

            if not updates:
                return {'success': False, 'error': 'No valid fields to update'}

            updates['updated_at'] = datetime.now().isoformat()
            set_clause = ', '.join([f"{k} = %s" for k in updates.keys()])
            values = list(updates.values()) + [track_id]

            cursor.execute(f'UPDATE tracks SET {set_clause} WHERE id = %s', values)
            conn.commit()
            return {'success': True, 'track_id': track_id}
        except Exception as e:
            logger.error(f"Error updating track: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()

    def delete_track(self, track_id: str) -> Dict[str, Any]:
        """Delete track and all related sections and questions"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('DELETE FROM questions WHERE track_id = %s', (track_id,))
            cursor.execute('DELETE FROM sections WHERE track_id = %s', (track_id,))
            cursor.execute('DELETE FROM tracks WHERE id = %s', (track_id,))
            conn.commit()
            return {'success': True}
        except Exception as e:
            logger.error(f"Error deleting track: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            conn.close()

