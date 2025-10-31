-- ============================================
-- IELTS EXAM PLATFORM - SEPARATE TABLES SCHEMA
-- Replaces JSON payload system with proper relational tables
-- Supports all 24 question types
-- ============================================

-- ============================================
-- BASE QUESTIONS TABLE (Modified - NO PAYLOAD)
-- ============================================

-- Drop payload column from questions table (will be done in migration)
-- ALTER TABLE questions DROP COLUMN payload;

-- Modified questions table structure
CREATE TABLE IF NOT EXISTS questions_new (
    id VARCHAR(50) PRIMARY KEY,
    section_id VARCHAR(50) NOT NULL,
    track_id VARCHAR(50) NOT NULL,
    question_number INTEGER,
    type VARCHAR(50) NOT NULL,
    -- Common fields across all types
    prompt TEXT,
    instructions TEXT,
    marks INTEGER DEFAULT 1,
    difficulty VARCHAR(20) DEFAULT 'medium',
    -- Media attachments
    audio_url TEXT,
    image_url TEXT,
    -- Reading passage (for reading questions)
    passage TEXT,
    passage_id VARCHAR(10),
    -- Metadata
    metadata TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (section_id) REFERENCES sections(id) ON DELETE CASCADE,
    FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
);

-- ============================================
-- MCQ QUESTIONS (Handles 4 types)
-- mcq_single, mcq_single_reading, mcq_multiple, mcq_multiple_reading
-- ============================================

