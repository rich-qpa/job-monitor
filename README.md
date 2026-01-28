# Service Monitoring System

[English](README.md) | [中文](README.cn.md)

## Project Introduction

Service Monitoring System is a Python-based desktop application for monitoring the availability of external services or custom metrics, and sending notifications when services are abnormal.

## Features

### 1. External Notification Management

- Support HTTP GET/POST requests
- Custom request headers
- JSON request body with code editor
- Variable substitution
- Email notification support

### 2. Scheduled Task Management

- Cron expression-based scheduled tasks
- Support three task types:
  - IP Check: Check if specified IP is reachable and measure latency
  - IPort Check: Check if specified IP and port are reachable and measure latency
  - Execute Script: Execute Python scripts
- Task status management (enable/disable)
- Failure retry mechanism
- Task variable support

### 3. Alarm Rule Management

- Alarm rules associated with tasks
- Variable configuration support
- Alarm status management
- Suppression mechanism

### 4. Unified Logging System

- Task execution records
- Notification sending records
- Detailed execution logs

## Technology Stack

- **Language**: Python 3.8+
- **UI Framework**: PyQt5 + PyQt-Fluent-Widgets
- **Scheduling Framework**: APScheduler
- **Database**: SQLite
- **HTTP Requests**: requests

## Installation

### 1. Clone Project

```bash
git clone https://github.com/rich-qpa/job-monitor.git
cd job-monitor
```

### 2. Create Virtual Environment

```bash
python -m virtualenv venv
```

### 3. Activate Virtual Environment

```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt

# If you encounter issues installing pywin32, try forcing a reinstall
pip install pywin32 --force-reinstall
pip install pypiwin32 pywin32-ctypes --force-reinstall
```

## Usage Guide

### 1. Start Application

```bash
python main.py
```

### 2. Create Notification

1. Click "Notification Management" in left navigation bar
2. Click "Add Notification" button
3. Select notification type (HTTP or Email)
4. Configure notification parameters
5. Click "Save" button

### 3. Create Task

1. Click "Task Management" in left navigation bar
2. Click "Add Task" button
3. Fill in task name and Cron expression
4. Select task type and configure parameters
5. Click "Save" button

### 4. Create Alarm Rule

1. Click "Alarm Rules" in left navigation bar
2. Click "Add Rule" button
3. Select associated task and notification
4. Configure rule variables
5. Click "Save" button

### 5. View Logs

1. Click "Log Management" in left navigation bar
2. View task execution records and notification sending records
3. Filter by time, task name, status, etc.

## Project Structure

```
src/
├── core/                  # Core business logic
│   ├── notification_senders/  # Notification senders
│   ├── task_executors/        # Task executors
│   ├── notification_sender_factory.py  # Notification sender factory
│   ├── task_executor_factory.py        # Task executor factory
│   └── task_scheduler.py               # Task scheduler
├── database/              # Database related
│   ├── daos/              # Data access objects
│   ├── db_manager.py      # Database manager
│   └── models.py          # Data models
├── ui/                    # UI related
│   ├── dialogs/           # Dialogs
│   ├── pages/             # Pages
│   └── main_window.py     # Main window
└── utils/                 # Utilities
    └── logger.py          # Logger utility
```

## Packaging Guide

### 1. Package with PyInstaller

#### 1.1 Install PyInstaller

```bash
pip install pyinstaller

# When packaging with PyInstaller, try forcing a reinstall
pip install pyinstaller --force-reinstall
```

#### 1.2 Package Command

```bash
# Package as executable file
python build.py
```

## Documentation Language Switching

This project supports bilingual documentation in Chinese and English. You can switch between them using the following methods:

### Using Script to Switch

```bash
# Switch to English documentation
python switch_language.py --to en

# Switch to Chinese documentation
python switch_language.py --to cn

# View current language status
python switch_language.py --status

# View help
python switch_language.py --help
```

### Manual Switching

- **English Documentation**: Currently displays English documentation by default
- **Chinese Documentation**: View [README.cn.md](README.cn.md) for Chinese version
- **Documentation Directory**: All documents in the docs/ directory have corresponding Chinese versions (with .cn.md suffix)

### Documentation Structure

```
docs/
├── developer-guide/          # Developer Guide
│   ├── best-practices.en.md    # Best Practices (English)
│   ├── best-practices.cn.md    # Best Practices (Chinese)
│   ├── development-setup.en.md
│   ├── development-setup.cn.md
│   └── packaging-guide.en.md
│   └── packaging-guide.cn.md
├── extension-guide/         # Extension Guide
│   ├── extending-notifications.en.md
│   ├── extending-notifications.cn.md
│   ├── extending-tasks.en.md
│   └── extending-tasks.cn.md
└── user-guide/             # User Guide
    ├── alarm-rules.en.md
    ├── alarm-rules.cn.md
    ├── notification-management.en.md
    ├── notification-management.cn.md
    ├── task-management.en.md
    └── task-management.cn.md
```
