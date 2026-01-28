# 扩展新的任务类型开发指南

本文档详细介绍如何为服务监控系统扩展新的任务类型，包括开发流程、接口规范、集成步骤等。

## 概述

系统采用工厂模式和策略模式设计，支持灵活扩展新的任务类型。通过实现标准接口，可以轻松添加自定义的监控任务，如数据库检测、API 监控、文件检查、性能监控等。

## 开发流程

### 1. 了解系统架构

在开始开发之前，需要了解系统的任务架构：

```
任务执行流程：
任务调度器 → 任务执行器工厂 → 具体执行器 → 执行任务 → 返回结果 → 存储日志 → 触发报警
```

核心组件：

- **BaseExecutor** - 所有任务执行器的基类
- **TaskExecutorFactory** - 任务执行器工厂类
- **TaskScheduler** - 任务调度器
- **任务配置** - 任务类型的配置信息

### 2. 创建新的执行器类

#### 步骤 1：创建执行器文件

在 `src/core/task_executors/` 目录下创建新的执行器文件：

```python
# src/core/task_executors/database_executor.py
import time
import logging
import traceback
from typing import Dict, Any, Optional
from datetime import datetime
import pymysql
import psycopg2
import cx_Oracle
from .base_executor import BaseExecutor

logger = logging.getLogger(__name__)

class DatabaseExecutor(BaseExecutor):
    """数据库检测任务执行器"""

    # 支持的数据库类型
    SUPPORTED_DATABASES = {
        'mysql': {
            'driver': 'pymysql',
            'default_port': 3306,
            'test_query': 'SELECT 1',
            'connection_params': ['host', 'port', 'user', 'password', 'database']
        },
        'postgresql': {
            'driver': 'psycopg2',
            'default_port': 5432,
            'test_query': 'SELECT 1',
            'connection_params': ['host', 'port', 'user', 'password', 'database']
        },
        'oracle': {
            'driver': 'cx_Oracle',
            'default_port': 1521,
            'test_query': 'SELECT 1 FROM DUAL',
            'connection_params': ['host', 'port', 'user', 'password', 'service_name']
        }
    }

    def __init__(self, task_config: Dict[str, Any]):
        """
        初始化数据库执行器

        Args:
            task_config: 任务配置信息
                - db_type: 数据库类型 (mysql, postgresql, oracle)
                - host: 数据库主机地址
                - port: 数据库端口
                - user: 用户名
                - password: 密码
                - database: 数据库名称
                - service_name: Oracle 服务名
                - connection_timeout: 连接超时时间（秒）
                - query_timeout: 查询超时时间（秒）
                - test_query: 测试查询语句
                - expected_result: 期望的查询结果
                - max_connections: 最大连接数
        """
        super().__init__(task_config)

        # 数据库配置
        self.db_type = task_config.get('db_type', 'mysql').lower()
        self.host = task_config.get('host', 'localhost')
        self.port = task_config.get('port')
        self.user = task_config.get('user')
        self.password = task_config.get('password')
        self.database = task_config.get('database')
        self.service_name = task_config.get('service_name')

        # 超时配置
        self.connection_timeout = task_config.get('connection_timeout', 10)
        self.query_timeout = task_config.get('query_timeout', 30)

        # 测试配置
        self.test_query = task_config.get('test_query', 'SELECT 1')
        self.expected_result = task_config.get('expected_result')

        # 连接配置
        self.max_connections = task_config.get('max_connections', 1)

        # 验证数据库类型
        if self.db_type not in self.SUPPORTED_DATABASES:
            raise ValueError(f"不支持的数据库类型: {self.db_type}")

        # 设置默认端口
        if not self.port:
            self.port = self.SUPPORTED_DATABASES[self.db_type]['default_port']

        # 验证必要配置
        self._validate_config()

        # 初始化连接池
        self.connection_pool = []

    def _validate_config(self):
        """验证配置完整性"""
        required_fields = self.SUPPORTED_DATABASES[self.db_type]['connection_params']

        for field in required_fields:
            if field == 'port' and self.port:  # 端口有默认值
                continue
            if not self.task_config.get(field):
                raise ValueError(f"缺少必要的配置字段: {field}")

    def execute(self, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        执行数据库检测任务

        Args:
            variables: 任务变量字典

        Returns:
            Dict: 执行结果
                - status: 执行状态 (success/failure)
                - message: 结果消息
                - connection_time: 连接时间（毫秒）
                - query_time: 查询时间（毫秒）
                - total_time: 总耗时（毫秒）
                - db_info: 数据库信息
                - query_result: 查询结果
                - error_type: 错误类型（如果有）
                - error_detail: 错误详情（如果有）
        """
        start_time = time.time()
        connection = None
        cursor = None

        try:
            logger.info(f"开始执行数据库检测任务: {self.task_config.get('name', 'Unknown')}")

            # 变量替换
            if variables:
                self._apply_variables(variables)

            # 建立数据库连接
            connection_start = time.time()
            connection = self._create_connection()
            connection_time = int((time.time() - connection_start) * 1000)

            # 执行测试查询
            query_start = time.time()
            cursor = connection.cursor()

            # 设置查询超时
            if self.db_type == 'mysql':
                cursor.execute(f"SET statement_timeout = {self.query_timeout * 1000}")
            elif self.db_type == 'postgresql':
                cursor.execute(f"SET statement_timeout = '{self.query_timeout}s'")

            # 执行测试查询
            cursor.execute(self.test_query)
            query_result = cursor.fetchall()
            query_time = int((time.time() - query_start) * 1000)

            # 验证查询结果
            validation_result = self._validate_query_result(query_result)

            if not validation_result['valid']:
                return {
                    'status': 'failure',
                    'message': f"查询结果验证失败: {validation_result['message']}",
                    'connection_time': connection_time,
                    'query_time': query_time,
                    'total_time': int((time.time() - start_time) * 1000),
                    'db_info': self._get_db_info(),
                    'query_result': query_result,
                    'error_type': 'validation_error',
                    'error_detail': validation_result['message']
                }

            # 获取数据库信息
            db_info = self._get_db_info()

            # 构建成功结果
            total_time = int((time.time() - start_time) * 1000)

            logger.info(f"数据库检测成功: 连接时间 {connection_time}ms, 查询时间 {query_time}ms, 总耗时 {total_time}ms")

            return {
                'status': 'success',
                'message': f"数据库检测成功: {self.db_type} 连接正常",
                'connection_time': connection_time,
                'query_time': query_time,
                'total_time': total_time,
                'db_info': db_info,
                'query_result': query_result,
                'error_type': None,
                'error_detail': None
            }

        except Exception as e:
            error_msg = str(e)
            error_detail = traceback.format_exc()
            total_time = int((time.time() - start_time) * 1000)

            logger.error(f"数据库检测失败: {error_msg}\n{error_detail}")

            # 错误分类
            error_type = self._classify_error(e)

            return {
                'status': 'failure',
                'message': f"数据库检测失败: {error_msg}",
                'connection_time': 0,
                'query_time': 0,
                'total_time': total_time,
                'db_info': self._get_db_info() if 'connection' in locals() else {},
                'query_result': None,
                'error_type': error_type,
                'error_detail': error_detail
            }

        finally:
            # 清理资源
            if cursor:
                try:
                    cursor.close()
                except:
                    pass

            if connection:
                try:
                    connection.close()
                except:
                    pass

    def _create_connection(self):
        """创建数据库连接"""
        try:
            if self.db_type == 'mysql':
                return pymysql.connect(
                    host=self.host,
                    port=self.port,
                    user=self.user,
                    password=self.password,
                    database=self.database,
                    connect_timeout=self.connection_timeout,
                    charset='utf8mb4'
                )

            elif self.db_type == 'postgresql':
                return psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    user=self.user,
                    password=self.password,
                    database=self.database,
                    connect_timeout=self.connection_timeout
                )

            elif self.db_type == 'oracle':
                # Oracle 连接字符串
                dsn = f"{self.host}:{self.port}/{self.service_name}"
                return cx_Oracle.connect(
                    user=self.user,
                    password=self.password,
                    dsn=dsn,
                    encoding='UTF-8'
                )

            else:
                raise ValueError(f"不支持的数据库类型: {self.db_type}")

        except Exception as e:
            raise Exception(f"数据库连接失败: {str(e)}")

    def _validate_query_result(self, query_result):
        """验证查询结果"""
        if self.expected_result is not None:
            if query_result != self.expected_result:
                return {
                    'valid': False,
                    'message': f"查询结果不匹配: 期望 {self.expected_result}, 实际 {query_result}"
                }

        # 基本验证：查询结果不为空
        if not query_result:
            return {
                'valid': False,
                'message': "查询结果为空"
            }

        return {
            'valid': True,
            'message': '验证通过'
        }

    def _get_db_info(self):
        """获取数据库信息"""
        info = {
            'type': self.db_type,
            'host': self.host,
            'port': self.port,
            'database': self.database,
            'user': self.user
        }

        # 添加数据库特定信息
        if self.db_type == 'mysql':
            info['driver'] = 'pymysql'
        elif self.db_type == 'postgresql':
            info['driver'] = 'psycopg2'
        elif self.db_type == 'oracle':
            info['driver'] = 'cx_Oracle'
            info['service_name'] = self.service_name

        return info

    def _classify_error(self, error):
        """错误分类"""
        error_msg = str(error).lower()

        if 'connection' in error_msg or 'connect' in error_msg:
            return 'connection_error'
        elif 'timeout' in error_msg:
            return 'timeout_error'
        elif 'authentication' in error_msg or 'access denied' in error_msg:
            return 'authentication_error'
        elif 'network' in error_msg or 'socket' in error_msg:
            return 'network_error'
        elif 'database' in error_msg or 'doesn\'t exist' in error_msg:
            return 'database_error'
        else:
            return 'unknown_error'

    def _apply_variables(self, variables: Dict[str, Any]):
        """应用变量替换"""
        # 对配置中的字符串进行变量替换
        for key, value in self.task_config.items():
            if isinstance(value, str):
                self.task_config[key] = self._render_template(value, variables)

        # 重新设置实例变量
        self.host = self.task_config.get('host', 'localhost')
        self.port = self.task_config.get('port')
        self.user = self.task_config.get('user')
        self.password = self.task_config.get('password')
        self.database = self.task_config.get('database')
        self.service_name = self.task_config.get('service_name')
        self.test_query = self.task_config.get('test_query', 'SELECT 1')

    def get_required_fields(self) -> list:
        """
        获取必填字段列表

        Returns:
            list: 必填字段列表
        """
        base_fields = [
            {
                'name': 'db_type',
                'label': '数据库类型',
                'type': 'select',
                'required': True,
                'options': list(self.SUPPORTED_DATABASES.keys()),
                'description': '选择要检测的数据库类型'
            },
            {
                'name': 'host',
                'label': '主机地址',
                'type': 'text',
                'required': True,
                'description': '数据库服务器主机地址'
            },
            {
                'name': 'port',
                'label': '端口号',
                'type': 'number',
                'required': False,
                'description': '数据库端口，不填写使用默认值'
            },
            {
                'name': 'user',
                'label': '用户名',
                'type': 'text',
                'required': True,
                'description': '数据库用户名'
            },
            {
                'name': 'password',
                'label': '密码',
                'type': 'password',
                'required': True,
                'description': '数据库密码'
            }
        ]

        # 根据数据库类型添加特定字段
        if self.db_type == 'oracle':
            base_fields.append({
                'name': 'service_name',
                'label': '服务名',
                'type': 'text',
                'required': True,
                'description': 'Oracle 服务名'
            })
        else:
            base_fields.append({
                'name': 'database',
                'label': '数据库名',
                'type': 'text',
                'required': True,
                'description': '要连接的数据库名称'
            })

        # 添加高级配置字段
        base_fields.extend([
            {
                'name': 'connection_timeout',
                'label': '连接超时时间',
                'type': 'number',
                'required': False,
                'default': 10,
                'description': '数据库连接超时时间（秒）'
            },
            {
                'name': 'query_timeout',
                'label': '查询超时时间',
                'type': 'number',
                'required': False,
                'default': 30,
                'description': '查询超时时间（秒）'
            },
            {
                'name': 'test_query',
                'label': '测试查询语句',
                'type': 'text',
                'required': False,
                'default': 'SELECT 1',
                'description': '用于测试数据库连接的查询语句'
            }
        ])

        return base_fields
```

