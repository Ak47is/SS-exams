# IELTS Platform

A modern web-based IELTS practice platform with multi-device support and PostgreSQL database.

## 🎯 Features

- **Multi-Device Support**
  - Admin and student interfaces
  - Network-enabled for LAN deployment
  - Role-based access control
  - Secure PostgreSQL database

- **Full-Featured Listening Test Interface**
  - Audio playback with automatic timing (31:24 + 2 min review)
  - Real-time countdown timer
  - Section-based navigation
  - Progress tracking
  - Answer submission to Firebase Realtime Database

- **Multiple Question Types**
  - Short answer / Fill-in-the-blank
  - Multiple choice (3-4 options)
  - Map labeling with images
  - Diagram labeling with images

- **Admin Panel** (Restricted Access)
  - Create and manage exams
  - Upload audio files (local or URL)
  - Question management
  - Publish/unpublish tests
  - View submissions
  - Student management
  - **Admin Emails**: aminulislam004474@gmail.com, shahsultanweb@gmail.com

- **Audio File Management**
  - Local file uploads stored in `/listening_tracks`
  - External URL support
  - Automatic file validation
  - Support for MP3, WAV, M4A, OGG, FLAC formats

## 📁 Project Structure

```
├── backend/           # Backend FastAPI application
│   ├── main.py       # Main application entry point
│   └── init_db.py    # Database initialization script
├── admin_app.py      # Admin interface application 
├── admin_tools.py    # Admin utilities
├── analytics_system.py # Analytics and reporting
├── backup_system.py  # Backup management
├── config.py         # Configuration management
└── database_factory.py # Database connection handling
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- FastAPI and uvicorn

### Installation

1. **Install PostgreSQL Dependencies**

```bash
pip install fastapi uvicorn psycopg2-binary sqlalchemy python-dotenv
```

2. **Create Database and User**

```bash
# Login as postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE ielts_platform;
CREATE USER ielts_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE ielts_platform TO ielts_user;
```

3. **Configure Environment**

Set environment variables:

```bash
# Windows PowerShell
$env:DATABASE_URL="postgresql://ielts_user:your_password@localhost:5432/ielts_platform"
```

4. **Initialize Database**

```bash
# Create database tables
python backend/init_db.py
```

5. **Start Server**

```bash
# Start FastAPI server (0.0.0.0 allows LAN access)
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 1
```

## 📝 Managing Tests

### Admin Access

**Authentication Method:** Firebase Google OAuth with Email Whitelist

**Access URL:** `/admin/login` or `/admin`

**Authorized Admin Emails:**
- aminulislam004474@gmail.com
- shahsultanweb@gmail.com

**How to Access:**
1. Navigate to `/admin` or `/admin/login`
2. Click "Sign in with Google"
3. Select your Google account
4. If your email is in the whitelist, you'll be granted admin access
5. If not authorized, you'll be redirected to the homepage

**Note:** Only users with whitelisted emails can access the admin panel. All other users will be denied access.

### Creating a New Test

1. **From Admin Panel:**
   - Go to Test Management
   - Click "Create Test"
   - Fill in test details (title, description, duration)
   - Upload audio file or provide URL
   - Add questions to sections
   - Publish test

2. **Programmatically:**

```python
# See /app/scripts/create_ielts_test.py for reference
python3 create_ielts_test.py
```

## 🎵 Audio File Management

### Uploading Audio Files

The platform stores all uploaded audio files in `/app/listening_tracks/` directory.

#### Via Admin Panel:
1. Navigate to Test Management
2. Click on test name
3. Click "Upload Audio" button
4. Choose "Upload File" tab
5. Select audio file (MP3, WAV, M4A, OGG, FLAC)
6. File uploads to `/listening_tracks/` automatically
7. Audio URL is saved to database

#### Via API:
```bash
curl -X POST "http://localhost:8001/api/upload-audio" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@path/to/audio.mp3"
```

Response:
```json
{
  "message": "Audio file uploaded successfully",
  "filename": "unique-id.mp3",
  "audio_url": "/listening_tracks/unique-id.mp3",
  "size": 15728640
}
```

### Supported Audio Formats

- MP3 (`.mp3`)
- WAV (`.wav`)
- M4A (`.m4a`)
- OGG (`.ogg`)
- FLAC (`.flac`)

### Audio File Storage

- **Location:** `/app/listening_tracks/`
- **Naming:** Files are renamed with unique IDs to prevent conflicts
- **Access:** Files are served as static files via `/listening_tracks/{filename}`
- **Size Limit:** Configurable (default: no limit, but consider server storage)

### External Audio URLs

You can also use external audio URLs instead of uploading:
1. Choose "External URL" tab in upload dialog
2. Paste direct URL to audio file
3. URL is validated before saving

## 👥 Role-Based Access Control

### Access Levels

The platform implements role-based access control with two main roles:

**Admin Users:**
- Full access to admin panel
- Test management
- User management
- Analytics and reporting

**Student Users:**
- Access to practice tests
- View and submit answers
- Track progress
- View results

### Authentication

Access control is enforced through:
- Role-based middleware
- Secure session handling
- Admin-only endpoints protection

### Student Dashboard Features

Once authenticated, students can:
- View all available exams
- Start new exams
- View submission history with scores
- Track progress and performance
- Access exam results with detailed breakdowns

### Taking an Exam

1. Login to student account
2. Select an exam from dashboard or homepage
3. Click "Start Test"
4. Listen to audio and answer questions
5. Submit when complete
6. View instant score and feedback

**Note:** Each student can attempt an exam only once. The system tracks attempts to maintain test integrity.

## 🔧 Multi-Device Network Setup

To enable multiple devices to connect:

1. **PostgreSQL Remote Access**
   - Edit pg_hba.conf to allow LAN connections
   - Configure postgresql.conf to listen on all interfaces
   - Restart PostgreSQL service

2. **FastAPI Server**
   - Start server with --host 0.0.0.0 to allow LAN access
   - Default port is 8000 (configurable)

3. **Firewall Configuration**
   - Allow incoming connections on port 8000
   - Allow PostgreSQL port (5432) if needed

4. **Access from Devices**
   - Use server IP address to connect
   - Example: http://192.168.1.100:8000

## 📊 Database Schema

### Firebase Realtime Database

**students/** - Student profiles
```javascript
{
  "{uid}": {
    uid: String,
    email: String,
    name: String,
    photoURL: String,
    phoneNumber: String,
    institution: String,
    department: String,
    rollNumber: String,
    profileCompleted: Boolean,
    createdAt: ISO Timestamp,
    updatedAt: ISO Timestamp
  }
}
```

**submissions/** - Exam submissions
```javascript
{
  "{submissionId}": {
    id: String,
    examId: String,
    examTitle: String,
    studentUid: String,
    studentName: String,
    studentEmail: String,
    answers: Object,
    score: Number,
    totalQuestions: Number,
    percentage: Number,
    startedAt: ISO Timestamp,
    finishedAt: ISO Timestamp,
    createdAt: ISO Timestamp
  }
}
```

### MongoDB Collections (Backend)

**exams** - Exam definitions (hardcoded or managed via admin)
```javascript
{
  id: String,
  title: String,
  description: String,
  audio_url: String,
  audio_source_method: String, // 'local' or 'url'
  loop_audio: Boolean,
  duration_seconds: Number,
  published: Boolean,
  created_at: String,
  updated_at: String,
  is_demo: Boolean,
  question_count: Number,
  submission_count: Number
}
```

**sections** - Exam sections
```javascript
{
  id: String,
  exam_id: String,
  index: Number,
  title: String
}
```

**questions** - Exam questions (stored in backend, not Firebase)
```javascript
{
  id: String,
  exam_id: String,
  section_id: String,
  index: Number,
  type: String, // 'short_answer', 'multiple_choice', 'map_labeling', 'diagram_labeling'
  payload: Object, // Question-specific data with answer_key
  marks: Number,
  created_by: String,
  is_demo: Boolean
}
```
  answers: Object, // { "1": "answer1", "2": "B", ... }
  progress_percent: Number,
  last_playback_time: Number
}
```

