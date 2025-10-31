#!/usr/bin/env python3
"""
Fixed PostgreSQL Migration Script
Handles table dependencies and data type conversions
"""

import os
import sys
import sqlite3
import psycopg2
from psycopg2 import sql

# Configuration
POSTGRES_HOST = 'localhost'
POSTGRES_PORT = 5432
IELTS_USER = 'ielts_user'
IELTS_PASSWORD = 'ielts_password_123'
IELTS_DB = 'ielts_db'
SQLITE_DB = 'backend/data/ielts.db'

# Table creation order (respecting foreign keys)
TABLE_ORDER = [
    'roles',
    'permissions',
    'students',
    'teachers',
    'tracks',
    'sections',
    'questions',
    'passages',
    'mcq_questions',
    'text_input_questions',
    'true_false_questions',
    'matching_questions',
    'writing_questions',
    'map_questions',
    'student_sessions',
    'teacher_sessions',
    'submissions',
    'submission_answers',
    'student_credentials_history',
    'admin_logs',
]

def print_step(msg):
    print(f"\n{'='*70}\n{msg}\n{'='*70}")

def print_success(msg):
    print(f"✅ {msg}")

def print_error(msg):
    print(f"❌ {msg}")

def get_sqlite_schema():
    """Get all table schemas from SQLite"""
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    
    schemas = {}
    cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    
    for name, sql_text in cursor.fetchall():
        schemas[name] = sql_text
    
    conn.close()
    return schemas

def convert_sqlite_to_postgres(sql_text):
    """Convert SQLite SQL to PostgreSQL"""
    # Replace AUTOINCREMENT
    sql_text = sql_text.replace('AUTOINCREMENT', '')
    sql_text = sql_text.replace('INTEGER PRIMARY KEY', 'SERIAL PRIMARY KEY')
    
    # Fix boolean defaults (0/1 -> false/true)
    sql_text = sql_text.replace('DEFAULT 0', 'DEFAULT false')
    sql_text = sql_text.replace('DEFAULT 1', 'DEFAULT true')
    
    # Remove PRAGMA statements
    sql_text = sql_text.replace('PRAGMA', '--PRAGMA')
    
    return sql_text

def create_tables_in_postgres():
    """Create all tables in PostgreSQL"""
    print_step("STEP 1: Creating Tables in PostgreSQL")
    
    schemas = get_sqlite_schema()
    conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        user=IELTS_USER,
        password=IELTS_PASSWORD,
        database=IELTS_DB
    )
    cursor = conn.cursor()
    
    for table_name in TABLE_ORDER:
        if table_name not in schemas:
            print(f"⚠️  Table {table_name} not found in SQLite")
            continue
        
        sql_text = schemas[table_name]
        pg_sql = convert_sqlite_to_postgres(sql_text)
        
        try:
            cursor.execute(pg_sql)
            conn.commit()
            print_success(f"Created table: {table_name}")
        except Exception as e:
            if 'already exists' in str(e):
                print_success(f"Table {table_name} already exists")
            else:
                print_error(f"Error creating {table_name}: {e}")
                conn.rollback()
    
    cursor.close()
    conn.close()

def migrate_data():
    """Migrate data from SQLite to PostgreSQL"""
    print_step("STEP 2: Migrating Data")
    
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    
    pg_conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        user=IELTS_USER,
        password=IELTS_PASSWORD,
        database=IELTS_DB
    )
    pg_cursor = pg_conn.cursor()
    
    for table_name in TABLE_ORDER:
        try:
            # Get data from SQLite
            sqlite_cursor.execute(f"SELECT * FROM {table_name}")
            rows = sqlite_cursor.fetchall()
            
            if not rows:
                print_success(f"{table_name}: 0 rows (empty)")
                continue
            
            # Get column names
            columns = [description[0] for description in sqlite_cursor.description]
            
            # Insert into PostgreSQL
            inserted = 0
            for row in rows:
                placeholders = ', '.join(['%s'] * len(columns))
                insert_sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
                
                try:
                    pg_cursor.execute(insert_sql, tuple(row))
                    inserted += 1
                except Exception as e:
                    print(f"⚠️  Error in {table_name}: {e}")
            
            pg_conn.commit()
            print_success(f"{table_name}: {inserted} rows migrated")
            
        except Exception as e:
            print_error(f"Error migrating {table_name}: {e}")
            pg_conn.rollback()
    
    pg_cursor.close()
    pg_conn.close()
    sqlite_cursor.close()
    sqlite_conn.close()

def verify_migration():
    """Verify data migration"""
    print_step("STEP 3: Verifying Migration")
    
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sqlite_cursor = sqlite_conn.cursor()
    
    pg_conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        user=IELTS_USER,
        password=IELTS_PASSWORD,
        database=IELTS_DB
    )
    pg_cursor = pg_conn.cursor()
    
    all_match = True
    for table_name in TABLE_ORDER:
        try:
            # Count rows in SQLite
            sqlite_cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            sqlite_count = sqlite_cursor.fetchone()[0]
            
            # Count rows in PostgreSQL
            pg_cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            pg_count = pg_cursor.fetchone()[0]
            
            if sqlite_count == pg_count:
                print_success(f"{table_name}: {pg_count} rows ✓")
            else:
                print_error(f"{table_name}: SQLite={sqlite_count}, PostgreSQL={pg_count} ✗")
                all_match = False
        except Exception as e:
            print_error(f"Error verifying {table_name}: {e}")
            all_match = False
    
    pg_cursor.close()
    pg_conn.close()
    sqlite_cursor.close()
    sqlite_conn.close()
    
    return all_match

def main():
    print("\n" + "="*70)
    print("IELTS PLATFORM - PostgreSQL Migration (Fixed)")
    print("="*70)
    
    if not os.path.exists(SQLITE_DB):
        print_error(f"SQLite database not found: {SQLITE_DB}")
        return False
    
    print_success(f"Found SQLite database: {SQLITE_DB}")
    
    # Step 1: Create tables
    create_tables_in_postgres()
    
    # Step 2: Migrate data
    migrate_data()
    
    # Step 3: Verify
    if verify_migration():
        print("\n" + "="*70)
        print("✅ PostgreSQL Migration Complete!")
        print("="*70)
        print(f"\nConnection String:")
        print(f"postgresql://{IELTS_USER}:{IELTS_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{IELTS_DB}")
        print("\n")
        return True
    else:
        print_error("Migration verification failed!")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