CREATE TABLE IF NOT EXISTS mcq_questions (
    question_id VARCHAR(50) PRIMARY KEY,
    -- Options (stored as individual columns for simplicity)
    option_a TEXT NOT NULL,
    option_b TEXT NOT NULL,
    option_c TEXT NOT NULL,
    option_d TEXT,
    option_e TEXT,
    option_f TEXT,
    -- Single answer (for mcq_single types)
    correct_answer_single CHAR(1) CHECK (correct_answer_single IN ('A','B','C','D','E','F')),
    -- Multiple answers (for mcq_multiple types) - stored as "A,B,C"
    correct_answers_multiple TEXT,
    num_required INTEGER DEFAULT 1,
    -- Additional context
    context TEXT,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

CREATE INDEX idx_mcq_question ON mcq_questions(question_id);

-- ============================================
-- TEXT INPUT QUESTIONS (Handles 14 types)
-- sentence_completion, sentence_completion_reading
-- form_completion, table_completion, table_completion_reading
-- flowchart_completion, flowchart_completion_reading
-- fill_gaps, fill_gaps_short
-- note_completion, summary_completion
-- short_answer
-- ============================================

CREATE TABLE IF NOT EXISTS text_input_questions (
    question_id VARCHAR(50) PRIMARY KEY,
    -- Configuration
    max_words INTEGER DEFAULT 3,
    min_words INTEGER DEFAULT 1,
    -- Support up to 10 fields/blanks per question
    field_1_label TEXT,
    field_1_answer TEXT,
    field_1_acceptable_answers TEXT, -- JSON array of acceptable answers
    field_2_label TEXT,
    field_2_answer TEXT,
    field_2_acceptable_answers TEXT,
    field_3_label TEXT,
    field_3_answer TEXT,
    field_3_acceptable_answers TEXT,
    field_4_label TEXT,
    field_4_answer TEXT,
    field_4_acceptable_answers TEXT,
    field_5_label TEXT,
    field_5_answer TEXT,
    field_5_acceptable_answers TEXT,
    field_6_label TEXT,
    field_6_answer TEXT,
    field_6_acceptable_answers TEXT,
    field_7_label TEXT,
    field_7_answer TEXT,
    field_7_acceptable_answers TEXT,
    field_8_label TEXT,
    field_8_answer TEXT,
    field_8_acceptable_answers TEXT,
    field_9_label TEXT,
    field_9_answer TEXT,
    field_9_acceptable_answers TEXT,
    field_10_label TEXT,
    field_10_answer TEXT,
    field_10_acceptable_answers TEXT,
    -- Layout type for rendering
    layout_type VARCHAR(50) DEFAULT 'simple', -- 'simple', 'table', 'form', 'flowchart'
    -- Table/Form structure (JSON for complex layouts)
    layout_data TEXT, -- JSON: table headers, form fields, flowchart structure
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

CREATE INDEX idx_text_input_question ON text_input_questions(question_id);

-- ============================================
-- TRUE/FALSE/NOT GIVEN QUESTIONS (Handles 1 type)
-- true_false_ng
-- ============================================

CREATE TABLE IF NOT EXISTS true_false_questions (
    question_id VARCHAR(50) PRIMARY KEY,
    statement TEXT NOT NULL,
    correct_answer VARCHAR(10) NOT NULL CHECK (correct_answer IN ('TRUE','FALSE','NOT_GIVEN','NOT GIVEN','NG')),
    explanation TEXT,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

CREATE INDEX idx_true_false_question ON true_false_questions(question_id);

-- ============================================
-- MATCHING QUESTIONS (Handles 4 types)
-- matching, matching_headings, matching_features, matching_endings
-- ============================================

CREATE TABLE IF NOT EXISTS matching_questions (
    question_id VARCHAR(50) PRIMARY KEY,
    -- Items to match (left side) - JSON array
    items TEXT NOT NULL, -- JSON: [{"id": "1", "text": "Item 1"}, ...]
    -- Options to match with (right side) - JSON array
    options TEXT NOT NULL, -- JSON: [{"id": "A", "text": "Option A"}, ...]
    -- Correct matches - JSON object
    correct_matches TEXT NOT NULL, -- JSON: {"1": "A", "2": "B", ...}
    -- Matching type for rendering
    matching_type VARCHAR(20) DEFAULT 'simple', -- 'simple', 'headings', 'features', 'endings'
    -- Allow reuse of options
    allow_reuse BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

CREATE INDEX idx_matching_question ON matching_questions(question_id);

-- ============================================
-- WRITING QUESTIONS (Handles 2 types)
-- writing_task1, writing_task2
-- ============================================

CREATE TABLE IF NOT EXISTS writing_questions (
    question_id VARCHAR(50) PRIMARY KEY,
    task_description TEXT NOT NULL,
    task_number INTEGER CHECK (task_number IN (1, 2)),
    min_words INTEGER DEFAULT 150,
    max_words INTEGER DEFAULT 250,
    time_limit INTEGER DEFAULT 20, -- minutes
    -- Grading rubric (JSON)
    rubric TEXT, -- JSON: {"task_achievement": {...}, "coherence": {...}, ...}
    -- Sample answer for reference
    sample_answer TEXT,
    -- Chart/diagram for Task 1
    chart_image_url TEXT,
    chart_description TEXT,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

CREATE INDEX idx_writing_question ON writing_questions(question_id);

-- ============================================
-- MAP LABELLING QUESTIONS (Handles 1 type)
-- map_labelling
-- ============================================

CREATE TABLE IF NOT EXISTS map_questions (
    question_id VARCHAR(50) PRIMARY KEY,
    map_image_url TEXT NOT NULL,
    -- Labels with positions and answers - JSON array
    labels TEXT NOT NULL, -- JSON: [{"id": "1", "x": 100, "y": 200, "answer": "Library"}, ...]
    -- Map description
    map_description TEXT,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

CREATE INDEX idx_map_question ON map_questions(question_id);

-- ============================================
-- PERFORMANCE INDEXES
-- ============================================

CREATE INDEX IF NOT EXISTS idx_questions_type ON questions(type);
CREATE INDEX IF NOT EXISTS idx_questions_section ON questions(section_id);
CREATE INDEX IF NOT EXISTS idx_questions_track ON questions(track_id);
CREATE INDEX IF NOT EXISTS idx_questions_number ON questions(question_number);

-- ============================================
-- QUESTION TYPE MAPPING REFERENCE
-- ============================================

/*
TABLE MAPPING:

mcq_questions:
  - mcq_single (Listening)
  - mcq_single_reading (Reading)
  - mcq_multiple (Listening)
  - mcq_multiple_reading (Reading)

text_input_questions:
  - sentence_completion (Listening)
  - sentence_completion_reading (Reading)
  - form_completion (Listening)
  - table_completion (Listening)
  - table_completion_reading (Reading)
  - flowchart_completion (Listening)
  - flowchart_completion_reading (Reading)
  - fill_gaps (Listening)
  - fill_gaps_short (Listening)
  - note_completion (Reading)
  - summary_completion (Reading)
  - short_answer (Reading)

true_false_questions:
  - true_false_ng (Reading)

matching_questions:
  - matching (Listening)
  - matching_headings (Reading)
  - matching_features (Reading)
  - matching_endings (Reading)

writing_questions:
  - writing_task1 (Writing)
  - writing_task2 (Writing)

map_questions:
  - map_labelling (Listening)

TOTAL: 24 question types
*/

