"""
Migration: Fix corrupted payload JSON in questions table
This migration converts Python dictionary strings to proper JSON format.
"""

import sqlite3
import json
import ast
import os
import sys
from pathlib import Path

# Determine database path
if getattr(sys, 'frozen', False):
    DATABASE_PATH = os.path.join(os.getcwd(), 'data', 'ielts.db')
else:
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'data', 'ielts.db')

def migrate():
    """Fix corrupted payload JSON in questions table"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        print(f"📦 Connecting to database: {DATABASE_PATH}")
        
        # Get all questions with payload
        cursor.execute('SELECT id, payload FROM questions')
        rows = cursor.fetchall()
        
        print(f"📊 Found {len(rows)} questions to check")
        
        fixed_count = 0
        error_count = 0
        
        for row in rows:
            q_id, payload = row
            
            if not payload:
                continue
            
            # Try to parse as JSON
            try:
                json.loads(payload)
                # Already valid JSON, skip
                continue
            except json.JSONDecodeError:
                # Try to convert from Python dict string to JSON
                try:
                    # Use ast.literal_eval to safely parse Python dict string
                    parsed_dict = ast.literal_eval(payload)
                    
                    # Convert to JSON
                    json_str = json.dumps(parsed_dict)
                    
                    # Update the database
                    cursor.execute('UPDATE questions SET payload = ? WHERE id = ?', (json_str, q_id))
                    fixed_count += 1
                    print(f"✅ Fixed question {q_id}")
                    
                except Exception as e:
                    error_count += 1
                    print(f"❌ Error fixing question {q_id}: {e}")
        
        conn.commit()
        conn.close()
        
        print("\n" + "=" * 60)
        print(f"✅ Migration completed!")
        print(f"   Fixed: {fixed_count} questions")
        print(f"   Errors: {error_count} questions")
        print("=" * 60)
        
        return error_count == 0
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Migration: Fix corrupted payload JSON")
    print("=" * 60)
    
    success = migrate()
    
    if success:
        print("\n✅ Migration completed successfully!")
        sys.exit(0)
    else:
        print("\n⚠️ Migration completed with warnings!")
        sys.exit(0)  # Exit 0 anyway since we fixed what we could

