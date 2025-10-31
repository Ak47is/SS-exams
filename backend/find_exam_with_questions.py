"""Find which exam has questions"""
import requests

BASE_URL = 'http://localhost:8000'

# Get all exams
response = requests.get(f'{BASE_URL}/api/exams')
exams = response.json()

print('Exams with question counts:')
print('=' * 80)

for exam in exams:
    exam_id = exam['id']
    # Get sections
    response = requests.get(f'{BASE_URL}/api/exams/{exam_id}/sections')
    sections = response.json()
    
    total_questions = 0
    for section in sections:
        questions = section.get('questions', [])
        total_questions += len(questions)
    
    title = exam.get('title', 'Unknown')
    if total_questions > 0:
        print(f'✅ {title}: {total_questions} questions')
        print(f'   ID: {exam_id}')
        print()

