"""
Show detailed information about demo exams
"""

import sqlite3
import os
import json

db_path = os.path.join(os.path.dirname(__file__), 'data', 'ielts.db')
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 80)
print("DEMO EXAMS DETAILED INFORMATION")
print("=" * 80)
print()

# Get all demo tracks
cursor.execute("""
    SELECT id, title, type
    FROM tracks
    WHERE title LIKE 'Demo%'
    ORDER BY title
""")

tracks = cursor.fetchall()

for track in tracks:
    track_id = track['id']
    track_title = track['title']
    track_type = track['type']
    
    print(f"📋 {track_title}")
    print(f"   ID: {track_id}")
    print(f"   Type: {track_type}")
    print()
    
    # Get questions for this track
    cursor.execute("""
        SELECT id, question_number, type, payload
        FROM questions
        WHERE track_id = ?
        ORDER BY question_number
    """, (track_id,))
    
    questions = cursor.fetchall()
    
    print(f"   Questions ({len(questions)} total):")
    print()
    
    for q in questions:
        q_num = q['question_number']
        q_type = q['type']
        q_id = q['id']
        payload = json.loads(q['payload'])
        prompt = payload.get('prompt', payload.get('statement', payload.get('text', 'No prompt')))[:60]
        
        print(f"   Q{q_num:2d}. {q_type:35s} | {prompt}...")
    
    print()
    print("-" * 80)
    print()

conn.close()

