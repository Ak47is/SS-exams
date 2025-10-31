"""
Question Service V2 - Separate Tables Architecture
Database CRUD operations for all 24 question types
Replaces JSON payload system with proper relational queries
"""

import json
import sqlite3
from typing import Dict, List, Any, Optional, Tuple
import logging
from database import db
from question_models_v2 import (
    QuestionBase, MCQQuestion, MCQQuestionData,
    TextInputQuestion, TextInputQuestionData, TextInputField,
    TrueFalseQuestion, TrueFalseQuestionData,
    MatchingQuestion, MatchingQuestionData, MatchingItem, MatchingOption,
    WritingQuestion, WritingQuestionData, WritingRubric,
    MapQuestion, MapQuestionData, MapLabel,
    get_question_model_for_type, get_table_name_for_type
)

logger = logging.getLogger(__name__)


class QuestionServiceV2:
    """Service for managing questions with separate tables"""

    # ============================================
    # CREATE OPERATIONS
    # ============================================

    @staticmethod
    def create_mcq_question(
        base_data: Dict[str, Any],
        mcq_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create MCQ question"""
        try:
            # Validate with Pydantic
            question = MCQQuestion(
                **base_data,
                mcq_data=MCQQuestionData(**mcq_data)
            )
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Insert base question
            cursor.execute('''
                INSERT INTO questions (
                    id, section_id, track_id, question_number, type,
                    prompt, instructions, marks, difficulty,
                    audio_url, image_url, passage, passage_id, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, question.section_id, question.track_id,
                question.question_number, question.type,
                question.prompt, question.instructions, question.marks, question.difficulty,
                question.audio_url, question.image_url, question.passage, question.passage_id,
                json.dumps(question.metadata)
            ))
            
            # Insert MCQ-specific data
            mcq = question.mcq_data
            cursor.execute('''
                INSERT INTO mcq_questions (
                    question_id, option_a, option_b, option_c, option_d, option_e, option_f,
                    correct_answer_single, correct_answers_multiple, num_required, context
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, mcq.option_a, mcq.option_b, mcq.option_c,
                mcq.option_d, mcq.option_e, mcq.option_f,
                mcq.correct_answer_single, mcq.correct_answers_multiple,
                mcq.num_required, mcq.context
            ))
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'question_id': question.id}
            
        except Exception as e:
            logger.error(f"Error creating MCQ question: {e}")
            return {'success': False, 'error': str(e)}

    @staticmethod
    def create_text_input_question(
        base_data: Dict[str, Any],
        text_input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create text input question"""
        try:
            # Validate with Pydantic
            question = TextInputQuestion(
                **base_data,
                text_input_data=TextInputQuestionData(**text_input_data)
            )
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Insert base question
            cursor.execute('''
                INSERT INTO questions (
                    id, section_id, track_id, question_number, type,
                    prompt, instructions, marks, difficulty,
                    audio_url, image_url, passage, passage_id, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, question.section_id, question.track_id,
                question.question_number, question.type,
                question.prompt, question.instructions, question.marks, question.difficulty,
                question.audio_url, question.image_url, question.passage, question.passage_id,
                json.dumps(question.metadata)
            ))
            
            # Insert text input data
            data = question.text_input_data
            
            # Prepare field data (up to 10 fields)
            field_values = []
            for i in range(10):
                if i < len(data.fields):
                    field = data.fields[i]
                    field_values.extend([
                        field.label,
                        field.answer,
                        json.dumps(field.acceptable_answers) if field.acceptable_answers else None
                    ])
                else:
                    field_values.extend([None, None, None])
            
            cursor.execute('''
                INSERT INTO text_input_questions (
                    question_id, max_words, min_words,
                    field_1_label, field_1_answer, field_1_acceptable_answers,
                    field_2_label, field_2_answer, field_2_acceptable_answers,
                    field_3_label, field_3_answer, field_3_acceptable_answers,
                    field_4_label, field_4_answer, field_4_acceptable_answers,
                    field_5_label, field_5_answer, field_5_acceptable_answers,
                    field_6_label, field_6_answer, field_6_acceptable_answers,
                    field_7_label, field_7_answer, field_7_acceptable_answers,
                    field_8_label, field_8_answer, field_8_acceptable_answers,
                    field_9_label, field_9_answer, field_9_acceptable_answers,
                    field_10_label, field_10_answer, field_10_acceptable_answers,
                    layout_type, layout_data
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, data.max_words, data.min_words,
                *field_values,
                data.layout_type,
                json.dumps(data.layout_data) if data.layout_data else None
            ))
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'question_id': question.id}
            
        except Exception as e:
            logger.error(f"Error creating text input question: {e}")
            return {'success': False, 'error': str(e)}

    @staticmethod
    def create_true_false_question(
        base_data: Dict[str, Any],
        true_false_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create True/False/Not Given question"""
        try:
            question = TrueFalseQuestion(
                **base_data,
                true_false_data=TrueFalseQuestionData(**true_false_data)
            )
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Insert base question
            cursor.execute('''
                INSERT INTO questions (
                    id, section_id, track_id, question_number, type,
                    prompt, instructions, marks, difficulty,
                    audio_url, image_url, passage, passage_id, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, question.section_id, question.track_id,
                question.question_number, question.type,
                question.prompt, question.instructions, question.marks, question.difficulty,
                question.audio_url, question.image_url, question.passage, question.passage_id,
                json.dumps(question.metadata)
            ))
            
            # Insert True/False data
            data = question.true_false_data
            cursor.execute('''
                INSERT INTO true_false_questions (
                    question_id, statement, correct_answer, explanation
                ) VALUES (%s, %s, %s, %s)
            ''', (question.id, data.statement, data.correct_answer, data.explanation))
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'question_id': question.id}
            
        except Exception as e:
            logger.error(f"Error creating true/false question: {e}")
            return {'success': False, 'error': str(e)}

    @staticmethod
    def create_matching_question(
        base_data: Dict[str, Any],
        matching_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create matching question"""
        try:
            question = MatchingQuestion(
                **base_data,
                matching_data=MatchingQuestionData(**matching_data)
            )
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Insert base question
            cursor.execute('''
                INSERT INTO questions (
                    id, section_id, track_id, question_number, type,
                    prompt, instructions, marks, difficulty,
                    audio_url, image_url, passage, passage_id, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, question.section_id, question.track_id,
                question.question_number, question.type,
                question.prompt, question.instructions, question.marks, question.difficulty,
                question.audio_url, question.image_url, question.passage, question.passage_id,
                json.dumps(question.metadata)
            ))
            
            # Insert matching data
            data = question.matching_data
            cursor.execute('''
                INSERT INTO matching_questions (
                    question_id, items, options, correct_matches, matching_type, allow_reuse
                ) VALUES (%s, %s, %s, %s, %s, %s)
            ''', (
                question.id,
                json.dumps([item.dict() for item in data.items]),
                json.dumps([opt.dict() for opt in data.options]),
                json.dumps(data.correct_matches),
                data.matching_type,
                data.allow_reuse
            ))
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'question_id': question.id}
            
        except Exception as e:
            logger.error(f"Error creating matching question: {e}")
            return {'success': False, 'error': str(e)}

    @staticmethod
    def create_writing_question(
        base_data: Dict[str, Any],
        writing_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create writing question"""
        try:
            question = WritingQuestion(
                **base_data,
                writing_data=WritingQuestionData(**writing_data)
            )
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Insert base question
            cursor.execute('''
                INSERT INTO questions (
                    id, section_id, track_id, question_number, type,
                    prompt, instructions, marks, difficulty,
                    audio_url, image_url, passage, passage_id, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, question.section_id, question.track_id,
                question.question_number, question.type,
                question.prompt, question.instructions, question.marks, question.difficulty,
                question.audio_url, question.image_url, question.passage, question.passage_id,
                json.dumps(question.metadata)
            ))
            
            # Insert writing data
            data = question.writing_data
            cursor.execute('''
                INSERT INTO writing_questions (
                    question_id, task_description, task_number, min_words, max_words,
                    time_limit, rubric, sample_answer, chart_image_url, chart_description
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, data.task_description, data.task_number,
                data.min_words, data.max_words, data.time_limit,
                json.dumps(data.rubric.dict()) if data.rubric else None,
                data.sample_answer, data.chart_image_url, data.chart_description
            ))
            
            conn.commit()
            conn.close()
            
            return {'success': True, 'question_id': question.id}
            
        except Exception as e:
            logger.error(f"Error creating writing question: {e}")
            return {'success': False, 'error': str(e)}

    @staticmethod
    def create_map_question(
        base_data: Dict[str, Any],
        map_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create map labelling question"""
        try:
            question = MapQuestion(
                **base_data,
                map_data=MapQuestionData(**map_data)
            )

            conn = db.get_connection()
            cursor = conn.cursor()

            # Insert base question
            cursor.execute('''
                INSERT INTO questions (
                    id, section_id, track_id, question_number, type,
                    prompt, instructions, marks, difficulty,
                    audio_url, image_url, passage, passage_id, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                question.id, question.section_id, question.track_id,
                question.question_number, question.type,
                question.prompt, question.instructions, question.marks, question.difficulty,
                question.audio_url, question.image_url, question.passage, question.passage_id,
                json.dumps(question.metadata)
            ))

            # Insert map data
            data = question.map_data
            cursor.execute('''
                INSERT INTO map_questions (
                    question_id, map_image_url, labels, map_description
                ) VALUES (%s, %s, %s, %s)
            ''', (
                question.id, data.map_image_url,
                json.dumps([label.dict() for label in data.labels]),
                data.map_description
            ))

            conn.commit()
            conn.close()

            return {'success': True, 'question_id': question.id}

        except Exception as e:
            logger.error(f"Error creating map question: {e}")
            return {'success': False, 'error': str(e)}

    # ============================================
    # READ OPERATIONS
    # ============================================

    @staticmethod
    def get_question(question_id: str) -> Optional[Dict[str, Any]]:
        """Get complete question by ID"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()

            # Get base question
            cursor.execute('''
                SELECT id, section_id, track_id, question_number, type,
                       prompt, instructions, marks, difficulty,
                       audio_url, image_url, passage, passage_id, metadata, created_at
                FROM questions
                WHERE id = %s
            ''', (question_id,))

            row = cursor.fetchone()
            if not row:
                conn.close()
                return None

            # Build base question dict
            base_question = {
                'id': row[0],
                'section_id': row[1],
                'track_id': row[2],
                'question_number': row[3],
                'type': row[4],
                'prompt': row[5],
                'instructions': row[6],
                'marks': row[7],
                'difficulty': row[8],
                'audio_url': row[9],
                'image_url': row[10],
                'passage': row[11],
                'passage_id': row[12],
                'metadata': json.loads(row[13]) if row[13] else {},
                'created_at': row[14]
            }

            question_type = row[4]
            table_name = get_table_name_for_type(question_type)

            # Get type-specific data
            if table_name == 'mcq_questions':
                cursor.execute('''
                    SELECT option_a, option_b, option_c, option_d, option_e, option_f,
                           correct_answer_single, correct_answers_multiple, num_required, context
                    FROM mcq_questions WHERE question_id = %s
                ''', (question_id,))
                mcq_row = cursor.fetchone()
                if mcq_row:
                    base_question['mcq_data'] = {
                        'option_a': mcq_row[0],
                        'option_b': mcq_row[1],
                        'option_c': mcq_row[2],
                        'option_d': mcq_row[3],
                        'option_e': mcq_row[4],
                        'option_f': mcq_row[5],
                        'correct_answer_single': mcq_row[6],
                        'correct_answers_multiple': mcq_row[7],
                        'num_required': mcq_row[8],
                        'context': mcq_row[9]
                    }

            elif table_name == 'text_input_questions':
                cursor.execute('''
                    SELECT max_words, min_words,
                           field_1_label, field_1_answer, field_1_acceptable_answers,
                           field_2_label, field_2_answer, field_2_acceptable_answers,
                           field_3_label, field_3_answer, field_3_acceptable_answers,
                           field_4_label, field_4_answer, field_4_acceptable_answers,
                           field_5_label, field_5_answer, field_5_acceptable_answers,
                           field_6_label, field_6_answer, field_6_acceptable_answers,
                           field_7_label, field_7_answer, field_7_acceptable_answers,
                           field_8_label, field_8_answer, field_8_acceptable_answers,
                           field_9_label, field_9_answer, field_9_acceptable_answers,
                           field_10_label, field_10_answer, field_10_acceptable_answers,
                           layout_type, layout_data
                    FROM text_input_questions WHERE question_id = %s
                ''', (question_id,))
                text_row = cursor.fetchone()
                if text_row:
                    fields = []
                    for i in range(10):
                        label_idx = 2 + (i * 3)
                        answer_idx = label_idx + 1
                        acceptable_idx = label_idx + 2

                        if text_row[answer_idx]:  # If answer exists
                            fields.append({
                                'label': text_row[label_idx],
                                'answer': text_row[answer_idx],
                                'acceptable_answers': json.loads(text_row[acceptable_idx]) if text_row[acceptable_idx] else []
                            })

                    base_question['text_input_data'] = {
                        'max_words': text_row[0],
                        'min_words': text_row[1],
                        'fields': fields,
                        'layout_type': text_row[32],
                        'layout_data': json.loads(text_row[33]) if text_row[33] else None
                    }

            elif table_name == 'true_false_questions':
                cursor.execute('''
                    SELECT statement, correct_answer, explanation
                    FROM true_false_questions WHERE question_id = %s
                ''', (question_id,))
                tf_row = cursor.fetchone()
                if tf_row:
                    base_question['true_false_data'] = {
                        'statement': tf_row[0],
                        'correct_answer': tf_row[1],
                        'explanation': tf_row[2]
                    }

            elif table_name == 'matching_questions':
                cursor.execute('''
                    SELECT items, options, correct_matches, matching_type, allow_reuse
                    FROM matching_questions WHERE question_id = %s
                ''', (question_id,))
                match_row = cursor.fetchone()
                if match_row:
                    base_question['matching_data'] = {
                        'items': json.loads(match_row[0]),
                        'options': json.loads(match_row[1]),
                        'correct_matches': json.loads(match_row[2]),
                        'matching_type': match_row[3],
                        'allow_reuse': match_row[4]
                    }

            elif table_name == 'writing_questions':
                cursor.execute('''
                    SELECT task_description, task_number, min_words, max_words,
                           time_limit, rubric, sample_answer, chart_image_url, chart_description
                    FROM writing_questions WHERE question_id = %s
                ''', (question_id,))
                write_row = cursor.fetchone()
                if write_row:
                    base_question['writing_data'] = {
                        'task_description': write_row[0],
                        'task_number': write_row[1],
                        'min_words': write_row[2],
                        'max_words': write_row[3],
                        'time_limit': write_row[4],
                        'rubric': json.loads(write_row[5]) if write_row[5] else None,
                        'sample_answer': write_row[6],
                        'chart_image_url': write_row[7],
                        'chart_description': write_row[8]
                    }

            elif table_name == 'map_questions':
                cursor.execute('''
                    SELECT map_image_url, labels, map_description
                    FROM map_questions WHERE question_id = %s
                ''', (question_id,))
                map_row = cursor.fetchone()
                if map_row:
                    base_question['map_data'] = {
                        'map_image_url': map_row[0],
                        'labels': json.loads(map_row[1]),
                        'map_description': map_row[2]
                    }

            conn.close()
            return base_question

        except Exception as e:
            logger.error(f"Error getting question: {e}")
            return None

    @staticmethod
    def get_section_questions(section_id: str) -> List[Dict[str, Any]]:
        """Get all questions for a section"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT id FROM questions
                WHERE section_id = %s
                ORDER BY question_number ASC
            ''', (section_id,))

            question_ids = [row[0] for row in cursor.fetchall()]
            conn.close()

            questions = []
            for qid in question_ids:
                question = QuestionServiceV2.get_question(qid)
                if question:
                    questions.append(question)

            return questions

        except Exception as e:
            logger.error(f"Error getting section questions: {e}")
            return []

    @staticmethod
    def get_track_questions(track_id: str) -> List[Dict[str, Any]]:
        """Get all questions for a track"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT id FROM questions
                WHERE track_id = %s
                ORDER BY section_id, question_number ASC
            ''', (track_id,))

            question_ids = [row[0] for row in cursor.fetchall()]
            conn.close()

            questions = []
            for qid in question_ids:
                question = QuestionServiceV2.get_question(qid)
                if question:
                    questions.append(question)

            return questions

        except Exception as e:
            logger.error(f"Error getting track questions: {e}")
            return []

    # ============================================
    # FRONTEND CONVERSION
    # ============================================

    @staticmethod
    def convert_to_frontend_format(question: Dict[str, Any], include_answers: bool = False) -> Dict[str, Any]:
        """
        Convert question to frontend format (compatible with existing components)
        This ensures backward compatibility with current frontend
        """
        question_type = question['type']

        # Build payload for frontend (maintains compatibility)
        payload = {
            'prompt': question.get('prompt', ''),
            'instructions': question.get('instructions', ''),
        }

        # Add type-specific data to payload
        if 'mcq_data' in question:
            data = question['mcq_data']
            options = [data['option_a'], data['option_b'], data['option_c']]
            if data.get('option_d'):
                options.append(data['option_d'])
            if data.get('option_e'):
                options.append(data['option_e'])
            if data.get('option_f'):
                options.append(data['option_f'])

            payload['options'] = options
            if include_answers:
                if data.get('correct_answer_single'):
                    payload['correctAnswer'] = data['correct_answer_single']
                if data.get('correct_answers_multiple'):
                    payload['correctAnswers'] = data['correct_answers_multiple'].split(',')

        elif 'text_input_data' in question:
            data = question['text_input_data']
            payload['max_words'] = data['max_words']
            payload['min_words'] = data.get('min_words', 1)

            # For simple text input (single field)
            if len(data['fields']) == 1:
                field = data['fields'][0]
                if include_answers:
                    payload['correctAnswer'] = field['answer']
                    payload['acceptableAnswers'] = field.get('acceptable_answers', [])
            else:
                # For multiple fields (form, table, etc.)
                payload['fields'] = data['fields']
                payload['layout_type'] = data.get('layout_type', 'simple')
                payload['layout_data'] = data.get('layout_data')

        elif 'true_false_data' in question:
            data = question['true_false_data']
            payload['statement'] = data['statement']
            if include_answers:
                payload['correctAnswer'] = data['correct_answer']
            if data.get('explanation'):
                payload['explanation'] = data['explanation']

        elif 'matching_data' in question:
            data = question['matching_data']
            payload['items'] = data['items']
            payload['options'] = data['options']
            payload['matching_type'] = data.get('matching_type', 'simple')
            if include_answers:
                payload['correct_matches'] = data['correct_matches']

        elif 'writing_data' in question:
            data = question['writing_data']
            payload['task_description'] = data['task_description']
            payload['task_number'] = data['task_number']
            payload['min_words'] = data['min_words']
            payload['max_words'] = data['max_words']
            payload['time_limit'] = data['time_limit']
            if data.get('chart_image_url'):
                payload['chart_image_url'] = data['chart_image_url']
            if data.get('chart_description'):
                payload['chart_description'] = data['chart_description']

        elif 'map_data' in question:
            data = question['map_data']
            payload['map_image_url'] = data['map_image_url']
            payload['labels'] = data['labels']
            if data.get('map_description'):
                payload['map_description'] = data['map_description']

        # Return frontend-compatible format
        return {
            'id': question['id'],
            'question_number': question['question_number'],
            'type': question_type,
            'payload': payload,
            'passage': question.get('passage', ''),
            'passage_id': question.get('passage_id', ''),
            'marks': question['marks'],
            'audio_url': question.get('audio_url'),
            'image_url': question.get('image_url')
        }

    # ============================================
    # DELETE OPERATIONS
    # ============================================

    @staticmethod
    def delete_question(question_id: str) -> Dict[str, Any]:
        """Delete question (cascades to type-specific table)"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()

            # Get question type first
            cursor.execute('SELECT type FROM questions WHERE id = %s', (question_id,))
            row = cursor.fetchone()

            if not row:
                conn.close()
                return {'success': False, 'error': 'Question not found'}

            # Delete from base table (CASCADE will handle type-specific table)
            cursor.execute('DELETE FROM questions WHERE id = %s', (question_id,))

            conn.commit()
            conn.close()

            return {'success': True}

        except Exception as e:
            logger.error(f"Error deleting question: {e}")
            return {'success': False, 'error': str(e)}

