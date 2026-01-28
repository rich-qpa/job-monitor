# 开发最佳实践指南

本文档总结服务监控系统开发中的最佳实践，包括代码规范、设计模式、性能优化等方面。

## 代码规范

### 1. Python 代码规范

遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 编码规范：

```python
# 正确的导入顺序
import os  # 标准库
import sys

import requests  # 第三方库
from PyQt5 import QtCore

from core.task_scheduler import TaskScheduler  # 本地模块
from database.db_manager import DatabaseManager

# 类名使用驼峰命名法
class TaskScheduler:
    """任务调度器类"""

    def __init__(self):
        self._tasks = {}  # 私有变量使用下划线前缀
        self._running = False

    def add_task(self, task: Task) -> bool:
        """添加任务"""
        pass

    def _validate_task(self, task: Task) -> bool:  # 私有方法使用下划线前缀
        """验证任务有效性"""
        pass

# 函数和变量使用小写加下划线
def calculate_next_execution(cron_expression: str) -> datetime:
    """计算下次执行时间"""
    pass

# 常量使用大写加下划线
MAX_RETRY_COUNT = 3
DEFAULT_TIMEOUT = 30
```

### 2. 类型注解

使用类型注解提高代码可读性和可维护性：

```python
from typing import Dict, List, Optional, Union, Any
from datetime import datetime

def create_notification(
    name: str,
    notification_type: str,
    config: Dict[str, Any],
    enabled: bool = True
) -> Optional[Notification]:
    """创建通知配置"""
    pass

def get_task_results(
    task_id: int,
    start_time: Optional[datetime] = None,
    limit: int = 100
) -> List[TaskResult]:
    """获取任务执行结果"""
    pass

def process_data(
    data: Union[str, bytes, dict],
    encoding: str = "utf-8"
) -> str:
    """处理数据"""
    pass
```

### 3. 文档字符串

为所有公共函数、类和方法编写文档字符串：

```python
class NotificationSender:
    """通知发送器基类

    提供通知发送的基本功能，所有具体的通知发送器都应继承此类。

    Attributes:
        config: 发送器配置信息
        logger: 日志记录器
    """

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """发送通知

        Args:
            context: 通知上下文信息，包含接收者、消息内容等
            variables: 变量替换字典

        Returns:
            Dict: 发送结果，包含成功状态、消息ID等信息

        Raises:
            NotificationError: 发送失败时抛出异常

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

## 设计模式

### 1. 工厂模式

用于创建对象，隐藏创建逻辑：

```python
class TaskExecutorFactory:
    """任务执行器工厂"""

    _executors = {
        'IP 检测': IPCheckExecutor,
        'IPort 检测': IPortCheckExecutor,
        '执行脚本': ScriptExecutor,
    }

    @classmethod
    def create_executor(cls, task_type: str, config: Dict[str, Any]) -> BaseExecutor:
        """创建任务执行器"""
        executor_class = cls._executors.get(task_type)
        if not executor_class:
            raise ValueError(f"不支持的任务类型: {task_type}")
        return executor_class(config)

    @classmethod
    def register_executor(cls, task_type: str, executor_class: Type[BaseExecutor]):
        """注册新的执行器类型"""
        cls._executors[task_type] = executor_class
```

### 2. 策略模式

用于封装算法，使其可以互换：

```python
from abc import ABC, abstractmethod

class NotificationSender(ABC):
    """通知发送器策略接口"""

    @abstractmethod
    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """发送通知"""
        pass

    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        """测试连接"""
        pass

class EmailSender(NotificationSender):
    """邮件发送策略"""

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        # 邮件发送实现
        pass

class HttpSender(NotificationSender):
    """HTTP 发送策略"""

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        # HTTP 发送实现
        pass
```

### 3. 观察者模式

用于实现事件通知机制：

```python
from typing import List, Callable

class TaskEvent:
    """任务事件"""

    def __init__(self, task_id: int, event_type: str, data: Dict[str, Any]):
        self.task_id = task_id
        self.event_type = event_type
        self.data = data
        self.timestamp = datetime.now()

