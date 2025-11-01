#!/usr/bin/env python3
"""
Create PostgreSQL schema for IELTS Platform
Converts SQLite schema to PostgreSQL compatible format
"""

import os
import sys
import sqlite3
import psycopg2
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# PostgreSQL Configuration
POSTGRES_CONFIG = {
    'host': 'localhost',
    'port': '5432',
    'user': 'ielts_user',
    'password': 'ielts_password_123',
    'database': 'ielts_db'
}

# SQLite Database Path
SQLITE_DB_PATH = '/app/backend/app.db'

def convert_sqlite_to_postgres_sql(sqlite_sql):
    """Convert SQLite CREATE TABLE statement to PostgreSQL"""
    
    # Basic conversions
    sql = sqlite_sql.replace('AUTOINCREMENT', '')
    sql = sql.replace('INTEGER PRIMARY KEY', 'SERIAL PRIMARY KEY')
    sql = sql.replace('PRAGMA', '--PRAGMA')
    
    # Replace SQLite types with PostgreSQL equivalents
    type_mappings = {
        'TEXT': 'TEXT',
        'INTEGER': 'INTEGER',
        'REAL': 'REAL',
        'BLOB': 'BYTEA',
        'VARCHAR(50)': 'VARCHAR(50)',
        'VARCHAR(255)': 'VARCHAR(255)',
        'VARCHAR(500)': 'VARCHAR(500)',
        'TIMESTAMP': 'TIMESTAMP',
        'BOOLEAN': 'BOOLEAN'
    }
    
    return sql

def get_sqlite_schema():
    """Get schema from SQLite database"""
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        # Get all table creation statements
        cursor.execute("""
            SELECT sql FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%' AND sql IS NOT NULL
            ORDER BY name
        """)
        
        tables = cursor.fetchall()
        conn.close()
        
        logger.info(f"Found {len(tables)} tables in SQLite database")
        return [table[0] for table in tables]
    
    except Exception as e:
        logger.error(f"Error reading SQLite schema: {e}")
        return []

def create_postgres_schema(table_sqls):
    """Create PostgreSQL schema from SQLite table definitions"""
    try:
        conn = psycopg2.connect(**POSTGRES_CONFIG)
        cursor = conn.cursor()
        
        for sql in table_sqls:
            if sql:
                # Convert to PostgreSQL syntax
                pg_sql = convert_sqlite_to_postgres_sql(sql)
                
                try:
                    cursor.execute(pg_sql)
                    table_name = extract_table_name(sql)
                    logger.info(f"✓ Created table: {table_name}")
                except psycopg2.Error as e:
                    if 'already exists' in str(e):
                        table_name = extract_table_name(sql)
                        logger.info(f"✓ Table already exists: {table_name}")
                    else:
                        logger.error(f"Error creating table: {e}")
                        logger.error(f"SQL: {pg_sql}")
        
        conn.commit()
        conn.close()
        logger.info("Schema creation completed")
        return True
        
    except Exception as e:
        logger.error(f"Error creating PostgreSQL schema: {e}")
        return False

def extract_table_name(sql):
    """Extract table name from CREATE TABLE statement"""
    try:
        parts = sql.split()
        for i, part in enumerate(parts):
            if part.upper() == 'TABLE':
                return parts[i + 1].strip('`"[]();')
        return 'unknown'
    except:
        return 'unknown'