### 3. 注册到工厂类

#### 步骤 1：修改工厂类

编辑 `src/core/task_executor_factory.py` 文件：

```python
# src/core/task_executor_factory.py
from typing import Dict, Any, Optional
from .task_executors.base_executor import BaseExecutor
from .task_executors.ip_check_executor import IPCheckExecutor
from .task_executors.iport_check_executor import IPortCheckExecutor
from .task_executors.script_executor import ScriptExecutor
from .task_executors.database_executor import DatabaseExecutor  # 添加导入

class TaskExecutorFactory:
    """任务执行器工厂类"""

    # 执行器类型映射
    EXECUTOR_TYPES = {
        'IP 检测': IPCheckExecutor,
        'IPort 检测': IPortCheckExecutor,
        '执行脚本': ScriptExecutor,
        '数据库检测': DatabaseExecutor,  # 添加数据库执行器
    }

    @classmethod
    def create_executor(cls, task_type: str, task_config: Dict[str, Any]) -> Optional[BaseExecutor]:
        """
        创建任务执行器实例

        Args:
            task_type: 任务类型
            task_config: 任务配置

        Returns:
            BaseExecutor: 执行器实例
        """
        executor_class = cls.EXECUTOR_TYPES.get(task_type)
        if executor_class:
            return executor_class(task_config)
        return None

    @classmethod
    def get_executor_types(cls) -> list:
        """
        获取支持的执行器类型列表

        Returns:
            list: 执行器类型列表
        """
        return list(cls.EXECUTOR_TYPES.keys())

    @classmethod
    def get_executor_class(cls, task_type: str):
        """
        获取执行器类

        Args:
            task_type: 任务类型

        Returns:
            Type[BaseExecutor]: 执行器类
        """
        return cls.EXECUTOR_TYPES.get(task_type)
```

