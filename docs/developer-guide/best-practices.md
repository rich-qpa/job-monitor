# Development Best Practices Guide

This document summarizes best practices for developing the service monitoring system, including coding standards, design patterns, performance optimization, and more.

## Coding Standards

### 1. Python Coding Standards

Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) coding standards:

```python
# Correct import order
import os  # Standard library
import sys

import requests  # Third-party library
from PyQt5 import QtCore

from core.task_scheduler import TaskScheduler  # Local modules
from database.db_manager import DatabaseManager

# Class names use CamelCase
class TaskScheduler:
    """Task scheduler class"""

    def __init__(self):
        self._tasks = {}  # Private variables use underscore prefix
        self._running = False

    def add_task(self, task: Task) -> bool:
        """Add task"""
        pass

    def _validate_task(self, task: Task) -> bool:  # Private methods use underscore prefix
        """Validate task validity"""
        pass

# Functions and variables use lowercase with underscores
def calculate_next_execution(cron_expression: str) -> datetime:
    """Calculate next execution time"""
    pass

# Constants use uppercase with underscores
MAX_RETRY_COUNT = 3
DEFAULT_TIMEOUT = 30
```

### 2. Type Annotations

Use type annotations to improve code readability and maintainability:

```python
from typing import Dict, List, Optional, Union, Any
from datetime import datetime

def create_notification(
    name: str,
    notification_type: str,
    config: Dict[str, Any],
    enabled: bool = True
) -> Optional[Notification]:
    """Create notification configuration"""
    pass

def get_task_results(
    task_id: int,
    start_time: Optional[datetime] = None,
    limit: int = 100
) -> List[TaskResult]:
    """Get task execution results"""
    pass

def process_data(
    data: Union[str, bytes, dict],
    encoding: str = "utf-8"
) -> str:
    """Process data"""
    pass
```

### 3. Docstrings

Write docstrings for all public functions, classes, and methods:

```python
class NotificationSender:
    """Base class for notification senders

    Provides basic functionality for sending notifications. All specific
    notification senders should inherit from this class.

    Attributes:
        config: Sender configuration information
        logger: Logger instance
    """

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """Send notification

        Args:
            context: Notification context information, including recipients, message content, etc.
            variables: Variable substitution dictionary

        Returns:
            Dict: Sending result, including success status, message ID, etc.

        Raises:
            NotificationError: Exception raised when sending fails

        Example:
            >>> sender = EmailSender(config)
            >>> result = sender.send(
            ...     {"to": "user@example.com", "subject": "Test"},
            ...     {"name": "John"}
            ... )
            >>> print(result["success"])
            True
        """
        pass
```

## Design Patterns

### 1. Factory Pattern

Used to create objects while hiding creation logic:

```python
class TaskExecutorFactory:
    """Task executor factory"""

    _executors = {
        'IP Check': IPCheckExecutor,
        'IPort Check': IPortCheckExecutor,
        'Execute Script': ScriptExecutor,
    }

    @classmethod
    def create_executor(cls, task_type: str, config: Dict[str, Any]) -> BaseExecutor:
        """Create task executor"""
        executor_class = cls._executors.get(task_type)
        if not executor_class:
            raise ValueError(f"Unsupported task type: {task_type}")
        return executor_class(config)

    @classmethod
    def register_executor(cls, task_type: str, executor_class: Type[BaseExecutor]):
        """Register new executor type"""
        cls._executors[task_type] = executor_class
```

### 2. Strategy Pattern

Used to encapsulate algorithms so they can be interchanged:

```python
from abc import ABC, abstractmethod

class NotificationSender(ABC):
    """Notification sender strategy interface"""

    @abstractmethod
    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """Send notification"""
        pass

    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        """Test connection"""
        pass

class EmailSender(NotificationSender):
    """Email sending strategy"""

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        # Email sending implementation
        pass

class HttpSender(NotificationSender):
    """HTTP sending strategy"""

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        # HTTP sending implementation
        pass
```

### 3. Observer Pattern

Used to implement event notification mechanism:

```python
from typing import List, Callable

class TaskEvent:
    """Task event"""

    def __init__(self, task_id: int, event_type: str, data: Dict[str, Any]):
        self.task_id = task_id
        self.event_type = event_type
        self.data = data
        self.timestamp = datetime.now()

class TaskEventManager:
    """Task event manager"""

    def __init__(self):
        self._listeners: Dict[str, List[Callable]] = {}

    def add_listener(self, event_type: str, listener: Callable):
        """Add event listener"""
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        self._listeners[event_type].append(listener)

    def remove_listener(self, event_type: str, listener: Callable):
        """Remove event listener"""
        if event_type in self._listeners:
            self._listeners[event_type].remove(listener)

    def emit(self, event: TaskEvent):
        """Trigger event"""
        if event.event_type in self._listeners:
            for listener in self._listeners[event.event_type]:
                try:
                    listener(event)
                except Exception as e:
                    logger.error(f"Event listener execution failed: {e}")
```

