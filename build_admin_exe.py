#!/usr/bin/env python3
"""
Build Admin.exe from launcher.py using PyInstaller
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    # Get project root
    project_root = Path(__file__).parent
    backend_dir = project_root / 'backend'
    dist_dir = project_root / 'installer' / 'admin_installer' / 'dist'
    
    # Create dist directory if it doesn't exist
    dist_dir.mkdir(parents=True, exist_ok=True)
    
    print("🔨 Building Admin.exe...")
    print("")
    
    # Build command
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--windowed',
        '--name', 'Admin',
        '--distpath', str(dist_dir),
        '--workpath', str(project_root / 'build'),
        '--specpath', str(project_root / 'build'),
        '--add-data', f'{backend_dir / "data"};data',
        '--add-data', f'{project_root / "frontend" / "build"};frontend',
        '--hidden-import=uvicorn',
        '--hidden-import=fastapi',
        '--hidden-import=starlette',
        '--hidden-import=pydantic',
        '--hidden-import=sqlalchemy',
        str(backend_dir / 'launcher.py')
    ]
    
    print(f"Command: {' '.join(cmd)}")
    print("")
    
    try:
        result = subprocess.run(cmd, check=True)
        print("")
        print("✅ Admin.exe built successfully!")
        print(f"📦 Location: {dist_dir / 'Admin.exe'}")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        return 1
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())

