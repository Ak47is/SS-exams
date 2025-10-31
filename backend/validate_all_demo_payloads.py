"""
Validate ALL demo question payloads to ensure they have required fields
"""

import sqlite3
import os
import json

db_path = os.path.join(os.path.dirname(__file__), 'data', 'ielts.db')
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 80)
print("VALIDATING ALL DEMO QUESTION PAYLOADS")
print("=" * 80)
print()

# Get all demo questions
cursor.execute("""
    SELECT q.id, q.type, q.payload, t.title
    FROM questions q
    JOIN tracks t ON q.track_id = t.id
    WHERE t.title LIKE 'Demo%'
    ORDER BY t.title, q.question_number
""")

questions = cursor.fetchall()

print(f"Found {len(questions)} demo questions")
print()

# Define required fields for each question type
required_fields = {
    # Listening types
    'mcq_single': ['prompt', 'options'],
    'mcq_multiple': ['prompt', 'options'],
    'sentence_completion': ['prompt'],
    'form_completion': ['prompt'],
    'table_completion': ['prompt'],
    'flowchart_completion': ['prompt'],
    'fill_gaps': ['prompt'],
    'fill_gaps_short': ['prompt'],
    'matching': ['prompt', 'options'],
    'map_labelling': ['prompt', 'options'],  # MUST have options!
    
    # Reading types
    'mcq_single_reading': ['prompt', 'options'],
    'mcq_multiple_reading': ['prompt', 'options'],
    'true_false_ng': ['prompt'],
    'matching_headings': ['prompt', 'options'],
    'matching_features': ['prompt', 'options'],
    'matching_endings': ['prompt', 'options'],
    'note_completion': ['prompt'],
    'summary_completion': ['prompt'],
    'sentence_completion_reading': ['prompt'],
    'table_completion_reading': ['prompt'],
    'flowchart_completion_reading': ['prompt'],
    'short_answer': ['prompt'],
    
    # Writing types
    'writing_task1': ['prompt'],
    'writing_task2': ['prompt'],
}

issues = []
valid_count = 0

for q in questions:
    q_id = q['id']
    q_type = q['type']
    payload_str = q['payload']
    track_title = q['title']
    
    try:
        payload = json.loads(payload_str)
    except json.JSONDecodeError as e:
        issues.append({
            'id': q_id,
            'type': q_type,
            'track': track_title,
            'issue': f'Invalid JSON: {e}'
        })
        continue
    
    # Check required fields
    if q_type in required_fields:
        missing_fields = []
        for field in required_fields[q_type]:
            if field not in payload:
                missing_fields.append(field)
            elif field == 'options' and (not isinstance(payload[field], list) or len(payload[field]) == 0):
                missing_fields.append(f'{field} (empty or not array)')
        
        if missing_fields:
            issues.append({
                'id': q_id,
                'type': q_type,
                'track': track_title,
                'issue': f'Missing fields: {", ".join(missing_fields)}'
            })
        else:
            valid_count += 1
    else:
        # Unknown type
        issues.append({
            'id': q_id,
            'type': q_type,
            'track': track_title,
            'issue': f'Unknown question type (no validation rules)'
        })

print("=" * 80)
print("VALIDATION RESULTS")
print("=" * 80)
print()

if issues:
    print(f"❌ FOUND {len(issues)} ISSUES:")
    print()
    for issue in issues:
        print(f"Question ID: {issue['id']}")
        print(f"  Track: {issue['track']}")
        print(f"  Type: {issue['type']}")
        print(f"  Issue: {issue['issue']}")
        print()
else:
    print(f"✅ ALL {valid_count} QUESTIONS VALID!")
    print()
    print("All question payloads have required fields.")

print("=" * 80)
print("SUMMARY")
print("=" * 80)
print(f"Total questions: {len(questions)}")
print(f"Valid: {valid_count}")
print(f"Issues: {len(issues)}")
print()

conn.close()

