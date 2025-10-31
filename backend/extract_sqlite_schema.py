#!/usr/bin/env python3
"""Extract SQLite schema and save to file"""

import sqlite3

db_path = 'backend/data/ielts.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all table creation statements
cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
tables = cursor.fetchall()

with open('backend/sqlite_schema_extracted.sql', 'w') as f:
    for table_sql in tables:
        if table_sql[0]:
            f.write(table_sql[0] + ';\n\n')

print(f"Extracted {len(tables)} tables to backend/sqlite_schema_extracted.sql")

conn.close()

