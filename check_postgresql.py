"""
PostgreSQL Installation Verification Script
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
        for version in ["18", "15", "14", "13"]:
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
    """Check for required client libraries"""
    required_files = {
        'Windows': [
            ('bin/libpq.dll', 'PostgreSQL client library'),
            ('bin/libcrypto-1_1-x64.dll', 'OpenSSL crypto library'),
            ('bin/libssl-1_1-x64.dll', 'OpenSSL SSL library'),
            ('lib/libpq.lib', 'PostgreSQL import library')
        ],
        'Linux': [
            ('lib/libpq.so', 'PostgreSQL client library'),
            ('lib/libcrypto.so', 'OpenSSL crypto library'),
            ('lib/libssl.so', 'OpenSSL SSL library')
        ]
    }
    
    os_type = platform.system()
    missing_files = []
    
    for file_path, description in required_files.get(os_type, []):
        full_path = os.path.join(pg_path, file_path)
        if not os.path.exists(full_path):
            missing_files.append((file_path, description))
    
    return missing_files

def check_psql_command():
    """Check if psql command is available"""
    try:
        result = subprocess.run(['psql', '--version'], 
                              capture_output=True, 
                              text=True)
        return result.returncode == 0, result.stdout
    except FileNotFoundError:
        return False, None

def check_pg_config():
    """Check pg_config availability and get PostgreSQL information"""
    try:
        result = subprocess.run(['pg_config'], 
                              capture_output=True, 
                              text=True)
        return result.returncode == 0, result.stdout
    except FileNotFoundError:
        return False, None

def update_path_variable(pg_path):
    """Update system PATH with PostgreSQL directories"""
    if platform.system() != 'Windows':
        return False

    try:
        # Get current PATH
        current_path = os.environ.get('PATH', '')
        paths = current_path.split(os.pathsep)
        
        # Directories to add
        bin_dir = os.path.join(pg_path, 'bin')
        lib_dir = os.path.join(pg_path, 'lib')
        
        # Add directories if they exist and aren't already in PATH
        new_paths = []
        if os.path.exists(bin_dir) and bin_dir not in paths:
            new_paths.append(bin_dir)
        if os.path.exists(lib_dir) and lib_dir not in paths:
            new_paths.append(lib_dir)
            
        if new_paths:
            # Create PowerShell command to update PATH
            ps_command = (
                f'[Environment]::SetEnvironmentVariable('
                f'"PATH", '
                f'"{os.pathsep.join([current_path] + new_paths)}", '
                f'"User")'
            )
            
            # Execute PowerShell command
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
            print("! Missing required files:")
            for file_path, desc in missing:
                print(f"  - {file_path} ({desc})")
            print("\nPlease reinstall PostgreSQL with the following components:")
            print("1. Client Tools Binaries")
            print("2. Client Development Libraries")
        else:
            print("✓ All required client libraries found")
    else:
        print("✕ PostgreSQL installation not found in default locations")
        print("\nPlease install PostgreSQL:")
        print("1. Download from: https://www.postgresql.org/download/")
        print("2. During installation, select:")
        print("   - Client Tools Binaries")
        print("   - Client Development Libraries")
        return False
    
    # Check psql command
    print("\nChecking psql command...")
    psql_ok, psql_version = check_psql_command()
    if psql_ok:
        print(f"✓ psql available: {psql_version.strip()}")
    else:
        print("✕ psql command not found in PATH")
        print("  Add PostgreSQL bin directory to system PATH")
    
    # Check pg_config
    print("\nChecking pg_config...")
    pg_config_ok, pg_config_info = check_pg_config()
    if pg_config_ok:
        print("✓ pg_config available")
    else:
        print("✕ pg_config not found in PATH")
        print("  Add PostgreSQL bin directory to system PATH")
    
    # Try to fix PATH if PostgreSQL is found but commands aren't accessible
    if pg_version_path and (not psql_ok or not pg_config_ok):
        version, path = pg_version_path
        print("\nAttempting to fix PATH environment variable...")
        if update_path_variable(path):
            print("✓ PATH updated successfully")
            print("Please restart your terminal or IDE for changes to take effect")
            # Recheck commands with updated PATH
            psql_ok, psql_version = check_psql_command()
            pg_config_ok, pg_config_info = check_pg_config()
    
    # Final status
    if pg_version_path and not missing and psql_ok and pg_config_ok:
        print("\n✓ PostgreSQL installation is complete and properly configured")
        return True
    else:
        print("\n! PostgreSQL installation needs attention")
        print("  Please fix the issues mentioned above")
        
        if missing:
            print("\nMissing files might be in a different location.")
            print("Please check these paths for the required files:")
            print(f"1. {os.path.expanduser('~')}\\PostgreSQL18\\bin")
            print(f"2. {os.path.expanduser('~')}\\PostgreSQL\\18\\bin")
            print(f"3. C:\\Program Files\\PostgreSQL\\18\\bin")
            print("\nIf found, copy these files to your PostgreSQL bin directory:")
            for file_path, desc in missing:
                print(f"  - {file_path}")
        
        return False

if __name__ == '__main__':
    sys.exit(0 if main() else 1)