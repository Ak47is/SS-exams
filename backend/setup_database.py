#!/usr/bin/env python3
"""
PostgreSQL Setup Script for IELTS Platform
This script:
1. Creates PostgreSQL user and database
2. Creates schema
3. Migrates data from SQLite
4. Verifies integrity
"""

import os
import sys
import sqlite3
import psycopg2
from psycopg2 import sql
import json
from pathlib import Path

# Configuration
POSTGRES_HOST = 'localhost'
POSTGRES_PORT = 5432
POSTGRES_USER = 'postgres'
POSTGRES_PASSWORD = 'postgres'  # Default PostgreSQL password
POSTGRES_DB = 'postgres'

IELTS_USER = 'ielts_user'
IELTS_PASSWORD = 'ielts_password_123'
IELTS_DB = 'ielts_db'

SQLITE_DB = os.path.join(os.path.dirname(__file__), 'data', 'ielts.db')

def print_step(step_num, message):
    """Print a step message"""
    print(f"\n{'='*60}")
    print(f"STEP {step_num}: {message}")
    print(f"{'='*60}")

def print_success(message):
    """Print success message"""
    print(f"✅ {message}")

def print_error(message):
    """Print error message"""
    print(f"❌ {message}")

def connect_postgres(user=POSTGRES_USER, password=POSTGRES_PASSWORD, db=POSTGRES_DB):
    """Connect to PostgreSQL"""
    try:
        conn = psycopg2.connect(
            host=POSTGRES_HOST,
            port=POSTGRES_PORT,
            user=user,
            password=password,
            database=db
        )
        return conn
    except Exception as e:
        print_error(f"Failed to connect to PostgreSQL: {e}")
        return None

def create_ielts_user():
    """Create IELTS user and database"""
    print_step(1, "Creating IELTS User and Database")
    
    conn = connect_postgres()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute("SELECT 1 FROM pg_user WHERE usename = %s", (IELTS_USER,))
        if cursor.fetchone():
            print_success(f"User '{IELTS_USER}' already exists")
        else:
            cursor.execute(
                sql.SQL("CREATE USER {} WITH PASSWORD %s").format(
                    sql.Identifier(IELTS_USER)
                ),
                (IELTS_PASSWORD,)
            )
            print_success(f"Created user '{IELTS_USER}'")
        
        # Grant privileges
        cursor.execute(
            sql.SQL("ALTER USER {} CREATEDB").format(sql.Identifier(IELTS_USER))
        )
        print_success(f"Granted CREATEDB privilege to '{IELTS_USER}'")
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (IELTS_DB,))
        if cursor.fetchone():
            print_success(f"Database '{IELTS_DB}' already exists")
        else:
            cursor.execute(
                sql.SQL("CREATE DATABASE {} OWNER {}").format(
                    sql.Identifier(IELTS_DB),
                    sql.Identifier(IELTS_USER)
                )
            )
            print_success(f"Created database '{IELTS_DB}'")
        
        # Grant privileges on database
        cursor.execute(
            sql.SQL("GRANT ALL PRIVILEGES ON DATABASE {} TO {}").format(
                sql.Identifier(IELTS_DB),
                sql.Identifier(IELTS_USER)
            )
        )
        print_success(f"Granted privileges on database '{IELTS_DB}'")
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print_error(f"Error creating user/database: {e}")
        conn.rollback()
        conn.close()
        return False