### 4. Singleton Pattern

Ensure a class has only one instance:

```python
from threading import Lock

class Singleton:
    """Singleton base class"""

    _instances = {}
    _lock = Lock()

    def __new__(cls, *args, **kwargs):
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    cls._instances[cls] = super().__new__(cls)
        return cls._instances[cls]

class DatabaseManager(Singleton):
    """Database manager (singleton)"""

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._connection = None
            self._init_database()
```

## Error Handling

### 1. Custom Exceptions

```python
class MonitorException(Exception):
    """Base exception for monitoring system"""

    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.timestamp = datetime.now()

class TaskExecutionError(MonitorException):
    """Task execution exception"""

    def __init__(self, task_id: int, message: str, error_type: str = None):
        super().__init__(message, error_code="TASK_EXECUTION_ERROR")
        self.task_id = task_id
        self.error_type = error_type

class NotificationError(MonitorException):
    """Notification sending exception"""

    def __init__(self, notification_id: int, message: str, provider: str = None):
        super().__init__(message, error_code="NOTIFICATION_ERROR")
        self.notification_id = notification_id
        self.provider = provider
```

### 2. Exception Handling Strategy

```python
def execute_task(self, task: Task) -> TaskResult:
    """Execute task"""
    try:
        # Task execution logic
        result = self._perform_task(task)
        return TaskResult.success(result)

    except TaskExecutionError as e:
        # Known exception, log detailed information
        logger.error(f"Task execution failed: {e.message}, Task ID: {e.task_id}")
        return TaskResult.failure(e.message, error_type=e.error_type)

    except Exception as e:
        # Unknown exception, log stack trace
        logger.error(f"Task execution exception: {str(e)}", exc_info=True)
        return TaskResult.failure(f"Task execution exception: {str(e)}", error_type="unknown")
```

### 3. Retry Mechanism

```python
import time
from functools import wraps

def retry(max_attempts: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """Retry decorator"""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            current_delay = delay

            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempt += 1

                    if attempt >= max_attempts:
                        logger.error(f"Function {func.__name__} failed after {max_attempts} attempts")
                        raise

                    logger.warning(f"Function {func.__name__} attempt {attempt} failed: {str(e)}")
                    time.sleep(current_delay)
                    current_delay *= backoff

            return None
        return wrapper
    return decorator

@retry(max_attempts=3, delay=1.0)
def send_notification(notification: Notification) -> bool:
    """Send notification (with retry)"""
    pass
```

## Performance Optimization

### 1. Database Optimization

```python
# Use connection pool
from sqlalchemy.pool import QueuePool

class DatabaseManager:
    """Database manager"""

    def __init__(self, database_url: str, pool_size: int = 10):
        self.engine = create_engine(
            database_url,
            poolclass=QueuePool,
            pool_size=pool_size,
            max_overflow=20,
            pool_pre_ping=True,
            pool_recycle=3600
        )

    def execute_query(self, query: str, params: Dict[str, Any] = None):
        """Execute query"""
        with self.engine.connect() as conn:
            return conn.execute(text(query), params or {})

# Use indexes
"""
CREATE INDEX idx_task_execution_time ON task_executions(task_id, execution_time);
CREATE INDEX idx_notification_created ON notifications(created_at);
"""

# Batch operations
class TaskBatchProcessor:
    """Task batch processor"""

    def __init__(self, batch_size: int = 100):
        self.batch_size = batch_size
        self._batch = []

    def add_task(self, task: Task):
        """Add task to batch"""
        self._batch.append(task)

        if len(self._batch) >= self.batch_size:
            self._process_batch()

    def _process_batch(self):
        """Process batch tasks"""
        if not self._batch:
            return

        try:
            # Batch insert
            db_manager.execute_batch_insert(self._batch)
            logger.info(f"Batch processing {len(self._batch)} tasks completed")
        except Exception as e:
            logger.error(f"Batch processing failed: {str(e)}")
            # Fallback to single processing
            for task in self._batch:
                self._process_single_task(task)
        finally:
            self._batch.clear()
```

### 2. Caching Strategy

