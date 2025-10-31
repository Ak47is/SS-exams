"""
Check database contents and structure
"""

import sqlite3

conn = sqlite3.connect('data/ielts.db')
cursor = conn.cursor()

# Get tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = cursor.fetchall()
print('=== DATABASE TABLES ===')
for table in tables:
    print(f'  - {table[0]}')

# Get sample data
print('\n=== SAMPLE DATA ===')

# Students
try:
    cursor.execute('SELECT COUNT(*) FROM students;')
    count = cursor.fetchone()[0]
    print(f'\nStudents: {count}')
    if count > 0:
        cursor.execute('SELECT user_id, name, email FROM students LIMIT 3;')
        for row in cursor.fetchall():
            print(f'  - {row[0]}: {row[1]} ({row[2]})')
except Exception as e:
    print(f'Error reading students: {e}')

# Teachers
try:
    cursor.execute('SELECT COUNT(*) FROM teachers;')
    count = cursor.fetchone()[0]
    print(f'\nTeachers: {count}')
    if count > 0:
        cursor.execute('SELECT username, full_name FROM teachers LIMIT 3;')
        for row in cursor.fetchall():
            print(f'  - {row[0]}: {row[1]}')
except Exception as e:
    print(f'Error reading teachers: {e}')

# Exams
try:
    cursor.execute('SELECT COUNT(*) FROM exams;')
    count = cursor.fetchone()[0]
    print(f'\nExams: {count}')
    if count > 0:
        cursor.execute('SELECT id, title FROM exams LIMIT 5;')
        for row in cursor.fetchall():
            print(f'  - {row[0]}: {row[1]}')
except Exception as e:
    print(f'Error reading exams: {e}')

# Questions
try:
    cursor.execute('SELECT COUNT(*) FROM questions;')
    count = cursor.fetchone()[0]
    print(f'\nQuestions: {count}')
except Exception as e:
    print(f'Error reading questions: {e}')

# Submissions
try:
    cursor.execute('SELECT COUNT(*) FROM submissions;')
    count = cursor.fetchone()[0]
    print(f'Submissions: {count}')
except Exception as e:
    print(f'Error reading submissions: {e}')

# Tracks
try:
    cursor.execute('SELECT COUNT(*) FROM tracks;')
    count = cursor.fetchone()[0]
    print(f'Tracks: {count}')
except Exception as e:
    print(f'Error reading tracks: {e}')

conn.close()
print('\n=== DATABASE CHECK COMPLETE ===')

