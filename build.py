"""
Build script for IELTS Platform
Handles building all applications with proper dependencies
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from build_config import *

def check_requirements():
    """Check if all required tools and dependencies are available"""
    print("Checking build requirements...")
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        raise RuntimeError("Python 3.8 or higher is required")
    
    # Check PyInstaller
    try:
        import PyInstaller
        print(f"PyInstaller version: {PyInstaller.__version__}")
    except ImportError:
        raise RuntimeError("PyInstaller is not installed. Run: pip install pyinstaller")
    
    # Check PostgreSQL client libraries
    if not os.path.exists(PG_LIB_DIR):
        raise RuntimeError(f"PostgreSQL libraries not found at {PG_LIB_DIR}")
    
    # Check required packages
    import pkg_resources
    missing = []
    for package in REQUIRED_PACKAGES:
        try:
            pkg_resources.require(package)
        except pkg_resources.DistributionNotFound:
            missing.append(package.split('>=')[0])
    
    if missing:
        raise RuntimeError(f"Missing required packages: {', '.join(missing)}")
    
    print("All requirements satisfied!")

def clean_build():
    """Clean previous build artifacts"""
    print("Cleaning previous builds...")
    
    # Remove build directories
    dirs_to_clean = ['build', 'dist']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
    
    # Remove spec files
    for spec in Path('.').glob('*.spec'):
        if spec.name not in ['admin.spec', 'teacher.spec', 'student.spec']:
            spec.unlink()
    
    print("Clean completed!")

def build_application(spec_file):
    """Build a single application"""
    print(f"Building {spec_file}...")
    
    # Run PyInstaller
    # Ensure current project path is available to PyInstaller when it runs the spec
    env = os.environ.copy()
    # Prepend project root to PYTHONPATH so spec imports (like build_config) succeed
    project_root = os.path.abspath('.')
    if 'PYTHONPATH' in env and env['PYTHONPATH']:
        env['PYTHONPATH'] = project_root + os.pathsep + env['PYTHONPATH']
    else:
        env['PYTHONPATH'] = project_root

    subprocess.run([
        'pyinstaller',
        '--clean',
        '--noconfirm',
        spec_file
    ], check=True, env=env)
    
    print(f"Build completed for {spec_file}!")

def copy_dependencies():
    """Copy additional dependencies to dist directory"""
    print("Copying dependencies...")
    
    # Ensure all required DLLs are present
    for src, _ in BINARIES:
        if not os.path.exists(src):
            raise RuntimeError(f"Required dependency not found: {src}")
    
    # Copy PostgreSQL configuration files
    pg_config_files = [
        'pg_service.conf',
        'pg_hba.conf',
        'postgresql.conf'
    ]
    
    for config_file in pg_config_files:
        src = os.path.join(PG_HOME, 'data', config_file)
        if os.path.exists(src):
            for app in ['IELTS_Admin', 'IELTS_Teacher', 'IELTS_Student']:
                dst = os.path.join('dist', app, 'postgresql', 'data')
                os.makedirs(dst, exist_ok=True)
                shutil.copy2(src, dst)
    
    print("Dependencies copied!")

def create_installer():
    """Create installers for all applications"""
    print("Creating installers...")
    
    # Create installer directories
    installer_dir = Path('installers')
    installer_dir.mkdir(exist_ok=True)
    
    # Copy applications to installer directory
    for app in ['IELTS_Admin', 'IELTS_Teacher', 'IELTS_Student']:
        src = os.path.join('dist', app)
        dst = os.path.join('installers', app)
        
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    
    # Create batch files for easy launching
    for app in ['IELTS_Admin', 'IELTS_Teacher', 'IELTS_Student']:
        with open(os.path.join('installers', app, 'launch.bat'), 'w') as f:
            f.write(f'@echo off\nstart "" "%~dp0{app}.exe"\n')
    
    print("Installers created!")

def main():
    """Main build process"""
    try:
        # Preparation
        check_requirements()
        clean_build()
        
        # Build all applications
        for spec in ['admin.spec', 'teacher.spec', 'student.spec']:
            build_application(spec)
        
        # Post-build steps
        copy_dependencies()
        create_installer()
        
        print("\nBuild process completed successfully!")
        print("Installers can be found in the 'installers' directory")
        
    except Exception as e:
        print(f"\nBuild failed: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()