```python
from functools import lru_cache
import time

class CacheManager:
    """Cache manager"""

    def __init__(self, default_ttl: int = 300):
        self._cache = {}
        self._ttl = default_ttl

    def get(self, key: str) -> Any:
        """Get cache value"""
        if key in self._cache:
            value, timestamp = self._cache[key]
            if time.time() - timestamp < self._ttl:
                return value
            else:
                del self._cache[key]
        return None

    def set(self, key: str, value: Any, ttl: int = None):
        """Set cache value"""
        ttl = ttl or self._ttl
        self._cache[key] = (value, time.time())

    def clear(self):
        """Clear cache"""
        self._cache.clear()

# Use LRU cache
@lru_cache(maxsize=128)
def get_task_config(task_id: int) -> Dict[str, Any]:
    """Get task configuration (with cache)"""
    return db_manager.get_task_config(task_id)
```

### 3. Asynchronous Processing

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

class AsyncTaskProcessor:
    """Asynchronous task processor"""

    def __init__(self, max_workers: int = 10):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.loop = asyncio.get_event_loop()

    async def process_tasks_async(self, tasks: List[Task]) -> List[TaskResult]:
        """Process multiple tasks asynchronously"""
        # Create async tasks
        async_tasks = [
            self.loop.run_in_executor(self.executor, self._execute_task, task)
            for task in tasks
        ]

        # Wait for all tasks to complete
        results = await asyncio.gather(*async_tasks, return_exceptions=True)

        # Process results
        return [
            result if not isinstance(result, Exception) else TaskResult.failure(str(result))
            for result in results
        ]

    def _execute_task(self, task: Task) -> TaskResult:
        """Execute task (synchronous)"""
        # Task execution logic
        pass
```

## Logging Management

### 1. Structured Logging

```python
import logging
import json
from pythonjsonlogger import jsonlogger

class StructuredLogger:
    """Structured logger"""

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)

        # JSON formatter
        formatter = jsonlogger.JsonFormatter(
            '%(asctime)s %(name)s %(levelname)s %(message)s',
            timestamp=True
        )

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # File handler
        file_handler = logging.handlers.RotatingFileHandler(
            'logs/app.log',
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

    def info(self, message: str, **kwargs):
        """Log info message"""
        self.logger.info(message, extra=kwargs)

    def error(self, message: str, error: Exception = None, **kwargs):
        """Log error message"""
        if error:
            kwargs['error_type'] = type(error).__name__
            kwargs['error_message'] = str(error)
        self.logger.error(message, extra=kwargs)

# Usage example
logger = StructuredLogger('task_executor')
logger.info('Task execution started', task_id=123, task_type='IP Check')
logger.error('Task execution failed', error=exception, task_id=123, retry_count=3)
```

### 2. Log Rotation

```python
import logging.handlers

class LogManager:
    """Log manager"""

    def __init__(self, log_dir: str = 'logs', max_bytes: int = 10*1024*1024, backup_count: int = 5):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        self.max_bytes = max_bytes
        self.backup_count = backup_count
        self._loggers = {}

    def get_logger(self, name: str) -> logging.Logger:
        """Get logger"""
        if name in self._loggers:
            return self._loggers[name]

        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)

        # File handler (size-based rotation)
        file_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / f'{name}.log',
            maxBytes=self.max_bytes,
            backupCount=self.backup_count,
            encoding='utf-8'
        )

        # Time-based rotation handler (one file per day)
        time_handler = logging.handlers.TimedRotatingFileHandler(
            self.log_dir / f'{name}.daily.log',
            when='midnight',
            interval=1,
            backupCount=30,
            encoding='utf-8'
        )

        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        file_handler.setFormatter(formatter)
        time_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(time_handler)

        self._loggers[name] = logger
        return logger
```

## Configuration Management

### 1. Configuration Layering

```python
from pathlib import Path
import json
import os

class ConfigManager:
    """Configuration manager"""

    def __init__(self, config_dir: str = 'config'):
        self.config_dir = Path(config_dir)
        self._config = {}
        self._load_config()

    def _load_config(self):
        """Load configuration"""
        # Default configuration
        default_config = self._load_json_file('default.json')

        # Environment-specific configuration
        env = os.getenv('ENV', 'development')
        env_config = self._load_json_file(f'{env}.json')

        # Local configuration (not committed to version control)
        local_config = self._load_json_file('local.json', default={})

        # Merge configurations
        self._config = self._merge_config(default_config, env_config)
        self._config = self._merge_config(self._config, local_config)

    def _load_json_file(self, filename: str, default=None):
        """Load JSON configuration file"""
        file_path = self.config_dir / filename
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default or {}

    def _merge_config(self, base: dict, override: dict) -> dict:
        """Merge configurations"""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value
        return result

    def get(self, key: str, default=None):
        """Get configuration value"""
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """Set configuration value"""
        keys = key.split('.')
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value
```

### 2. Environment Variable Support

```python
class EnvironmentConfig:
    """Environment variable configuration"""

    @staticmethod
    def get_database_url() -> str:
        """Get database connection string"""
        return os.getenv(
            'DATABASE_URL',
            'sqlite:///data/monitor.db'
        )

    @staticmethod
    def get_log_level() -> str:
        """Get log level"""
        return os.getenv('LOG_LEVEL', 'INFO').upper()

    @staticmethod
    def get_api_timeout() -> int:
        """Get API timeout"""
        return int(os.getenv('API_TIMEOUT', '30'))

    @staticmethod
    def get_max_workers() -> int:
        """Get maximum worker threads"""
        return int(os.getenv('MAX_WORKERS', '10'))
