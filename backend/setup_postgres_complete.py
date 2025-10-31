#!/usr/bin/env python3
"""
Complete PostgreSQL Setup for IELTS Platform
Handles: User creation, Database creation, Schema creation, Data migration
"""

import os
import sys
import sqlite3
import subprocess
import json
from pathlib import Path

# PostgreSQL Configuration
POSTGRES_BIN = r"C:\Users\Aminul\Downloads\postgresql-18.0-2-windows-x64-binaries\pgsql\bin"
POSTGRES_HOST = 'localhost'
POSTGRES_PORT = 5432
POSTGRES_SUPERUSER = 'postgres'
POSTGRES_SUPERUSER_PASSWORD = 'postgres'

IELTS_USER = 'ielts_user'
IELTS_PASSWORD = 'ielts_password_123'
IELTS_DB = 'ielts_db'

SQLITE_DB = 'backend/data/ielts.db'

def print_step(step_num, message):
    print(f"\n{'='*70}")
    print(f"STEP {step_num}: {message}")
    print(f"{'='*70}")

def print_success(message):
    print(f"✅ {message}")

def print_error(message):
    print(f"❌ {message}")

def print_info(message):
    print(f"ℹ️  {message}")

def run_psql_command(sql_command, user=POSTGRES_SUPERUSER, password=POSTGRES_SUPERUSER_PASSWORD, db='postgres'):
    """Run a psql command"""
    try:
        psql_exe = os.path.join(POSTGRES_BIN, 'psql.exe')
        
        # Create command
        cmd = [
            psql_exe,
            '-h', POSTGRES_HOST,
            '-p', str(POSTGRES_PORT),
            '-U', user,
            '-d', db,
            '-c', sql_command
        ]
        
        # Set password environment variable
        env = os.environ.copy()
        env['PGPASSWORD'] = password
        
        # Run command
        result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=30)
        
        if result.returncode != 0:
            print_error(f"Command failed: {result.stderr}")
            return False, result.stderr
        
        return True, result.stdout
    except Exception as e:
        print_error(f"Error running psql command: {e}")
        return False, str(e)

def step1_create_user_and_database():
    """Step 1: Create IELTS user and database"""
    print_step(1, "Creating IELTS User and Database")
    
    # Create user
    print_info("Creating user...")
    sql = f"CREATE USER {IELTS_USER} WITH PASSWORD '{IELTS_PASSWORD}';"
    success, output = run_psql_command(sql)
    
    if not success:
        if 'already exists' in output:
            print_success(f"User '{IELTS_USER}' already exists")
        else:
            print_error(f"Failed to create user: {output}")
            return False
    else:
        print_success(f"Created user '{IELTS_USER}'")
    
    # Grant privileges
    print_info("Granting privileges...")
    sql = f"ALTER USER {IELTS_USER} CREATEDB;"
    success, output = run_psql_command(sql)
    if success:
        print_success("Granted CREATEDB privilege")
    
    # Create database
    print_info("Creating database...")
    sql = f"CREATE DATABASE {IELTS_DB} OWNER {IELTS_USER};"
    success, output = run_psql_command(sql)
    
    if not success:
        if 'already exists' in output:
            print_success(f"Database '{IELTS_DB}' already exists")
        else:
            print_error(f"Failed to create database: {output}")
            return False
    else:
        print_success(f"Created database '{IELTS_DB}'")
    
    # Grant privileges on database
    print_info("Granting database privileges...")
    sql = f"GRANT ALL PRIVILEGES ON DATABASE {IELTS_DB} TO {IELTS_USER};"
    success, output = run_psql_command(sql)
    if success:
        print_success("Granted database privileges")
    
    return True

def step2_create_schema():
    """Step 2: Create database schema from SQLite"""
    print_step(2, "Creating Database Schema")
    
    if not os.path.exists(SQLITE_DB):
        print_error(f"SQLite database not found: {SQLITE_DB}")
        return False
    
    print_info(f"Reading schema from: {SQLITE_DB}")
    
    try:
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
                
                # Create table in PostgreSQL
                success, output = run_psql_command(pg_sql, user=IELTS_USER, password=IELTS_PASSWORD, db=IELTS_DB)
                
                table_name = extract_table_name(table_sql[0])
                if success or 'already exists' in output:
                    print_success(f"Created table: {table_name}")
                else:
                    print_error(f"Failed to create table {table_name}: {output}")
        
        sqlite_cursor.close()
        sqlite_conn.close()
        return True
        
    except Exception as e:
        print_error(f"Error creating schema: {e}")
        return False

def step3_migrate_data():
    """Step 3: Migrate data from SQLite to PostgreSQL"""
    print_step(3, "Migrating Data from SQLite to PostgreSQL")
    
    try:
        import psycopg2
        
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
        return False

def step4_verify_migration():
    """Step 4: Verify data migration"""
    print_step(4, "Verifying Data Migration")
    
    try:
        import psycopg2
        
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

def convert_sqlite_to_postgres(sql_statement):
    """Convert SQLite SQL to PostgreSQL SQL"""
    sql_statement = sql_statement.replace('AUTOINCREMENT', '')
    sql_statement = sql_statement.replace('INTEGER PRIMARY KEY', 'SERIAL PRIMARY KEY')
    sql_statement = sql_statement.replace('PRAGMA', '--PRAGMA')
    return sql_statement

def extract_table_name(sql_statement):
    """Extract table name from CREATE TABLE statement"""
    parts = sql_statement.split()
    for i, part in enumerate(parts):
        if part.upper() == 'TABLE':
            return parts[i + 1].strip('`"[]')
    return 'unknown'

def main():
    """Main setup function"""
    print("\n" + "="*70)
    print("IELTS PLATFORM - PostgreSQL Setup & Migration")
    print("="*70)
    
    # Step 1: Create user and database
    if not step1_create_user_and_database():
        print_error("Failed to create user and database")
        return False
    
    # Step 2: Create schema
    if not step2_create_schema():
        print_error("Failed to create schema")
        return False
    
    # Step 3: Migrate data
    if not step3_migrate_data():
        print_error("Failed to migrate data")
        return False
    
    # Step 4: Verify migration
    if not step4_verify_migration():
        print_error("Data verification failed!")
        return False
    
    print("\n" + "="*70)
    print("✅ PostgreSQL Setup & Migration Complete!")
    print("="*70)
    print(f"\nConnection Details:")
    print(f"  Host: {POSTGRES_HOST}")
    print(f"  Port: {POSTGRES_PORT}")
    print(f"  User: {IELTS_USER}")
    print(f"  Password: {IELTS_PASSWORD}")
    print(f"  Database: {IELTS_DB}")
    print(f"\nConnection String:")
    print(f"  postgresql://{IELTS_USER}:{IELTS_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{IELTS_DB}")
    print("\n")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

