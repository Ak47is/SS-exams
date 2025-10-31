CREATE TABLE admin_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    admin_ip VARCHAR(50),
                    action VARCHAR(100),
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

CREATE TABLE map_questions (
            question_id VARCHAR(50) PRIMARY KEY,
            map_image_url TEXT NOT NULL,
            labels TEXT NOT NULL,
            FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

CREATE TABLE matching_questions (
            question_id VARCHAR(50) PRIMARY KEY,
            items_list TEXT NOT NULL,
            options_list TEXT NOT NULL,
            correct_matches TEXT NOT NULL,
            matching_type VARCHAR(50) DEFAULT 'simple',
            FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

CREATE TABLE mcq_questions (
            question_id VARCHAR(50) PRIMARY KEY,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT,
            option_e TEXT,
            option_f TEXT,
            correct_answer_single CHAR(1) CHECK (correct_answer_single IN ('A','B','C','D','E','F')),
            correct_answers_multiple TEXT,
            num_required INTEGER DEFAULT 1,
            context TEXT,
            FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

CREATE TABLE passages (
                    id VARCHAR(50) PRIMARY KEY,
                    section_id VARCHAR(50) NOT NULL,
                    track_id VARCHAR(50) NOT NULL,
                    passage_label VARCHAR(10),
                    passage_order INTEGER,
                    passage_text TEXT,
                    passage_type VARCHAR(50),
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (section_id) REFERENCES sections(id),
                    FOREIGN KEY (track_id) REFERENCES tracks(id)
                );

CREATE TABLE permissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    permission_name VARCHAR(100) UNIQUE NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

CREATE TABLE questions (
                    id VARCHAR(50) PRIMARY KEY,
                    section_id VARCHAR(50) NOT NULL,
                    track_id VARCHAR(50) NOT NULL,
                    question_number INTEGER,
                    type VARCHAR(50),
                    payload TEXT,
                    marks INTEGER DEFAULT 1,
                    difficulty VARCHAR(20),
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, html_content TEXT, answer_extraction TEXT, grading_rules TEXT, question_type VARCHAR(50) DEFAULT 'standard', passage_id VARCHAR(50), image_url VARCHAR(500), passage TEXT,
                    FOREIGN KEY (section_id) REFERENCES sections(id),
                    FOREIGN KEY (track_id) REFERENCES tracks(id)
                );

CREATE TABLE roles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role_name VARCHAR(50) UNIQUE NOT NULL,
                    description TEXT,
                    permissions TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

CREATE TABLE sections (
                    id VARCHAR(50) PRIMARY KEY,
                    track_id VARCHAR(50) NOT NULL,
                    section_number INTEGER,
                    title VARCHAR(255),
                    description TEXT,
                    question_count INTEGER DEFAULT 0,
                    duration_minutes INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP,
                    FOREIGN KEY (track_id) REFERENCES tracks(id)
                );

CREATE TABLE student_credentials_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id VARCHAR(50) NOT NULL,
                    old_registration_number VARCHAR(50),
                    new_registration_number VARCHAR(50),
                    reason VARCHAR(255),
                    changed_by VARCHAR(255),
                    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES students(user_id)
                );

CREATE TABLE student_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id VARCHAR(50) NOT NULL,
                    session_token VARCHAR(500) UNIQUE NOT NULL,
                    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    ip_address VARCHAR(50),
                    device_info VARCHAR(500),
                    FOREIGN KEY (user_id) REFERENCES students(user_id)
                );

CREATE TABLE students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id VARCHAR(50) UNIQUE NOT NULL,
                    registration_number VARCHAR(50) UNIQUE NOT NULL,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255),
                    mobile_number VARCHAR(20),
                    institute VARCHAR(255),
                    department VARCHAR(255),
                    roll_number VARCHAR(50),
                    photo_path VARCHAR(500),
                    status VARCHAR(20) DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by VARCHAR(255),
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                );

