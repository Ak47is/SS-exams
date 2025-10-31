"""
Migration Script: Payload to Separate Tables
Transforms existing JSON payload system to separate tables architecture
Handles all 24 question types
"""

import json
import sqlite3
import sys
from datetime import datetime
from typing import Dict, Any, List
from database import db
from question_service_v2 import QuestionServiceV2
from question_models_v2 import get_table_name_for_type


class PayloadMigration:
    """Migrate questions from payload to separate tables"""

    def __init__(self):
        self.stats = {
            'total_questions': 0,
            'migrated': 0,
            'failed': 0,
            'by_type': {}
        }

    def run(self, backup_first: bool = True):
        """Run the migration"""
        print("=" * 80)
        print("PAYLOAD TO SEPARATE TABLES MIGRATION")
        print("=" * 80)
        print()

        if backup_first:
            self.backup_database()

        # Step 1: Create new tables
        print("Step 1: Creating new tables...")
        self.create_new_tables()

        # Step 2: Migrate data
        print("\nStep 2: Migrating question data...")
        self.migrate_questions()

        # Step 3: Verify migration
        print("\nStep 3: Verifying migration...")
        self.verify_migration()

        # Step 4: Show statistics
        print("\nStep 4: Migration Statistics")
        self.show_statistics()

        print("\n" + "=" * 80)
        print("MIGRATION COMPLETE")
        print("=" * 80)

    def backup_database(self):
        """Backup the database before migration"""
        import shutil
        from pathlib import Path

        db_path = Path('data/ielts.db')
        backup_path = Path(f'data/ielts_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db')

        if db_path.exists():
            shutil.copy2(db_path, backup_path)
            print(f"✅ Database backed up to: {backup_path}")
        else:
            print("⚠️  Database file not found, skipping backup")

    def create_new_tables(self):
        """Create new separate tables"""
        conn = db.get_connection()
        cursor = conn.cursor()

        # Read and execute schema
        with open('backend/database_schema_separate_tables.sql', 'r') as f:
            schema_sql = f.read()

        # Execute each statement
        statements = schema_sql.split(';')
        for statement in statements:
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                try:
                    cursor.execute(statement)
                except sqlite3.Error as e:
                    # Ignore "table already exists" errors
                    if 'already exists' not in str(e):
                        print(f"⚠️  SQL Error: {e}")

        conn.commit()
        conn.close()
        print("✅ New tables created")

    def migrate_questions(self):
        """Migrate all questions from payload to separate tables"""
        conn = db.get_connection()
        cursor = conn.cursor()

        # Get all questions
        cursor.execute('''
            SELECT id, section_id, track_id, question_number, type, payload,
                   passage, marks, difficulty, metadata, created_at
            FROM questions
        ''')

        questions = cursor.fetchall()
        self.stats['total_questions'] = len(questions)

        print(f"Found {len(questions)} questions to migrate")
        print()

        for row in questions:
            question_id = row[0]
            section_id = row[1]
            track_id = row[2]
            question_number = row[3]
            question_type = row[4]
            payload_str = row[5]
            passage = row[6]
            marks = row[7]
            difficulty = row[8]
            metadata_str = row[9]
            created_at = row[10]

            # Parse payload
            try:
                payload = json.loads(payload_str) if payload_str else {}
            except json.JSONDecodeError:
                print(f"❌ Failed to parse payload for question {question_id}")
                self.stats['failed'] += 1
                continue

            # Parse metadata
            try:
                metadata = json.loads(metadata_str) if metadata_str else {}
            except:
                metadata = {}

            # Migrate based on type
            success = self.migrate_question(
                question_id, section_id, track_id, question_number,
                question_type, payload, passage, marks, difficulty, metadata
            )

            if success:
                self.stats['migrated'] += 1
                self.stats['by_type'][question_type] = self.stats['by_type'].get(question_type, 0) + 1
                print(f"✅ Migrated {question_type}: {question_id}")
            else:
                self.stats['failed'] += 1
                print(f"❌ Failed to migrate {question_type}: {question_id}")

        conn.close()

    def migrate_question(
        self, question_id: str, section_id: str, track_id: str,
        question_number: int, question_type: str, payload: Dict[str, Any],
        passage: str, marks: int, difficulty: str, metadata: Dict[str, Any]
    ) -> bool:
        """Migrate a single question"""
        try:
            # Build base data
            base_data = {
                'id': question_id,
                'section_id': section_id,
                'track_id': track_id,
                'question_number': question_number,
                'type': question_type,
                'prompt': payload.get('prompt') or payload.get('text') or payload.get('statement'),
                'instructions': payload.get('instructions'),
                'marks': marks,
                'difficulty': difficulty or 'medium',
                'audio_url': payload.get('audio_url'),
                'image_url': payload.get('image_url'),
                'passage': passage or payload.get('passage'),
                'passage_id': payload.get('passage_id'),
                'metadata': metadata
            }

            # Extract type-specific data and create question
            if question_type in ['mcq_single', 'mcq_single_reading', 'mcq_multiple', 'mcq_multiple_reading']:
                return self.migrate_mcq(base_data, payload, question_type)

            elif question_type in ['sentence_completion', 'sentence_completion_reading', 'form_completion',
                                   'table_completion', 'table_completion_reading', 'flowchart_completion',
                                   'flowchart_completion_reading', 'fill_gaps', 'fill_gaps_short',
                                   'note_completion', 'summary_completion', 'short_answer']:
                return self.migrate_text_input(base_data, payload)

            elif question_type == 'true_false_ng':
                return self.migrate_true_false(base_data, payload)

            elif question_type in ['matching', 'matching_headings', 'matching_features', 'matching_endings']:
                return self.migrate_matching(base_data, payload, question_type)

            elif question_type in ['writing_task1', 'writing_task2']:
                return self.migrate_writing(base_data, payload, question_type)

            elif question_type == 'map_labelling':
                return self.migrate_map(base_data, payload)

            else:
                print(f"⚠️  Unknown question type: {question_type}")
                return False

        except Exception as e:
            print(f"❌ Error migrating question {question_id}: {e}")
            return False

    def migrate_mcq(self, base_data: Dict, payload: Dict, question_type: str) -> bool:
        """Migrate MCQ question"""
        options = payload.get('options', [])
        
        mcq_data = {
            'option_a': options[0] if len(options) > 0 else '',
            'option_b': options[1] if len(options) > 1 else '',
            'option_c': options[2] if len(options) > 2 else '',
            'option_d': options[3] if len(options) > 3 else None,
            'option_e': options[4] if len(options) > 4 else None,
            'option_f': options[5] if len(options) > 5 else None,
            'context': payload.get('context')
        }

        # Handle single vs multiple answers
        if 'multiple' in question_type:
            correct_answers = payload.get('correctAnswers', [])
            mcq_data['correct_answers_multiple'] = ','.join(str(a) for a in correct_answers)
            mcq_data['num_required'] = len(correct_answers)
            mcq_data['correct_answer_single'] = None
        else:
            mcq_data['correct_answer_single'] = str(payload.get('correctAnswer', 'A'))
            mcq_data['correct_answers_multiple'] = None
            mcq_data['num_required'] = 1

        result = QuestionServiceV2.create_mcq_question(base_data, mcq_data)
        return result.get('success', False)

    def migrate_text_input(self, base_data: Dict, payload: Dict) -> bool:
        """Migrate text input question"""
        # Handle different payload structures
        fields = []

        # Check for single answer
        if 'correctAnswer' in payload:
            fields.append({
                'label': None,
                'answer': payload['correctAnswer'],
                'acceptable_answers': payload.get('acceptableAnswers', [])
            })
        # Check for multiple fields
        elif 'fields' in payload:
            for field in payload['fields']:
                fields.append({
                    'label': field.get('label'),
                    'answer': field.get('answer', ''),
                    'acceptable_answers': field.get('acceptable_answers', [])
                })
        # Check for blanks/gaps
        elif 'blanks' in payload or 'gaps' in payload:
            blanks = payload.get('blanks') or payload.get('gaps', [])
            for blank in blanks:
                fields.append({
                    'label': blank.get('label') or blank.get('id'),
                    'answer': blank.get('answer') or blank.get('expectedAnswer', ''),
                    'acceptable_answers': blank.get('acceptable_answers', [])
                })

        if not fields:
            # Default single field
            fields.append({
                'label': None,
                'answer': '',
                'acceptable_answers': []
            })

        text_input_data = {
            'max_words': payload.get('max_words') or payload.get('maxWords', 3),
            'min_words': payload.get('min_words') or payload.get('minWords', 1),
            'fields': fields,
            'layout_type': payload.get('layout_type', 'simple'),
            'layout_data': payload.get('layout_data')
        }

        result = QuestionServiceV2.create_text_input_question(base_data, text_input_data)
        return result.get('success', False)

    def migrate_true_false(self, base_data: Dict, payload: Dict) -> bool:
        """Migrate True/False/Not Given question"""
        true_false_data = {
            'statement': payload.get('statement') or payload.get('prompt', ''),
            'correct_answer': payload.get('correctAnswer', 'TRUE'),
            'explanation': payload.get('explanation')
        }

        result = QuestionServiceV2.create_true_false_question(base_data, true_false_data)
        return result.get('success', False)

    def migrate_matching(self, base_data: Dict, payload: Dict, question_type: str) -> bool:
        """Migrate matching question"""
        # Extract items
        items = []
        if 'items' in payload:
            for item in payload['items']:
                if isinstance(item, dict):
                    items.append(item)
                else:
                    items.append({'id': str(len(items) + 1), 'text': str(item)})
        elif 'blanks' in payload:
            for i, blank in enumerate(payload['blanks']):
                items.append({'id': str(i + 1), 'text': blank.get('text', '')})

        # Extract options
        options = []
        if 'options' in payload:
            for opt in payload['options']:
                if isinstance(opt, dict):
                    options.append(opt)
                else:
                    options.append({'id': chr(65 + len(options)), 'text': str(opt)})
        elif 'headings' in payload:
            for i, heading in enumerate(payload['headings']):
                options.append({'id': chr(65 + i), 'text': heading})

        # Extract correct matches
        correct_matches = payload.get('correct_matches', {})
        if not correct_matches and 'correctAnswers' in payload:
            # Convert array to dict
            for i, ans in enumerate(payload['correctAnswers']):
                correct_matches[str(i + 1)] = ans

        matching_data = {
            'items': items,
            'options': options,
            'correct_matches': correct_matches,
            'matching_type': 'headings' if 'headings' in question_type else 'simple',
            'allow_reuse': payload.get('allow_reuse', False)
        }

        result = QuestionServiceV2.create_matching_question(base_data, matching_data)
        return result.get('success', False)

    def migrate_writing(self, base_data: Dict, payload: Dict, question_type: str) -> bool:
        """Migrate writing question"""
        task_number = 1 if 'task1' in question_type else 2

        writing_data = {
            'task_description': payload.get('task_description') or payload.get('prompt', ''),
            'task_number': task_number,
            'min_words': payload.get('min_words') or payload.get('minWords', 150),
            'max_words': payload.get('max_words') or payload.get('maxWords', 250),
            'time_limit': payload.get('time_limit') or payload.get('timeLimit', 20),
            'rubric': payload.get('rubric'),
            'sample_answer': payload.get('sample_answer'),
            'chart_image_url': payload.get('chart_image_url'),
            'chart_description': payload.get('chart_description')
        }

        result = QuestionServiceV2.create_writing_question(base_data, writing_data)
        return result.get('success', False)

    def migrate_map(self, base_data: Dict, payload: Dict) -> bool:
        """Migrate map labelling question"""
        labels = []
        if 'labels' in payload:
            for label in payload['labels']:
                if isinstance(label, dict):
                    labels.append(label)

        map_data = {
            'map_image_url': payload.get('map_image_url', ''),
            'labels': labels,
            'map_description': payload.get('map_description')
        }

        result = QuestionServiceV2.create_map_question(base_data, map_data)
        return result.get('success', False)

    def verify_migration(self):
        """Verify migration was successful"""
        conn = db.get_connection()
        cursor = conn.cursor()

        # Check each type-specific table
        tables = [
            'mcq_questions',
            'text_input_questions',
            'true_false_questions',
            'matching_questions',
            'writing_questions',
            'map_questions'
        ]

        print("\nTable counts:")
        for table in tables:
            cursor.execute(f'SELECT COUNT(*) FROM {table}')
            count = cursor.fetchone()[0]
            print(f"  {table}: {count} records")

        conn.close()

    def show_statistics(self):
        """Show migration statistics"""
        print()
        print("=" * 80)
        print(f"Total Questions: {self.stats['total_questions']}")
        print(f"Successfully Migrated: {self.stats['migrated']}")
        print(f"Failed: {self.stats['failed']}")
        print()
        print("By Type:")
        for qtype, count in sorted(self.stats['by_type'].items()):
            print(f"  {qtype:30} - {count:3} questions")
        print("=" * 80)


def main():
    """Run migration"""
    print("\n⚠️  WARNING: This will modify your database!")
    print("A backup will be created automatically.")
    print()

    response = input("Continue with migration? (yes/no): ")
    if response.lower() != 'yes':
        print("Migration cancelled.")
        return

    migration = PayloadMigration()
    migration.run(backup_first=True)


if __name__ == '__main__':
    main()

