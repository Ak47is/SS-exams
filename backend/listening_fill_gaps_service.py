"""
Service for handling Listening Fill in the Gaps questions
Manages question storage, retrieval, and auto-grading
"""

import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class ListeningFillGapsService:
    """Service for Listening Fill in the Gaps questions"""
    
    def __init__(self, db):
        """Initialize service with database connection"""
        self.db = db
    
    def create_question(self, 
                       section_id: str,
                       track_id: str,
                       question_number: int,
                       audio_url: str,
                       gaps: List[Dict],
                       table_data: List[Dict],
                       instructions: str = "",
                       marks: int = 7,
                       difficulty: str = "intermediate",
                       metadata: Optional[Dict] = None) -> Dict:
        """
        Create a new Listening Fill in the Gaps question
        
        Args:
            section_id: Section ID
            track_id: Track ID
            question_number: Question number in section
            audio_url: URL to audio file
            gaps: List of gap objects with id, gapNumber, maxLength, expectedAnswer
            table_data: Table structure with headers and cells
            instructions: Question instructions
            marks: Total marks for question
            difficulty: Difficulty level (easy, intermediate, hard)
            metadata: Additional metadata
        
        Returns:
            Created question object
        """
        try:
            question_id = f"listening-fill-gaps-{str(uuid.uuid4())[:8]}"
            
            payload = {
                "audioUrl": audio_url,
                "instructions": instructions,
                "gaps": gaps,
                "tableData": table_data
            }
            
            question_data = {
                'id': question_id,
                'section_id': section_id,
                'track_id': track_id,
                'question_number': question_number,
                'type': 'listening_fill_in_gaps',
                'payload': json.dumps(payload),
                'marks': marks,
                'difficulty': difficulty,
                'metadata': json.dumps(metadata or {})
            }
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO questions 
                (id, section_id, track_id, question_number, type, payload, marks, difficulty, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                question_data['id'],
                question_data['section_id'],
                question_data['track_id'],
                question_data['question_number'],
                question_data['type'],
                question_data['payload'],
                question_data['marks'],
                question_data['difficulty'],
                question_data['metadata']
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Created question: {question_id}")
            return {
                'id': question_id,
                'type': 'listening_fill_in_gaps',
                'marks': marks,
                'payload': payload
            }
        
        except Exception as e:
            logger.error(f"Error creating question: {e}")
            raise
    
    def get_question(self, question_id: str) -> Optional[Dict]:
        """
        Get question by ID
        
        Args:
            question_id: Question ID
        
        Returns:
            Question object or None
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM questions WHERE id = ?', (question_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'id': row['id'],
                    'section_id': row['section_id'],
                    'track_id': row['track_id'],
                    'question_number': row['question_number'],
                    'type': row['type'],
                    'payload': json.loads(row['payload']),
                    'marks': row['marks'],
                    'difficulty': row['difficulty'],
                    'metadata': json.loads(row['metadata']) if row['metadata'] else {}
                }
            return None
        
        except Exception as e:
            logger.error(f"Error getting question: {e}")
            raise
    
    def get_questions_by_section(self, section_id: str) -> List[Dict]:
        """
        Get all questions in a section
        
        Args:
            section_id: Section ID
        
        Returns:
            List of questions
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT * FROM questions WHERE section_id = ? ORDER BY question_number',
                (section_id,)
            )
            rows = cursor.fetchall()
            conn.close()
            
            questions = []
            for row in rows:
                questions.append({
                    'id': row['id'],
                    'section_id': row['section_id'],
                    'track_id': row['track_id'],
                    'question_number': row['question_number'],
                    'type': row['type'],
                    'payload': json.loads(row['payload']),
                    'marks': row['marks'],
                    'difficulty': row['difficulty']
                })
            
            return questions
        
        except Exception as e:
            logger.error(f"Error getting questions: {e}")
            raise
    
    def save_student_answer(self,
                           submission_id: str,
                           question_id: str,
                           question_number: int,
                           student_answer: Dict[str, str]) -> Dict:
        """
        Save student's answer
        
        Args:
            submission_id: Submission ID
            question_id: Question ID
            question_number: Question number
            student_answer: Dict of gap_id -> student_text
        
        Returns:
            Saved answer object
        """
        try:
            answer_id = str(uuid.uuid4())
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO submission_answers
                (id, submission_id, question_id, question_number, question_type, student_answer)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                answer_id,
                submission_id,
                question_id,
                question_number,
                'listening_fill_in_gaps',
                json.dumps(student_answer)
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Saved answer: {answer_id}")
            return {
                'id': answer_id,
                'submission_id': submission_id,
                'question_id': question_id,
                'student_answer': student_answer
            }
        
        except Exception as e:
            logger.error(f"Error saving answer: {e}")
            raise
    
    def grade_answer(self,
                    student_answer: Dict[str, str],
                    correct_answer: Dict[str, str]) -> Dict:
        """
        Grade a Listening Fill in the Gaps answer
        
        Args:
            student_answer: Dict of gap_id -> student_text
            correct_answer: Dict of gap_id -> expected_text
        
        Returns:
            Grading result with is_correct and marks_obtained
        """
        try:
            correct_count = 0
            total_gaps = len(correct_answer)
            
            for gap_id, expected in correct_answer.items():
                student_text = student_answer.get(gap_id, '').strip().lower()
                expected_text = expected.strip().lower()
                
                if student_text == expected_text:
                    correct_count += 1
            
            marks_obtained = correct_count
            is_correct = correct_count == total_gaps
            percentage = (correct_count / total_gaps * 100) if total_gaps > 0 else 0
            
            return {
                'is_correct': is_correct,
                'marks_obtained': marks_obtained,
                'marks_total': total_gaps,
                'percentage': percentage,
                'correct_count': correct_count,
                'total_gaps': total_gaps
            }
        
        except Exception as e:
            logger.error(f"Error grading answer: {e}")
            raise
    
    def get_submission_answers(self, submission_id: str) -> List[Dict]:
        """
        Get all answers for a submission
        
        Args:
            submission_id: Submission ID
        
        Returns:
            List of answers
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT * FROM submission_answers WHERE submission_id = ?',
                (submission_id,)
            )
            rows = cursor.fetchall()
            conn.close()
            
            answers = []
            for row in rows:
                answers.append({
                    'id': row['id'],
                    'question_id': row['question_id'],
                    'question_number': row['question_number'],
                    'student_answer': json.loads(row['student_answer']),
                    'correct_answer': json.loads(row['correct_answer']) if row['correct_answer'] else None,
                    'is_correct': row['is_correct'],
                    'marks_obtained': row['marks_obtained'],
                    'marks_total': row['marks_total']
                })
            
            return answers
        
        except Exception as e:
            logger.error(f"Error getting answers: {e}")
            raise
    
    def update_answer_with_grading(self,
                                  answer_id: str,
                                  correct_answer: Dict[str, str],
                                  grading_result: Dict) -> Dict:
        """
        Update answer with grading results
        
        Args:
            answer_id: Answer ID
            correct_answer: Correct answer dict
            grading_result: Grading result from grade_answer()
        
        Returns:
            Updated answer object
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE submission_answers
                SET correct_answer = ?,
                    is_correct = ?,
                    marks_obtained = ?,
                    marks_total = ?
                WHERE id = ?
            ''', (
                json.dumps(correct_answer),
                grading_result['is_correct'],
                grading_result['marks_obtained'],
                grading_result['marks_total'],
                answer_id
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Updated answer with grading: {answer_id}")
            return {
                'id': answer_id,
                'is_correct': grading_result['is_correct'],
                'marks_obtained': grading_result['marks_obtained'],
                'marks_total': grading_result['marks_total']
            }
        
        except Exception as e:
            logger.error(f"Error updating answer: {e}")
            raise

