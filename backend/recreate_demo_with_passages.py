import sqlite3

conn = sqlite3.connect('data/ielts.db')
cursor = conn.cursor()

# Delete the old demo test
cursor.execute('SELECT id FROM tracks WHERE title LIKE "%Reading Demo%"')
track = cursor.fetchone()

if track:
    track_id = track[0]
    print(f'Deleting old demo test: {track_id}')
    
    # Delete questions
    cursor.execute('DELETE FROM questions WHERE track_id = ?', (track_id,))
    deleted_questions = cursor.rowcount
    
    # Delete sections
    cursor.execute('DELETE FROM sections WHERE track_id = ?', (track_id,))
    deleted_sections = cursor.rowcount
    
    # Delete track
    cursor.execute('DELETE FROM tracks WHERE id = ?', (track_id,))
    
    conn.commit()
    print(f'✓ Deleted {deleted_questions} questions')
    print(f'✓ Deleted {deleted_sections} sections')
    print(f'✓ Deleted track')
else:
    print('No demo test found')

conn.close()

# Now recreate the demo test
print('\nRecreating demo test with passages...')
import subprocess
result = subprocess.run(['python', 'create_comprehensive_reading_demo.py'], capture_output=True, text=True)
print(result.stdout)
if result.stderr:
    print('Errors:', result.stderr)

