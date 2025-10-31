import sqlite3

conn = sqlite3.connect('data/ielts.db')
cursor = conn.cursor()

# Delete the old demo test
track_id = '7333a616-30f2-45b4-a2c9-54bdd0fae6ef'
cursor.execute('DELETE FROM questions WHERE track_id = ?', (track_id,))
cursor.execute('DELETE FROM sections WHERE track_id = ?', (track_id,))
cursor.execute('DELETE FROM tracks WHERE id = ?', (track_id,))

conn.commit()
conn.close()

print("✓ Old demo test deleted")

