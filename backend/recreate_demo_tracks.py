"""
Recreate Demo Tracks - Delete old and create fresh with correct payloads
"""

import sqlite3
import json
import uuid
from datetime import datetime

def generate_id(prefix='q'):
    """Generate unique ID"""
    return f"{prefix}-{uuid.uuid4().hex[:12]}"

def recreate_demo_tracks():
    conn = sqlite3.connect('backend/data/ielts.db')
    cursor = conn.cursor()
    
    print("=" * 100)
    print("RECREATING DEMO TRACKS")
    print("=" * 100)
    print()
    
    # Step 1: Delete old demo tracks and their questions
    print("Step 1: Deleting old demo tracks...")
    cursor.execute("SELECT id, title FROM tracks WHERE title LIKE '%Demo%'")
    old_tracks = cursor.fetchall()
    
    for track_id, title in old_tracks:
        print(f"  - Deleting: {title}")
        cursor.execute("DELETE FROM questions WHERE track_id = ?", (track_id,))
        cursor.execute("DELETE FROM tracks WHERE id = ?", (track_id,))
    
    conn.commit()
    print(f"✅ Deleted {len(old_tracks)} old demo tracks")
    print()
    
    # Step 2: Create new demo tracks
    print("Step 2: Creating new demo tracks...")
    
    now = datetime.now().isoformat()
    
    # ========================================
    # DEMO LISTENING TRACK
    # ========================================
    listening_track_id = generate_id('track')
    print(f"\n📝 Creating: Demo Listening Test - All Types (ID: {listening_track_id})")

    cursor.execute('''
        INSERT INTO tracks (id, title, type, description, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        listening_track_id,
        'Demo Listening Test - All Types',
        'listening',
        'Demonstration of all 10 listening question types with correct payloads',
        now,
        now
    ))

    # Create section for listening track
    listening_section_id = generate_id('section')
    cursor.execute('''
        INSERT INTO sections (id, track_id, section_number, title, description, question_count, duration_minutes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        listening_section_id,
        listening_track_id,
        1,
        'Listening Section',
        'All listening question types',
        10,
        30,
        now
    ))
    
    listening_questions = [
        # Q1: MCQ Single
        {
            'type': 'mcq_single',
            'payload': {
                'prompt': 'What is the main topic of the conversation?',
                'options': ['Job interview', 'University application', 'Housing rental', 'Travel booking'],
                'answer_key': 'B'
            }
        },
        # Q2: MCQ Multiple
        {
            'type': 'mcq_multiple',
            'payload': {
                'prompt': 'Which TWO documents are required?',
                'options': ['Passport', 'Birth certificate', 'Transcript', 'Photo ID', 'Reference letter'],
                'answer_key': 'A,C',
                'num_required': 2
            }
        },
        # Q3: Sentence Completion
        {
            'type': 'sentence_completion',
            'payload': {
                'prompt': 'Complete the sentence below (max 2 words)',
                'text': 'The deadline is ___',
                'max_words': 2,
                'answer_key': 'June 30th'
            }
        },
        # Q4: Form Completion
        {
            'type': 'form_completion',
            'payload': {
                'prompt': 'Complete the application form below (max 2 words per answer)',
                'max_words': 2,
                'fields': [
                    {'label': 'Name', 'answer': 'Sarah Johnson'},
                    {'label': 'Course', 'answer': 'Computer Science'},
                    {'label': 'Start Date', 'answer': 'September 2024'}
                ]
            }
        },
        # Q5: Table Completion
        {
            'type': 'table_completion',
            'payload': {
                'prompt': 'Complete the table below (max 1 word per answer)',
                'max_words': 1,
                'headers': ['Day', 'Subject'],
                'rows': [
                    {'cells': ['Monday', '[____1____]']},
                    {'cells': ['Wednesday', '[____2____]']},
                    {'cells': ['Friday', '[____3____]']}
                ]
            }
        },
        # Q6: Flowchart Completion
        {
            'type': 'flowchart_completion',
            'payload': {
                'prompt': 'Complete the flowchart below (max 2 words per answer)',
                'max_words': 2,
                'flowchart': '''┌─────────────────────┐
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
└─────────────────────┘'''
            }
        },
        # Q7: Fill Gaps
        {
            'type': 'fill_gaps',
            'payload': {
                'prompt': 'Fill in the gap (max 1 word)',
                'text': 'The library is located in the ___ building.',
                'max_words': 1,
                'answer_key': 'main'
            }
        },
        # Q8: Fill Gaps Short
        {
            'type': 'fill_gaps_short',
            'payload': {
                'prompt': 'Fill in the gap (max 1 word)',
                'text': 'Classes start on ___.',
                'max_words': 1,
                'answer_key': 'Monday'
            }
        },
        # Q9: Matching
        {
            'type': 'matching',
            'payload': {
                'prompt': 'Match the speakers to their opinions',
                'items': ['Speaker 1', 'Speaker 2', 'Speaker 3'],
                'options': ['Agrees', 'Disagrees', 'Neutral', 'Uncertain'],
                'answer_key': {
                    'Speaker 1': 'Agrees',
                    'Speaker 2': 'Disagrees',
                    'Speaker 3': 'Neutral'
                }
            }
        },
        # Q10: Map Labelling
        {
            'type': 'map_labelling',
            'payload': {
                'prompt': 'Label the locations on the campus map',
                'image_url': '/images/campus_map.png',
                'labels': [
                    {'id': 'location_A', 'name': 'A'},
                    {'id': 'location_B', 'name': 'B'},
                    {'id': 'location_C', 'name': 'C'}
                ],
                'options': ['Library', 'Cafeteria', 'Sports Center']
            }
        }
    ]
    
    for idx, q_data in enumerate(listening_questions, 1):
        q_id = generate_id('q')
        cursor.execute('''
            INSERT INTO questions (id, section_id, track_id, question_number, type, payload, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (q_id, listening_section_id, listening_track_id, idx, q_data['type'], json.dumps(q_data['payload']), now))
        print(f"  ✅ Q{idx}: {q_data['type']}")
    
    # ========================================
    # DEMO READING TRACK
    # ========================================
    reading_track_id = generate_id('track')
    print(f"\n📝 Creating: Demo Reading Test - All Types (ID: {reading_track_id})")

    cursor.execute('''
        INSERT INTO tracks (id, title, type, description, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        reading_track_id,
        'Demo Reading Test - All Types',
        'reading',
        'Demonstration of all 12 reading question types with correct payloads',
        now,
        now
    ))

    # Create section for reading track
    reading_section_id = generate_id('section')
    cursor.execute('''
        INSERT INTO sections (id, track_id, section_number, title, description, question_count, duration_minutes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        reading_section_id,
        reading_track_id,
        1,
        'Reading Section',
        'All reading question types',
        12,
        60,
        now
    ))
    
    reading_questions = [
        # Q1: True/False/Not Given
        {
            'type': 'true_false_ng',
            'payload': {
                'prompt': 'The author supports renewable energy',
                'answer_key': 'TRUE'
            }
        },
        # Q2: MCQ Single Reading
        {
            'type': 'mcq_single_reading',
            'payload': {
                'prompt': 'What is the main idea of the passage?',
                'options': ['Climate change effects', 'Technology advancement', 'Economic growth', 'Social issues'],
                'answer_key': 'A'
            }
        },
        # Q3: MCQ Multiple Reading
        {
            'type': 'mcq_multiple_reading',
            'payload': {
                'prompt': 'Which TWO benefits are mentioned?',
                'options': ['Cost savings', 'Job creation', 'Environmental protection', 'Health improvement', 'Education access'],
                'answer_key': 'A,B',
                'num_required': 2
            }
        },
        # Q4: Matching Headings
        {
            'type': 'matching_headings',
            'payload': {
                'prompt': 'Match each paragraph to the correct heading',
                'paragraphs': ['Paragraph A', 'Paragraph B', 'Paragraph C'],
                'headings': ['Introduction to topic', 'Main argument', 'Supporting evidence', 'Conclusion', 'Counter-argument'],
                'answer_key': {
                    'Paragraph A': 'Introduction to topic',
                    'Paragraph B': 'Main argument',
                    'Paragraph C': 'Supporting evidence'
                }
            }
        },
        # Q5: Matching Features
        {
            'type': 'matching_features',
            'payload': {
                'prompt': 'Match each feature to the correct description',
                'features': ['Solar panels', 'Wind turbines', 'Hydroelectric dams'],
                'descriptions': ['Uses water flow', 'Converts sunlight', 'Harnesses wind', 'Burns fuel'],
                'answer_key': {
                    'Solar panels': 'Converts sunlight',
                    'Wind turbines': 'Harnesses wind',
                    'Hydroelectric dams': 'Uses water flow'
                }
            }
        },
        # Q6: Matching Endings
        {
            'type': 'matching_endings',
            'payload': {
                'prompt': 'Match sentence beginnings to the correct endings',
                'beginnings': ['Renewable energy is', 'Solar power has', 'Wind farms are'],
                'endings': ['becoming more affordable', 'essential for the future', 'built in many countries', 'expensive to maintain'],
                'answer_key': {
                    'Renewable energy is': 'essential for the future',
                    'Solar power has': 'becoming more affordable',
                    'Wind farms are': 'built in many countries'
                }
            }
        },
        # Q7: Note Completion
        {
            'type': 'note_completion',
            'payload': {
                'prompt': 'Complete the notes below (max 2 words per answer)',
                'max_words': 2,
                'notes': '''RENEWABLE ENERGY NOTES

Main topic: [____1____]

Key benefit: [____2____]

Main challenge: [____3____]'''
            }
        },
        # Q8: Summary Completion
        {
            'type': 'summary_completion',
            'payload': {
                'prompt': 'Complete the summary below using words from the box (max 2 words per answer)',
                'max_words': 2,
                'summary': 'The development of renewable energy has seen significant progress. [____1____] have become more efficient, while [____2____] are now more affordable. Additionally, [____3____] continues to be a reliable source.',
                'word_bank': ['solar panels', 'wind turbines', 'hydroelectric power', 'nuclear energy', 'fossil fuels']
            }
        },
        # Q9: Sentence Completion Reading
        {
            'type': 'sentence_completion_reading',
            'payload': {
                'prompt': 'Complete the sentences below (max 3 words per answer)',
                'max_words': 3,
                'sentences': [
                    'Renewable energy has grown [____1____].',
                    'The industry has made [____2____].'
                ]
            }
        },
        # Q10: Table Completion Reading
        {
            'type': 'table_completion_reading',
            'payload': {
                'prompt': 'Complete the table below (max 2 words per answer)',
                'max_words': 2,
                'headers': ['Energy Type', 'Main Advantage'],
                'rows': [
                    {'cells': ['Solar', '[____1____]']},
                    {'cells': ['Wind', '[____2____]']},
                    {'cells': ['Hydro', '[____3____]']}
                ]
            }
        },
        # Q11: Flowchart Completion Reading
        {
            'type': 'flowchart_completion_reading',
            'payload': {
                'prompt': 'Complete the flowchart below (max 2 words per answer)',
                'max_words': 2,
                'flowchart': '''┌─────────────────────┐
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
└─────────────────────┘'''
            }
        },
        # Q12: Short Answer
        {
            'type': 'short_answer',
            'payload': {
                'prompt': 'Answer the question below (max 2 words)',
                'text': 'What was the main finding?',
                'max_words': 2,
                'answer_key': 'cost reduction'
            }
        }
    ]
    
    for idx, q_data in enumerate(reading_questions, 1):
        q_id = generate_id('q')
        cursor.execute('''
            INSERT INTO questions (id, section_id, track_id, question_number, type, payload, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (q_id, reading_section_id, reading_track_id, idx, q_data['type'], json.dumps(q_data['payload']), now))
        print(f"  ✅ Q{idx}: {q_data['type']}")
    
    # ========================================
    # DEMO WRITING TRACK
    # ========================================
    writing_track_id = generate_id('track')
    print(f"\n📝 Creating: Demo Writing Test - All Types (ID: {writing_track_id})")

    cursor.execute('''
        INSERT INTO tracks (id, title, type, description, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        writing_track_id,
        'Demo Writing Test - All Types',
        'writing',
        'Demonstration of both writing task types',
        now,
        now
    ))

    # Create section for writing track
    writing_section_id = generate_id('section')
    cursor.execute('''
        INSERT INTO sections (id, track_id, section_number, title, description, question_count, duration_minutes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        writing_section_id,
        writing_track_id,
        1,
        'Writing Section',
        'Both writing task types',
        2,
        60,
        now
    ))
    
    writing_questions = [
        # Q1: Writing Task 1
        {
            'type': 'writing_task1',
            'payload': {
                'prompt': 'The chart shows the percentage of households with internet access from 2010 to 2020. Summarize the information by selecting and reporting the main features.',
                'min_words': 150,
                'time_limit': 20
            }
        },
        # Q2: Writing Task 2
        {
            'type': 'writing_task2',
            'payload': {
                'prompt': 'Some people believe that technology has improved education, while others think it has made learning more difficult. Discuss both views and give your own opinion.',
                'min_words': 250,
                'time_limit': 40
            }
        }
    ]
    
    for idx, q_data in enumerate(writing_questions, 1):
        q_id = generate_id('q')
        cursor.execute('''
            INSERT INTO questions (id, section_id, track_id, question_number, type, payload, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (q_id, writing_section_id, writing_track_id, idx, q_data['type'], json.dumps(q_data['payload']), now))
        print(f"  ✅ Q{idx}: {q_data['type']}")
    
    conn.commit()
    conn.close()
    
    print()
    print("=" * 100)
    print("✅ COMPLETE! Created 3 new demo tracks with 24 questions")
    print("=" * 100)
    print()
    print("Summary:")
    print(f"  - Demo Listening Test: 10 questions")
    print(f"  - Demo Reading Test: 12 questions")
    print(f"  - Demo Writing Test: 2 questions")
    print()
    print("Next steps:")
    print("  1. Restart backend server")
    print("  2. Clear browser cache (Ctrl+Shift+R)")
    print("  3. Test all demo exams")

if __name__ == '__main__':
    recreate_demo_tracks()

