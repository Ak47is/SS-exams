"""
Set up PostgreSQL environment for IELTS platform
Helps users configure database connection and create tables
"""
import os
import sys
import subprocess
import logging
from urllib.parse import urlparse
from database_factory import db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_postgresql_connection(database_url):
    """Test PostgreSQL connection with given URL"""
    try:
        db.connect_postgresql(database_url)
        return True
    except Exception as e:
        logger.error(f"Connection test failed: {e}")
        return False

def main():
    # Check for DATABASE_URL
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        logger.error("DATABASE_URL environment variable not set")
        logger.info("\nPlease set DATABASE_URL in PowerShell:")
        logger.info('$env:DATABASE_URL="postgresql://user:password@localhost:5432/dbname"')
        sys.exit(1)

    # Parse URL to get components
    try:
        url = urlparse(database_url)
        if url.scheme != 'postgresql':
            raise ValueError("URL must start with postgresql://")
    except Exception as e:
        logger.error(f"Invalid DATABASE_URL format: {e}")
        sys.exit(1)

    # Test database connection
    logger.info("Testing database connection...")
    if not test_postgresql_connection(database_url):
        logger.error("Could not connect to PostgreSQL database")
        sys.exit(1)

    logger.info("Database connection successful")

    # Initialize database schema
    logger.info("Creating database tables...")
    try:
        from backend.init_db import init_database
        init_database()
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create tables: {e}")
        sys.exit(1)

    logger.info("\n✅ PostgreSQL setup complete!")
    logger.info("\nTo start the server, run:")
    logger.info("uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 1")

if __name__ == '__main__':
    main()