CREATE TABLE submission_answers (
                    id VARCHAR(50) PRIMARY KEY,
                    submission_id VARCHAR(50) NOT NULL,
                    question_id VARCHAR(50) NOT NULL,
                    question_number INTEGER,
                    question_type VARCHAR(50),
                    student_answer TEXT,
                    correct_answer TEXT,
                    is_correct BOOLEAN DEFAULT 0,
                    marks_obtained INTEGER DEFAULT 0,
                    marks_total INTEGER DEFAULT 1,
                    feedback TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (submission_id) REFERENCES submissions(id),
                    FOREIGN KEY (question_id) REFERENCES questions(id)
                );

CREATE TABLE submissions (
                    id VARCHAR(50) PRIMARY KEY,
                    track_id VARCHAR(50) NOT NULL,
                    student_id VARCHAR(50) NOT NULL,
                    status VARCHAR(20) DEFAULT 'in_progress',
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    time_spent_seconds INTEGER DEFAULT 0,
                    total_questions INTEGER DEFAULT 0,
                    total_marks INTEGER DEFAULT 0,
                    obtained_marks INTEGER DEFAULT 0,
                    percentage REAL DEFAULT 0.0,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (track_id) REFERENCES tracks(id),
                    FOREIGN KEY (student_id) REFERENCES students(user_id)
                );

CREATE TABLE teacher_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    teacher_id VARCHAR(50) NOT NULL,
                    session_token VARCHAR(500) UNIQUE NOT NULL,
                    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    ip_address VARCHAR(50),
                    device_info VARCHAR(500),
                    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id)
                );

CREATE TABLE teachers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    teacher_id VARCHAR(50) UNIQUE NOT NULL,
                    full_name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    phone_number VARCHAR(20),
                    subject VARCHAR(255),
                    photo_path VARCHAR(500),
                    bio TEXT,
                    password_hash VARCHAR(500) NOT NULL,
                    role VARCHAR(50) DEFAULT 'teacher',
                    status VARCHAR(20) DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by VARCHAR(255),
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    FOREIGN KEY (role) REFERENCES roles(role_name)
                );

CREATE TABLE text_input_questions (
            question_id VARCHAR(50) PRIMARY KEY,
            max_words INTEGER DEFAULT 3,
            min_words INTEGER DEFAULT 1,
            layout_type VARCHAR(20) DEFAULT 'simple',
            layout_data TEXT,
            field_1_label TEXT,
            field_1_answer TEXT,
            field_1_acceptable TEXT,
            field_2_label TEXT,
            field_2_answer TEXT,
            field_2_acceptable TEXT,
            field_3_label TEXT,
            field_3_answer TEXT,
            field_3_acceptable TEXT,
            field_4_label TEXT,
            field_4_answer TEXT,
            field_4_acceptable TEXT,
            field_5_label TEXT,
            field_5_answer TEXT,
            field_5_acceptable TEXT,
            field_6_label TEXT,
            field_6_answer TEXT,
            field_6_acceptable TEXT,
            field_7_label TEXT,
            field_7_answer TEXT,
            field_7_acceptable TEXT,
            field_8_label TEXT,
            field_8_answer TEXT,
            field_8_acceptable TEXT,
            field_9_label TEXT,
            field_9_answer TEXT,
            field_9_acceptable TEXT,
            field_10_label TEXT,
            field_10_answer TEXT,
            field_10_acceptable TEXT,
            FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

CREATE TABLE tracks (
                    id VARCHAR(50) PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    type VARCHAR(50),
                    description TEXT,
                    total_questions INTEGER DEFAULT 0,
                    total_sections INTEGER DEFAULT 0,
                    status VARCHAR(20) DEFAULT 'draft',
                    created_by VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT
                , published BOOLEAN DEFAULT 0, audio_file_path TEXT);

CREATE TABLE true_false_questions (
            question_id VARCHAR(50) PRIMARY KEY,
            statement TEXT NOT NULL,
            correct_answer VARCHAR(10) NOT NULL CHECK (correct_answer IN ('TRUE', 'FALSE', 'NOT GIVEN')),
            explanation TEXT,
            FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

CREATE TABLE writing_questions (
            question_id VARCHAR(50) PRIMARY KEY,
            task_type VARCHAR(20) NOT NULL CHECK (task_type IN ('task1', 'task2')),
            min_words INTEGER DEFAULT 150,
            time_limit INTEGER DEFAULT 20,
            rubric TEXT,
            sample_answer TEXT,
            FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

