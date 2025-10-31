#!/usr/bin/env python3
"""
Fix existing corrupted payloads in the database.
Converts Python dict strings to valid JSON.
"""
import sqlite3
import json
import re

def fix_corrupted_payloads():
    """Fix all corrupted payloads in the questions table"""
    
    conn = sqlite3.connect('data/ielts.db')
    cursor = conn.cursor()
    
    print("=" * 60)
    print("FIXING CORRUPTED PAYLOADS IN DATABASE")
    print("=" * 60)
    
    # Get all questions with payloads
    cursor.execute('SELECT id, payload FROM questions WHERE payload IS NOT NULL')
    rows = cursor.fetchall()
    
    fixed_count = 0
    error_count = 0
    
    for question_id, payload_str in rows:
        if not payload_str:
            continue
        
        try:
            # Try to parse as JSON first
            try:
                json.loads(payload_str)
                # Already valid JSON, skip
                continue
            except json.JSONDecodeError:
                pass
            
            # Try to fix Python dict string
            # Replace single quotes with double quotes (careful with apostrophes)
            fixed_payload = payload_str
            
            # Convert Python dict syntax to JSON
            # This is a simple approach - replace single quotes with double quotes
            # But we need to be careful with apostrophes in strings
            
            # First, try to evaluate as Python dict
            try:
                # Use ast.literal_eval to safely evaluate Python literals
                import ast
                py_dict = ast.literal_eval(payload_str)
                # Convert back to JSON
                fixed_payload = json.dumps(py_dict)
                
                # Update the database
                cursor.execute('UPDATE questions SET payload = ? WHERE id = ?', 
                             (fixed_payload, question_id))
                fixed_count += 1
                print(f"✅ Fixed question {question_id}")
                
            except (ValueError, SyntaxError) as e:
                print(f"⚠️  Could not fix question {question_id}: {e}")
                error_count += 1
        
        except Exception as e:
            print(f"❌ Error processing question {question_id}: {e}")
            error_count += 1
    
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 60)
    print(f"RESULTS:")
    print(f"  Fixed: {fixed_count}")
    print(f"  Errors: {error_count}")
    print("=" * 60)
    
    return fixed_count, error_count

if __name__ == "__main__":
    fixed, errors = fix_corrupted_payloads()
    exit(0 if errors == 0 else 1)

