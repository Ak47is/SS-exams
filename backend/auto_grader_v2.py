"""
Auto-Grader V2 - Separate Tables Architecture
Grading logic using new question structure
Supports all 24 question types
"""

import re
from typing import Dict, Any, Tuple, List
from difflib import SequenceMatcher
import logging

logger = logging.getLogger(__name__)


class AutoGraderV2:
    """Auto-grader for separate tables architecture"""

    SIMILARITY_THRESHOLD = 0.85

    @staticmethod
    def grade_question(
        question: Dict[str, Any],
        user_answer: Any
    ) -> Tuple[bool, float, str]:
        """
        Grade a question answer

        Args:
            question: Complete question dict with type-specific data
            user_answer: Student's answer

        Returns:
            (is_correct, score, feedback)
        """
        question_type = question['type']

        # Route to appropriate grader based on type
        if question_type in ['mcq_single', 'mcq_single_reading']:
            return AutoGraderV2._grade_mcq_single(question, user_answer)

        elif question_type in ['mcq_multiple', 'mcq_multiple_reading']:
            return AutoGraderV2._grade_mcq_multiple(question, user_answer)

        elif question_type == 'true_false_ng':
            return AutoGraderV2._grade_true_false(question, user_answer)

        elif question_type in ['sentence_completion', 'sentence_completion_reading',
                               'fill_gaps', 'fill_gaps_short', 'short_answer']:
            return AutoGraderV2._grade_text_input(question, user_answer)

        elif question_type in ['form_completion', 'table_completion', 'table_completion_reading',
                               'flowchart_completion', 'flowchart_completion_reading',
                               'note_completion', 'summary_completion']:
            return AutoGraderV2._grade_multi_field(question, user_answer)

        elif question_type in ['matching', 'matching_headings', 'matching_features', 'matching_endings']:
            return AutoGraderV2._grade_matching(question, user_answer)

        elif question_type in ['writing_task1', 'writing_task2']:
            return AutoGraderV2._grade_writing(question, user_answer)

        elif question_type == 'map_labelling':
            return AutoGraderV2._grade_map(question, user_answer)

        else:
            logger.warning(f"Unknown question type for grading: {question_type}")
            return False, 0.0, "Question type not supported for auto-grading"

    # ============================================
    # MCQ GRADING
    # ============================================

    @staticmethod
    def _grade_mcq_single(question: Dict, user_answer: str) -> Tuple[bool, float, str]:
        """Grade single choice MCQ"""
        if 'mcq_data' not in question:
            return False, 0.0, "Invalid question data"

        correct_answer = question['mcq_data'].get('correct_answer_single', '')

        if not user_answer:
            return False, 0.0, "No answer provided"

        is_correct = str(user_answer).upper() == str(correct_answer).upper()
        score = 1.0 if is_correct else 0.0
        feedback = "Correct!" if is_correct else f"Incorrect. Correct answer: {correct_answer}"

        return is_correct, score, feedback

    @staticmethod
    def _grade_mcq_multiple(question: Dict, user_answers: Any) -> Tuple[bool, float, str]:
        """Grade multiple choice MCQ"""
        if 'mcq_data' not in question:
            return False, 0.0, "Invalid question data"

        correct_answers_str = question['mcq_data'].get('correct_answers_multiple', '')
        correct_answers = set(a.strip().upper() for a in correct_answers_str.split(',') if a.strip())

        # Handle different user answer formats
        if isinstance(user_answers, str):
            user_answers_set = set(a.strip().upper() for a in user_answers.split(',') if a.strip())
        elif isinstance(user_answers, list):
            user_answers_set = set(str(a).upper() for a in user_answers)
        else:
            return False, 0.0, "Invalid answer format"

        if not user_answers_set:
            return False, 0.0, "No answers provided"

        # Partial credit: correct answers / total correct answers
        correct_count = len(user_answers_set & correct_answers)
        total_correct = len(correct_answers)

        score = correct_count / total_correct if total_correct > 0 else 0.0
        is_correct = user_answers_set == correct_answers

        feedback = "Correct!" if is_correct else f"Partial credit: {correct_count}/{total_correct} correct"

        return is_correct, score, feedback

    # ============================================
    # TRUE/FALSE GRADING
    # ============================================

    @staticmethod
    def _grade_true_false(question: Dict, user_answer: str) -> Tuple[bool, float, str]:
        """Grade True/False/Not Given"""
        if 'true_false_data' not in question:
            return False, 0.0, "Invalid question data"

        correct_answer = question['true_false_data'].get('correct_answer', '')

        if not user_answer:
            return False, 0.0, "No answer provided"

        # Normalize answers
        user_ans = str(user_answer).upper().strip().replace(' ', '_')
        correct_ans = str(correct_answer).upper().strip().replace(' ', '_')

        # Handle variations
        variations = {
            'TRUE': ['TRUE', 'T', 'YES'],
            'FALSE': ['FALSE', 'F', 'NO'],
            'NOT_GIVEN': ['NOT_GIVEN', 'NG', 'NOTGIVEN', 'NOT GIVEN']
        }

        user_normalized = None
        correct_normalized = None

        for key, vals in variations.items():
            if user_ans in vals:
                user_normalized = key
            if correct_ans in vals:
                correct_normalized = key

        is_correct = user_normalized == correct_normalized
        score = 1.0 if is_correct else 0.0
        feedback = "Correct!" if is_correct else f"Incorrect. Correct answer: {correct_answer}"

        return is_correct, score, feedback

    # ============================================
    # TEXT INPUT GRADING
    # ============================================

    @staticmethod
    def _grade_text_input(question: Dict, user_answer: str) -> Tuple[bool, float, str]:
        """Grade single text input question"""
        if 'text_input_data' not in question:
            return False, 0.0, "Invalid question data"

        fields = question['text_input_data'].get('fields', [])
        if not fields:
            return False, 0.0, "No answer key found"

        # For single field questions
        field = fields[0]
        correct_answer = field.get('answer', '')
        acceptable_answers = field.get('acceptable_answers', [])

        if not user_answer:
            return False, 0.0, "No answer provided"

        user_ans = str(user_answer).strip().lower()
        correct_ans = str(correct_answer).strip().lower()

        # Check exact match
        if user_ans == correct_ans:
            return True, 1.0, "Correct!"

        # Check acceptable answers
        for acceptable in acceptable_answers:
            if user_ans == str(acceptable).strip().lower():
                return True, 1.0, "Correct!"

        # Check fuzzy match
        similarity = AutoGraderV2._calculate_similarity(user_ans, correct_ans)
        if similarity >= AutoGraderV2.SIMILARITY_THRESHOLD:
            return True, 1.0, "Correct!"

        return False, 0.0, f"Incorrect. Expected: {correct_answer}"

    @staticmethod
    def _grade_multi_field(question: Dict, user_answers: Dict) -> Tuple[bool, float, str]:
        """Grade multi-field questions (forms, tables, etc.)"""
        if 'text_input_data' not in question:
            return False, 0.0, "Invalid question data"

        fields = question['text_input_data'].get('fields', [])
        if not fields:
            return False, 0.0, "No answer key found"

        if not isinstance(user_answers, dict):
            return False, 0.0, "Invalid answer format"

        total_fields = len(fields)
        correct_count = 0

        for i, field in enumerate(fields):
            field_id = str(i + 1)
            user_answer = user_answers.get(field_id, '').strip().lower()
            correct_answer = field.get('answer', '').strip().lower()
            acceptable_answers = [a.strip().lower() for a in field.get('acceptable_answers', [])]

            # Check if correct
            if user_answer == correct_answer or user_answer in acceptable_answers:
                correct_count += 1
            else:
                # Check fuzzy match
                similarity = AutoGraderV2._calculate_similarity(user_answer, correct_answer)
                if similarity >= AutoGraderV2.SIMILARITY_THRESHOLD:
                    correct_count += 1

        score = correct_count / total_fields if total_fields > 0 else 0.0
        is_correct = correct_count == total_fields

        feedback = "Correct!" if is_correct else f"Partial credit: {correct_count}/{total_fields} correct"

        return is_correct, score, feedback

    # ============================================
    # MATCHING GRADING
    # ============================================

    @staticmethod
    def _grade_matching(question: Dict, user_matches: Dict) -> Tuple[bool, float, str]:
        """Grade matching questions"""
        if 'matching_data' not in question:
            return False, 0.0, "Invalid question data"

        correct_matches = question['matching_data'].get('correct_matches', {})

        if not isinstance(user_matches, dict):
            return False, 0.0, "Invalid answer format"

        total_items = len(correct_matches)
        correct_count = 0

        for item_id, correct_option in correct_matches.items():
            user_option = user_matches.get(item_id, '')
            if str(user_option).upper() == str(correct_option).upper():
                correct_count += 1

        score = correct_count / total_items if total_items > 0 else 0.0
        is_correct = correct_count == total_items

        feedback = "Correct!" if is_correct else f"Partial credit: {correct_count}/{total_items} correct"

        return is_correct, score, feedback

    # ============================================
    # WRITING GRADING
    # ============================================

    @staticmethod
    def _grade_writing(question: Dict, user_answer: str) -> Tuple[bool, float, str]:
        """Grade writing task (manual grading required)"""
        if not user_answer:
            return False, 0.0, "No answer provided"

        # Basic validation only
        word_count = len(user_answer.split())
        min_words = question.get('writing_data', {}).get('min_words', 150)
        max_words = question.get('writing_data', {}).get('max_words', 250)

        if word_count < min_words:
            return False, 0.0, f"Word count too low: {word_count}/{min_words}"

        # Writing tasks require manual grading
        return False, 0.0, "Requires manual grading"

    # ============================================
    # MAP LABELLING GRADING
    # ============================================

    @staticmethod
    def _grade_map(question: Dict, user_labels: Dict) -> Tuple[bool, float, str]:
        """Grade map labelling question"""
        if 'map_data' not in question:
            return False, 0.0, "Invalid question data"

        labels = question['map_data'].get('labels', [])

        if not isinstance(user_labels, dict):
            return False, 0.0, "Invalid answer format"

        total_labels = len(labels)
        correct_count = 0

        for label in labels:
            label_id = label.get('id')
            correct_answer = label.get('answer', '').strip().lower()
            acceptable_answers = [a.strip().lower() for a in label.get('acceptable_answers', [])]

            user_answer = user_labels.get(label_id, '').strip().lower()

            if user_answer == correct_answer or user_answer in acceptable_answers:
                correct_count += 1
            else:
                # Check fuzzy match
                similarity = AutoGraderV2._calculate_similarity(user_answer, correct_answer)
                if similarity >= AutoGraderV2.SIMILARITY_THRESHOLD:
                    correct_count += 1

        score = correct_count / total_labels if total_labels > 0 else 0.0
        is_correct = correct_count == total_labels

        feedback = "Correct!" if is_correct else f"Partial credit: {correct_count}/{total_labels} correct"

        return is_correct, score, feedback

    # ============================================
    # HELPER METHODS
    # ============================================

    @staticmethod
    def _calculate_similarity(str1: str, str2: str) -> float:
        """Calculate similarity between two strings"""
        return SequenceMatcher(None, str1, str2).ratio()

    @staticmethod
    def _normalize_text(text: str) -> str:
        """Normalize text for comparison"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text)
        return text.strip().lower()