def create_basic_schema():
    """Create basic PostgreSQL schema if SQLite doesn't exist"""
    basic_schema = """
    -- Roles table
    CREATE TABLE IF NOT EXISTS roles (
        id SERIAL PRIMARY KEY,
        role_name VARCHAR(50) UNIQUE NOT NULL,
        description TEXT,
        permissions TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Students table
    CREATE TABLE IF NOT EXISTS students (
        id SERIAL PRIMARY KEY,
        user_id VARCHAR(50) UNIQUE NOT NULL,
        registration_number VARCHAR(50) UNIQUE NOT NULL,
        name VARCHAR(255) NOT NULL,
        email VARCHAR(255),
        mobile_number VARCHAR(20),
        institute VARCHAR(255),
        department VARCHAR(255),
        roll_number VARCHAR(50),
        photo_path VARCHAR(500),
        role VARCHAR(50) DEFAULT 'student',
        status VARCHAR(20) DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        created_by VARCHAR(255),
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP
    );

    -- Teachers table
    CREATE TABLE IF NOT EXISTS teachers (
        id SERIAL PRIMARY KEY,
        teacher_id VARCHAR(50) UNIQUE NOT NULL,
        full_name VARCHAR(255) NOT NULL,
        email VARCHAR(255) UNIQUE NOT NULL,
        phone_number VARCHAR(20),
        subject VARCHAR(255),
        photo_path VARCHAR(500),
        bio TEXT,
        password_hash VARCHAR(500) NOT NULL,
        role VARCHAR(50) DEFAULT 'teacher',
        status VARCHAR(20) DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        created_by VARCHAR(255),
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP
    );

    -- Tracks table (exams)
    CREATE TABLE IF NOT EXISTS tracks (
        id VARCHAR(50) PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        type VARCHAR(50),
        description TEXT,
        total_questions INTEGER DEFAULT 0,
        total_sections INTEGER DEFAULT 0,
        status VARCHAR(20) DEFAULT 'draft',
        created_by VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        metadata TEXT,
        audio_file_path TEXT,
        published BOOLEAN DEFAULT FALSE
    );

    -- Sections table
    CREATE TABLE IF NOT EXISTS sections (
        id VARCHAR(50) PRIMARY KEY,
        track_id VARCHAR(50) NOT NULL,
        section_number INTEGER,
        title VARCHAR(255),
        description TEXT,
        question_count INTEGER DEFAULT 0,
        duration_minutes INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (track_id) REFERENCES tracks(id)
    );

    -- Questions table
    CREATE TABLE IF NOT EXISTS questions (
        id VARCHAR(50) PRIMARY KEY,
        section_id VARCHAR(50) NOT NULL,
        track_id VARCHAR(50) NOT NULL,
        question_number INTEGER,
        type VARCHAR(50),
        payload TEXT,
        passage TEXT,
        marks INTEGER DEFAULT 1,
        difficulty VARCHAR(20),
        metadata TEXT,
        image_url VARCHAR(500),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (section_id) REFERENCES sections(id),
        FOREIGN KEY (track_id) REFERENCES tracks(id)
    );

    -- Submissions table
    CREATE TABLE IF NOT EXISTS submissions (
        id VARCHAR(50) PRIMARY KEY,
        track_id VARCHAR(50) NOT NULL,
        student_id VARCHAR(50) NOT NULL,
        status VARCHAR(20) DEFAULT 'in_progress',
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        time_spent_seconds INTEGER DEFAULT 0,
        total_questions INTEGER DEFAULT 0,
        total_marks INTEGER DEFAULT 0,
        obtained_marks INTEGER DEFAULT 0,
        percentage REAL DEFAULT 0.0,
        metadata TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (track_id) REFERENCES tracks(id)
    );

    -- Submission answers table
    CREATE TABLE IF NOT EXISTS submission_answers (
        id VARCHAR(50) PRIMARY KEY,
        submission_id VARCHAR(50) NOT NULL,
        question_id VARCHAR(50) NOT NULL,
        question_number INTEGER,
        question_type VARCHAR(50),
        student_answer TEXT,
        correct_answer TEXT,
        is_correct BOOLEAN DEFAULT FALSE,
        marks_obtained INTEGER DEFAULT 0,
        marks_total INTEGER DEFAULT 1,
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (submission_id) REFERENCES submissions(id),
        FOREIGN KEY (question_id) REFERENCES questions(id)
    );

    -- Session tables
    CREATE TABLE IF NOT EXISTS student_sessions (
        id SERIAL PRIMARY KEY,
        user_id VARCHAR(50) NOT NULL,
        session_token VARCHAR(500) UNIQUE NOT NULL,
        login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        expires_at TIMESTAMP,
        ip_address VARCHAR(50),
        device_info VARCHAR(500)
    );

    CREATE TABLE IF NOT EXISTS teacher_sessions (
        id SERIAL PRIMARY KEY,
        teacher_id VARCHAR(50) NOT NULL,
        session_token VARCHAR(500) UNIQUE NOT NULL,
        login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        expires_at TIMESTAMP,
        ip_address VARCHAR(50),
        device_info VARCHAR(500)
    );

    -- Admin tables
    CREATE TABLE IF NOT EXISTS admin_logs (
        id SERIAL PRIMARY KEY,
        user_id VARCHAR(50),
        user_role VARCHAR(50),
        action VARCHAR(100),
        resource_type VARCHAR(50),
        resource_id VARCHAR(50),
        details TEXT,
        ip_address VARCHAR(50),
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS admin_settings (
        id SERIAL PRIMARY KEY,
        setting_key VARCHAR(100) UNIQUE NOT NULL,
        setting_value TEXT,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    try:
        conn = psycopg2.connect(**POSTGRES_CONFIG)
        cursor = conn.cursor()
        
        # Execute schema creation
        cursor.execute(basic_schema)
        conn.commit()
        conn.close()
        
        logger.info("✓ Basic PostgreSQL schema created successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error creating basic schema: {e}")
        return False

def main():
    """Main function"""
    logger.info("Starting PostgreSQL schema creation...")
    
    # Check if SQLite database exists
    if os.path.exists(SQLITE_DB_PATH):
        logger.info(f"Found SQLite database at: {SQLITE_DB_PATH}")
        
        # Get SQLite schema
        table_sqls = get_sqlite_schema()
        
        if table_sqls:
            # Create PostgreSQL schema from SQLite
            success = create_postgres_schema(table_sqls)
        else:
            # Fallback to basic schema
            success = create_basic_schema()
    else:
        logger.info("SQLite database not found, creating basic schema")
        success = create_basic_schema()
    
    if success:
        logger.info("✓ PostgreSQL schema setup completed successfully!")
        return True
    else:
        logger.error("✗ PostgreSQL schema setup failed!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)