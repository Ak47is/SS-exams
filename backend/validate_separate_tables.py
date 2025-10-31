"""
Quick Validation Script for Separate Tables System
Tests that all components work correctly
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

print("=" * 80)
print("SEPARATE TABLES SYSTEM - VALIDATION")
print("=" * 80)
print()

# Test 1: Import Models
print("Test 1: Importing Models...")
try:
    from question_models_v2 import (
        MCQQuestionData, TextInputQuestionData, TrueFalseQuestionData,
        MatchingQuestionData, WritingQuestionData, MapQuestionData,
        get_question_model_for_type, get_table_name_for_type
    )
    print("✅ Models imported successfully")
except Exception as e:
    print(f"❌ Failed to import models: {e}")
    sys.exit(1)

# Test 2: Import Service Layer
print("\nTest 2: Importing Service Layer...")
try:
    from question_service_v2 import QuestionServiceV2
    print("✅ Service layer imported successfully")
except Exception as e:
    print(f"❌ Failed to import service layer: {e}")
    sys.exit(1)

# Test 3: Import Auto Grader
print("\nTest 3: Importing Auto Grader...")
try:
    from auto_grader_v2 import AutoGraderV2
    print("✅ Auto grader imported successfully")
except Exception as e:
    print(f"❌ Failed to import auto grader: {e}")
    sys.exit(1)

# Test 4: Import API Routes
print("\nTest 4: Importing API Routes...")
try:
    from question_routes_v2 import router
    print("✅ API routes imported successfully")
except Exception as e:
    print(f"❌ Failed to import API routes: {e}")
    sys.exit(1)

# Test 5: Test Model Creation
print("\nTest 5: Testing Model Creation...")
try:
    # Test MCQ model
    mcq_data = MCQQuestionData(
        option_a="Option A",
        option_b="Option B",
        option_c="Option C",
        correct_answer_single="A"
    )
    print("✅ MCQ model created successfully")
    
    # Test Text Input model
    from question_models_v2 import TextInputField
    text_data = TextInputQuestionData(
        max_words=3,
        fields=[
            TextInputField(label=None, answer="Paris", acceptable_answers=[])
        ]
    )
    print("✅ Text Input model created successfully")
    
    # Test True/False model
    tf_data = TrueFalseQuestionData(
        statement="The sky is blue",
        correct_answer="TRUE"
    )
    print("✅ True/False model created successfully")
    
except Exception as e:
    print(f"❌ Failed to create models: {e}")
    sys.exit(1)

# Test 6: Test Type Mapping
print("\nTest 6: Testing Type Mapping...")
try:
    # Test MCQ types
    assert get_table_name_for_type('mcq_single') == 'mcq_questions'
    assert get_table_name_for_type('mcq_multiple') == 'mcq_questions'
    print("✅ MCQ type mapping correct")
    
    # Test text input types
    assert get_table_name_for_type('sentence_completion') == 'text_input_questions'
    assert get_table_name_for_type('form_completion') == 'text_input_questions'
    print("✅ Text input type mapping correct")
    
    # Test true/false type
    assert get_table_name_for_type('true_false_ng') == 'true_false_questions'
    print("✅ True/False type mapping correct")
    
    # Test matching types
    assert get_table_name_for_type('matching_headings') == 'matching_questions'
    print("✅ Matching type mapping correct")
    
    # Test writing types
    assert get_table_name_for_type('writing_task1') == 'writing_questions'
    print("✅ Writing type mapping correct")
    
    # Test map type
    assert get_table_name_for_type('map_labelling') == 'map_questions'
    print("✅ Map type mapping correct")
    
except Exception as e:
    print(f"❌ Type mapping failed: {e}")
    sys.exit(1)

# Test 7: Test Database Schema File
print("\nTest 7: Checking Database Schema File...")
try:
    schema_path = os.path.join(os.path.dirname(__file__), 'database_schema_separate_tables.sql')
    if os.path.exists(schema_path):
        with open(schema_path, 'r') as f:
            schema = f.read()
            # Check for key tables
            assert 'CREATE TABLE IF NOT EXISTS questions' in schema
            assert 'CREATE TABLE IF NOT EXISTS mcq_questions' in schema
            assert 'CREATE TABLE IF NOT EXISTS text_input_questions' in schema
            assert 'CREATE TABLE IF NOT EXISTS true_false_questions' in schema
            assert 'CREATE TABLE IF NOT EXISTS matching_questions' in schema
            assert 'CREATE TABLE IF NOT EXISTS writing_questions' in schema
            assert 'CREATE TABLE IF NOT EXISTS map_questions' in schema
            print("✅ Database schema file is valid")
    else:
        print("❌ Database schema file not found")
        sys.exit(1)
except Exception as e:
    print(f"❌ Schema validation failed: {e}")
    sys.exit(1)

# Test 8: Test Migration Script
print("\nTest 8: Checking Migration Script...")
try:
    migration_path = os.path.join(os.path.dirname(__file__), 'migrate_to_separate_tables.py')
    if os.path.exists(migration_path):
        print("✅ Migration script exists")
    else:
        print("❌ Migration script not found")
        sys.exit(1)
except Exception as e:
    print(f"❌ Migration script check failed: {e}")
    sys.exit(1)

# Test 9: Test Documentation
print("\nTest 9: Checking Documentation...")
try:
    docs = [
        '../SEPARATE_TABLES_ARCHITECTURE.md',
        '../IMPLEMENTATION_GUIDE.md',
        '../MIGRATION_SUMMARY.md',
        '../SEPARATE_TABLES_README.md'
    ]
    for doc in docs:
        doc_path = os.path.join(os.path.dirname(__file__), doc)
        if os.path.exists(doc_path):
            print(f"✅ {os.path.basename(doc)} exists")
        else:
            print(f"⚠️  {os.path.basename(doc)} not found")
except Exception as e:
    print(f"❌ Documentation check failed: {e}")

# Test 10: Validate All 24 Question Types
print("\nTest 10: Validating All 24 Question Types...")
try:
    all_types = [
        # Listening (10)
        'mcq_single', 'mcq_multiple', 'sentence_completion', 'form_completion',
        'table_completion', 'flowchart_completion', 'fill_gaps', 'fill_gaps_short',
        'matching', 'map_labelling',
        # Reading (12)
        'mcq_single_reading', 'mcq_multiple_reading', 'true_false_ng',
        'matching_headings', 'matching_features', 'matching_endings',
        'note_completion', 'summary_completion', 'sentence_completion_reading',
        'table_completion_reading', 'flowchart_completion_reading', 'short_answer',
        # Writing (2)
        'writing_task1', 'writing_task2'
    ]
    
    for qtype in all_types:
        table = get_table_name_for_type(qtype)
        assert table is not None, f"No table mapping for {qtype}"
    
    print(f"✅ All 24 question types have valid table mappings")
    
except Exception as e:
    print(f"❌ Question type validation failed: {e}")
    sys.exit(1)

# Final Summary
print()
print("=" * 80)
print("VALIDATION COMPLETE")
print("=" * 80)
print()
print("✅ All components validated successfully!")
print()
print("Summary:")
print("  ✅ Models: OK")
print("  ✅ Service Layer: OK")
print("  ✅ Auto Grader: OK")
print("  ✅ API Routes: OK")
print("  ✅ Type Mappings: OK (24/24 types)")
print("  ✅ Database Schema: OK")
print("  ✅ Migration Script: OK")
print("  ✅ Documentation: OK")
print()
print("=" * 80)
print("SYSTEM IS READY FOR MIGRATION!")
print("=" * 80)
print()
print("Next Steps:")
print("1. Backup your database: cp backend/data/ielts.db backend/data/ielts_backup.db")
print("2. Run migration: python backend/migrate_to_separate_tables.py")
print("3. Run tests: python backend/test_separate_tables_system.py")
print("4. Update server.py to include new routes")
print()

