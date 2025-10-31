"""
Database Initialization Script
Creates all necessary tables for the IELTS Platform
"""

import logging
from sqlalchemy import create_engine, text
import sys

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

def init_database():
    """Initialize database with required tables"""
    # Use SQLite in local mode
    engine = create_engine("sqlite:///local.db")
    
    try:
        with engine.connect() as conn:
            # Create students table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS students (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    mobile_number TEXT,
                    institute TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            # Create exams table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS exams (
                    exam_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    exam_type TEXT NOT NULL,
                    duration INTEGER NOT NULL,
                    total_marks INTEGER NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            # Create exam_results table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS exam_results (
                    result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    exam_id INTEGER REFERENCES exams(exam_id),
                    student_id INTEGER REFERENCES students(user_id),
                    marks_obtained REAL,
                    completion_time INTEGER,
                    submitted_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(exam_id, student_id)
                )
            """))
            
            # Create questions table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS questions (
                    question_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    exam_id INTEGER REFERENCES exams(exam_id),
                    question_text TEXT NOT NULL,
                    question_type TEXT NOT NULL,
                    marks INTEGER NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            # Create answers table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS answers (
                    answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_id INTEGER REFERENCES questions(question_id),
                    student_id INTEGER REFERENCES students(user_id),
                    answer_text TEXT,
                    marks_obtained REAL,
                    submitted_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """))

            # Create tracks table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS tracks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    type TEXT NOT NULL,
                    description TEXT,
                    total_questions INTEGER DEFAULT 0,
                    total_sections INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'draft',
                    created_by TEXT,
                    created_at TEXT,
                    updated_at TEXT,
                    metadata TEXT,
                    audio_file_path TEXT
                )
            """))

            # Create sections table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS sections (
                    id TEXT PRIMARY KEY,
                    track_id TEXT NOT NULL,
                    section_number INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    question_count INTEGER DEFAULT 0,
                    duration_minutes INTEGER DEFAULT 0,
                    created_at TEXT,
                    updated_at TEXT,
                    FOREIGN KEY(track_id) REFERENCES tracks(id) ON DELETE CASCADE
                )
            """))
            
            conn.commit()
            logger.info("✓ All tables created successfully")
            return True
            
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return False

if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)