### 4. 添加 UI 支持

#### 步骤 1：修改任务编辑对话框

编辑 `src/ui/dialogs/task_edit_dialog.py` 文件，添加数据库检测类型的 UI 支持：

```python
# src/ui/dialogs/task_edit_dialog.py
# 在类型选择器中添加数据库检测选项
self.type_combo.addItems(["IP 检测", "IPort 检测", "执行脚本", "数据库检测"])  # 添加数据库检测

# 添加数据库检测类型的字段处理逻辑
def _create_database_fields(self):
    """创建数据库检测类型字段"""
    db_group = self._create_group_box("数据库配置")

    # 数据库类型选择
    self.db_type_combo = QComboBox()
    self.db_type_combo.addItems(['mysql', 'postgresql', 'oracle'])
    self.db_type_combo.currentTextChanged.connect(self._on_db_type_changed)
    db_group.layout().addWidget(self._create_form_row("数据库类型", self.db_type_combo))

    # 主机地址
    self.db_host_input = QLineEdit()
    self.db_host_input.setPlaceholderText("例如: localhost")
    db_group.layout().addWidget(self._create_form_row("主机地址", self.db_host_input))

    # 端口号
    self.db_port_input = QLineEdit()
    self.db_port_input.setPlaceholderText("留空使用默认值")
    db_group.layout().addWidget(self._create_form_row("端口号", self.db_port_input))

    # 用户名
    self.db_user_input = QLineEdit()
    db_group.layout().addWidget(self._create_form_row("用户名", self.db_user_input))

    # 密码
    self.db_password_input = QLineEdit()
    self.db_password_input.setEchoMode(QLineEdit.Password)
    db_group.layout().addWidget(self._create_form_row("密码", self.db_password_input))

    # 数据库名（MySQL/PostgreSQL）
    self.db_name_input = QLineEdit()
    db_group.layout().addWidget(self._create_form_row("数据库名", self.db_name_input))

    # Oracle 服务名
    self.oracle_service_input = QLineEdit()
    self.oracle_service_input.setVisible(False)
    db_group.layout().addWidget(self._create_form_row("服务名", self.oracle_service_input))

    # 高级配置
    advanced_group = self._create_group_box("高级配置")

    # 连接超时
    self.connection_timeout_input = QSpinBox()
    self.connection_timeout_input.setRange(1, 300)
    self.connection_timeout_input.setValue(10)
    advanced_group.layout().addWidget(self._create_form_row("连接超时(秒)", self.connection_timeout_input))

    # 查询超时
    self.query_timeout_input = QSpinBox()
    self.query_timeout_input.setRange(1, 600)
    self.query_timeout_input.setValue(30)
    advanced_group.layout().addWidget(self._create_form_row("查询超时(秒)", self.query_timeout_input))

    # 测试查询
    self.test_query_input = QLineEdit()
    self.test_query_input.setText("SELECT 1")
    advanced_group.layout().addWidget(self._create_form_row("测试查询", self.test_query_input))

    db_group.layout().addWidget(advanced_group)

    return db_group

def _on_db_type_changed(self, db_type):
    """数据库类型改变时的处理"""
    if db_type == 'oracle':
        self.db_name_input.setVisible(False)
        self.oracle_service_input.setVisible(True)
        # 更新 Oracle 默认端口
        if not self.db_port_input.text():
            self.db_port_input.setText("1521")
    else:
        self.db_name_input.setVisible(True)
        self.oracle_service_input.setVisible(False)
        # 更新默认端口
        if db_type == 'mysql' and not self.db_port_input.text():
            self.db_port_input.setText("3306")
        elif db_type == 'postgresql' and not self.db_port_input.text():
            self.db_port_input.setText("5432")
```

