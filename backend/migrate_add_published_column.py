"""
Migration: Add 'published' column to tracks table
Purpose: Store the published status of exams/tracks
"""

import sqlite3
import sys

def migrate():
    try:
        conn = sqlite3.connect('data/ielts.db')
        cursor = conn.cursor()
        
        print("=" * 60)
        print("Migration: Add 'published' column to tracks table")
        print("=" * 60)
        
        # Check if column already exists
        cursor.execute("PRAGMA table_info(tracks)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'published' in columns:
            print("✓ Column 'published' already exists in tracks table")
            conn.close()
            return True
        
        # Add the published column
        print("Adding 'published' column to tracks table...")
        cursor.execute('''
            ALTER TABLE tracks
            ADD COLUMN published BOOLEAN DEFAULT 0
        ''')
        
        conn.commit()
        print("✓ Successfully added 'published' column to tracks table")
        
        # Verify the column was added
        cursor.execute("PRAGMA table_info(tracks)")
        columns = cursor.fetchall()
        
        print("\nUpdated tracks table schema:")
        for col in columns:
            col_id, col_name, col_type, not_null, default_val, pk = col
            if col_name == 'published':
                print(f"  ✓ {col_name:20} {col_type:15} DEFAULT={default_val}")
        
        conn.close()
        print("\n✓ Migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        return False

if __name__ == "__main__":
    success = migrate()
    sys.exit(0 if success else 1)

