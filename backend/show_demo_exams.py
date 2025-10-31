"""
Display All Demo Exams - Visual Summary
Shows all created exams with questions
"""

import sqlite3
import os
import json

print("=" * 80)
print("DEMO EXAMS - VISUAL SUMMARY")
print("=" * 80)
print()

# Database connection
db_path = os.path.join(os.path.dirname(__file__), 'data', 'ielts.db')
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Get all demo tracks
cursor.execute("SELECT * FROM tracks WHERE title LIKE 'Demo%' ORDER BY title")
tracks = cursor.fetchall()

for track in tracks:
    print("=" * 80)
    print(f"📚 {track['title'].upper()}")
    print("=" * 80)
    print(f"ID: {track['id']}")
    print(f"Type: {track['type']}")
    print(f"Description: {track['description']}")
    print(f"Total Questions: {track['total_questions']}")
    print(f"Total Sections: {track['total_sections']}")
    print()
    
    # Get sections for this track
    cursor.execute("SELECT * FROM sections WHERE track_id = ?", (track['id'],))
    sections = cursor.fetchall()
    
    for section in sections:
        print(f"  📖 {section['title']}")
        print(f"     Section Number: {section['section_number']}")
        print(f"     Duration: {section['duration_minutes']} minutes")
        print(f"     Question Count: {section['question_count']}")
        print()
        
        # Get questions for this section
        cursor.execute("""
            SELECT * FROM questions 
            WHERE section_id = ? 
            ORDER BY question_number
        """, (section['id'],))
        questions = cursor.fetchall()
        
        for q in questions:
            print(f"     Q{q['question_number']}: {q['type']}")
            
            # Parse payload to show prompt
            try:
                payload = json.loads(q['payload'])
                prompt = payload.get('prompt', 'No prompt')
                print(f"        Prompt: {prompt[:80]}...")
                
                # Show type-specific data
                if 'mcq' in q['type']:
                    cursor.execute("SELECT * FROM mcq_questions WHERE question_id = ?", (q['id'],))
                    mcq = cursor.fetchone()
                    if mcq:
                        print(f"        Options: A) {mcq['option_a'][:30]}... B) {mcq['option_b'][:30]}...")
                        if 'single' in q['type']:
                            print(f"        Correct: {mcq['correct_answer_single']}")
                        else:
                            print(f"        Correct: {mcq['correct_answers_multiple']}")
                
                elif q['type'] in ['form_completion', 'fill_gaps', 'sentence_completion', 'short_answer']:
                    cursor.execute("SELECT * FROM text_input_questions WHERE question_id = ?", (q['id'],))
                    text = cursor.fetchone()
                    if text:
                        print(f"        Max Words: {text['max_words']}")
                        if text['field_1_answer']:
                            print(f"        Answer 1: {text['field_1_answer']}")
                        if text['field_2_answer']:
                            print(f"        Answer 2: {text['field_2_answer']}")
                        if text['field_3_answer']:
                            print(f"        Answer 3: {text['field_3_answer']}")
                
                elif q['type'] == 'true_false_ng':
                    cursor.execute("SELECT * FROM true_false_questions WHERE question_id = ?", (q['id'],))
                    tf = cursor.fetchone()
                    if tf:
                        print(f"        Statement: {tf['statement'][:60]}...")
                        print(f"        Correct: {tf['correct_answer']}")
                
                elif 'matching' in q['type']:
                    cursor.execute("SELECT * FROM matching_questions WHERE question_id = ?", (q['id'],))
                    match = cursor.fetchone()
                    if match:
                        items = json.loads(match['items_list'])
                        print(f"        Items: {len(items)} items to match")
                
                elif 'writing' in q['type']:
                    cursor.execute("SELECT * FROM writing_questions WHERE question_id = ?", (q['id'],))
                    writing = cursor.fetchone()
                    if writing:
                        print(f"        Task Type: {writing['task_type']}")
                        print(f"        Min Words: {writing['min_words']}")
                        print(f"        Time Limit: {writing['time_limit']} minutes")
                
                print(f"        Marks: {q['marks']}")
                
            except Exception as e:
                print(f"        Error: {e}")
            
            print()
        
    print()

# Summary statistics
print("=" * 80)
print("SUMMARY STATISTICS")
print("=" * 80)
print()

cursor.execute("SELECT COUNT(*) as count FROM tracks WHERE title LIKE 'Demo%'")
print(f"Total Demo Tracks: {cursor.fetchone()['count']}")

cursor.execute("SELECT COUNT(*) as count FROM sections WHERE track_id IN (SELECT id FROM tracks WHERE title LIKE 'Demo%')")
print(f"Total Sections: {cursor.fetchone()['count']}")

cursor.execute("SELECT COUNT(*) as count FROM questions WHERE track_id IN (SELECT id FROM tracks WHERE title LIKE 'Demo%')")
print(f"Total Question Records: {cursor.fetchone()['count']}")

cursor.execute("SELECT type, COUNT(*) as count FROM questions WHERE track_id IN (SELECT id FROM tracks WHERE title LIKE 'Demo%') GROUP BY type ORDER BY type")
print()
print("Questions by Type:")
for row in cursor.fetchall():
    print(f"  - {row['type']}: {row['count']}")

print()
print("Type-Specific Tables:")
cursor.execute("SELECT COUNT(*) as count FROM mcq_questions")
print(f"  - MCQ Questions: {cursor.fetchone()['count']}")

cursor.execute("SELECT COUNT(*) as count FROM text_input_questions")
print(f"  - Text Input Questions: {cursor.fetchone()['count']}")

cursor.execute("SELECT COUNT(*) as count FROM true_false_questions")
print(f"  - True/False Questions: {cursor.fetchone()['count']}")

cursor.execute("SELECT COUNT(*) as count FROM matching_questions")
print(f"  - Matching Questions: {cursor.fetchone()['count']}")

cursor.execute("SELECT COUNT(*) as count FROM writing_questions")
print(f"  - Writing Questions: {cursor.fetchone()['count']}")

cursor.execute("SELECT COUNT(*) as count FROM map_questions")
print(f"  - Map Questions: {cursor.fetchone()['count']}")

print()
print("=" * 80)
print("✅ ALL DEMO EXAMS DISPLAYED SUCCESSFULLY!")
print("=" * 80)
print()

conn.close()