### 5. 实现高级功能

#### 连接池管理

```python
def _get_connection_from_pool(self):
    """从连接池获取连接"""
    if self.connection_pool:
        return self.connection_pool.pop()
    return None

def _return_connection_to_pool(self, connection):
    """将连接返回连接池"""
    if len(self.connection_pool) < self.max_connections:
        self.connection_pool.append(connection)
    else:
        try:
            connection.close()
        except:
            pass

def _create_pooled_connection(self):
    """创建连接池连接"""
    # 先从池中获取
    connection = self._get_connection_from_pool()
    if connection:
        # 测试连接是否有效
        try:
            cursor = connection.cursor()
            cursor.execute('SELECT 1')
            cursor.close()
            return connection
        except:
            # 连接无效，创建新连接
            pass

    # 创建新连接
    return self._create_connection()
```

#### 性能监控

```python
def _collect_performance_metrics(self, connection):
    """收集数据库性能指标"""
    metrics = {}

    try:
        cursor = connection.cursor()

        if self.db_type == 'mysql':
            # MySQL 性能指标
            cursor.execute("""
                SHOW GLOBAL STATUS WHERE Variable_name IN (
                    'Threads_connected', 'Threads_running', 'Questions',
                    'Slow_queries', 'Uptime', 'Bytes_received', 'Bytes_sent'
                )
            """)

            for row in cursor.fetchall():
                metrics[row[0].lower()] = row[1]

            # 获取连接数
            cursor.execute("SHOW PROCESSLIST")
            metrics['active_connections'] = len(cursor.fetchall())

        elif self.db_type == 'postgresql':
            # PostgreSQL 性能指标
            cursor.execute("""
                SELECT
                    numbackends as active_connections,
                    xact_commit as transactions_committed,
                    xact_rollback as transactions_rolled_back,
                    blks_read as blocks_read,
                    blks_hit as blocks_hit,
                    tup_returned as tuples_returned,
                    tup_fetched as tuples_fetched
                FROM pg_stat_database
                WHERE datname = %s
            """, (self.database,))

            result = cursor.fetchone()
            if result:
                columns = [desc[0] for desc in cursor.description]
                metrics = dict(zip(columns, result))

        cursor.close()

    except Exception as e:
        logger.warning(f"收集性能指标失败: {str(e)}")

    return metrics
```

#### 高级查询支持

```python
def execute_advanced_query(self, query_config: Dict[str, Any]) -> Dict[str, Any]:
    """
    执行高级查询任务

    Args:
        query_config: 查询配置
            - query_type: 查询类型 (count, performance, custom)
            - custom_query: 自定义查询语句
            - table_name: 表名
            - conditions: 查询条件

    Returns:
        Dict: 查询结果
    """
    connection = None
    cursor = None

    try:
        connection = self._create_connection()
        cursor = connection.cursor()

        query_type = query_config.get('query_type', 'custom')

        if query_type == 'count':
            # 计数查询
            table_name = query_config.get('table_name')
            conditions = query_config.get('conditions', {})

            query = f"SELECT COUNT(*) FROM {table_name}"
            if conditions:
                where_clause = " AND ".join([f"{k} = %s" for k in conditions.keys()])
                query += f" WHERE {where_clause}"
                cursor.execute(query, list(conditions.values()))
            else:
                cursor.execute(query)

            result = cursor.fetchone()
            return {
                'status': 'success',
                'count': result[0] if result else 0,
                'query': query
            }

        elif query_type == 'performance':
            # 性能查询
            metrics = self._collect_performance_metrics(connection)
            return {
                'status': 'success',
                'metrics': metrics
            }

        elif query_type == 'custom':
            # 自定义查询
            custom_query = query_config.get('custom_query')
            cursor.execute(custom_query)

            # 获取列名
            columns = [desc[0] for desc in cursor.description]

            # 获取结果
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))

            return {
                'status': 'success',
                'columns': columns,
                'results': results,
                'row_count': len(results)
            }

    except Exception as e:
        return {
            'status': 'failure',
            'error': str(e)
        }

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
```

## 测试验证

### 1. 单元测试

创建测试文件 `tests/test_database_executor.py`：

