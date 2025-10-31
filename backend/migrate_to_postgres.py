"""
Data migration script to transfer data from SQLite to PostgreSQL
"""

import os
import sys
import sqlite3
import psycopg2
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseMigration:
    def __init__(self, sqlite_path: str, pg_config: Dict[str, str]):
        self.sqlite_path = sqlite_path
        self.pg_config = pg_config
        self.backup_path = None
        
    def create_backup(self) -> str:
        """Create a backup of the SQLite database"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{self.sqlite_path}_backup_{timestamp}"
        
        try:
            import shutil
            shutil.copy2(self.sqlite_path, backup_path)
            self.backup_path = backup_path
            logger.info(f"Created backup at: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            raise
    
    def get_sqlite_connection(self) -> sqlite3.Connection:
        """Get SQLite database connection"""
        try:
            return sqlite3.connect(self.sqlite_path)
        except Exception as e:
            logger.error(f"SQLite connection failed: {e}")
            raise
    
    def get_pg_connection(self) -> psycopg2.extensions.connection:
        """Get PostgreSQL database connection"""
        try:
            return psycopg2.connect(**self.pg_config)
        except Exception as e:
            logger.error(f"PostgreSQL connection failed: {e}")
            raise
    
    def get_table_names(self, sqlite_conn: sqlite3.Connection) -> List[str]:
        """Get list of all tables in SQLite database"""
        cursor = sqlite_conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return [row[0] for row in cursor.fetchall()]
    
    def get_table_data(self, sqlite_conn: sqlite3.Connection, table: str) -> Tuple[List[str], List[tuple]]:
        """Get column names and data from a SQLite table"""
        cursor = sqlite_conn.cursor()
        
        # Get column names
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [row[1] for row in cursor.fetchall()]
        
        # Get data
        cursor.execute(f"SELECT * FROM {table}")
        data = cursor.fetchall()
        
        return columns, data
    
    def insert_data(self, pg_conn: psycopg2.extensions.connection, table: str, 
                   columns: List[str], data: List[tuple]) -> int:
        """Insert data into PostgreSQL table"""
        cursor = pg_conn.cursor()
        
        if not data:
            return 0
        
        # Create parameterized query
        placeholders = ','.join(['%s' for _ in range(len(columns))])
        column_names = ','.join(columns)
        query = f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})"
        
        try:
            cursor.executemany(query, data)
            pg_conn.commit()
            return len(data)
        except Exception as e:
            pg_conn.rollback()
            logger.error(f"Insert into {table} failed: {e}")
            raise
    
    def validate_migration(self, sqlite_conn: sqlite3.Connection, 
                         pg_conn: psycopg2.extensions.connection, table: str) -> bool:
        """Validate data migration for a table"""
        sqlite_cursor = sqlite_conn.cursor()
        pg_cursor = pg_conn.cursor()
        
        # Compare row counts
        sqlite_cursor.execute(f"SELECT COUNT(*) FROM {table}")
        sqlite_count = sqlite_cursor.fetchone()[0]
        
        pg_cursor.execute(f"SELECT COUNT(*) FROM {table}")
        pg_count = pg_cursor.fetchone()[0]
        
        if sqlite_count != pg_count:
            logger.error(f"Row count mismatch in {table}: SQLite={sqlite_count}, PostgreSQL={pg_count}")
            return False
        
        return True
    
    def migrate(self) -> bool:
        """Perform the complete migration"""
        logger.info("Starting migration process...")
        
        # Create backup first
        self.create_backup()
        
        try:
            sqlite_conn = self.get_sqlite_connection()
            pg_conn = self.get_pg_connection()
            
            # Get all tables
            tables = self.get_table_names(sqlite_conn)
            logger.info(f"Found {len(tables)} tables to migrate")
            
            # Migrate each table
            for table in tables:
                logger.info(f"Migrating table: {table}")
                
                # Get data from SQLite
                columns, data = self.get_table_data(sqlite_conn, table)
                
                # Insert into PostgreSQL
                rows_inserted = self.insert_data(pg_conn, table, columns, data)
                logger.info(f"Inserted {rows_inserted} rows into {table}")
                
                # Validate migration
                if not self.validate_migration(sqlite_conn, pg_conn, table):
                    raise Exception(f"Validation failed for table: {table}")
                
                logger.info(f"Successfully migrated and validated table: {table}")
            
            logger.info("Migration completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Migration failed: {e}")
            self.rollback()
            return False
            
        finally:
            sqlite_conn.close()
            pg_conn.close()
    
    def rollback(self):
        """Rollback the migration by restoring the backup"""
        if self.backup_path and os.path.exists(self.backup_path):
            try:
                import shutil
                shutil.copy2(self.backup_path, self.sqlite_path)
                logger.info("Rollback completed - restored from backup")
            except Exception as e:
                logger.error(f"Rollback failed: {e}")
                raise

def main():
    # Configuration
    sqlite_path = "backend/data/ielts.db"
    pg_config = {
        "host": "localhost",
        "port": "5432",
        "database": "ielts_db",
        "user": "ielts_user",
        "password": "ielts_password_123"
    }
    
    # Create migration instance
    migration = DatabaseMigration(sqlite_path, pg_config)
    
    # Run migration
    success = migration.migrate()
    
    if success:
        print("Migration completed successfully!")
        sys.exit(0)
    else:
        print("Migration failed - check logs for details")
        sys.exit(1)

if __name__ == "__main__":
    main()