def create_schema():
    """Create database schema"""
    print_step(2, "Creating Database Schema")
    
    conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        user=IELTS_USER,
        password=IELTS_PASSWORD,
        database=IELTS_DB
    )
    
    try:
        cursor = conn.cursor()
        
        # Read schema from SQLite database
        sqlite_conn = sqlite3.connect(SQLITE_DB)
        sqlite_cursor = sqlite_conn.cursor()
        
        # Get all table creation statements
        sqlite_cursor.execute("""
            SELECT sql FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        
        tables = sqlite_cursor.fetchall()
        print_success(f"Found {len(tables)} tables in SQLite")
        
        for table_sql in tables:
            if table_sql[0]:
                # Convert SQLite syntax to PostgreSQL
                pg_sql = convert_sqlite_to_postgres(table_sql[0])
                try:
                    cursor.execute(pg_sql)
                    table_name = extract_table_name(table_sql[0])
                    print_success(f"Created table: {table_name}")
                except Exception as e:
                    print(f"⚠️  Table may already exist: {e}")
        
        conn.commit()
        cursor.close()
        sqlite_cursor.close()
        sqlite_conn.close()
        conn.close()
        return True
        
    except Exception as e:
        print_error(f"Error creating schema: {e}")
        conn.rollback()
        conn.close()
        return False

def convert_sqlite_to_postgres(sql_statement):
    """Convert SQLite SQL to PostgreSQL SQL"""
    # Replace AUTOINCREMENT with SERIAL
    sql_statement = sql_statement.replace('AUTOINCREMENT', '')
    sql_statement = sql_statement.replace('INTEGER PRIMARY KEY', 'SERIAL PRIMARY KEY')
    
    # Replace PRAGMA statements
    sql_statement = sql_statement.replace('PRAGMA', '--PRAGMA')
    
    return sql_statement

def extract_table_name(sql_statement):
    """Extract table name from CREATE TABLE statement"""
    parts = sql_statement.split()
    for i, part in enumerate(parts):
        if part.upper() == 'TABLE':
            return parts[i + 1].strip('`"[]')
    return 'unknown'

def migrate_data():
    """Migrate data from SQLite to PostgreSQL"""
    print_step(3, "Migrating Data from SQLite to PostgreSQL")
    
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
    
    try:
        # Get all tables
        sqlite_cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        
        tables = [row[0] for row in sqlite_cursor.fetchall()]
        
        for table_name in tables:
            # Get data from SQLite
            sqlite_cursor.execute(f"SELECT * FROM {table_name}")
            rows = sqlite_cursor.fetchall()
            
            if rows:
                # Get column names
                columns = [description[0] for description in sqlite_cursor.description]
                
                # Insert into PostgreSQL
                for row in rows:
                    placeholders = ', '.join(['%s'] * len(columns))
                    insert_sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
                    
                    try:
                        pg_cursor.execute(insert_sql, tuple(row))
                    except Exception as e:
                        print(f"⚠️  Error inserting row in {table_name}: {e}")
                
                pg_conn.commit()
                print_success(f"Migrated {len(rows)} rows from {table_name}")
            else:
                print_success(f"Table {table_name} is empty (0 rows)")
        
        pg_cursor.close()
        pg_conn.close()
        sqlite_cursor.close()
        sqlite_conn.close()
        return True
        
    except Exception as e:
        print_error(f"Error migrating data: {e}")
        pg_conn.rollback()
        pg_conn.close()
        sqlite_cursor.close()
        sqlite_conn.close()
        return False

def verify_migration():
    """Verify data migration"""
    print_step(4, "Verifying Data Migration")
    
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
    
    try:
        # Get all tables
        sqlite_cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        
        tables = [row[0] for row in sqlite_cursor.fetchall()]
        all_match = True
        
        for table_name in tables:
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
        
        pg_cursor.close()
        pg_conn.close()
        sqlite_cursor.close()
        sqlite_conn.close()
        
        return all_match
        
    except Exception as e:
        print_error(f"Error verifying migration: {e}")
        return False

def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("IELTS PLATFORM - PostgreSQL Setup")
    print("="*60)
    
    # Check if SQLite database exists
    if not os.path.exists(SQLITE_DB):
        print_error(f"SQLite database not found: {SQLITE_DB}")
        return False
    
    print_success(f"Found SQLite database: {SQLITE_DB}")
    
    # Step 1: Create user and database
    if not create_ielts_user():
        return False
    
    # Step 2: Create schema
    if not create_schema():
        return False
    
    # Step 3: Migrate data
    if not migrate_data():
        return False
    
    # Step 4: Verify migration
    if not verify_migration():
        print_error("Data verification failed!")
        return False
    
    print("\n" + "="*60)
    print("✅ PostgreSQL Setup Complete!")
    print("="*60)
    print(f"\nConnection String:")
    print(f"postgresql://{IELTS_USER}:{IELTS_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{IELTS_DB}")
    print("\n")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