```python
# tests/test_database_executor.py
import unittest
from unittest.mock import Mock, patch, MagicMock
from src.core.task_executors.database_executor import DatabaseExecutor

class TestDatabaseExecutor(unittest.TestCase):

    def setUp(self):
        self.config = {
            'db_type': 'mysql',
            'host': 'localhost',
            'port': 3306,
            'user': 'test_user',
            'password': 'test_password',
            'database': 'test_db',
            'connection_timeout': 10,
            'query_timeout': 30,
            'test_query': 'SELECT 1'
        }
        self.executor = DatabaseExecutor(self.config)

    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.executor.db_type, 'mysql')
        self.assertEqual(self.executor.host, 'localhost')
        self.assertEqual(self.executor.port, 3306)
        self.assertEqual(self.executor.user, 'test_user')
        self.assertEqual(self.executor.database, 'test_db')

    def test_validate_config_success(self):
        """测试配置验证成功"""
        # 应该不抛出异常
        self.executor._validate_config()

    def test_validate_config_missing_field(self):
        """测试配置验证失败"""
        invalid_config = {
            'db_type': 'mysql',
            'host': 'localhost'
            # 缺少其他必填字段
        }
        with self.assertRaises(ValueError):
            DatabaseExecutor(invalid_config)

    def test_unsupported_database_type(self):
        """测试不支持的数据库类型"""
        invalid_config = {
            'db_type': 'mongodb',  # 不支持的数据库
            'host': 'localhost',
            'user': 'test',
            'password': 'test',
            'database': 'test'
        }
        with self.assertRaises(ValueError):
            DatabaseExecutor(invalid_config)

    @patch('src.core.task_executors.database_executor.pymysql.connect')
    def test_execute_success(self, mock_connect):
        """测试执行成功"""
        # 模拟数据库连接和查询
        mock_connection = Mock()
        mock_cursor = Mock()

        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_cursor.fetchall.return_value = [(1,)]

        result = self.executor.execute()

        self.assertEqual(result['status'], 'success')
        self.assertIn('数据库检测成功', result['message'])
        self.assertIn('connection_time', result)
        self.assertIn('query_time', result)
        self.assertIn('total_time', result)
        self.assertIsNone(result['error_type'])

    @patch('src.core.task_executors.database_executor.pymysql.connect')
    def test_execute_connection_failure(self, mock_connect):
        """测试连接失败"""
        mock_connect.side_effect = Exception("Connection refused")

        result = self.executor.execute()

        self.assertEqual(result['status'], 'failure')
        self.assertIn('数据库检测失败', result['message'])
        self.assertEqual(result['error_type'], 'connection_error')
        self.assertIsNotNone(result['error_detail'])

    @patch('src.core.task_executors.database_executor.pymysql.connect')
    def test_execute_query_validation_failure(self, mock_connect):
        """测试查询结果验证失败"""
        # 设置期望结果
        self.executor.expected_result = [(2,)]  # 期望不同的结果

        # 模拟数据库连接和查询
        mock_connection = Mock()
        mock_cursor = Mock()

        mock_connect.return_value = mock_connection
        mock_connection.cursor.return_value = mock_cursor
        mock_cursor.fetchall.return_value = [(1,)]  # 实际结果

        result = self.executor.execute()

        self.assertEqual(result['status'], 'failure')
        self.assertIn('查询结果验证失败', result['message'])
        self.assertEqual(result['error_type'], 'validation_error')

    def test_get_required_fields(self):
        """测试获取必填字段"""
        fields = self.executor.get_required_fields()

        self.assertIsInstance(fields, list)
        self.assertGreater(len(fields), 0)

        # 验证字段格式
        for field in fields:
            self.assertIn('name', field)
            self.assertIn('label', field)
            self.assertIn('type', field)
            self.assertIn('required', field)

    def test_classify_error(self):
        """测试错误分类"""
        # 连接错误
        self.assertEqual(self.executor._classify_error(Exception("Connection failed")), 'connection_error')

        # 超时错误
        self.assertEqual(self.executor._classify_error(Exception("Timeout occurred")), 'timeout_error')

        # 认证错误
        self.assertEqual(self.executor._classify_error(Exception("Access denied")), 'authentication_error')

        # 网络错误
        self.assertEqual(self.executor._classify_error(Exception("Network socket error")), 'network_error')

        # 未知错误
        self.assertEqual(self.executor._classify_error(Exception("Unknown error")), 'unknown_error')

if __name__ == '__main__':
    unittest.main()
```

### 2. 集成测试

```python
# tests/integration/test_task_integration.py
import unittest
from src.core.task_executor_factory import TaskExecutorFactory

class TestTaskIntegration(unittest.TestCase):

    def test_database_executor_factory(self):
        """测试数据库执行器工厂创建"""
        config = {
            'db_type': 'mysql',
            'host': 'localhost',
            'port': 3306,
            'user': 'test',
            'password': 'test',
            'database': 'test'
        }

        executor = TaskExecutorFactory.create_executor('数据库检测', config)

        self.assertIsNotNone(executor)
        self.assertEqual(executor.__class__.__name__, 'DatabaseExecutor')

    def test_executor_types(self):
        """测试执行器类型列表"""
        executor_types = TaskExecutorFactory.get_executor_types()

        self.assertIn('数据库检测', executor_types)
        self.assertIn('IP 检测', executor_types)
        self.assertIn('IPort 检测', executor_types)
        self.assertIn('执行脚本', executor_types)

if __name__ == '__main__':
    unittest.main()
```

## 常见任务类型实现示例

### API 监控执行器

