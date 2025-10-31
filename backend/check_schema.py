"""
Check database schema
"""

import sqlite3

conn = sqlite3.connect('data/ielts.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = cursor.fetchall()

print('=== DATABASE SCHEMA ===\n')

for table in tables:
    table_name = table[0]
    cursor.execute(f'PRAGMA table_info({table_name});')
    columns = cursor.fetchall()
    print(f'{table_name}:')
    for col in columns:
        col_name = col[1]
        col_type = col[2]
        print(f'  - {col_name} ({col_type})')
    print()

conn.close()