class TaskEventManager:
    """任务事件管理器"""

    def __init__(self):
        self._listeners: Dict[str, List[Callable]] = {}

    def add_listener(self, event_type: str, listener: Callable):
        """添加事件监听器"""
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        self._listeners[event_type].append(listener)

    def remove_listener(self, event_type: str, listener: Callable):
        """移除事件监听器"""
        if event_type in self._listeners:
            self._listeners[event_type].remove(listener)

    def emit(self, event: TaskEvent):
        """触发事件"""
        if event.event_type in self._listeners:
            for listener in self._listeners[event.event_type]:
                try:
                    listener(event)
                except Exception as e:
                    logger.error(f"事件监听器执行失败: {e}")
```

### 4. 单例模式

确保类只有一个实例：

```python
from threading import Lock

class Singleton:
    """单例模式基类"""

    _instances = {}
    _lock = Lock()

    def __new__(cls, *args, **kwargs):
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    cls._instances[cls] = super().__new__(cls)
        return cls._instances[cls]

class DatabaseManager(Singleton):
    """数据库管理器（单例）"""

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._connection = None
            self._init_database()
```

## 错误处理

### 1. 自定义异常

```python
class MonitorException(Exception):
    """监控系统基础异常"""

    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.timestamp = datetime.now()

class TaskExecutionError(MonitorException):
    """任务执行异常"""

    def __init__(self, task_id: int, message: str, error_type: str = None):
        super().__init__(message, error_code="TASK_EXECUTION_ERROR")
        self.task_id = task_id
        self.error_type = error_type

class NotificationError(MonitorException):
    """通知发送异常"""

    def __init__(self, notification_id: int, message: str, provider: str = None):
        super().__init__(message, error_code="NOTIFICATION_ERROR")
        self.notification_id = notification_id
        self.provider = provider
```

### 2. 异常处理策略

```python
def execute_task(self, task: Task) -> TaskResult:
    """执行任务"""
    try:
        # 任务执行逻辑
        result = self._perform_task(task)
        return TaskResult.success(result)

    except TaskExecutionError as e:
        # 已知异常，记录详细信息
        logger.error(f"任务执行失败: {e.message}, 任务ID: {e.task_id}")
        return TaskResult.failure(e.message, error_type=e.error_type)

    except Exception as e:
        # 未知异常，记录堆栈信息
        logger.error(f"任务执行异常: {str(e)}", exc_info=True)
        return TaskResult.failure(f"任务执行异常: {str(e)}", error_type="unknown")
```

### 3. 重试机制

```python
import time
from functools import wraps

