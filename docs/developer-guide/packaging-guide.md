# Packaging and Release Guide

This document provides detailed instructions on packaging the service monitoring system into executable files and releasing to different platforms.

## Overview

The system uses PyInstaller to package Python applications into standalone executable files, supporting Windows, macOS, and Linux platforms. Packaged applications can run without Python environment.

## Pre-Packaging Preparation

### 1. Environment Check

```bash
# Ensure virtual environment is activated
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Check dependency integrity
pip check

# Run tests to ensure functionality
python -m pytest tests/ -v
```

### 2. Clean Project

```bash
# Clean temporary files
find . -type f -name "*.pyc" -delete
find . -type d -name "__pycache__" -delete
find . -type d -name "*.egg-info" -exec rm -rf {} +

# Clean log files
rm -rf logs/*

# Clean build cache
rm -rf build/ dist/ *.spec

# Clean database (optional)
rm -f data/*.db
```

### 3. Update Version Information

```python
# Update version number in __init__.py or version.py
__version__ = "1.0.0"
__build__ = "20240125"
```

### 4. Prepare Icon Files

Ensure icon files exist:

- Windows: `res/favicon.ico` (256x256)
- macOS: `res/favicon.icns` (512x512)
- Linux: `res/favicon.png` (256x256)

## PyInstaller Configuration

### 1. Install PyInstaller

```bash
pip install pyinstaller
```

### 2. Create Packaging Configuration

#### Windows Configuration (build_windows.spec)

```python
# -*- mode: python ; coding: utf-8 -*-

import sys
sys.setrecursionlimit(5000)

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['src'],
    binaries=[],
    datas=[
        ('res', 'res'),
        ('config', 'config'),
        ('i18n', 'i18n'),
        ('data', 'data'),
    ],
    hiddenimports=[
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'PyQt5.QtNetwork',
        'PyQt5.QtPrintSupport',
        'PyQt5.QtSql',
        'apscheduler',
        'apscheduler.schedulers.qt',
        'apscheduler.executors.pool',
        'requests',
        'sqlite3',
        'pymysql',
        'psycopg2',
        'cx_Oracle',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='job-monitor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='res/favicon.ico',
)
```

### 3. Create Packaging Script

#### Windows Packaging Script (build_windows.py)

```python
#!/usr/bin/env python3
"""
Windows platform packaging script
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def clean_build():
    """Clean build files"""
    print("Cleaning build files...")

    dirs_to_clean = ['build', 'dist', '__pycache__']
    files_to_clean = ['*.spec', '*.pyc']

    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"Deleted: {dir_name}")

    for pattern in files_to_clean:
        for file_path in Path('.').glob(pattern):
            file_path.unlink()
            print(f"Deleted: {file_path}")

def install_dependencies():
    """Install dependencies"""
    print("Installing dependencies...")

    # Upgrade pip
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])

    # Install project dependencies
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])

    # Install PyInstaller
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])

def build_application():
    """Build application"""
    print("Building application...")

    # Build command
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=job-monitor',
        '--windowed',
        '--onefile',
        '--icon=res/favicon.ico',
        '--add-data=res;res',
        '--add-data=config;config',
        '--add-data=i18n;i18n',
        '--add-data=data;data',
        '--hidden-import=PyQt5.QtCore',
        '--hidden-import=PyQt5.QtGui',
        '--hidden-import=PyQt5.QtWidgets',
        '--hidden-import=PyQt5.QtNetwork',
        '--hidden-import=PyQt5.QtPrintSupport',
        '--hidden-import=PyQt5.QtSql',
        '--hidden-import=apscheduler',
        '--hidden-import=apscheduler.schedulers.qt',
        '--hidden-import=apscheduler.executors.pool',
        '--hidden-import=requests',
        '--hidden-import=sqlite3',
        '--hidden-import=pymysql',
        '--hidden-import=psycopg2',
        '--hidden-import=cx_Oracle',
        'main.py'
    ]

    # Execute build
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("Build failed:")
        print(result.stderr)
        return False

    print("Build successful!")
    return True

def create_installer():
    """Create installer (optional)"""
    print("Creating installer...")

    # You can use NSIS, Inno Setup, or other tools to create installer
    # Example: Create simple ZIP package

    import zipfile
    from datetime import datetime

    # Create release package
    version = "1.0.0"
    timestamp = datetime.now().strftime("%Y%m%d")
    zip_name = f"job-monitor-v{version}-{timestamp}-windows.zip"

    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add executable file
        zipf.write('dist/job-monitor.exe', 'job-monitor.exe')

        # Add resource files
        for root, dirs, files in os.walk('res'):
            for file in files:
                file_path = os.path.join(root, file)
                arc_path = os.path.relpath(file_path, '.')
                zipf.write(file_path, arc_path)

        # Add configuration file
        zipf.write('config/config.example.json', 'config/config.example.json')

        # Add documentation
        if os.path.exists('README.md'):
            zipf.write('README.md', 'README.md')

        # Add license
        if os.path.exists('LICENSE'):
            zipf.write('LICENSE', 'LICENSE')

    print(f"Installer created: {zip_name}")

def main():
    """Main function"""
    print("=== Job Monitor Windows Packaging Script ===")

    # Check if in project root
    if not os.path.exists('main.py'):
        print("Error: Please run this script in project root directory")
        sys.exit(1)

    # Clean build files
    clean_build()

    # Install dependencies
    install_dependencies()

    # Build application
    if build_application():
        # Create installer
        create_installer()
        print("Packaging complete!")
    else:
        print("Packaging failed!")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

## Universal Packaging Script

### Create Universal Packaging Script (build.py)

```python
#!/usr/bin/env python3
"""
Universal packaging script - supports multiple platforms
"""