```python
# src/core/task_executors/api_monitor_executor.py
import time
import requests
import json
from typing import Dict, Any
from .base_executor import BaseExecutor

class APIMonitorExecutor(BaseExecutor):
    """API 监控任务执行器"""

    def __init__(self, task_config: Dict[str, Any]):
        super().__init__(task_config)
        self.api_url = task_config.get('api_url')
        self.method = task_config.get('method', 'GET').upper()
        self.headers = task_config.get('headers', {})
        self.params = task_config.get('params', {})
        self.data = task_config.get('data')
        self.json_data = task_config.get('json_data')
        self.timeout = task_config.get('timeout', 30)
        self.expected_status = task_config.get('expected_status', 200)
        self.expected_response = task_config.get('expected_response')
        self.validation_rules = task_config.get('validation_rules', [])

    def execute(self, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """执行 API 监控任务"""
        start_time = time.time()

        try:
            # 变量替换
            if variables:
                self._apply_variables(variables)

            # 准备请求参数
            request_params = {
                'method': self.method,
                'url': self.api_url,
                'headers': self.headers,
                'timeout': self.timeout
            }

            if self.params:
                request_params['params'] = self.params

            if self.data:
                request_params['data'] = self.data

            if self.json_data:
                request_params['json'] = self.json_data

            # 发送请求
            response_start = time.time()
            response = requests.request(**request_params)
            response_time = int((time.time() - response_start) * 1000)

            # 验证响应状态码
            if response.status_code != self.expected_status:
                return {
                    'status': 'failure',
                    'message': f"HTTP 状态码异常: 期望 {self.expected_status}, 实际 {response.status_code}",
                    'response_time': response_time,
                    'status_code': response.status_code,
                    'expected_status': self.expected_status,
                    'response_headers': dict(response.headers),
                    'response_size': len(response.content),
                    'error_type': 'status_error'
                }

            # 验证响应内容
            try:
                response_data = response.json()
            except:
                response_data = response.text

            validation_result = self._validate_response(response_data, response)

            if not validation_result['valid']:
                return {
                    'status': 'failure',
                    'message': f"响应内容验证失败: {validation_result['message']}",
                    'response_time': response_time,
                    'status_code': response.status_code,
                    'response_data': response_data,
                    'response_size': len(response.content),
                    'error_type': 'validation_error',
                    'error_detail': validation_result['message']
                }

            # 构建成功结果
            total_time = int((time.time() - start_time) * 1000)

            return {
                'status': 'success',
                'message': f"API 监控成功: {self.method} {self.api_url}",
                'response_time': response_time,
                'total_time': total_time,
                'status_code': response.status_code,
                'response_data': response_data,
                'response_size': len(response.content),
                'response_headers': dict(response.headers),
                'error_type': None
            }

        except requests.exceptions.Timeout:
            return {
                'status': 'failure',
                'message': f"API 请求超时: {self.timeout}秒",
                'response_time': 0,
                'error_type': 'timeout_error'
            }

        except requests.exceptions.ConnectionError as e:
            return {
                'status': 'failure',
                'message': f"API 连接失败: {str(e)}",
                'response_time': 0,
                'error_type': 'connection_error'
            }

        except Exception as e:
            return {
                'status': 'failure',
                'message': f"API 监控异常: {str(e)}",
                'response_time': 0,
                'error_type': 'unknown_error'
            }

    def _validate_response(self, response_data, response):
        """验证响应内容"""
        # 验证期望的响应内容
        if self.expected_response:
            if response_data != self.expected_response:
                return {
                    'valid': False,
                    'message': f"响应内容不匹配: 期望 {self.expected_response}, 实际 {response_data}"
                }

        # 应用验证规则
        for rule in self.validation_rules:
            rule_type = rule.get('type')
            rule_params = rule.get('params', {})

            if rule_type == 'json_path':
                # JSONPath 验证
                from jsonpath_ng import parse
                json_path = rule_params.get('path')
                expected_value = rule_params.get('expected_value')

                try:
                    jsonpath_expr = parse(json_path)
                    matches = [match.value for match in jsonpath_expr.find(response_data)]

                    if not matches or matches[0] != expected_value:
                        return {
                            'valid': False,
                            'message': f"JSONPath 验证失败: {json_path} = {matches[0] if matches else None}, 期望 {expected_value}"
                        }
                except Exception as e:
                    return {
                        'valid': False,
                        'message': f"JSONPath 解析失败: {str(e)}"
                    }

            elif rule_type == 'response_time':
                # 响应时间验证
                max_time = rule_params.get('max_time', 1000)
                actual_time = int(response.elapsed.total_seconds() * 1000)

                if actual_time > max_time:
                    return {
                        'valid': False,
                        'message': f"响应时间超过阈值: {actual_time}ms > {max_time}ms"
                    }

        return {
            'valid': True,
            'message': '验证通过'
        }
```

### 文件检查执行器