def retry(max_attempts: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """重试装饰器"""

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
                        logger.error(f"函数 {func.__name__} 在 {max_attempts} 次尝试后失败")
                        raise

                    logger.warning(f"函数 {func.__name__} 第 {attempt} 次尝试失败: {str(e)}")
                    time.sleep(current_delay)
                    current_delay *= backoff

            return None
        return wrapper
    return decorator

@retry(max_attempts=3, delay=1.0)
def send_notification(notification: Notification) -> bool:
    """发送通知（带重试）"""
    pass
```

## 性能优化

### 1. 数据库优化

```python
# 使用连接池
from sqlalchemy.pool import QueuePool

class DatabaseManager:
    """数据库管理器"""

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
        """执行查询"""
        with self.engine.connect() as conn:
            return conn.execute(text(query), params or {})

# 使用索引
"""
CREATE INDEX idx_task_execution_time ON task_executions(task_id, execution_time);
CREATE INDEX idx_notification_created ON notifications(created_at);
"""

# 批量操作
class TaskBatchProcessor:
    """任务批量处理器"""

    def __init__(self, batch_size: int = 100):
        self.batch_size = batch_size
        self._batch = []

    def add_task(self, task: Task):
        """添加任务到批次"""
        self._batch.append(task)

        if len(self._batch) >= self.batch_size:
            self._process_batch()

    def _process_batch(self):
        """处理批次任务"""
        if not self._batch:
            return

        try:
            # 批量插入
            db_manager.execute_batch_insert(self._batch)
            logger.info(f"批量处理 {len(self._batch)} 个任务完成")
        except Exception as e:
            logger.error(f"批量处理失败: {str(e)}")
            # 降级到单个处理
            for task in self._batch:
                self._process_single_task(task)
        finally:
            self._batch.clear()
```

### 2. 缓存策略

```python
from functools import lru_cache
import time

class CacheManager:
    """缓存管理器"""

    def __init__(self, default_ttl: int = 300):
        self._cache = {}
        self._ttl = default_ttl

    def get(self, key: str) -> Any:
        """获取缓存值"""
        if key in self._cache:
            value, timestamp = self._cache[key]
            if time.time() - timestamp < self._ttl:
                return value
            else:
                del self._cache[key]
        return None

    def set(self, key: str, value: Any, ttl: int = None):
        """设置缓存值"""
        ttl = ttl or self._ttl
        self._cache[key] = (value, time.time())

    def clear(self):
        """清空缓存"""
        self._cache.clear()

# 使用 LRU 缓存
@lru_cache(maxsize=128)
def get_task_config(task_id: int) -> Dict[str, Any]:
    """获取任务配置（带缓存）"""
    return db_manager.get_task_config(task_id)
```

### 3. 异步处理

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

class AsyncTaskProcessor:
    """异步任务处理器"""

    def __init__(self, max_workers: int = 10):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.loop = asyncio.get_event_loop()

    async def process_tasks_async(self, tasks: List[Task]) -> List[TaskResult]:
        """异步处理多个任务"""
        # 创建异步任务
        async_tasks = [
            self.loop.run_in_executor(self.executor, self._execute_task, task)
            for task in tasks
        ]

        # 等待所有任务完成
        results = await asyncio.gather(*async_tasks, return_exceptions=True)

        # 处理结果
        return [
            result if not isinstance(result, Exception) else TaskResult.failure(str(result))
            for result in results
        ]

    def _execute_task(self, task: Task) -> TaskResult:
        """执行任务（同步）"""
        # 任务执行逻辑
        pass
```

## 日志管理

### 1. 结构化日志

```python
import logging
import json
from pythonjsonlogger import jsonlogger

class StructuredLogger:
    """结构化日志记录器"""

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)

        # JSON 格式化器
        formatter = jsonlogger.JsonFormatter(
            '%(asctime)s %(name)s %(levelname)s %(message)s',
            timestamp=True
        )

        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # 文件处理器
        file_handler = logging.handlers.RotatingFileHandler(
            'logs/app.log',
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

    def info(self, message: str, **kwargs):
        """记录信息日志"""
        self.logger.info(message, extra=kwargs)

    def error(self, message: str, error: Exception = None, **kwargs):
        """记录错误日志"""
        if error:
            kwargs['error_type'] = type(error).__name__
            kwargs['error_message'] = str(error)
        self.logger.error(message, extra=kwargs)

# 使用示例
logger = StructuredLogger('task_executor')
logger.info('任务执行开始', task_id=123, task_type='IP检测')
logger.error('任务执行失败', error=exception, task_id=123, retry_count=3)
```

### 2. 日志轮转

```python
import logging.handlers

class LogManager:
    """日志管理器"""

    def __init__(self, log_dir: str = 'logs', max_bytes: int = 10*1024*1024, backup_count: int = 5):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        self.max_bytes = max_bytes
        self.backup_count = backup_count
        self._loggers = {}

    def get_logger(self, name: str) -> logging.Logger:
        """获取日志记录器"""
        if name in self._loggers:
            return self._loggers[name]

        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)

        # 文件处理器（按大小轮转）
        file_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / f'{name}.log',
            maxBytes=self.max_bytes,
            backupCount=self.backup_count,
            encoding='utf-8'
        )

        # 时间轮转处理器（每天一个文件）
        time_handler = logging.handlers.TimedRotatingFileHandler(
            self.log_dir / f'{name}.daily.log',
            when='midnight',
            interval=1,
            backupCount=30,
            encoding='utf-8'
        )

        # 格式化器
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

## 配置管理

### 1. 配置分层

```python
from pathlib import Path
import json
import os

class ConfigManager:
    """配置管理器"""

    def __init__(self, config_dir: str = 'config'):
        self.config_dir = Path(config_dir)
        self._config = {}
        self._load_config()

    def _load_config(self):
        """加载配置"""
        # 默认配置
        default_config = self._load_json_file('default.json')

        # 环境特定配置
        env = os.getenv('ENV', 'development')
        env_config = self._load_json_file(f'{env}.json')

        # 本地配置（不提交到版本控制）
        local_config = self._load_json_file('local.json', default={})

        # 合并配置
        self._config = self._merge_config(default_config, env_config)
        self._config = self._merge_config(self._config, local_config)

    def _load_json_file(self, filename: str, default=None):
        """加载 JSON 配置文件"""
        file_path = self.config_dir / filename
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default or {}

    def _merge_config(self, base: dict, override: dict) -> dict:
        """合并配置"""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value
        return result

    def get(self, key: str, default=None):
        """获取配置值"""
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """设置配置值"""
        keys = key.split('.')
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value
```

### 2. 环境变量支持

```python
class EnvironmentConfig:
    """环境变量配置"""

    @staticmethod
    def get_database_url() -> str:
        """获取数据库连接字符串"""
        return os.getenv(
            'DATABASE_URL',
            'sqlite:///data/monitor.db'
        )

    @staticmethod
    def get_log_level() -> str:
        """获取日志级别"""
        return os.getenv('LOG_LEVEL', 'INFO').upper()

    @staticmethod
    def get_api_timeout() -> int:
        """获取 API 超时时间"""
        return int(os.getenv('API_TIMEOUT', '30'))

    @staticmethod
    def get_max_workers() -> int:
        """获取最大工作线程数"""
        return int(os.getenv('MAX_WORKERS', '10'))
```

## 测试策略

### 1. 单元测试

```python
import unittest
from unittest.mock import Mock, patch, MagicMock

class TestTaskExecutor(unittest.TestCase):
    """任务执行器单元测试"""

    def setUp(self):
        """测试前准备"""
        self.executor = TaskExecutor()
        self.mock_task = Mock()
        self.mock_task.id = 1
        self.mock_task.name = "测试任务"

    def test_execute_success(self):
        """测试执行成功"""
        # 准备
        self.executor._perform_task = Mock(return_value={"status": "success"})

        # 执行
        result = self.executor.execute(self.mock_task)

        # 断言
        self.assertEqual(result.status, "success")
        self.executor._perform_task.assert_called_once_with(self.mock_task)

    def test_execute_failure(self):
        """测试执行失败"""
        # 准备
        self.executor._perform_task = Mock(side_effect=Exception("执行失败"))

        # 执行
        result = self.executor.execute(self.mock_task)

        # 断言
        self.assertEqual(result.status, "failure")
        self.assertIn("执行失败", result.message)

    @patch('core.task_executor.time.sleep')
    def test_retry_mechanism(self, mock_sleep):
        """测试重试机制"""
        # 准备
        self.executor._perform_task = Mock(side_effect=[
            Exception("第一次失败"),
            Exception("第二次失败"),
            {"status": "success"}
        ])

        # 执行
        result = self.executor.execute_with_retry(self.mock_task, max_attempts=3)

        # 断言
        self.assertEqual(result.status, "success")
        self.assertEqual(self.executor._perform_task.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)
```

### 2. 集成测试

```python
class TestNotificationSystem(unittest.TestCase):
    """通知系统集成测试"""

    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        cls.db_manager = DatabaseManager('sqlite:///:memory:')
        cls.notification_manager = NotificationManager(cls.db_manager)

    def test_notification_workflow(self):
        """测试通知工作流"""
        # 创建通知配置
        notification = self.notification_manager.create_notification(
            name="测试通知",
            type="HTTP",
            config={"url": "http://example.com/webhook"}
        )

        # 创建任务
        task = self.db_manager.create_task(
            name="测试任务",
            type="IP检测",
            config={"host": "192.168.1.1"}
        )

        # 创建报警规则
        rule = self.notification_manager.create_alarm_rule(
            task_id=task.id,
            notification_id=notification.id,
            condition="status == 'failure'"
        )

        # 模拟任务失败
        task_result = TaskResult.failure("连接失败")

        # 触发报警
        self.notification_manager.handle_alarm(task, task_result)

        # 验证通知已发送
        notifications = self.notification_manager.get_sent_notifications(task.id)
        self.assertEqual(len(notifications), 1)
        self.assertEqual(notifications[0].status, "sent")
```

### 3. 性能测试

```python
import time
import cProfile
import pstats

class TestPerformance(unittest.TestCase):
    """性能测试"""

    def test_task_execution_performance(self):
        """测试任务执行性能"""
        # 创建大量任务
        tasks = []
        for i in range(1000):
            task = Task(
                name=f"任务{i}",
                type="IP检测",
                config={"host": f"192.168.1.{i}"}
            )
            tasks.append(task)

        # 性能分析
        profiler = cProfile.Profile()
        profiler.enable()

        start_time = time.time()

        # 执行任务
        executor = TaskExecutor()
        results = []
        for task in tasks:
            result = executor.execute(task)
            results.append(result)

        end_time = time.time()

        profiler.disable()

        # 分析结果
        execution_time = end_time - start_time
        avg_time = execution_time / len(tasks)

        print(f"总执行时间: {execution_time:.2f}秒")
        print(f"平均执行时间: {avg_time*1000:.2f}毫秒")
        print(f"任务成功率: {sum(1 for r in results if r.success) / len(results) * 100:.1f}%")

        # 性能分析统计
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(20)  # 显示前20个耗时函数

        # 断言性能要求
        self.assertLess(avg_time, 0.1)  # 平均每个任务小于100ms
        self.assertLess(execution_time, 60)  # 总时间小于60秒
```

## 部署最佳实践

### 1. 环境配置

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

### 2. 监控和告警

```python
class SystemMonitor:
    """系统监控器"""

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
        """收集系统指标"""
        # CPU 使用率
        self.metrics['cpu_usage'] = psutil.cpu_percent()

        # 内存使用率
        memory = psutil.virtual_memory()
        self.metrics['memory_usage'] = memory.percent

        # 磁盘使用率
        disk = psutil.disk_usage('/')
        self.metrics['disk_usage'] = (disk.used / disk.total) * 100

        # 任务统计
        self.metrics['active_tasks'] = len(task_scheduler.get_active_tasks())
        self.metrics['failed_tasks'] = db_manager.get_failed_task_count(hours=1)

        # 通知队列
        self.metrics['notification_queue_size'] = notification_manager.get_queue_size()

    def check_alerts(self):
        """检查告警条件"""
        alerts = []

        if self.metrics['cpu_usage'] > 80:
            alerts.append({
                'type': 'high_cpu',
                'message': f"CPU 使用率过高: {self.metrics['cpu_usage']:.1f}%",
                'severity': 'warning'
            })

        if self.metrics['memory_usage'] > 85:
            alerts.append({
                'type': 'high_memory',
                'message': f"内存使用率过高: {self.metrics['memory_usage']:.1f}%",
                'severity': 'critical'
            })

        if self.metrics['failed_tasks'] > 10:
            alerts.append({
                'type': 'high_failure_rate',
                'message': f"任务失败数量过多: {self.metrics['failed_tasks']}",
                'severity': 'error'
            })

        return alerts
```

### 3. 备份策略

```python
class BackupManager:
    """备份管理器"""

    def __init__(self, backup_dir: str = 'backups'):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)

    def create_database_backup(self):
        """创建数据库备份"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'database_backup_{timestamp}.sql'

        # 使用数据库工具创建备份
        cmd = f"pg_dump -h localhost -U postgres job_monitor > {backup_file}"
        subprocess.run(cmd, shell=True, check=True)

        logger.info(f"数据库备份已创建: {backup_file}")
        return backup_file

    def create_config_backup(self):
        """创建配置文件备份"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'config_backup_{timestamp}.tar.gz'

        # 打包配置文件
        with tarfile.open(backup_file, 'w:gz') as tar:
            tar.add('config', arcname='config')
            tar.add('logs', arcname='logs')

        logger.info(f"配置文件备份已创建: {backup_file}")
        return backup_file

    def cleanup_old_backups(self, days: int = 30):
        """清理旧备份"""
        cutoff_date = datetime.now() - timedelta(days=days)

        for backup_file in self.backup_dir.glob('*.sql'):
            file_time = datetime.fromtimestamp(backup_file.stat().st_mtime)
            if file_time < cutoff_date:
                backup_file.unlink()
                logger.info(f"删除旧备份: {backup_file}")
```

## 总结

遵循这些最佳实践可以帮助您：

1. **提高代码质量**：通过规范的编码标准和设计模式
2. **增强可维护性**：通过清晰的文档和测试
3. **提升性能**：通过优化策略和缓存机制
4. **确保可靠性**：通过完善的错误处理和监控
5. **简化部署**：通过标准化的配置和流程

记住，最佳实践不是一成不变的，应根据项目需求和团队情况进行调整。持续改进和适应变化是保持代码质量的关键。
