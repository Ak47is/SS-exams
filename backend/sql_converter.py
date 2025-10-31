"""
SQL Converter - Converts SQLite SQL syntax to PostgreSQL syntax
Used during migration from SQLite to PostgreSQL
"""

import re
from typing import Tuple


def convert_sql_query(sql: str) -> str:
    """
    Convert SQLite SQL syntax to PostgreSQL syntax
    
    Changes:
    1. Replace ? placeholders with %s
    2. Replace SQLite functions with PostgreSQL equivalents
    3. Fix boolean comparisons (1/0 -> true/false)
    4. Fix JSON functions
    """
    
    # 1. Replace ? with %s for parameter placeholders
    sql = sql.replace('?', '%s')
    
    # 2. Replace SQLite JSON functions with PostgreSQL equivalents
    # json_set(COALESCE(metadata, '{}'), '$.is_visible', ?) -> 
    # jsonb_set(COALESCE(metadata::jsonb, '{}'::jsonb), '{is_visible}', to_jsonb(?))
    sql = re.sub(
        r"json_set\(COALESCE\((\w+),\s*'{}'\),\s*'(\$\.\w+)',\s*(%s)\)",
        lambda m: f"jsonb_set(COALESCE({m.group(1)}::jsonb, '{{}}'::jsonb), '{{{m.group(2).replace('$.', '')}}}'::text[], to_jsonb({m.group(3)}))",
        sql
    )
    
    # 3. Replace PRAGMA statements (comment them out)
    sql = re.sub(r'PRAGMA\s+\w+\s*=\s*\w+;?', lambda m: f"-- {m.group(0)}", sql)
    
    # 4. Replace AUTOINCREMENT (PostgreSQL uses SERIAL)
    sql = sql.replace('AUTOINCREMENT', '')
    
    # 5. Replace INTEGER PRIMARY KEY with SERIAL PRIMARY KEY
    sql = re.sub(r'INTEGER\s+PRIMARY\s+KEY', 'SERIAL PRIMARY KEY', sql)
    
    # 6. Fix boolean defaults (0/1 -> false/true)
    sql = re.sub(r'DEFAULT\s+0(?=\s|,|;|$)', 'DEFAULT false', sql, flags=re.IGNORECASE)
    sql = re.sub(r'DEFAULT\s+1(?=\s|,|;|$)', 'DEFAULT true', sql, flags=re.IGNORECASE)
    
    # 7. Fix boolean comparisons in WHERE clauses
    # published = 1 -> published = true
    # published = 0 -> published = false
    sql = re.sub(r'(\w+)\s*=\s*1(?=\s+OR|\s+AND|$|;|\))', r'\1 = true', sql, flags=re.IGNORECASE)
    sql = re.sub(r'(\w+)\s*=\s*0(?=\s+OR|\s+AND|$|;|\))', r'\1 = false', sql, flags=re.IGNORECASE)
    
    # 8. Fix CAST syntax (SQLite: CAST(x AS TEXT) -> PostgreSQL: x::TEXT)
    sql = re.sub(r'CAST\((\w+)\s+AS\s+(\w+)\)', r'\1::\2', sql, flags=re.IGNORECASE)
    
    # 9. Replace LIKE with ILIKE for case-insensitive search (optional, keep LIKE for now)
    # sql = re.sub(r'\bLIKE\b', 'ILIKE', sql, flags=re.IGNORECASE)
    
    # 10. Fix LIMIT/OFFSET syntax (same in both, but ensure proper format)
    # Already compatible
    
    return sql


def convert_parameter_placeholder(sql: str) -> str:
    """Convert ? to %s for parameter placeholders"""
    return sql.replace('?', '%s')


def convert_boolean_values(value):
    """Convert SQLite boolean values (0/1) to PostgreSQL (false/true)"""
    if isinstance(value, int):
        return value == 1
    elif isinstance(value, str):
        return value.lower() in ('true', '1', 'yes')
    return value


def convert_json_function(sql: str) -> str:
    """Convert SQLite JSON functions to PostgreSQL"""
    # json_set -> jsonb_set
    sql = sql.replace('json_set', 'jsonb_set')
    
    # json_extract -> jsonb_extract_text or ->
    sql = re.sub(r'json_extract\((\w+),\s*\'(\$\.\w+)\'\)', r"\1->'\2'", sql)
    
    return sql


def test_converter():
    """Test the SQL converter"""
    test_cases = [
        (
            "SELECT * FROM tracks WHERE id = ?",
            "SELECT * FROM tracks WHERE id = %s"
        ),
        (
            "INSERT INTO tracks VALUES (?, ?, ?, ?)",
            "INSERT INTO tracks VALUES (%s, %s, %s, %s)"
        ),
        (
            "UPDATE tracks SET published = 1 WHERE id = ?",
            "UPDATE tracks SET published = true WHERE id = %s"
        ),
        (
            "SELECT * FROM tracks WHERE published = 0 OR status = 'draft'",
            "SELECT * FROM tracks WHERE published = false OR status = 'draft'"
        ),
        (
            "CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)",
            "CREATE TABLE users (id SERIAL PRIMARY KEY, name TEXT)"
        ),
    ]
    
    print("=" * 80)
    print("SQL CONVERTER TEST")
    print("=" * 80)
    
    for i, (input_sql, expected) in enumerate(test_cases, 1):
        result = convert_sql_query(input_sql)
        status = "✓" if result == expected else "✗"
        print(f"\nTest {i}: {status}")
        print(f"Input:    {input_sql}")
        print(f"Expected: {expected}")
        print(f"Got:      {result}")
        if result != expected:
            print("MISMATCH!")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    test_converter()

