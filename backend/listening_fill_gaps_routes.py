"""
API routes for Listening Fill in the Gaps questions
"""

from flask import Blueprint, request, jsonify
from listening_fill_gaps_service import ListeningFillGapsService
from database import Database
import logging

logger = logging.getLogger(__name__)

# Create blueprint
listening_fill_gaps_bp = Blueprint('listening_fill_gaps', __name__, url_prefix='/api/listening-fill-gaps')

# Initialize database and service
db = Database()
service = ListeningFillGapsService(db)


@listening_fill_gaps_bp.route('/questions', methods=['POST'])
def create_question():
    """Create a new Listening Fill in the Gaps question"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['section_id', 'track_id', 'question_number', 'audio_url', 'gaps', 'table_data']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        question = service.create_question(
            section_id=data['section_id'],
            track_id=data['track_id'],
            question_number=data['question_number'],
            audio_url=data['audio_url'],
            gaps=data['gaps'],
            table_data=data['table_data'],
            instructions=data.get('instructions', ''),
            marks=data.get('marks', 7),
            difficulty=data.get('difficulty', 'intermediate'),
            metadata=data.get('metadata')
        )
        
        return jsonify(question), 201
    
    except Exception as e:
        logger.error(f"Error creating question: {e}")
        return jsonify({'error': str(e)}), 500


@listening_fill_gaps_bp.route('/questions/<question_id>', methods=['GET'])
def get_question(question_id):
    """Get a question by ID"""
    try:
        question = service.get_question(question_id)
        
        if not question:
            return jsonify({'error': 'Question not found'}), 404
        
        return jsonify(question), 200
    
    except Exception as e:
        logger.error(f"Error getting question: {e}")
        return jsonify({'error': str(e)}), 500


@listening_fill_gaps_bp.route('/sections/<section_id>/questions', methods=['GET'])
def get_section_questions(section_id):
    """Get all questions in a section"""
    try:
        questions = service.get_questions_by_section(section_id)
        return jsonify(questions), 200
    
    except Exception as e:
        logger.error(f"Error getting questions: {e}")
        return jsonify({'error': str(e)}), 500


@listening_fill_gaps_bp.route('/submissions/<submission_id>/answers', methods=['POST'])
def save_answer(submission_id):
    """Save a student's answer"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['question_id', 'question_number', 'student_answer']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        answer = service.save_student_answer(
            submission_id=submission_id,
            question_id=data['question_id'],
            question_number=data['question_number'],
            student_answer=data['student_answer']
        )
        
        return jsonify(answer), 201
    
    except Exception as e:
        logger.error(f"Error saving answer: {e}")
        return jsonify({'error': str(e)}), 500


@listening_fill_gaps_bp.route('/submissions/<submission_id>/answers', methods=['GET'])
def get_submission_answers(submission_id):
    """Get all answers for a submission"""
    try:
        answers = service.get_submission_answers(submission_id)
        return jsonify(answers), 200
    
    except Exception as e:
        logger.error(f"Error getting answers: {e}")
        return jsonify({'error': str(e)}), 500


@listening_fill_gaps_bp.route('/grade', methods=['POST'])
def grade_answer():
    """Grade a Listening Fill in the Gaps answer"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'student_answer' not in data or 'correct_answer' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
        
        grading_result = service.grade_answer(
            student_answer=data['student_answer'],
            correct_answer=data['correct_answer']
        )
        
        return jsonify(grading_result), 200
    
    except Exception as e:
        logger.error(f"Error grading answer: {e}")
        return jsonify({'error': str(e)}), 500


@listening_fill_gaps_bp.route('/answers/<answer_id>/grade', methods=['PUT'])
def update_answer_with_grading(answer_id):
    """Update answer with grading results"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'correct_answer' not in data or 'grading_result' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
        
        updated_answer = service.update_answer_with_grading(
            answer_id=answer_id,
            correct_answer=data['correct_answer'],
            grading_result=data['grading_result']
        )
        
        return jsonify(updated_answer), 200
    
    except Exception as e:
        logger.error(f"Error updating answer: {e}")
        return jsonify({'error': str(e)}), 500


@listening_fill_gaps_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'listening_fill_gaps',
        'version': '1.0'
    }), 200

