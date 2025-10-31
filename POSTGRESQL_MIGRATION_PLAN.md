# PostgreSQL Migration Plan for Local Network Use

## 📋 Current System Analysis

### Existing Database Structure
- Currently using SQLite (local file-based)
- Location: `%APPDATA%\IELTS-Platform\ielts.db`
- Tables: roles, students, teachers, questions, tracks, sections, submissions, etc.
- All applications share the same database file

### Current Limitations
- SQLite doesn't support multiple network connections effectively
- No built-in network access
- Limited concurrent write operations
- Not suitable for multiple devices over WiFi

## 🎯 Migration Goals

1. Enable multiple device access over local WiFi
2. Support concurrent users (teachers/students)
3. Maintain existing functionality
4. Preserve all data during migration
5. Keep the system working offline within the local network

## 📦 Implementation Plan

### Phase 1: PostgreSQL Setup (30 minutes)

1. Install PostgreSQL Server
   ```sql
   -- Use provided setup script
   backend/setup_postgresql.sql
   ```

2. Create Database Users and Permissions
   - Database: ielts_db
   - User: ielts_user
   - Password: ielts_password_123

3. Configure Network Access
   - Edit postgresql.conf for network access
   - Configure pg_hba.conf for local network access

### Phase 2: Code Migration (1 hour)

1. Update Database Factory
   ```python
   # backend/database_factory.py
   - Enable dynamic switching between SQLite and PostgreSQL
   - Update connection management
   - Implement connection pooling
   ```

2. Implement PostgreSQL Module
   ```python
   # backend/database_postgres.py
   - Port all SQLite queries to PostgreSQL
   - Implement connection pooling
   - Add error handling
   ```

3. Update Configuration
   ```python
   # backend/database_config.py
   - Add network mode detection
   - Configure database URLs
   - Set up connection pools
   ```

### Phase 3: Data Migration (30 minutes)

1. Create Migration Script
   ```python
   # backend/migrations/sqlite_to_postgres.py
   - Export data from SQLite
   - Import data to PostgreSQL
   - Verify data integrity
   ```

2. Run Data Migration
   - Backup current SQLite database
   - Execute migration script
   - Verify all data transferred correctly

### Phase 4: Network Configuration (1 hour)

1. Update Server Configuration
   ```python
   # backend/server.py
   - Listen on all network interfaces (0.0.0.0)
   - Configure CORS for local network
   - Add connection pooling
   ```

2. Update Client Configuration
   ```python
   # frontend/src/config.js
   - Add server discovery
   - Configure network mode
   - Add connection retry logic
   ```

3. Update Build Configuration
   ```python
   # build/windows-exe/shared/config.py
   - Add network mode settings
   - Configure database connection
   - Add server discovery
   ```

## 🔧 Technical Changes Required

### 1. Database Connection Changes
```python
# FROM:
DATABASE_PATH = str(APP_DATA_DIR / 'ielts.db')
conn = sqlite3.connect(DATABASE_PATH)

# TO:
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL, pool_size=20, max_overflow=40)
```

### 2. Query Modifications
```python
# FROM: SQLite-specific queries
cursor.execute('SELECT COUNT(*) FROM sqlite_master')

# TO: PostgreSQL-compatible queries
cursor.execute('SELECT COUNT(*) FROM information_schema.tables')
```

### 3. Environment Configuration
```bash
# Local Network Mode
NETWORK_MODE=true
DATABASE_MODE=postgres
POSTGRES_HOST=192.168.1.100
POSTGRES_PORT=5432
POSTGRES_DB=ielts_db
POSTGRES_USER=ielts_user
POSTGRES_PASSWORD=ielts_password_123
```

## 🔍 Testing Plan

### 1. Unit Tests
- Test database connections
- Verify CRUD operations
- Check connection pooling
- Test concurrent access

### 2. Integration Tests
- Test multi-device access
- Verify data synchronization
- Check network performance
- Test offline fallback

### 3. End-to-End Tests
- Test all applications over network
- Verify real-time updates
- Check concurrent user support
- Validate data integrity

## 🚀 Deployment Steps

1. **Prepare Server**
   - Install PostgreSQL
   - Configure network access
   - Create database and user

2. **Deploy Database**
   - Run setup script
   - Migrate existing data
   - Verify data integrity

3. **Update Applications**
   - Build new versions with PostgreSQL support
   - Update configuration files
   - Deploy to all devices

4. **Network Setup**
   - Configure WiFi access
   - Set up IP addressing
   - Configure firewalls

## ⚠️ Important Considerations

1. **Backup**
   - Take full backup of SQLite database
   - Document current configuration
   - Create rollback plan

2. **Network Security**
   - Limit database access to local network
   - Use strong passwords
   - Configure firewall rules

3. **Performance**
   - Monitor connection pool usage
   - Track query performance
   - Monitor network bandwidth

4. **Offline Support**
   - Implement connection retry logic
   - Add offline data caching
   - Handle network interruptions

## 📋 Execution Timeline

1. **Phase 1** (30 minutes)
   - PostgreSQL installation
   - Database creation
   - Network configuration

2. **Phase 2** (1 hour)
   - Code migration
   - Query updates
   - Connection pooling

3. **Phase 3** (30 minutes)
   - Data migration
   - Data verification
   - Backup creation

4. **Phase 4** (1 hour)
   - Network setup
   - Application updates
   - Testing and verification

Total estimated time: 3 hours

## 🎯 Success Criteria

1. All devices can access the system over WiFi
2. Data synchronizes correctly across devices
3. System performs well with concurrent users
4. All existing functionality works as before
5. Data remains consistent across all devices

## 📞 Support & Troubleshooting

### Common Issues
1. Database connection failures
2. Network connectivity issues
3. Data synchronization problems
4. Performance bottlenecks

### Solutions
1. Check network connectivity
2. Verify PostgreSQL service
3. Check connection pools
4. Monitor server logs