```python
# src/core/task_executors/file_check_executor.py
import os
import time
import hashlib
from typing import Dict, Any
from datetime import datetime
from .base_executor import BaseExecutor

class FileCheckExecutor(BaseExecutor):
    """文件检查任务执行器"""

    def __init__(self, task_config: Dict[str, Any]):
        super().__init__(task_config)
        self.file_path = task_config.get('file_path')
        self.check_type = task_config.get('check_type', 'exists')  # exists, size, modified_time, checksum, content
        self.expected_size = task_config.get('expected_size')
        self.size_range = task_config.get('size_range')  # {'min': 0, 'max': 1024}
        self.max_age = task_config.get('max_age')  # 最大文件年龄（秒）
        self.expected_checksum = task_config.get('expected_checksum')
        self.checksum_algorithm = task_config.get('checksum_algorithm', 'md5')
        self.content_patterns = task_config.get('content_patterns', [])
        self.case_sensitive = task_config.get('case_sensitive', True)
        self.encoding = task_config.get('encoding', 'utf-8')

    def execute(self, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """执行文件检查任务"""
        start_time = time.time()

        try:
            # 变量替换
            if variables:
                self._apply_variables(variables)

            # 检查文件是否存在
            if not os.path.exists(self.file_path):
                return {
                    'status': 'failure',
                    'message': f"文件不存在: {self.file_path}",
                    'file_path': self.file_path,
                    'exists': False,
                    'error_type': 'file_not_found'
                }

            # 获取文件基本信息
            file_stats = os.stat(self.file_path)
            file_info = {
                'file_path': self.file_path,
                'exists': True,
                'size': file_stats.st_size,
                'modified_time': datetime.fromtimestamp(file_stats.st_mtime),
                'created_time': datetime.fromtimestamp(file_stats.st_ctime),
                'access_time': datetime.fromtimestamp(file_stats.st_atime)
            }

            # 根据检查类型执行相应的检查
            if self.check_type == 'exists':
                return self._check_exists(file_info)
            elif self.check_type == 'size':
                return self._check_size(file_info)
            elif self.check_type == 'modified_time':
                return self._check_modified_time(file_info)
            elif self.check_type == 'checksum':
                return self._check_checksum(file_info)
            elif self.check_type == 'content':
                return self._check_content(file_info)
            else:
                return {
                    'status': 'failure',
                    'message': f"未知的检查类型: {self.check_type}",
                    'file_path': self.file_path,
                    'error_type': 'invalid_check_type'
                }

        except Exception as e:
            return {
                'status': 'failure',
                'message': f"文件检查异常: {str(e)}",
                'file_path': self.file_path,
                'error_type': 'unknown_error'
            }

    def _check_exists(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """检查文件是否存在"""
        if file_info['exists']:
            return {
                'status': 'success',
                'message': f"文件存在: {self.file_path}",
                'file_path': self.file_path,
                'exists': True,
                'file_info': file_info
            }
        else:
            return {
                'status': 'failure',
                'message': f"文件不存在: {self.file_path}",
                'file_path': self.file_path,
                'exists': False,
                'error_type': 'file_not_found'
            }

    def _check_size(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """检查文件大小"""
        actual_size = file_info['size']

        # 检查期望大小
        if self.expected_size is not None and actual_size != self.expected_size:
            return {
                'status': 'failure',
                'message': f"文件大小不匹配: 期望 {self.expected_size} 字节, 实际 {actual_size} 字节",
                'file_path': self.file_path,
                'expected_size': self.expected_size,
                'actual_size': actual_size,
                'error_type': 'size_mismatch'
            }

        # 检查大小范围
        if self.size_range:
            min_size = self.size_range.get('min', 0)
            max_size = self.size_range.get('max', float('inf'))

            if actual_size < min_size or actual_size > max_size:
                return {
                    'status': 'failure',
                    'message': f"文件大小超出范围: 期望 [{min_size}, {max_size}], 实际 {actual_size}",
                    'file_path': self.file_path,
                    'size_range': self.size_range,
                    'actual_size': actual_size,
                    'error_type': 'size_out_of_range'
                }

        return {
            'status': 'success',
            'message': f"文件大小检查通过: {actual_size} 字节",
            'file_path': self.file_path,
            'size': actual_size
        }

    def _check_modified_time(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """检查文件修改时间"""
        if self.max_age is None:
            return {
                'status': 'success',
                'message': "未设置文件年龄检查",
                'file_path': self.file_path,
                'modified_time': file_info['modified_time']
            }

        # 计算文件年龄
        current_time = datetime.now()
        file_age = (current_time - file_info['modified_time']).total_seconds()

        if file_age > self.max_age:
            return {
                'status': 'failure',
                'message': f"文件太旧: 年龄 {file_age} 秒 > 最大年龄 {self.max_age} 秒",
                'file_path': self.file_path,
                'file_age': file_age,
                'max_age': self.max_age,
                'modified_time': file_info['modified_time'],
                'error_type': 'file_too_old'
            }

        return {
            'status': 'success',
            'message': f"文件修改时间检查通过: 年龄 {file_age} 秒",
            'file_path': self.file_path,
            'file_age': file_age,
            'modified_time': file_info['modified_time']
        }

    def _check_checksum(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """检查文件校验和"""
        if not self.expected_checksum:
            return {
                'status': 'success',
                'message': "未设置校验和检查",
                'file_path': self.file_path
            }

        # 计算文件校验和
        actual_checksum = self._calculate_checksum()

        if actual_checksum != self.expected_checksum:
            return {
                'status': 'failure',
                'message': f"文件校验和不匹配: 期望 {self.expected_checksum}, 实际 {actual_checksum}",
                'file_path': self.file_path,
                'expected_checksum': self.expected_checksum,
                'actual_checksum': actual_checksum,
                'algorithm': self.checksum_algorithm,
                'error_type': 'checksum_mismatch'
            }

        return {
            'status': 'success',
            'message': f"文件校验和检查通过: {actual_checksum}",
            'file_path': self.file_path,
            'checksum': actual_checksum,
            'algorithm': self.checksum_algorithm
        }

    def _calculate_checksum(self) -> str:
        """计算文件校验和"""
        hash_func = getattr(hashlib, self.checksum_algorithm)()

        with open(self.file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)

        return hash_func.hexdigest()

    def _check_content(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """检查文件内容"""
        if not self.content_patterns:
            return {
                'status': 'success',
                'message': "未设置内容检查模式",
                'file_path': self.file_path
            }

        try:
            # 读取文件内容
            with open(self.file_path, 'r', encoding=self.encoding) as f:
                content = f.read()

            # 检查每个模式
            matched_patterns = []
            unmatched_patterns = []

            for pattern in self.content_patterns:
                pattern_type = pattern.get('type', 'contains')  # contains, regex, starts_with, ends_with
                pattern_text = pattern.get('pattern')
                must_match = pattern.get('must_match', True)

                if pattern_type == 'contains':
                    search_content = content if self.case_sensitive else content.lower()
                    search_pattern = pattern_text if self.case_sensitive else pattern_text.lower()
                    is_match = search_pattern in search_content
                elif pattern_type == 'regex':
                    import re
                    flags = 0 if self.case_sensitive else re.IGNORECASE
                    is_match = bool(re.search(pattern_text, content, flags))
                elif pattern_type == 'starts_with':
                    search_content = content if self.case_sensitive else content.lower()
                    search_pattern = pattern_text if self.case_sensitive else pattern_text.lower()
                    is_match = search_content.startswith(search_pattern)
                elif pattern_type == 'ends_with':
                    search_content = content if self.case_sensitive else content.lower()
                    search_pattern = pattern_text if self.case_sensitive else pattern_text.lower()
                    is_match = search_content.endswith(search_pattern)
                else:
                    is_match = False

                if is_match:
                    matched_patterns.append(pattern)
                else:
                    unmatched_patterns.append(pattern)

                # 如果必须匹配的模式没有匹配，则检查失败
                if must_match and not is_match:
                    return {
                        'status': 'failure',
                        'message': f"内容检查失败: 模式 '{pattern_text}' 未找到",
                        'file_path': self.file_path,
                        'pattern': pattern,
                        'content_preview': content[:200] + '...' if len(content) > 200 else content,
                        'error_type': 'content_pattern_not_found'
                    }

            return {
                'status': 'success',
                'message': f"内容检查通过: 匹配 {len(matched_patterns)} 个模式",
                'file_path': self.file_path,
                'matched_patterns': matched_patterns,
                'unmatched_patterns': unmatched_patterns,
                'content_length': len(content)
            }

        except Exception as e:
            return {
                'status': 'failure',
                'message': f"文件内容读取失败: {str(e)}",
                'file_path': self.file_path,
                'error_type': 'content_read_error'
            }
```

