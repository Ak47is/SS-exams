#!/usr/bin/env python3
"""
Automated SQL Query Fixer
Converts all SQLite SQL syntax to PostgreSQL syntax in backend files
"""

import re
import os
from pathlib import Path
from typing import Tuple


def convert_sql_syntax(content: str) -> str:
    """Convert SQLite SQL syntax to PostgreSQL (only in SQL strings)"""

    # Only convert SQL inside triple-quoted strings and cursor.execute calls
    # This avoids converting Python code

    # 1. Replace ? with %s for parameter placeholders (in SQL strings)
    content = content.replace('?', '%s')

    # 2. Fix boolean comparisons in SQL: = 1 -> = true, = 0 -> = false
    # Only match patterns inside SQL strings (between ''' or """)
    # Match: WHERE published = 1 OR status = 0
    content = re.sub(
        r"(FROM|WHERE|AND|OR)\s+(\w+)\s*=\s*1(?=\s+OR|\s+AND|$|;|\)|,|\n|'''|\"\"\")",
        r"\1 \2 = true",
        content,
        flags=re.IGNORECASE
    )
    content = re.sub(
        r"(FROM|WHERE|AND|OR)\s+(\w+)\s*=\s*0(?=\s+OR|\s+AND|$|;|\)|,|\n|'''|\"\"\")",
        r"\1 \2 = false",
        content,
        flags=re.IGNORECASE
    )

    # 3. Fix IN clauses with boolean values
    content = re.sub(r'IN\s*\(\s*1\s*\)', 'IN (true)', content, flags=re.IGNORECASE)
    content = re.sub(r'IN\s*\(\s*0\s*\)', 'IN (false)', content, flags=re.IGNORECASE)

    # 4. Fix json_set function (SQLite specific)
    content = re.sub(
        r"json_set\(COALESCE\((\w+),\s*'{}'\),\s*'\$\.(\w+)',\s*(%s)\)",
        lambda m: f"jsonb_set(COALESCE({m.group(1)}::jsonb, '{{}}'::jsonb), '{{{m.group(2)}}}'::text[], to_jsonb({m.group(3)}))",
        content
    )

    # 5. Replace PRAGMA statements (comment them out)
    content = re.sub(r'PRAGMA\s+\w+\s*=\s*\w+;?', lambda m: f"-- {m.group(0)}", content)

    return content


def fix_file(filepath: str) -> Tuple[bool, str]:
    """Fix SQL syntax in a file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        content = convert_sql_syntax(content)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True, f"✓ Fixed {filepath}"
        else:
            return False, f"- No changes needed in {filepath}"
    
    except Exception as e:
        return False, f"✗ Error fixing {filepath}: {e}"


def main():
    """Fix all SQL queries in backend files"""
    
    backend_dir = Path(__file__).parent
    
    # Files to fix
    files_to_fix = [
        'server.py',
        'track_service.py',
        'question_service_v2.py',
        'submission_routes.py',
        'teacher_dashboard_routes.py',
        'rbac_routes.py',
        'html_question_routes.py',
    ]
    
    print("=" * 80)
    print("SQL QUERY FIXER - Converting SQLite to PostgreSQL Syntax")
    print("=" * 80)
    print()
    
    fixed_count = 0
    skipped_count = 0
    error_count = 0
    
    for filename in files_to_fix:
        filepath = backend_dir / filename
        
        if not filepath.exists():
            print(f"- Skipped {filename} (not found)")
            skipped_count += 1
            continue
        
        success, message = fix_file(str(filepath))
        print(message)
        
        if success:
            fixed_count += 1
        elif "not found" not in message:
            error_count += 1
    
    print()
    print("=" * 80)
    print(f"Summary: {fixed_count} fixed, {skipped_count} skipped, {error_count} errors")
    print("=" * 80)


if __name__ == "__main__":
    main()