import os
import sys
import platform
import subprocess
from pathlib import Path

def get_platform():
    """Get current platform"""
    system = platform.system().lower()
    if system == 'windows':
        return 'windows'
    elif system == 'darwin':
        return 'macos'
    elif system == 'linux':
        return 'linux'
    else:
        return 'unknown'

def run_platform_script():
    """Run platform-specific packaging script"""
    platform_name = get_platform()

    if platform_name == 'windows':
        script = 'build_windows.py'
    elif platform_name == 'macos':
        script = 'build_macos.py'
    elif platform_name == 'linux':
        script = 'build_linux.py'
    else:
        print(f"Unsupported platform: {platform.system()}")
        return False

    if not os.path.exists(script):
        print(f"Packaging script not found: {script}")
        return False

    print(f"Running {platform_name} packaging script...")
    result = subprocess.run([sys.executable, script])

    return result.returncode == 0

def main():
    """Main function"""
    print("=== Job Monitor Universal Packaging Script ===")
    print(f"Current platform: {platform.system()} {platform.release()}")

    # Run platform-specific script
    if run_platform_script():
        print("Packaging complete!")
    else:
        print("Packaging failed!")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

## Post-Packaging Testing

### 1. Basic Functionality Testing

```bash
# Run packaged application
# Windows
dist\job-monitor.exe

# macOS
dist/job-monitor.app/Contents/MacOS/job-monitor

# Linux
dist/job-monitor

# Test basic functionality
# - Interface displays normally
# - Task creation and editing
# - Notification sending
# - Data storage
```

### 2. Performance Testing

```bash
# Check startup time
# Check memory usage
# Check CPU usage
# Check disk I/O
```

### 3. Compatibility Testing

```bash
# Test on different system versions
# Windows: 7, 8, 10, 11
# macOS: 10.14, 10.15, 11, 12, 13
# Linux: Ubuntu 18.04, 20.04, 22.04
```

## Release Process

### 1. Version Management

```bash
# Create version tag
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0

# Create release branch
git checkout -b release/v1.0.0
```

### 2. Create Release Package

```bash
# Create release directory
mkdir releases/v1.0.0

# Copy packaged files
cp dist/job-monitor.exe releases/v1.0.0/
cp dist/job-monitor.dmg releases/v1.0.0/
cp dist/job-monitor.tar.gz releases/v1.0.0/

# Create checksums
cd releases/v1.0.0
sha256sum * > SHA256SUMS
```

### 3. Create Release Notes

```markdown
# Job Monitor v1.0.0 Release Notes

## New Features

- Added database check task type
- SMS notification support
- Task dependency support

## Improvements

- Optimized interface response speed
- Improved error handling mechanism
- Enhanced logging functionality

## Fixes

- Fixed task scheduling exception
- Fixed notification sending failure
- Fixed memory leak issue

## Downloads

- Windows: [job-monitor-v1.0.0-windows.zip](download link)
- macOS: [job-monitor-v1.0.0.dmg](download link)
- Linux: [job-monitor-v1.0.0-linux.tar.gz](download link)

## Checksums

SHA256(job-monitor-v1.0.0-windows.zip) = xxxxxxxx
SHA256(job-monitor-v1.0.0.dmg) = xxxxxxxx
SHA256(job-monitor-v1.0.0-linux.tar.gz) = xxxxxxxx
```

## Summary

Through this guide, you should have learned how to package the service monitoring system into executable files and release to different platforms. Packaging process requires attention to the following points:

1. **Environment Preparation**: Ensure development environment is clean and dependencies are complete
2. **Configuration Optimization**: Choose appropriate configuration based on target platform
3. **Testing Verification**: Fully test functionality after packaging
4. **Release Management**: Use version control and release processes

### Best Practices:

- Regularly clean build cache
- Use version control to manage packaging scripts
- Automate packaging process
- Thoroughly test packaged applications
- Provide detailed release notes

### Common Issues:

- **Package size too large**: Use excludes to exclude unnecessary modules
- **Slow startup**: Optimize hiddenimports configuration
- **Compatibility issues**: Package on target platform
- **Signing issues**: Ensure certificate is valid and configured correctly
