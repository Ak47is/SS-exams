#!/usr/bin/env python3
"""
PostgreSQL Migration with Type Conversion
Handles SQLite to PostgreSQL type conversions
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

# Table order (respecting foreign keys)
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

# Boolean columns that need conversion
BOOLEAN_COLUMNS = {
    'tracks': ['published'],
    'submission_answers': ['is_correct'],
}

def print_step(msg):
    print(f"\n{'='*70}\n{msg}\n{'='*70}")

def print_success(msg):
    print(f"✅ {msg}")

def print_error(msg):
    print(f"❌ {msg}")

def create_schema():
    """Create schema from SQL file"""
    print_step("STEP 1: Creating PostgreSQL Schema")
    
    conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        user=IELTS_USER,
        password=IELTS_PASSWORD,
        database=IELTS_DB
    )
    cursor = conn.cursor()
    
    try:
        with open('backend/create_postgres_schema_actual.sql', 'r') as f:
            schema_sql = f.read()
        
        # Execute schema
        cursor.execute(schema_sql)
        conn.commit()
        print_success("Schema created successfully")
        
    except Exception as e:
        print_error(f"Error creating schema: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()
    
    return True

def disable_foreign_keys(cursor):
    """Disable foreign key constraints by dropping them"""
    try:
        # Drop foreign key constraints
        cursor.execute("ALTER TABLE sections DROP CONSTRAINT IF EXISTS sections_track_id_fkey;")
        cursor.execute("ALTER TABLE questions DROP CONSTRAINT IF EXISTS questions_section_id_fkey;")
        cursor.execute("ALTER TABLE questions DROP CONSTRAINT IF EXISTS questions_track_id_fkey;")
        cursor.execute("ALTER TABLE passages DROP CONSTRAINT IF EXISTS passages_section_id_fkey;")
        cursor.execute("ALTER TABLE passages DROP CONSTRAINT IF EXISTS passages_track_id_fkey;")
        cursor.execute("ALTER TABLE mcq_questions DROP CONSTRAINT IF EXISTS mcq_questions_question_id_fkey;")
        cursor.execute("ALTER TABLE text_input_questions DROP CONSTRAINT IF EXISTS text_input_questions_question_id_fkey;")
        cursor.execute("ALTER TABLE true_false_questions DROP CONSTRAINT IF EXISTS true_false_questions_question_id_fkey;")
        cursor.execute("ALTER TABLE matching_questions DROP CONSTRAINT IF EXISTS matching_questions_question_id_fkey;")
        cursor.execute("ALTER TABLE writing_questions DROP CONSTRAINT IF EXISTS writing_questions_question_id_fkey;")
        cursor.execute("ALTER TABLE map_questions DROP CONSTRAINT IF EXISTS map_questions_question_id_fkey;")
        cursor.execute("ALTER TABLE student_sessions DROP CONSTRAINT IF EXISTS student_sessions_user_id_fkey;")
        cursor.execute("ALTER TABLE teacher_sessions DROP CONSTRAINT IF EXISTS teacher_sessions_teacher_id_fkey;")
        cursor.execute("ALTER TABLE submissions DROP CONSTRAINT IF EXISTS submissions_track_id_fkey;")
        cursor.execute("ALTER TABLE submissions DROP CONSTRAINT IF EXISTS submissions_student_id_fkey;")
        cursor.execute("ALTER TABLE submission_answers DROP CONSTRAINT IF EXISTS submission_answers_submission_id_fkey;")
        cursor.execute("ALTER TABLE submission_answers DROP CONSTRAINT IF EXISTS submission_answers_question_id_fkey;")
        cursor.execute("ALTER TABLE student_credentials_history DROP CONSTRAINT IF EXISTS student_credentials_history_user_id_fkey;")
    except Exception as e:
        print(f"Warning: Could not drop constraints: {e}")

def enable_foreign_keys(cursor):
    """Re-enable foreign key constraints"""
    try:
        # Re-add foreign key constraints
        cursor.execute("ALTER TABLE sections ADD CONSTRAINT sections_track_id_fkey FOREIGN KEY (track_id) REFERENCES tracks(id);")
        cursor.execute("ALTER TABLE questions ADD CONSTRAINT questions_section_id_fkey FOREIGN KEY (section_id) REFERENCES sections(id);")
        cursor.execute("ALTER TABLE questions ADD CONSTRAINT questions_track_id_fkey FOREIGN KEY (track_id) REFERENCES tracks(id);")
        cursor.execute("ALTER TABLE passages ADD CONSTRAINT passages_section_id_fkey FOREIGN KEY (section_id) REFERENCES sections(id);")
        cursor.execute("ALTER TABLE passages ADD CONSTRAINT passages_track_id_fkey FOREIGN KEY (track_id) REFERENCES tracks(id);")
        cursor.execute("ALTER TABLE mcq_questions ADD CONSTRAINT mcq_questions_question_id_fkey FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE;")
        cursor.execute("ALTER TABLE text_input_questions ADD CONSTRAINT text_input_questions_question_id_fkey FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE;")
        cursor.execute("ALTER TABLE true_false_questions ADD CONSTRAINT true_false_questions_question_id_fkey FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE;")
        cursor.execute("ALTER TABLE matching_questions ADD CONSTRAINT matching_questions_question_id_fkey FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE;")
        cursor.execute("ALTER TABLE writing_questions ADD CONSTRAINT writing_questions_question_id_fkey FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE;")
        cursor.execute("ALTER TABLE map_questions ADD CONSTRAINT map_questions_question_id_fkey FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE;")
        cursor.execute("ALTER TABLE student_sessions ADD CONSTRAINT student_sessions_user_id_fkey FOREIGN KEY (user_id) REFERENCES students(user_id);")
        cursor.execute("ALTER TABLE teacher_sessions ADD CONSTRAINT teacher_sessions_teacher_id_fkey FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id);")
        cursor.execute("ALTER TABLE submissions ADD CONSTRAINT submissions_track_id_fkey FOREIGN KEY (track_id) REFERENCES tracks(id);")
        cursor.execute("ALTER TABLE submissions ADD CONSTRAINT submissions_student_id_fkey FOREIGN KEY (student_id) REFERENCES students(user_id);")
        cursor.execute("ALTER TABLE submission_answers ADD CONSTRAINT submission_answers_submission_id_fkey FOREIGN KEY (submission_id) REFERENCES submissions(id);")
        cursor.execute("ALTER TABLE submission_answers ADD CONSTRAINT submission_answers_question_id_fkey FOREIGN KEY (question_id) REFERENCES questions(id);")
        cursor.execute("ALTER TABLE student_credentials_history ADD CONSTRAINT student_credentials_history_user_id_fkey FOREIGN KEY (user_id) REFERENCES students(user_id);")
    except Exception as e:
        print(f"Warning: Could not re-add constraints: {e}")

def convert_value(value, table_name, column_name):
    """Convert SQLite value to PostgreSQL value"""
    if value is None:
        return None
    
    # Check if this is a boolean column
    if table_name in BOOLEAN_COLUMNS and column_name in BOOLEAN_COLUMNS[table_name]:
        if isinstance(value, int):
            return bool(value)
        elif isinstance(value, str):
            return value.lower() in ('true', '1', 'yes')
    
    return value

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
    
    # Disable foreign key checks
    disable_foreign_keys(pg_cursor)
    pg_conn.commit()
    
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
                # Convert values
                converted_row = []
                for i, col in enumerate(columns):
                    val = row[i]
                    val = convert_value(val, table_name, col)
                    converted_row.append(val)
                
                placeholders = ', '.join(['%s'] * len(columns))
                insert_sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
                
                try:
                    pg_cursor.execute(insert_sql, tuple(converted_row))
                    inserted += 1
                except Exception as e:
                    print(f"⚠️  Error in {table_name}: {e}")
            
            pg_conn.commit()
            print_success(f"{table_name}: {inserted} rows migrated")
            
        except Exception as e:
            print_error(f"Error migrating {table_name}: {e}")
            pg_conn.rollback()
    
    # Re-enable foreign key checks
    enable_foreign_keys(pg_cursor)
    pg_conn.commit()
    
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
    print("IELTS PLATFORM - PostgreSQL Migration (With Type Conversion)")
    print("="*70)
    
    if not os.path.exists(SQLITE_DB):
        print_error(f"SQLite database not found: {SQLITE_DB}")
        return False
    
    print_success(f"Found SQLite database: {SQLITE_DB}")
    
    # Step 1: Create schema
    if not create_schema():
        return False
    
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