## 🎓 IELTS Listening Practice Test 1

A complete IELTS Listening test is pre-installed with the application:

- **Test ID:** `ielts-listening-practice-test-1`
- **Duration:** 33:24 (31:24 audio + 2:00 review)
- **Sections:** 4
- **Questions:** 40
- **Status:** Published and ready for use

### Test Structure:

- **Section 1 (Q1-10):** Job information - Note completion
- **Section 2 (Q11-20):** Ferry facilities - Map labeling + Multiple choice
- **Section 3 (Q21-30):** University presentation - Multiple choice + Note completion
- **Section 4 (Q31-40):** Nuclear energy - Diagram labeling + Note completion

## 🔒 Security Notes

- Change default admin credentials in production
- Configure CORS_ORIGINS properly
- Use HTTPS in production
- Implement rate limiting for file uploads
- Validate file sizes and types
- Regularly backup the database and listening_tracks directory

## 🛠️ Maintenance

### Backing Up Audio Files

```bash
# Backup listening tracks
tar -czf listening_tracks_backup_$(date +%Y%m%d).tar.gz /app/listening_tracks/

# Restore
tar -xzf listening_tracks_backup_YYYYMMDD.tar.gz -C /
```

### Cleaning Up Unused Audio Files

```bash
# List all audio files
ls -lh /app/listening_tracks/

# Remove specific file (use with caution)
rm /app/listening_tracks/filename.mp3
```

### Re-initializing Default Test

```bash
# This will only create the test if it doesn't exist
cd /app/backend
python3 init_ielts_test.py
```

## 📞 Support

For issues or questions, refer to the application logs:

```bash
# Backend logs
tail -f /var/log/supervisor/backend.*.log

# Frontend logs
tail -f /var/log/supervisor/frontend.*.log

# Check service status
sudo supervisorctl status
```

## 📄 License

This project is proprietary software. All rights reserved.

---

**Built with:** FastAPI, React, MongoDB, and ❤️
#   S S - e x a m s  
 