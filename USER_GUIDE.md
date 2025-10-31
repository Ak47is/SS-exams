# IELTS Platform User Guide

## Table of Contents
1. [Installation Guide](#installation-guide)
2. [Getting Started](#getting-started)
3. [Network Configuration](#network-configuration)
4. [Using the Application](#using-the-application)
5. [Administrator Guide](#administrator-guide)
6. [Troubleshooting](#troubleshooting)

## Installation Guide

### System Requirements
- Windows 10 or later
- PostgreSQL 14 or later
- Minimum 4GB RAM
- 500MB free disk space

### Installing the Application
1. Download the latest executable (`.exe`) file
2. Double-click the executable to start installation
3. Follow the installation wizard
4. When prompted, enter PostgreSQL credentials
5. Complete the installation

### Database Setup
The application requires PostgreSQL database:
1. Make sure PostgreSQL is installed and running
2. Default credentials:
   - Username: postgres
   - Password: 12344123
   - Database: ielts_test
   - Port: 5432

## Getting Started

### First Launch
1. Launch the application from the Start menu or desktop shortcut
2. On first run, the application will:
   - Create necessary database tables
   - Configure network settings
   - Initialize user profiles
3. Login using default admin credentials:
   - Username: admin
   - Password: admin123

### Initial Configuration
1. Change default admin password
2. Configure network settings if using WiFi
3. Set up additional user accounts if needed

## Network Configuration

### Local WiFi Setup
1. Go to Settings > Network Configuration
2. Choose "WiFi Mode"
3. Enter network details:
   - Network name (SSID)
   - Security type
   - Network password (if required)
4. Click "Apply" and wait for confirmation

### Multiple Device Support
The application supports multiple devices connected via local WiFi:
1. All devices must be on the same network
2. Configure PostgreSQL to accept remote connections
3. Maximum recommended concurrent users: 50

## Using the Application

### Student Features
- Take practice tests
- Review previous attempts
- Track progress
- Generate performance reports

### Test Types
1. Reading Tests
   - Multiple choice
   - Fill in the blanks
   - Matching
   - True/False/Not Given

2. Listening Tests
   - Multiple choice
   - Fill in the blanks
   - Form completion
   - Note completion

3. Writing Tests
   - Task 1 (Graph/Chart description)
   - Task 2 (Essay writing)

4. Speaking Tests
   - Interview simulation
   - Topic discussion
   - Follow-up questions

### Progress Tracking
- View test history
- Check scores by section
- Track improvement over time
- Generate progress reports

## Administrator Guide

### Admin Tools
1. Launch admin interface:
   ```
   admin_app.exe
   ```

2. Admin features:
   - User management
   - Test creation and editing
   - Result analysis
   - System monitoring

### Database Management
1. Backup data:
   - Regular backups recommended
   - Use backup_system.py
   - Store backups securely

2. Maintenance:
   - Regular cleanup of old data
   - Performance optimization
   - System health monitoring

### Network Management
1. Monitor connections:
   - Active users
   - Network performance
   - Connection issues

2. Security:
   - SSL encryption
   - User authentication
   - Activity logging

## Troubleshooting

### Common Issues

1. Database Connection Issues
   - Check PostgreSQL service is running
   - Verify credentials
   - Test network connectivity

2. Network Problems
   - Check WiFi connection
   - Verify all devices on same network
   - Check firewall settings

3. Performance Issues
   - Check system resources
   - Monitor database connections
   - Clear temporary files

### Error Codes
- ERR_001: Database connection failed
- ERR_002: Network connectivity issue
- ERR_003: Authentication failed
- ERR_004: File access error

### Support
For additional support:
1. Check documentation in the application folder
2. Contact system administrator
3. Email support: support@shahsultanacademy.com

### Updates
- Check for updates regularly
- Install security patches promptly
- Back up data before updating

## Building from Source

### Requirements
- Python 3.11 or later
- Required packages:
  ```
  pip install -r requirements.txt
  ```

### Build Steps
1. Clone the repository
2. Install dependencies
3. Run build script:
   ```
   python build.py
   ```
4. Find executable in `dist` folder

### Custom Builds
For custom builds:
1. Modify `build_config.py`
2. Run `build_admin_exe.py` for admin tools
3. Use `--custom-options` for specific needs