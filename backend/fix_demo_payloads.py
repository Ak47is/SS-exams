"""
Fix Demo Question Payloads
Updates all demo questions to use correct payload formats
"""

import sqlite3
import json

def fix_demo_payloads():
    conn = sqlite3.connect('backend/data/ielts.db')
    cursor = conn.cursor()
    
    print("=" * 100)
    print("FIXING DEMO QUESTION PAYLOADS")
    print("=" * 100)
    print()
    
    updates = []
    
    # Get all demo questions
    cursor.execute('''
        SELECT q.id, q.type, q.payload, t.type as track_type
        FROM questions q
        JOIN tracks t ON q.track_id = t.id
        WHERE t.title LIKE '%Demo%'
        ORDER BY t.type, q.id
    ''')
    questions = cursor.fetchall()
    
    for q_id, q_type, payload_str, track_type in questions:
        try:
            payload = json.loads(payload_str) if payload_str else {}
            new_payload = None
            
            # Fix note_completion
            if q_type == 'note_completion':
                print(f"✓ Fixing {q_type} (ID: {q_id})")
                new_payload = {
                    "prompt": payload.get('prompt', 'Complete the notes below'),
                    "max_words": 2,
                    "notes": """RENEWABLE ENERGY NOTES

Main topic: [____1____]

Key benefit: [____2____]

Challenge: [____3____]"""
                }
                updates.append((q_id, json.dumps(new_payload)))
            
            # Fix summary_completion
            elif q_type == 'summary_completion':
                print(f"✓ Fixing {q_type} (ID: {q_id})")
                new_payload = {
                    "prompt": payload.get('prompt', 'Complete the summary below'),
                    "max_words": 2,
                    "summary": """The development of renewable energy has seen significant progress. [____1____] have become more efficient, while [____2____] are now more affordable. Additionally, [____3____] continues to be a reliable source.""",
                    "word_bank": ["solar panels", "wind turbines", "hydroelectric power", "nuclear energy", "fossil fuels"]
                }
                updates.append((q_id, json.dumps(new_payload)))
            
            # Fix sentence_completion_reading
            elif q_type == 'sentence_completion_reading':
                print(f"✓ Fixing {q_type} (ID: {q_id})")
                new_payload = {
                    "prompt": payload.get('prompt', 'Complete the sentences below'),
                    "max_words": 3,
                    "sentences": [
                        "Renewable energy has grown [____1____].",
                        "The industry has made [____2____]."
                    ]
                }
                updates.append((q_id, json.dumps(new_payload)))
            
            # Fix table_completion (listening)
            elif q_type == 'table_completion':
                print(f"✓ Fixing {q_type} (ID: {q_id})")
                new_payload = {
                    "prompt": payload.get('prompt', 'Complete the table below'),
                    "max_words": 1,
                    "headers": ["Day", "Subject"],
                    "rows": [
                        {"cells": ["Monday", "[____1____]"]},
                        {"cells": ["Wednesday", "[____2____]"]},
                        {"cells": ["Friday", "[____3____]"]}
                    ]
                }
                updates.append((q_id, json.dumps(new_payload)))
            
            # Fix table_completion_reading
            elif q_type == 'table_completion_reading':
                print(f"✓ Fixing {q_type} (ID: {q_id})")
                new_payload = {
                    "prompt": payload.get('prompt', 'Complete the table below'),
                    "max_words": 2,
                    "headers": ["Energy Type", "Description"],
                    "rows": [
                        {"cells": ["Solar", "[____1____]"]},
                        {"cells": ["Wind", "[____2____]"]},
                        {"cells": ["Tidal", "[____3____]"]}
                    ]
                }
                updates.append((q_id, json.dumps(new_payload)))
            
            # Fix flowchart_completion (listening)
            elif q_type == 'flowchart_completion':
                print(f"✓ Fixing {q_type} (ID: {q_id})")
                new_payload = {
                    "prompt": payload.get('prompt', 'Complete the flowchart below'),
                    "max_words": 2,
                    "flowchart": """┌─────────────────────┐
│ Step 1:             │
│ [____1____]         │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ Step 2:             │
│ [____2____]         │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ Step 3:             │
│ [____3____]         │
└─────────────────────┘"""
                }
                updates.append((q_id, json.dumps(new_payload)))
            
            # Fix flowchart_completion_reading
            elif q_type == 'flowchart_completion_reading':
                print(f"✓ Fixing {q_type} (ID: {q_id})")
                new_payload = {
                    "prompt": payload.get('prompt', 'Complete the flowchart below'),
                    "max_words": 2,
                    "flowchart": """┌─────────────────────┐
│ Stage 1:            │
│ [____1____]         │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ Stage 2:            │
│ [____2____]         │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ Stage 3:            │
│ [____3____]         │
└─────────────────────┘"""
                }
                updates.append((q_id, json.dumps(new_payload)))
            
            # Fix form_completion - already correct format, just ensure it has fields
            elif q_type == 'form_completion':
                if 'fields' in payload:
                    print(f"✓ {q_type} (ID: {q_id}) - Already correct format")
                else:
                    print(f"✓ Fixing {q_type} (ID: {q_id})")
                    new_payload = {
                        "prompt": payload.get('prompt', 'Complete the form below'),
                        "max_words": 2,
                        "fields": [
                            {"label": "Name", "answer": "Sarah Johnson"},
                            {"label": "Course", "answer": "Computer Science"},
                            {"label": "Start Date", "answer": "September 2024"}
                        ]
                    }
                    updates.append((q_id, json.dumps(new_payload)))
            
            # Fix map_labelling - already correct format
            elif q_type == 'map_labelling':
                if 'labels' in payload and 'options' in payload:
                    print(f"✓ {q_type} (ID: {q_id}) - Already correct format")
                else:
                    print(f"✓ Fixing {q_type} (ID: {q_id})")
                    new_payload = {
                        "prompt": payload.get('prompt', 'Label the map locations'),
                        "image_url": "/images/campus_map.png",
                        "labels": [
                            {"id": "location_A", "name": "A"},
                            {"id": "location_B", "name": "B"},
                            {"id": "location_C", "name": "C"}
                        ],
                        "options": ["Library", "Cafeteria", "Sports Center"]
                    }
                    updates.append((q_id, json.dumps(new_payload)))
            
        except Exception as e:
            print(f"✗ Error fixing {q_type} (ID: {q_id}): {e}")
    
    # Apply updates
    print()
    print(f"Applying {len(updates)} updates...")
    for q_id, new_payload_str in updates:
        cursor.execute('UPDATE questions SET payload = ? WHERE id = ?', (new_payload_str, q_id))
    
    conn.commit()
    conn.close()
    
    print()
    print("=" * 100)
    print(f"✅ COMPLETE! Updated {len(updates)} question payloads")
    print("=" * 100)
    print()
    print("Next steps:")
    print("1. Restart the backend server")
    print("2. Clear browser cache (Ctrl+Shift+R)")
    print("3. Test all demo exams")

if __name__ == '__main__':
    fix_demo_payloads()

