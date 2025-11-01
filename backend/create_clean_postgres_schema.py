#!/usr/bin/env python3
"""
Create PostgreSQL schema for IELTS Platform
Creates schema in correct order to avoid foreign key issues
"""

import psycopg2
import logging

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

def create_postgres_schema():
    """Create PostgreSQL schema in correct order"""
    
    schema_sql = [
        # Drop existing tables (in reverse dependency order)
        """DROP TABLE IF EXISTS submission_answers CASCADE;""",
        """DROP TABLE IF EXISTS submissions CASCADE;""",
        """DROP TABLE IF EXISTS questions CASCADE;""",
        """DROP TABLE IF EXISTS sections CASCADE;""",
        """DROP TABLE IF EXISTS tracks CASCADE;""",
        """DROP TABLE IF EXISTS student_sessions CASCADE;""",
        """DROP TABLE IF EXISTS teacher_sessions CASCADE;""",
        """DROP TABLE IF EXISTS teachers CASCADE;""",
        """DROP TABLE IF EXISTS students CASCADE;""",
        """DROP TABLE IF EXISTS roles CASCADE;""",
        """DROP TABLE IF EXISTS admin_logs CASCADE;""",
        """DROP TABLE IF EXISTS admin_settings CASCADE;""",
        
        # Create tables in dependency order
        """
        CREATE TABLE roles (
            id SERIAL PRIMARY KEY,
            role_name VARCHAR(50) UNIQUE NOT NULL,
            description TEXT,
            permissions TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,
        
        """
        CREATE TABLE students (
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
        """,
        
        """
        CREATE TABLE teachers (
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
        """,
        
        """
        CREATE TABLE tracks (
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
        """,
        
        """
        CREATE TABLE sections (
            id VARCHAR(50) PRIMARY KEY,
            track_id VARCHAR(50) NOT NULL,
            section_number INTEGER,
            title VARCHAR(255),
            description TEXT,
            question_count INTEGER DEFAULT 0,
            duration_minutes INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
        );
        """,
        
        """
        CREATE TABLE questions (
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
            FOREIGN KEY (section_id) REFERENCES sections(id) ON DELETE CASCADE,
            FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
        );
        """,
        
        """
        CREATE TABLE submissions (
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
            FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
        );
        """,
        
        """
        CREATE TABLE submission_answers (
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
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
            FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
        );
        """,
        
        """
        CREATE TABLE student_sessions (
            id SERIAL PRIMARY KEY,
            user_id VARCHAR(50) NOT NULL,
            session_token VARCHAR(500) UNIQUE NOT NULL,
            login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            ip_address VARCHAR(50),
            device_info VARCHAR(500)
        );
        """,
        
        """
        CREATE TABLE teacher_sessions (
            id SERIAL PRIMARY KEY,
            teacher_id VARCHAR(50) NOT NULL,
            session_token VARCHAR(500) UNIQUE NOT NULL,
            login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            ip_address VARCHAR(50),
            device_info VARCHAR(500)
        );
        """,
        
        """
        CREATE TABLE admin_logs (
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
        """,
        
        """
        CREATE TABLE admin_settings (
            id SERIAL PRIMARY KEY,
            setting_key VARCHAR(100) UNIQUE NOT NULL,
            setting_value TEXT,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,
        
        # Create indexes for better performance
        """CREATE INDEX IF NOT EXISTS idx_students_user_id ON students(user_id);""",
        """CREATE INDEX IF NOT EXISTS idx_students_email ON students(email);""",
        """CREATE INDEX IF NOT EXISTS idx_tracks_id ON tracks(id);""",
        """CREATE INDEX IF NOT EXISTS idx_sections_track_id ON sections(track_id);""",
        """CREATE INDEX IF NOT EXISTS idx_questions_section_id ON questions(section_id);""",
        """CREATE INDEX IF NOT EXISTS idx_questions_track_id ON questions(track_id);""",
        """CREATE INDEX IF NOT EXISTS idx_submissions_track_id ON submissions(track_id);""",
        """CREATE INDEX IF NOT EXISTS idx_submissions_student_id ON submissions(student_id);""",
        """CREATE INDEX IF NOT EXISTS idx_submission_answers_submission_id ON submission_answers(submission_id);""",
        """CREATE INDEX IF NOT EXISTS idx_submission_answers_question_id ON submission_answers(question_id);""",
        """CREATE INDEX IF NOT EXISTS idx_student_sessions_token ON student_sessions(session_token);""",
        """CREATE INDEX IF NOT EXISTS idx_teacher_sessions_token ON teacher_sessions(session_token);""",
        
        # Insert default roles
        """
        INSERT INTO roles (role_name, description, permissions) VALUES
        ('admin', 'Administrator with full system access', 
         '["create_questions","edit_questions","delete_questions","create_exams","edit_exams","delete_exams","grade_submissions","publish_results","manage_users","view_analytics"]'),
        ('teacher', 'Teacher can grade submissions and view analytics', 
         '["grade_submissions","publish_results","view_analytics","view_submissions"]'),
        ('student', 'Student can take exams and view results', 
         '["take_exams","view_results","view_submissions"]')
        ON CONFLICT (role_name) DO NOTHING;
        """,
        
        # Insert default admin settings
        """
        INSERT INTO admin_settings (setting_key, setting_value, description) VALUES
        ('admin_panel_locked', 'true', 'Lock admin panel to prevent unauthorized access'),
        ('admin_password', 'admin123', 'Default admin password (should be changed)'),
        ('require_admin_login', 'true', 'Require admin login to access admin panel')
        ON CONFLICT (setting_key) DO NOTHING;
        """
    ]
    
    try:
        conn = psycopg2.connect(**POSTGRES_CONFIG)
        cursor = conn.cursor()
        
        for i, sql in enumerate(schema_sql):
            try:
                cursor.execute(sql)
                logger.info(f"✓ Executed SQL statement {i+1}/{len(schema_sql)}")
            except Exception as e:
                logger.error(f"Error executing SQL {i+1}: {e}")
                logger.error(f"SQL: {sql[:100]}...")
        
        conn.commit()
        conn.close()
        
        logger.info("✓ PostgreSQL schema created successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Error creating PostgreSQL schema: {e}")
        return False

def main():
    """Main function"""
    logger.info("Creating clean PostgreSQL schema...")
    
    success = create_postgres_schema()
    
    if success:
        logger.info("✓ PostgreSQL schema setup completed successfully!")
        return True
    else:
        logger.error("✗ PostgreSQL schema setup failed!")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)