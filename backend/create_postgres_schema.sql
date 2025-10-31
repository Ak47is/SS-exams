-- PostgreSQL Schema for IELTS Platform
-- Created from SQLite database.py

-- Roles table
CREATE TABLE IF NOT EXISTS roles (
    id SERIAL PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    permissions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Permissions table
CREATE TABLE IF NOT EXISTS permissions (
    id SERIAL PRIMARY KEY,
    permission_name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Students table
CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(50) UNIQUE NOT NULL,
    registration_number VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    mobile_number VARCHAR(20),
    institute VARCHAR(255),
    department VARCHAR(255),
    roll_number VARCHAR(50),
    photo_path VARCHAR(500),
    role VARCHAR(50) DEFAULT 'student',
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(255),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Teachers table
CREATE TABLE IF NOT EXISTS teachers (
    id SERIAL PRIMARY KEY,
    teacher_id VARCHAR(50) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone_number VARCHAR(20),
    subject VARCHAR(255),
    photo_path VARCHAR(500),
    password_hash VARCHAR(255),
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tracks table
CREATE TABLE IF NOT EXISTS tracks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    type VARCHAR(50),
    description TEXT,
    total_questions INTEGER DEFAULT 0,
    duration_minutes INTEGER,
    published BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sections table
CREATE TABLE IF NOT EXISTS sections (
    id SERIAL PRIMARY KEY,
    track_id INTEGER NOT NULL,
    section_number INTEGER,
    title VARCHAR(255),
    description TEXT,
    question_count INTEGER DEFAULT 0,
    duration_minutes INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (track_id) REFERENCES tracks(id)
);

-- Questions table
CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    section_id INTEGER,
    track_id INTEGER,
    question_number INTEGER,
    question_text TEXT,
    question_type VARCHAR(50),
    marks INTEGER DEFAULT 1,
    answer_key TEXT,
    payload JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (section_id) REFERENCES sections(id),
    FOREIGN KEY (track_id) REFERENCES tracks(id)
);

-- Passages table
CREATE TABLE IF NOT EXISTS passages (
    id SERIAL PRIMARY KEY,
    section_id INTEGER,
    passage_label VARCHAR(10),
    passage_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (section_id) REFERENCES sections(id)
);

-- MCQ Questions table
CREATE TABLE IF NOT EXISTS mcq_questions (
    id SERIAL PRIMARY KEY,
    question_id INTEGER NOT NULL,
    option_a TEXT,
    option_b TEXT,
    option_c TEXT,
    option_d TEXT,
    correct_answer VARCHAR(10),
    FOREIGN KEY (question_id) REFERENCES questions(id)
);

-- Text Input Questions table
CREATE TABLE IF NOT EXISTS text_input_questions (
    id SERIAL PRIMARY KEY,
    question_id INTEGER NOT NULL,
    max_words INTEGER DEFAULT 100,
    min_words INTEGER DEFAULT 10,
    FOREIGN KEY (question_id) REFERENCES questions(id)
);

-- True/False Questions table
CREATE TABLE IF NOT EXISTS true_false_questions (
    id SERIAL PRIMARY KEY,
    question_id INTEGER NOT NULL,
    statement TEXT,
    correct_answer VARCHAR(10),
    FOREIGN KEY (question_id) REFERENCES questions(id)
);

-- Matching Questions table
CREATE TABLE IF NOT EXISTS matching_questions (
    id SERIAL PRIMARY KEY,
    question_id INTEGER NOT NULL,
    items_list JSONB,
    options_list JSONB,
    FOREIGN KEY (question_id) REFERENCES questions(id)
);

-- Writing Questions table
CREATE TABLE IF NOT EXISTS writing_questions (
    id SERIAL PRIMARY KEY,
    question_id INTEGER NOT NULL,
    task_type VARCHAR(50),
    min_words INTEGER DEFAULT 150,
    max_words INTEGER DEFAULT 400,
    FOREIGN KEY (question_id) REFERENCES questions(id)
);

-- Map Labelling Questions table
CREATE TABLE IF NOT EXISTS map_questions (
    id SERIAL PRIMARY KEY,
    question_id INTEGER NOT NULL,
    map_image_url VARCHAR(500),
    labels JSONB,
    FOREIGN KEY (question_id) REFERENCES questions(id)
);

-- Student Sessions table
CREATE TABLE IF NOT EXISTS student_sessions (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(50),
    session_token VARCHAR(255) UNIQUE,
    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    ip_address VARCHAR(50),
    device_info TEXT,
    FOREIGN KEY (user_id) REFERENCES students(user_id)
);

-- Teacher Sessions table
CREATE TABLE IF NOT EXISTS teacher_sessions (
    id SERIAL PRIMARY KEY,
    teacher_id VARCHAR(50),
    session_token VARCHAR(255) UNIQUE,
    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    ip_address VARCHAR(50),
    device_info TEXT,
    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id)
);

-- Submissions table
CREATE TABLE IF NOT EXISTS submissions (
    id SERIAL PRIMARY KEY,
    track_id INTEGER,
    student_id VARCHAR(50),
    status VARCHAR(50) DEFAULT 'in_progress',
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    percentage REAL DEFAULT 0.0,
    total_marks INTEGER DEFAULT 0,
    obtained_marks INTEGER DEFAULT 0,
    FOREIGN KEY (track_id) REFERENCES tracks(id),
    FOREIGN KEY (student_id) REFERENCES students(user_id)
);

-- Submission Answers table
CREATE TABLE IF NOT EXISTS submission_answers (
    id SERIAL PRIMARY KEY,
    submission_id INTEGER,
    question_id INTEGER,
    student_answer TEXT,
    is_correct BOOLEAN DEFAULT false,
    marks_obtained INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id),
    FOREIGN KEY (question_id) REFERENCES questions(id)
);

-- Student Credentials History table
CREATE TABLE IF NOT EXISTS student_credentials_history (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(50),
    old_password_hash VARCHAR(255),
    new_password_hash VARCHAR(255),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    changed_by VARCHAR(255),
    FOREIGN KEY (student_id) REFERENCES students(user_id)
);

-- Admin Logs table
CREATE TABLE IF NOT EXISTS admin_logs (
    id SERIAL PRIMARY KEY,
    admin_id VARCHAR(50),
    action VARCHAR(255),
    resource_type VARCHAR(100),
    resource_id VARCHAR(100),
    details TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_students_user_id ON students(user_id);
CREATE INDEX IF NOT EXISTS idx_students_registration_number ON students(registration_number);
CREATE INDEX IF NOT EXISTS idx_teachers_teacher_id ON teachers(teacher_id);
CREATE INDEX IF NOT EXISTS idx_questions_section_id ON questions(section_id);
CREATE INDEX IF NOT EXISTS idx_questions_track_id ON questions(track_id);
CREATE INDEX IF NOT EXISTS idx_sections_track_id ON sections(track_id);
CREATE INDEX IF NOT EXISTS idx_submissions_track_id ON submissions(track_id);
CREATE INDEX IF NOT EXISTS idx_submissions_student_id ON submissions(student_id);
CREATE INDEX IF NOT EXISTS idx_submission_answers_submission_id ON submission_answers(submission_id);
CREATE INDEX IF NOT EXISTS idx_student_sessions_user_id ON student_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_teacher_sessions_teacher_id ON teacher_sessions(teacher_id);

