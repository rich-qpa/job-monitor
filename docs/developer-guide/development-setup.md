# Development Setup Guide

This document provides detailed instructions on setting up the development environment for the service monitoring system, including system requirements, dependency installation, and development tool configuration.

## System Requirements

### 1. Hardware Requirements

| Component | Minimum       | Recommended  |
| --------- | ------------- | ------------ |
| CPU       | Dual-core 2.0GHz | Quad-core 2.5GHz+ |
| Memory    | 4GB           | 8GB+         |
| Disk      | 10GB free space | 20GB+ SSD    |
| Network   | Stable connection | High-speed connection |

### 2. Software Requirements

| Software     | Minimum Version                              | Recommended Version                           |
| ------------ | -------------------------------------------- | -------------------------------------------- |
| OS           | Windows 10 / macOS 10.14 / Ubuntu 18.04     | Windows 11 / macOS 12 / Ubuntu 22.04        |
| Python       | 3.8                                          | 3.9+                                         |
| Git          | 2.20                                         | 2.30+                                        |

### 3. Supported Operating Systems

- **Windows**: Windows 10 and above

## Setup Steps

### 1. Install Python

#### Windows System

1. **Download Python Installer**
   - Visit [Python official website](https://www.python.org/downloads/)
   - Download Python 3.9+ Windows installer

2. **Install Python**

   ```powershell
   # Run installer, check "Add Python to PATH"
   # Select "Customize installation"
   # Ensure "pip" and "py launcher" are checked
   # Click "Install Now"
   ```

3. **Verify Installation**
   ```powershell
   python --version
   pip --version
   ```

#### macOS System

1. **Install using Homebrew (recommended)**

   ```bash
   # Install Homebrew (if not already installed)
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

   # Install Python
   brew install python@3.9
   ```

2. **Verify Installation**
   ```bash
   python3 --version
   pip3 --version
   ```

#### Linux System

1. **Ubuntu/Debian**

   ```bash
   # Update package list
   sudo apt update

   # Install Python and pip
   sudo apt install python3.9 python3.9-pip python3.9-venv
   ```

2. **CentOS/RHEL**

   ```bash
   # Enable EPEL repository
   sudo yum install epel-release

   # Install Python
   sudo yum install python39 python39-pip
   ```

3. **Verify Installation**
   ```bash
   python3.9 --version
   pip3.9 --version
   ```

### 2. Install Git

#### Windows System

1. **Download Git**
   - Visit [Git official website](https://git-scm.com/download/win)
   - Download Git Windows installer

2. **Install Git**

   ```powershell
   # Run installer
   # Select "Use Git from Windows Command Prompt"
   # Keep other options as default
   ```

3. **Verify Installation**
   ```powershell
   git --version
   ```

#### macOS System

1. **Install using Homebrew (recommended)**

   ```bash
   brew install git
   ```

2. **Verify Installation**
   ```bash
   git --version
   ```

#### Linux System

1. **Ubuntu/Debian**

   ```bash
   sudo apt install git
   ```

2. **CentOS/RHEL**

   ```bash
   sudo yum install git
   ```

3. **Verify Installation**
   ```bash
   git --version
   ```

### 3. Clone Project Code

1. **Create Project Directory**

   ```bash
   # Windows (PowerShell)
   mkdir D:\Projects
   cd D:\Projects

   # macOS/Linux
   mkdir -p ~/Projects
   cd ~/Projects
   ```

2. **Clone Repository**
   ```bash
   git clone https://github.com/yourusername/job-monitor.git
   cd job-monitor
   ```

### 4. Create Virtual Environment

#### Create Virtual Environment

```bash
# Windows
python -m venv venv

# macOS/Linux
python3 -m venv venv
```

#### Activate Virtual Environment

```bash
# Windows (PowerShell)
.\venv\Scripts\activate

# Windows (Command Prompt)
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

#### Verify Virtual Environment

```bash
# Check Python path
which python  # macOS/Linux
where python  # Windows

# Check pip path
which pip  # macOS/Linux
where pip  # Windows
```

### 5. Install Project Dependencies

#### Install Basic Dependencies

```bash
# Ensure virtual environment is activated
pip install --upgrade pip

# Install project dependencies
pip install -r requirements.txt
```

#### Verify Dependency Installation

```bash
# Check installed packages
pip list

# Test importing main modules
python -c "import PyQt5; print('PyQt5:', PyQt5.__version__)"
python -c "import apscheduler; print('APScheduler:', apscheduler.__version__)"
python -c "import requests; print('Requests:', requests.__version__)"
```

### 6. Install Development Tools

#### Code Editor/IDE

**VS Code (recommended)**

```bash
# Download: https://code.visualstudio.com/
# Install Python extension
# Install following extensions:
# - Python
# - Pylance
# - Python Extension Pack
# - GitLens
```

**PyCharm (optional)**

```bash
# Download: https://www.jetbrains.com/pycharm/download/
# Choose Community version (free) or Professional version (paid)
```

#### Code Quality Tools

```bash
# Install code formatter
pip install black

# Install code linter
pip install flake8

# Install type checker
pip install mypy

# Install import sorter
pip install isort
```

#### Git Tools

```bash
# Configure Git user info
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Configure Git editor (optional)
git config --global core.editor "code --wait"  # VS Code
git config --global core.editor "pycharm"     # PyCharm
```

### 7. Configure Development Environment

#### Create Configuration File

```bash
# Copy example configuration file
cp config/config.example.json config/config.json

# Edit configuration file
# Windows
notepad config/config.json

# macOS/Linux
nano config/config.json
```

#### Configure Log Level

```python
# In development environment, set DEBUG level
# config/config.json
{
    "logging": {
        "level": "DEBUG",
        "file": "logs/app.log",
        "max_size": "10MB",
        "backup_count": 5
    }
}
```

#### Configure Database

```python
# Use SQLite for development (default configuration)
# config/config.json
{
    "database": {
        "type": "sqlite",
        "path": "data/monitor.db"
    }
}
```

### 8. Verify Development Environment

#### Run Basic Tests

```bash
# Test Python imports
python -c "
import sys
sys.path.append('src')
from core.task_scheduler import TaskScheduler
from database.db_manager import DatabaseManager
print('✓ Basic import test passed')
"
```

#### Run Application

```bash
# Start application
python main.py

# If you see the main interface, environment setup is successful
```

#### Run Tests

```bash
# Run unit tests (if available)
python -m pytest tests/ -v

# Or run specific test file
python -m pytest tests/test_basic.py -v
```

## Development Tools Configuration

### 1. VS Code Configuration

#### Create VS Code Configuration File

Create `.vscode/settings.json` in project root:

```json
{
  "python.defaultInterpreterPath": "./venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "python.linting.pylintEnabled": false,
  "python.formatting.provider": "black",
  "python.sortImports.args": ["--profile", "black"],
  "python.analysis.autoImportCompletions": true,
  "python.analysis.typeCheckingMode": "basic",
  "files.exclude": {
    "**/__pycache__": true,
    "**/*.pyc": true,
    "**/venv": true,
    "**/.git": true
  },
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  },
  "python.analysis.extraPaths": ["src"]
}
```

#### Create Debug Configuration

Create `.vscode/launch.json` in project root:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Main",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/main.py",
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/src"
      },
      "args": ["--debug"]
    },
    {
      "name": "Python: Current File",
      "type": "python",
      "request": "launch",
      "program": "${file}",
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/src"
      }
    }
  ]
}
```

### 2. PyCharm Configuration

#### Project Configuration

1. **Open Project**
   - Launch PyCharm
   - Select "Open" or "File" -> "Open"
   - Select project root directory

2. **Configure Python Interpreter**
   - File -> Settings -> Project -> Python Interpreter
   - Click gear icon -> Add
   - Select "Existing environment"
   - Select Python interpreter in virtual environment: `venv/bin/python` or `venv\Scripts\python.exe`

3. **Configure Project Structure**
   - File -> Settings -> Project -> Project Structure
   - Mark `src` directory as "Sources"
   - Mark `tests` directory as "Tests"

#### Run Configuration

1. **Create Run Configuration**
   - Run -> Edit Configurations
   - Click "+" -> Python
   - Name: "Main"
   - Script path: Select `main.py`
   - Python interpreter: Select project interpreter
   - Working directory: Select project root directory
   - Environment variables: Add `PYTHONPATH=src`

### 3. Git Configuration

#### Create `.gitignore` File

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Logs
logs/
*.log

# Database
data/
*.db
*.sqlite
*.sqlite3

# Configuration
config/config.json
config/*.local.json

# OS
.DS_Store
Thumbs.db

# Temporary files
temp/
tmp/
*.tmp

# Build artifacts
build/
dist/
*.spec
```

#### Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# After development
# 1. Add modified files
git add .

# 2. Commit changes
git commit -m "feat: add new feature"

# 3. Push to remote repository
git push origin feature/new-feature

# 4. Create Pull Request (on GitHub/GitLab)
```

## Development Best Practices

### 1. Code Standards

#### Use Black to Format Code

```bash
# Format single file
black src/core/task_scheduler.py

# Format entire directory
black src/

# Check format without modifying
black --check src/
```

#### Use Flake8 to Check Code

```bash
# Check entire project
flake8 src/ --max-line-length=100 --ignore=E203,W503

# Check specific file
flake8 src/core/task_scheduler.py --max-line-length=100
```

#### Use isort to Organize Imports

```bash
# Organize import order
isort src/ --profile=black

# Check without modifying
isort src/ --check-only --profile=black
```

### 2. Type Annotations

```python
# Add type annotations
def create_task(
    name: str,
    task_type: str,
    config: Dict[str, Any],
    schedule: str,
    enabled: bool = True
) -> Task:
    """Create new task"""
    pass
```

### 3. Docstrings

```python
def execute_task(self, task_id: int) -> Dict[str, Any]:
    """
    Execute specified task

    Args:
        task_id: Task ID

    Returns:
        Dict: Execution result, including status, message, duration, etc.

    Raises:
        TaskNotFoundError: Task does not exist
        TaskExecutionError: Task execution failed
    """
    pass
```

### 4. Error Handling

```python
try:
    result = risky_operation()
except SpecificException as e:
    logger.error(f"Specific operation failed: {str(e)}")
    raise CustomException(f"Operation failed: {str(e)}") from e
except Exception as e:
    logger.error(f"Unknown error: {str(e)}", exc_info=True)
    raise
```

### 5. Logging

```python
import logging

# Get module logger
logger = logging.getLogger(__name__)

def some_function():
    logger.debug("Debug information")
    logger.info("General information")
    logger.warning("Warning information")
    logger.error("Error information")
    logger.critical("Critical error")
```

## Debugging Tips

### 1. Using Debugger

#### VS Code Debugging

1. Set breakpoint: Click on left side of line number
2. Start debugging: Press F5 or click "Run" -> "Start Debugging"
3. Use debug controls:
   - F10: Step over
   - F11: Step into
   - Shift+F11: Step out
   - F5: Continue

#### PyCharm Debugging

1. Set breakpoint: Click on left side of line number
2. Start debugging: Click debug button or press Shift+F9
3. Use debug tool window

### 2. Using Logs for Debugging

```python
# Add logs at key locations
logger.debug(f"Variable value: {variable}")
logger.info(f"Function called, parameters: {args}")
logger.error(f"Error occurred: {error}", exc_info=True)
```

### 3. Using Python Debugger

```bash
# Use pdb to debug
python -m pdb main.py

# Common pdb commands
# n: Execute next line
# s: Step into function
# c: Continue execution
# l: View code
# p: Print variable value
# q: Exit debugging
```

## Common Issues

### 1. Dependency Installation Failure

```bash
# Upgrade pip
python -m pip install --upgrade pip

# Use domestic mirror (China)
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# Clear cache and retry
pip cache purge
pip install -r requirements.txt
```

### 2. PyQt5 Installation Issues

```bash
# Windows system may need Visual C++
# Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Use precompiled wheel
pip install PyQt5 --only-binary=all
```

### 3. Permission Issues

```bash
# Linux/macOS system
# Add execute permission to script
chmod +x main.py

# Use sudo to install system dependencies (not recommended)
sudo pip install package_name
```

### 4. Virtual Environment Issues

```bash
# Recreate virtual environment
rm -rf venv
python -m venv venv
source venv/bin/activate  # macOS/Linux
# Or
venv\Scripts\activate  # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

## Performance Optimization Suggestions

### 1. Development Environment Optimization

- Use SSD for faster file I/O
- Increase memory to 8GB or more
- Use multi-core CPU
- Close unnecessary background programs

### 2. IDE Optimization

- Disable unnecessary plugins
- Adjust code checking level
- Use incremental compilation
- Configure appropriate memory settings

### 3. Code Optimization

- Use lazy loading
- Avoid circular imports
- Use generators for large data
- Use caching appropriately

## Security Considerations

### 1. Sensitive Information Protection

- Do not commit API keys, passwords, or other sensitive information to code repository
- Use environment variables or configuration files to store sensitive information
- Add configuration files to `.gitignore`

### 2. Dependency Security

- Regularly update dependency packages
- Use `pip-audit` to check for security vulnerabilities
- Use virtual environment to isolate dependencies

### 3. Code Security

- Validate all user inputs
- Use parameterized queries to prevent SQL injection
- Avoid using dangerous functions like `eval()`

## Updates and Maintenance

### 1. Regular Updates

```bash
# Update pip
python -m pip install --upgrade pip

# Update dependencies
pip install -r requirements.txt --upgrade

# Update development tools
pip install black flake8 mypy isort --upgrade
```

### 2. Environment Backup

```bash
# Export current dependencies
pip freeze > requirements-dev.txt

# Backup configuration files
cp config/config.json config/config.json.backup
```

### 3. Clean Environment

```bash
# Clear pip cache
pip cache purge

# Clear temporary files
find . -type f -name "*.pyc" -delete
find . -type d -name "__pycache__" -delete

# Clear logs
rm -rf logs/*
```

By following this guide to set up your development environment, you should be able to smoothly develop the service monitoring system. If you encounter issues, refer to the Common Issues section or seek community help.