```

## Testing Strategy

### 1. Unit Testing

```python
import unittest
from unittest.mock import Mock, patch, MagicMock

class TestTaskExecutor(unittest.TestCase):
    """Unit tests for task executor"""

    def setUp(self):
        """Test setup"""
        self.executor = TaskExecutor()
        self.mock_task = Mock()
        self.mock_task.id = 1
        self.mock_task.name = "Test Task"

    def test_execute_success(self):
        """Test successful execution"""
        # Setup
        self.executor._perform_task = Mock(return_value={"status": "success"})

        # Execute
        result = self.executor.execute(self.mock_task)

        # Assert
        self.assertEqual(result.status, "success")
        self.executor._perform_task.assert_called_once_with(self.mock_task)

    def test_execute_failure(self):
        """Test failed execution"""
        # Setup
        self.executor._perform_task = Mock(side_effect=Exception("Execution failed"))

        # Execute
        result = self.executor.execute(self.mock_task)

        # Assert
        self.assertEqual(result.status, "failure")
        self.assertIn("Execution failed", result.message)

    @patch('core.task_executor.time.sleep')
    def test_retry_mechanism(self, mock_sleep):
        """Test retry mechanism"""
        # Setup
        self.executor._perform_task = Mock(side_effect=[
            Exception("First failure"),
            Exception("Second failure"),
            {"status": "success"}
        ])

        # Execute
        result = self.executor.execute_with_retry(self.mock_task, max_attempts=3)

        # Assert
        self.assertEqual(result.status, "success")
        self.assertEqual(self.executor._perform_task.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)
```

### 2. Integration Testing

```python
class TestNotificationSystem(unittest.TestCase):
    """Integration tests for notification system"""

    @classmethod
    def setUpClass(cls):
        """Test class initialization"""
        cls.db_manager = DatabaseManager('sqlite:///:memory:')
        cls.notification_manager = NotificationManager(cls.db_manager)

    def test_notification_workflow(self):
        """Test notification workflow"""
        # Create notification configuration
        notification = self.notification_manager.create_notification(
            name="Test Notification",
            type="HTTP",
            config={"url": "http://example.com/webhook"}
        )

        # Create task
        task = self.db_manager.create_task(
            name="Test Task",
            type="IP Check",
            config={"host": "192.168.1.1"}
        )

        # Create alarm rule
        rule = self.notification_manager.create_alarm_rule(
            task_id=task.id,
            notification_id=notification.id,
            condition="status == 'failure'"
        )

        # Simulate task failure
        task_result = TaskResult.failure("Connection failed")

        # Trigger alarm
        self.notification_manager.handle_alarm(task, task_result)

        # Verify notification sent
        notifications = self.notification_manager.get_sent_notifications(task.id)
        self.assertEqual(len(notifications), 1)
        self.assertEqual(notifications[0].status, "sent")
```

### 3. Performance Testing

```python
import time
import cProfile
import pstats

class TestPerformance(unittest.TestCase):
    """Performance tests"""

    def test_task_execution_performance(self):
        """Test task execution performance"""
        # Create many tasks
        tasks = []
        for i in range(1000):
            task = Task(
                name=f"Task{i}",
                type="IP Check",
                config={"host": f"192.168.1.{i}"}
            )
            tasks.append(task)

        # Performance profiling
        profiler = cProfile.Profile()
        profiler.enable()

        start_time = time.time()

        # Execute tasks
        executor = TaskExecutor()
        results = []
        for task in tasks:
            result = executor.execute(task)
            results.append(result)

        end_time = time.time()

        profiler.disable()

        # Analyze results
        execution_time = end_time - start_time
        avg_time = execution_time / len(tasks)

        print(f"Total execution time: {execution_time:.2f} seconds")
        print(f"Average execution time: {avg_time*1000:.2f} milliseconds")
        print(f"Task success rate: {sum(1 for r in results if r.success) / len(results) * 100:.1f}%")

        # Performance analysis statistics
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(20)  # Show top 20 time-consuming functions

        # Assert performance requirements
        self.assertLess(avg_time, 0.1)  # Average task less than 100ms
        self.assertLess(execution_time, 60)  # Total time less than 60 seconds