## 部署指南

### 1. 代码部署

1. 将新的执行器文件放入 `src/core/task_executors/` 目录
2. 修改工厂类 `task_executor_factory.py`，添加新的执行器
3. 更新 UI 组件，支持新的任务类型
4. 运行测试验证功能

### 2. 依赖管理

如果新的执行器需要额外的依赖，在 `requirements.txt` 中添加：

```
# 数据库相关依赖
pymysql>=1.0.2
psycopg2-binary>=2.9.0
cx_Oracle>=8.3.0

# API 监控相关依赖
requests>=2.28.0
jsonpath-ng>=1.5.3

# 文件检查相关依赖
chardet>=5.0.0
```

### 3. 配置说明

在配置文件中添加新的任务类型：

```json
{
  "task_types": {
    "database": {
      "name": "数据库检测",
      "description": "检测数据库连接和查询性能",
      "required_config": ["db_type", "host", "user", "password"],
      "optional_config": [
        "port",
        "connection_timeout",
        "query_timeout",
        "test_query"
      ]
    },
    "api_monitor": {
      "name": "API 监控",
      "description": "监控 API 服务的可用性和性能",
      "required_config": ["api_url", "method"],
      "optional_config": [
        "headers",
        "params",
        "data",
        "timeout",
        "expected_status"
      ]
    },
    "file_check": {
      "name": "文件检查",
      "description": "检查文件的存在性、大小、修改时间等属性",
      "required_config": ["file_path", "check_type"],
      "optional_config": [
        "expected_size",
        "max_age",
        "content_patterns",
        "case_sensitive"
      ]
    }
  }
}
```

## 最佳实践

### 1. 错误处理

- **异常捕获**：所有外部调用都要进行异常捕获
- **错误分类**：区分可恢复错误和不可恢复错误
- **详细信息**：提供详细的错误信息和调试信息
- **资源清理**：确保在异常情况下正确清理资源

### 2. 性能优化

- **连接池**：对需要频繁连接的任务使用连接池
- **超时设置**：合理设置各种超时时间
- **批量处理**：支持批量操作减少开销
- **缓存机制**：缓存不变的数据和配置

### 3. 安全考虑

- **输入验证**：对所有输入参数进行验证
- **敏感信息**：敏感信息（如密码）要加密存储
- **权限控制**：确保任务执行有足够的权限
- **审计日志**：记录关键操作和异常信息

### 4. 可维护性

- **代码规范**：遵循 PEP 8 代码规范
- **文档完整**：提供完整的文档和注释
- **单元测试**：编写充分的单元测试
- **配置管理**：支持灵活的配置管理

## 总结

通过本指南，您应该已经了解了如何为服务监控系统扩展新的任务类型。系统提供了完整的扩展框架，只需要按照标准接口实现，就可以轻松添加各种监控任务。

### 开发要点回顾：

1. **继承 BaseExecutor**：实现标准的执行器接口
2. **实现核心方法**：`execute()`、`get_required_fields()`
3. **注册到工厂**：在工厂类中添加新的执行器类型
4. **添加 UI 支持**：在界面中添加对应的配置选项
5. **编写测试**：确保功能的正确性和稳定性
6. **文档完善**：提供完整的使用文档

### 后续优化方向：

- 支持更多的监控类型
- 提供更丰富的监控指标
- 实现更智能的监控策略
- 添加更多的测试用例
- 优化性能和稳定性
