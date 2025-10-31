"""
Initialize PostgreSQL database schema
"""
import logging
import os
from sqlalchemy import text
from database_factory import db

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def init_database():
    """Create PostgreSQL tables if they don't exist"""
    try:
        # Get DATABASE_URL from environment
        database_url = os.getenv('DATABASE_URL')
        if not database_url:
            raise ValueError("DATABASE_URL environment variable not set")

        # Connect to PostgreSQL
        db.connect_postgresql(database_url)

        # Create tracks table
        db.execute('''
        CREATE TABLE IF NOT EXISTS tracks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            type TEXT NOT NULL,
            description TEXT,
            total_questions INTEGER DEFAULT 0,
            total_sections INTEGER DEFAULT 0,
            status TEXT DEFAULT 'draft',
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            metadata JSONB,
            audio_file_path TEXT
        )
        ''')

        # Create sections table
        db.execute('''
        CREATE TABLE IF NOT EXISTS sections (
            id TEXT PRIMARY KEY,
            track_id TEXT NOT NULL,
            section_number INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            question_count INTEGER DEFAULT 0,
            duration_minutes INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (track_id) REFERENCES tracks (id) ON DELETE CASCADE
        )
        ''')

        logger.info("Database initialized successfully")

    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise

if __name__ == '__main__':
    init_database()