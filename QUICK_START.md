# IELTS Platform Quick Start Guide

## Executable Installation

### Download and Install
1. Get the latest version from:
   - Admin version: `IELTS_Admin.exe`
   - Student version: `IELTS_Student.exe`
   - Teacher version: `IELTS_Teacher.exe`

2. Quick Installation Steps:
   ```
   1. Double-click the executable
   2. Choose installation directory
   3. Enter database credentials
   4. Create desktop shortcuts (recommended)
   5. Launch the application
   ```

### First Run Configuration
1. Database Setup:
   ```
   Host: localhost
   Port: 5432
   Database: ielts_test
   Username: postgres
   Password: 12344123
   ```

2. Network Mode:
   - Single device: Uses SQLite (default)
   - Multiple devices: Uses PostgreSQL (recommended)

### Running the Application

1. Admin Interface:
   ```
   Launch: IELTS_Admin.exe
   Default login:
   - Username: admin
   - Password: admin123
   ```

2. Student Interface:
   ```
   Launch: IELTS_Student.exe
   Features:
   - Take tests
   - View results
   - Track progress
   ```

3. Teacher Interface:
   ```
   Launch: IELTS_Teacher.exe
   Features:
   - Create tests
   - Grade submissions
   - Monitor students
   ```

## Common Issues and Solutions

### Database Connection
If you see "Database connection failed":
1. Check PostgreSQL is running:
   ```
   Services app > PostgreSQL > Status should be "Running"
   ```
2. Verify credentials in config file
3. Test connection using pgAdmin

### Network Issues
If multiple devices can't connect:
1. Ensure all devices on same network
2. Check firewall settings
3. Verify PostgreSQL remote access

### Performance
For best performance:
1. Run with administrator privileges
2. Keep database maintained
3. Regular system restarts

## Support and Updates

### Getting Help
- Check documentation in installation folder
- Contact support: support@shahsultanacademy.com
- Visit website for tutorials

### Updates
1. Check for updates monthly
2. Always backup before updating
3. Update all components together