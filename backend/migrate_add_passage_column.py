"""
Migration: Add passage column to questions table
This migration adds the passage TEXT column to the questions table to support
reading passages and context for questions.
"""

import sqlite3
import os
import sys
from pathlib import Path

# Determine database path
if getattr(sys, 'frozen', False):
    DATABASE_PATH = os.path.join(os.getcwd(), 'data', 'ielts.db')
else:
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'data', 'ielts.db')

def migrate():
    """Add passage column to questions table"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        print(f"📦 Connecting to database: {DATABASE_PATH}")
        
        # Check if passage column already exists
        cursor.execute("PRAGMA table_info(questions)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'passage' in columns:
            print("✅ Column 'passage' already exists in questions table")
            conn.close()
            return True
        
        print("🔄 Adding 'passage' column to questions table...")
        
        # Add passage column
        cursor.execute('''
            ALTER TABLE questions
            ADD COLUMN passage TEXT
        ''')
        
        conn.commit()
        print("✅ Successfully added 'passage' column to questions table")
        
        # Verify the column was added
        cursor.execute("PRAGMA table_info(questions)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'passage' in columns:
            print("✅ Verification: 'passage' column is now in questions table")
            print(f"📊 Questions table columns: {columns}")
            conn.close()
            return True
        else:
            print("❌ Verification failed: 'passage' column not found")
            conn.close()
            return False
            
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("✅ Column 'passage' already exists")
            return True
        else:
            print(f"❌ Error: {e}")
            return False
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Migration: Add passage column to questions table")
    print("=" * 60)
    
    success = migrate()
    
    if success:
        print("\n✅ Migration completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Migration failed!")
        sys.exit(1)

