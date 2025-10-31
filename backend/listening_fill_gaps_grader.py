"""
Grading service for Listening Fill in the Gaps questions
Handles automatic grading and result calculation
"""

import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ListeningFillGapsGrader:
    """Service for grading Listening Fill in the Gaps answers"""
    
    def __init__(self, db):
        """Initialize grader with database connection"""
        self.db = db
    
    def grade_single_answer(self,
                           student_answer: Dict[str, str],
                           correct_answer: Dict[str, str],
                           case_sensitive: bool = False,
                           trim_whitespace: bool = True) -> Dict:
        """
        Grade a single Listening Fill in the Gaps answer
        
        Args:
            student_answer: Dict of gap_id -> student_text
            correct_answer: Dict of gap_id -> expected_text
            case_sensitive: Whether to do case-sensitive comparison
            trim_whitespace: Whether to trim whitespace
        
        Returns:
            Dict with grading details
        """
        try:
            correct_count = 0
            total_gaps = len(correct_answer)
            gap_results = []
            
            for gap_id, expected in correct_answer.items():
                student_text = student_answer.get(gap_id, '')
                
                # Process text
                if trim_whitespace:
                    student_text = student_text.strip()
                    expected = expected.strip()
                
                if not case_sensitive:
                    student_text = student_text.lower()
                    expected = expected.lower()
                
                # Check if correct
                is_correct = student_text == expected
                if is_correct:
                    correct_count += 1
                
                gap_results.append({
                    'gap_id': gap_id,
                    'student_answer': student_text,
                    'expected_answer': expected,
                    'is_correct': is_correct
                })
            
            # Calculate marks (1 mark per gap)
            marks_obtained = correct_count
            marks_total = total_gaps
            percentage = (correct_count / total_gaps * 100) if total_gaps > 0 else 0
            
            return {
                'is_correct': correct_count == total_gaps,
                'marks_obtained': marks_obtained,
                'marks_total': marks_total,
                'percentage': round(percentage, 2),
                'correct_count': correct_count,
                'total_gaps': total_gaps,
                'gap_results': gap_results
            }
        
        except Exception as e:
            logger.error(f"Error grading answer: {e}")
            raise
    
    def grade_submission(self, submission_id: str) -> Dict:
        """
        Grade all answers in a submission
        
        Args:
            submission_id: Submission ID
        
        Returns:
            Submission grading results
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Get all answers for submission
            cursor.execute('''
                SELECT * FROM submission_answers 
                WHERE submission_id = ?
                ORDER BY question_number
            ''', (submission_id,))
            
            answers = cursor.fetchall()
            
            if not answers:
                conn.close()
                return {
                    'submission_id': submission_id,
                    'total_questions': 0,
                    'total_marks': 0,
                    'obtained_marks': 0,
                    'percentage': 0,
                    'status': 'no_answers'
                }
            
            total_marks = 0
            obtained_marks = 0
            question_results = []
            
            for answer in answers:
                student_answer = json.loads(answer['student_answer'])
                correct_answer = json.loads(answer['correct_answer']) if answer['correct_answer'] else {}
                
                # Grade this answer
                grading_result = self.grade_single_answer(student_answer, correct_answer)
                
                # Update answer in database
                cursor.execute('''
                    UPDATE submission_answers
                    SET is_correct = ?,
                        marks_obtained = ?,
                        marks_total = ?
                    WHERE id = ?
                ''', (
                    grading_result['is_correct'],
                    grading_result['marks_obtained'],
                    grading_result['marks_total'],
                    answer['id']
                ))
                
                total_marks += grading_result['marks_total']
                obtained_marks += grading_result['marks_obtained']
                
                question_results.append({
                    'question_id': answer['question_id'],
                    'question_number': answer['question_number'],
                    'is_correct': grading_result['is_correct'],
                    'marks_obtained': grading_result['marks_obtained'],
                    'marks_total': grading_result['marks_total'],
                    'percentage': grading_result['percentage']
                })
            
            # Calculate overall percentage
            overall_percentage = (obtained_marks / total_marks * 100) if total_marks > 0 else 0
            
            # Update submission
            cursor.execute('''
                UPDATE submissions
                SET total_marks = ?,
                    obtained_marks = ?,
                    percentage = ?,
                    status = 'graded',
                    completed_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (
                total_marks,
                obtained_marks,
                round(overall_percentage, 2),
                submission_id
            ))
            
            conn.commit()
            conn.close()
            
            return {
                'submission_id': submission_id,
                'total_questions': len(question_results),
                'total_marks': total_marks,
                'obtained_marks': obtained_marks,
                'percentage': round(overall_percentage, 2),
                'status': 'graded',
                'question_results': question_results
            }
        
        except Exception as e:
            logger.error(f"Error grading submission: {e}")
            raise
    
    def get_submission_results(self, submission_id: str) -> Dict:
        """
        Get grading results for a submission
        
        Args:
            submission_id: Submission ID
        
        Returns:
            Submission results
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Get submission
            cursor.execute('SELECT * FROM submissions WHERE id = ?', (submission_id,))
            submission = cursor.fetchone()
            
            if not submission:
                conn.close()
                return None
            
            # Get all answers
            cursor.execute('''
                SELECT * FROM submission_answers 
                WHERE submission_id = ?
                ORDER BY question_number
            ''', (submission_id,))
            
            answers = cursor.fetchall()
            conn.close()
            
            answer_results = []
            for answer in answers:
                answer_results.append({
                    'question_id': answer['question_id'],
                    'question_number': answer['question_number'],
                    'student_answer': json.loads(answer['student_answer']),
                    'correct_answer': json.loads(answer['correct_answer']) if answer['correct_answer'] else None,
                    'is_correct': answer['is_correct'],
                    'marks_obtained': answer['marks_obtained'],
                    'marks_total': answer['marks_total']
                })
            
            return {
                'submission_id': submission_id,
                'student_id': submission['student_id'],
                'track_id': submission['track_id'],
                'status': submission['status'],
                'started_at': submission['started_at'],
                'completed_at': submission['completed_at'],
                'total_marks': submission['total_marks'],
                'obtained_marks': submission['obtained_marks'],
                'percentage': submission['percentage'],
                'answers': answer_results
            }
        
        except Exception as e:
            logger.error(f"Error getting results: {e}")
            raise
    
    def get_student_statistics(self, student_id: str, track_id: Optional[str] = None) -> Dict:
        """
        Get statistics for a student
        
        Args:
            student_id: Student ID
            track_id: Optional track ID to filter by
        
        Returns:
            Student statistics
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Get submissions
            if track_id:
                cursor.execute('''
                    SELECT * FROM submissions 
                    WHERE student_id = ? AND track_id = ?
                    ORDER BY completed_at DESC
                ''', (student_id, track_id))
            else:
                cursor.execute('''
                    SELECT * FROM submissions 
                    WHERE student_id = ?
                    ORDER BY completed_at DESC
                ''', (student_id,))
            
            submissions = cursor.fetchall()
            conn.close()
            
            if not submissions:
                return {
                    'student_id': student_id,
                    'total_submissions': 0,
                    'average_percentage': 0,
                    'best_percentage': 0,
                    'worst_percentage': 0,
                    'submissions': []
                }
            
            percentages = []
            submission_results = []
            
            for submission in submissions:
                percentage = submission['percentage']
                percentages.append(percentage)
                
                submission_results.append({
                    'submission_id': submission['id'],
                    'track_id': submission['track_id'],
                    'completed_at': submission['completed_at'],
                    'total_marks': submission['total_marks'],
                    'obtained_marks': submission['obtained_marks'],
                    'percentage': percentage
                })
            
            average_percentage = sum(percentages) / len(percentages)
            
            return {
                'student_id': student_id,
                'total_submissions': len(submissions),
                'average_percentage': round(average_percentage, 2),
                'best_percentage': max(percentages),
                'worst_percentage': min(percentages),
                'submissions': submission_results
            }
        
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            raise

