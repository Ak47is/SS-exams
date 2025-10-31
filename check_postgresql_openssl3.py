"""
PostgreSQL Installation Verification Script (OpenSSL 3.x Compatible)
Checks for required PostgreSQL components and client libraries
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def get_default_pg_paths():
    """Get default PostgreSQL installation paths based on OS"""
    if platform.system() == 'Windows':
        # Get user's home directory
        user_home = os.path.expanduser('~')
        paths = [
            r"C:\Program Files\PostgreSQL",
            r"C:\Program Files (x86)\PostgreSQL",
            os.path.join(user_home, "PostgreSQL"),
            user_home,  # Check directly in user's home directory
            r"C:\PostgreSQL"  # Root directory check
        ]
        
        # Add potential version-specific paths
        for version in ["18", "17", "15", "14", "13"]:
            paths.append(os.path.join(user_home, f"PostgreSQL{version}"))
            paths.append(rf"C:\Program Files\PostgreSQL\{version}")
    else:
        paths = [
            "/usr/lib/postgresql",
            "/usr/local/postgresql",
            "/opt/postgresql"
        ]
    return paths

def find_postgresql():
    """Find PostgreSQL installation"""
    pg_paths = get_default_pg_paths()
    
    # Check each potential PostgreSQL path
    for base_path in pg_paths:
        if os.path.exists(base_path):
            # Look for version-specific directories
            versions = []
            try:
                for item in os.listdir(base_path):
                    version_path = os.path.join(base_path, item)
                    if os.path.isdir(version_path) and item[0].isdigit():
                        versions.append((item, version_path))
            except PermissionError:
                print(f"Warning: Permission denied accessing {base_path}")
                continue
            
            if versions:
                # Sort by version number
                versions.sort(reverse=True)
                return versions[0]  # Return newest version
    
    return None

def check_client_libraries(pg_path):
    """Check for required client libraries (OpenSSL 3.x)"""
    required_files = [
        ('bin/libcrypto-3-x64.dll', 'OpenSSL 3.x crypto library'),
        ('bin/libssl-3-x64.dll', 'OpenSSL 3.x SSL library')
    ]
    
    missing = []
    for file_path, desc in required_files:
        full_path = os.path.join(pg_path, file_path.replace('/', os.path.sep))
        if not os.path.exists(full_path):
            missing.append((file_path, desc))
    
    return missing

def check_psql_command():
    """Check if psql command is available"""
    try:
        result = subprocess.run(['psql', '--version'], 
                              capture_output=True, 
                              text=True)
        return True, result.stdout
    except:
        return False, None

def check_pg_config():
    """Check pg_config availability and get PostgreSQL information"""
    try:
        result = subprocess.run(['pg_config', '--version'], 
                              capture_output=True, 
                              text=True)
        return True, result.stdout
    except:
        return False, None

def update_path_variable(pg_path):
    """Update system PATH with PostgreSQL directories"""
    try:
        if platform.system() == 'Windows':
            # Get current PATH
            current_path = os.environ.get('PATH', '')
            
            # Paths to add
            new_paths = [
                os.path.join(pg_path, 'bin'),
                os.path.join(pg_path, 'lib')
            ]
            
            # Remove these paths if they already exist
            current_paths = current_path.split(os.pathsep)
            current_paths = [p for p in current_paths 
                           if not any(n.lower() in p.lower() 
                                    for n in new_paths)]
            
            # Add new paths
            paths_to_set = new_paths + current_paths
            
            # Create PowerShell command
            ps_paths = os.pathsep.join(paths_to_set)
            ps_command = f'[Environment]::SetEnvironmentVariable("Path", "{ps_paths}", "User")'
            
            # Execute command
            subprocess.run(['powershell', '-Command', ps_command], check=True)
            
            # Also update current process environment
            os.environ['PATH'] = os.pathsep.join([current_path] + new_paths)
            return True
            
    except Exception as e:
        print(f"Error updating PATH: {e}")
    return False

def main():
    """Main verification process"""
    print("PostgreSQL Installation Verification\n")
    
    # Check PostgreSQL installation
    print("Checking PostgreSQL installation...")
    pg_version_path = find_postgresql()
    
    if pg_version_path:
        version, path = pg_version_path
        print(f"✓ PostgreSQL {version} found at: {path}")
        
        # Check client libraries
        print("\nChecking client libraries...")
        missing = check_client_libraries(path)
        if missing:
            print("! Missing required OpenSSL 3.x files:")
            for file_path, desc in missing:
                print(f"  - {file_path} ({desc})")
            print("\nPlease reinstall PostgreSQL with the following components:")
            print("1. Client Tools Binaries")
            print("2. Client Development Libraries")
        else:
            print("✓ All required OpenSSL 3.x libraries found")
            
        # Check commands
        print("\nChecking psql command...")
        psql_ok, psql_version = check_psql_command()
        if psql_ok:
            print(f"✓ psql available: {psql_version.strip()}")
        else:
            print("✕ psql command not found in PATH")
            print("  Add PostgreSQL bin directory to system PATH")
        
        print("\nChecking pg_config...")
        pg_config_ok, pg_config_info = check_pg_config()
        if pg_config_ok:
            print("✓ pg_config available")
        else:
            print("✕ pg_config not found in PATH")
            print("  Add PostgreSQL bin directory to system PATH")
        
        # Try to fix PATH if needed
        if not psql_ok or not pg_config_ok:
            print("\nAttempting to fix PATH environment variable...")
            if update_path_variable(path):
                print("✓ PATH updated successfully")
                print("Please restart your terminal or IDE for changes to take effect")
            else:
                print("✕ Failed to update PATH")
        
        return psql_ok and pg_config_ok and not missing
        
    else:
        print("✕ PostgreSQL installation not found in default locations")
        print("\nPlease install PostgreSQL:")
        print("1. Download from: https://www.postgresql.org/download/")
        print("2. During installation, select:")
        print("   - PostgreSQL Server")
        print("   - Client Tools Binaries")
        print("   - Client Development Libraries")
        return False

if __name__ == '__main__':
    sys.exit(0 if main() else 1)