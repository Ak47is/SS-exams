"""
View Demo Questions - Display detailed information about created demo questions
"""

import sqlite3
import json

def main():
    conn = sqlite3.connect('data/ielts.db')
    cursor = conn.cursor()
    
    print('=' * 80)
    print('DEMO QUESTIONS - DETAILED VIEW')
    print('=' * 80)
    print()
    
    # Get all questions from the demo track
    cursor.execute('''
        SELECT q.id, q.type, q.question_number, q.marks, q.difficulty, 
               q.payload, s.title as section_title
        FROM questions q
        JOIN sections s ON q.section_id = s.id
        JOIN tracks t ON q.track_id = t.id
        WHERE t.title = "IELTS Demo Exam - Full Test"
        ORDER BY s.section_number, q.question_number
    ''')
    
    questions = cursor.fetchall()
    
    for i, q in enumerate(questions, 1):
        qid, qtype, qnum, marks, difficulty, payload_json, section = q
        payload = json.loads(payload_json)
        
        print(f'QUESTION {i}: {section}')
        print('-' * 80)
        print(f'ID: {qid}')
        print(f'Type: {qtype}')
        print(f'Marks: {marks}')
        print(f'Difficulty: {difficulty}')
        print()
        print(f'PROMPT:')
        print(f'{payload.get("prompt", "N/A")}')
        print()
        
        if qtype == 'mcq_single':
            print('OPTIONS:')
            for opt in payload.get('options', []):
                marker = '✓' if opt['id'] == payload.get('answer_key') else ' '
                print(f'  [{marker}] {opt["id"]}) {opt["text"]}')
            print()
            print(f'CORRECT ANSWER: {payload.get("answer_key")}')
            if 'transcript' in payload:
                print()
                print('TRANSCRIPT:')
                print(payload['transcript'])
        
        elif qtype == 'true_false_ng':
            print('PASSAGE:')
            print(payload.get('passage', ''))
            print()
            print('OPTIONS:')
            for opt in payload.get('options', []):
                marker = '✓' if opt['id'] == payload.get('answer_key') else ' '
                print(f'  [{marker}] {opt["text"]}')
            print()
            print(f'CORRECT ANSWER: {payload.get("answer_key")}')
            if 'explanation' in payload:
                print()
                print('EXPLANATION:')
                print(payload['explanation'])
        
        elif qtype == 'writing_task1':
            print(f'TASK TYPE: {payload.get("task_type", "N/A")}')
            print(f'WORD COUNT: {payload.get("min_words")}-{payload.get("max_words")} words')
            print(f'TIME LIMIT: {payload.get("time_limit")} minutes')
            print(f'IMAGE: {payload.get("image_url", "N/A")}')
            print()
            if 'rubric' in payload:
                print('GRADING RUBRIC:')
                for criterion, desc in payload['rubric'].items():
                    print(f'  • {criterion.replace("_", " ").title()}: {desc}')
            print()
            if 'sample_answer' in payload:
                print('SAMPLE ANSWER:')
                print(payload['sample_answer'])
        
        print()
        print('=' * 80)
        print()
    
    # Summary statistics
    cursor.execute('SELECT COUNT(*) FROM questions')
    total = cursor.fetchone()[0]
    
    cursor.execute('SELECT type, COUNT(*) FROM questions GROUP BY type')
    by_type = cursor.fetchall()
    
    print('DATABASE STATISTICS')
    print('-' * 80)
    print(f'Total Questions in Database: {total}')
    print()
    print('Questions by Type:')
    for qtype, count in by_type:
        print(f'  • {qtype}: {count}')
    print()
    
    # Track info
    cursor.execute('''
        SELECT id, title, total_questions, total_sections, status
        FROM tracks
        WHERE title = "IELTS Demo Exam - Full Test"
    ''')
    track = cursor.fetchone()
    if track:
        print('DEMO TRACK INFO:')
        print(f'  ID: {track[0]}')
        print(f'  Title: {track[1]}')
        print(f'  Questions: {track[2]}')
        print(f'  Sections: {track[3]}')
        print(f'  Status: {track[4]}')
    
    conn.close()
    print()
    print('✅ Query complete!')


if __name__ == "__main__":
    main()

