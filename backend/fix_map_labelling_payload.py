"""
Fix map_labelling question payload to include options array
"""

import sqlite3
import os
import json

db_path = os.path.join(os.path.dirname(__file__), 'data', 'ielts.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 80)
print("FIXING MAP_LABELLING QUESTION PAYLOAD")
print("=" * 80)
print()

# Get the map_labelling question
cursor.execute("""
    SELECT q.id, q.type, q.payload, m.map_image_url, m.labels
    FROM questions q
    LEFT JOIN map_questions m ON q.id = m.question_id
    WHERE q.type = 'map_labelling'
""")

questions = cursor.fetchall()

print(f"Found {len(questions)} map_labelling questions")
print()

for row in questions:
    q_id = row[0]
    q_type = row[1]
    payload_str = row[2]
    map_image_url = row[3]
    labels_str = row[4]
    
    print(f"Question ID: {q_id}")
    print(f"Type: {q_type}")
    
    # Parse current payload
    payload = json.loads(payload_str)
    print(f"Current payload: {json.dumps(payload, indent=2)}")
    
    # Parse labels from map_questions table
    if labels_str:
        labels = json.loads(labels_str)
        print(f"Labels from map_questions: {json.dumps(labels, indent=2)}")
        
        # Create options array from labels
        # Options should be the possible answers (Library, Cafeteria, Sports Center)
        options = [label['answer'] for label in labels]
        
        # Update payload to include options
        payload['options'] = options
        payload['answer_key'] = [label['answer'] for label in labels]  # All labels are correct answers
        
        print(f"New payload: {json.dumps(payload, indent=2)}")
        
        # Update the question
        cursor.execute("""
            UPDATE questions
            SET payload = ?
            WHERE id = ?
        """, (json.dumps(payload), q_id))
        
        print(f"✅ Updated question {q_id}")
    else:
        print(f"❌ No labels found in map_questions table")
    
    print()

conn.commit()
conn.close()

print("=" * 80)
print("DONE!")
print("=" * 80)