```

## Deployment Best Practices

### 1. Environment Configuration

```python
# config/production.json
{
    "environment": "production",
    "debug": false,
    "logging": {
        "level": "INFO",
        "file": "logs/app.log",
        "max_size": "50MB",
        "backup_count": 10
    },
    "database": {
        "type": "postgresql",
        "host": "localhost",
        "port": 5432,
        "database": "job_monitor",
        "pool_size": 20,
        "max_overflow": 40
    },
    "security": {
        "secret_key": "${SECRET_KEY}",
        "password_hash_algorithm": "bcrypt",
        "session_timeout": 3600
    },
    "performance": {
        "max_workers": 50,
        "task_timeout": 300,
        "notification_timeout": 30
    }
}
```

### 2. Monitoring and Alerting

```python
class SystemMonitor:
    """System monitor"""

    def __init__(self):
        self.metrics = {
            'cpu_usage': 0,
            'memory_usage': 0,
            'disk_usage': 0,
            'active_tasks': 0,
            'failed_tasks': 0,
            'notification_queue_size': 0
        }

    def collect_metrics(self):
        """Collect system metrics"""
        # CPU usage
        self.metrics['cpu_usage'] = psutil.cpu_percent()

        # Memory usage
        memory = psutil.virtual_memory()
        self.metrics['memory_usage'] = memory.percent

        # Disk usage
        disk = psutil.disk_usage('/')
        self.metrics['disk_usage'] = (disk.used / disk.total) * 100

        # Task statistics
        self.metrics['active_tasks'] = len(task_scheduler.get_active_tasks())
        self.metrics['failed_tasks'] = db_manager.get_failed_task_count(hours=1)

        # Notification queue
        self.metrics['notification_queue_size'] = notification_manager.get_queue_size()

    def check_alerts(self):
        """Check alert conditions"""
        alerts = []

        if self.metrics['cpu_usage'] > 80:
            alerts.append({
                'type': 'high_cpu',
                'message': f"High CPU usage: {self.metrics['cpu_usage']:.1f}%",
                'severity': 'warning'
            })

        if self.metrics['memory_usage'] > 85:
            alerts.append({
                'type': 'high_memory',
                'message': f"High memory usage: {self.metrics['memory_usage']:.1f}%",
                'severity': 'critical'
            })

        if self.metrics['failed_tasks'] > 10:
            alerts.append({
                'type': 'high_failure_rate',
                'message': f"Too many failed tasks: {self.metrics['failed_tasks']}",
                'severity': 'error'
            })

        return alerts
```

### 3. Backup Strategy

```python
class BackupManager:
    """Backup manager"""

    def __init__(self, backup_dir: str = 'backups'):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)

    def create_database_backup(self):
        """Create database backup"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'database_backup_{timestamp}.sql'

        # Use database tool to create backup
        cmd = f"pg_dump -h localhost -U postgres job_monitor > {backup_file}"
        subprocess.run(cmd, shell=True, check=True)

        logger.info(f"Database backup created: {backup_file}")
        return backup_file

    def create_config_backup(self):
        """Create configuration file backup"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'config_backup_{timestamp}.tar.gz'

        # Package configuration files
        with tarfile.open(backup_file, 'w:gz') as tar:
            tar.add('config', arcname='config')
            tar.add('logs', arcname='logs')

        logger.info(f"Configuration backup created: {backup_file}")
        return backup_file

    def cleanup_old_backups(self, days: int = 30):
        """Clean up old backups"""
        cutoff_date = datetime.now() - timedelta(days=days)

        for backup_file in self.backup_dir.glob('*.sql'):
            file_time = datetime.fromtimestamp(backup_file.stat().st_mtime)
            if file_time < cutoff_date:
                backup_file.unlink()
                logger.info(f"Deleted old backup: {backup_file}")
```

## Summary

Following these best practices will help you:

1. **Improve code quality**: Through standardized coding standards and design patterns
2. **Enhance maintainability**: Through clear documentation and testing
3. **Boost performance**: Through optimization strategies and caching mechanisms
4. **Ensure reliability**: Through comprehensive error handling and monitoring
5. **Simplify deployment**: Through standardized configuration and processes

Remember, best practices are not set in stone and should be adjusted according to project requirements and team situations. Continuous improvement and adaptation to change are key to maintaining code quality.
