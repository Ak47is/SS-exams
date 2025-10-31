# Phase 2: Backend Configuration for PostgreSQL

## Overview
This phase configures the backend to use PostgreSQL instead of SQLite, enabling multi-device WiFi access.

## Prerequisites
✅ Phase 1 Complete: PostgreSQL database migrated with all data
✅ PostgreSQL running at: localhost:5432
✅ Database: ielts_db
✅ User: ielts_user
✅ Password: ielts_password_123

## Files Created/Modified

### New Files
1. **database_postgres.py** - PostgreSQL database manager
   - Replaces SQLite connection logic
   - Uses psycopg2 for PostgreSQL
   - Implements same interface as database.py

2. **database_factory.py** - Database factory pattern
   - Switches between SQLite and PostgreSQL
   - Uses DATABASE_MODE environment variable
   - Maintains backward compatibility

3. **.env.postgres** - PostgreSQL configuration template
   - Connection settings
   - CORS configuration
   - Server settings

## Setup Steps

### Step 1: Install PostgreSQL Python Driver
```bash
pip install psycopg2-binary
```

### Step 2: Configure Environment
Copy .env.postgres to .env:
```bash
cp backend/.env.postgres backend/.env
```

Or manually set environment variables:
```bash
export DATABASE_MODE=postgres
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432
export POSTGRES_USER=ielts_user
export POSTGRES_PASSWORD=ielts_password_123
export POSTGRES_DB=ielts_db
```

### Step 3: Update server.py Import
Change line 25 in server.py from:
```python
from database import db
```

To:
```python
from database_factory import db
```

### Step 4: Test Connection
Run the backend:
```bash
python backend/server.py
```

Expected output:
```
✓ PostgreSQL connection successful: ielts_user@localhost:5432/ielts_db
✓ Database initialized in POSTGRES mode
```

## Multi-Device Access

### Local Network Setup
1. Find your computer's IP address:
   ```bash
   ipconfig  # Windows
   ifconfig  # Linux/Mac
   ```

2. Access from another device:
   ```
   http://<YOUR_IP>:8000
   ```

### Example
If your computer IP is 192.168.1.100:
- Admin: http://192.168.1.100:8000/admin
- Student: http://192.168.1.100:8000/student
- Teacher: http://192.168.1.100:8000/teacher

## Verification Checklist

- [ ] PostgreSQL running
- [ ] psycopg2-binary installed
- [ ] .env configured with DATABASE_MODE=postgres
- [ ] server.py imports from database_factory
- [ ] Backend starts without errors
- [ ] Can access from local machine
- [ ] Can access from another device on same network

## Troubleshooting

### Connection Refused
- Check PostgreSQL is running
- Verify host/port in .env
- Check firewall settings

### Authentication Failed
- Verify username/password in .env
- Check PostgreSQL user exists
- Verify database exists

### Module Not Found
- Run: pip install psycopg2-binary
- Verify import in server.py

## Next Steps
Phase 3: Frontend Configuration
- Update API endpoints for network access
- Configure CORS for multi-device
- Test from multiple devices

