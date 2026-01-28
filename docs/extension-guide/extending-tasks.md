# Guide to Extending New Task Types

This document provides detailed instructions on how to extend new task types for the service monitoring system, including development workflow, interface specifications, and integration steps.

## Overview

The system uses factory and strategy patterns for flexible extension of new task types. By implementing standard interfaces, you can easily add custom monitoring tasks such as database checks, API monitoring, file checks, performance monitoring, etc.

## Development Workflow

### 1. Understand System Architecture

Before starting development, understand the task architecture:

```
Task execution flow:
Task scheduler → Task executor factory → Specific executor → Execute task → Return result → Store log → Trigger alarm
```

Core components:

- **BaseExecutor** - Base class for all task executors
- **TaskExecutorFactory** - Task executor factory class
- **TaskScheduler** - Task scheduler
- **Task Configuration** - Task type configuration information

### 2. Create New Executor Class

#### Step 1: Create Executor File

Create new executor file in `src/core/task_executors/` directory:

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
    """Database check task executor"""

    # Supported database types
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
        Initialize database executor

        Args:
            task_config: Task configuration information
                - db_type: Database type (mysql, postgresql, oracle)
                - host: Database host address
                - port: Database port
                - user: Username
                - password: Password
                - database: Database name
                - service_name: Oracle service name
                - connection_timeout: Connection timeout (seconds)
                - query_timeout: Query timeout (seconds)
                - test_query: Test query statement
                - expected_result: Expected query result
                - max_connections: Maximum connections
        """
        super().__init__(task_config)

        # Database configuration
        self.db_type = task_config.get('db_type', 'mysql').lower()
        self.host = task_config.get('host', 'localhost')
        self.port = task_config.get('port')
        self.user = task_config.get('user')
        self.password = task_config.get('password')
        self.database = task_config.get('database')
        self.service_name = task_config.get('service_name')

        # Timeout configuration
        self.connection_timeout = task_config.get('connection_timeout', 10)
        self.query_timeout = task_config.get('query_timeout', 30)

        # Test configuration
        self.test_query = task_config.get('test_query', 'SELECT 1')
        self.expected_result = task_config.get('expected_result')

        # Connection configuration
        self.max_connections = task_config.get('max_connections', 1)

        # Validate database type
        if self.db_type not in self.SUPPORTED_DATABASES:
            raise ValueError(f"Unsupported database type: {self.db_type}")

        # Set default port
        if not self.port:
            self.port = self.SUPPORTED_DATABASES[self.db_type]['default_port']

        # Validate required configuration
        self._validate_config()

        # Initialize connection pool
        self.connection_pool = []

    def _validate_config(self):
        """Validate configuration completeness"""
        required_fields = self.SUPPORTED_DATABASES[self.db_type]['connection_params']

        for field in required_fields:
            if field == 'port' and self.port:  # Port has default value
                continue
            if not self.task_config.get(field):
                raise ValueError(f"Missing required configuration field: {field}")

    def execute(self, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute database check task

        Args:
            variables: Task variable dictionary

        Returns:
            Dict: Execution result
                - status: Execution status (success/failure)
                - message: Result message
                - connection_time: Connection time (milliseconds)
                - query_time: Query time (milliseconds)
                - total_time: Total time (milliseconds)
                - db_info: Database information
                - query_result: Query result
                - error_type: Error type (if any)
                - error_detail: Error detail (if any)
        """
        start_time = time.time()
        connection = None
        cursor = None

        try:
            logger.info(f"Starting database check task: {self.task_config.get('name', 'Unknown')}")

            # Variable substitution
            if variables:
                self._apply_variables(variables)

            # Establish database connection
            connection_start = time.time()
            connection = self._create_connection()
            connection_time = int((time.time() - connection_start) * 1000)

            # Execute test query
            query_start = time.time()
            cursor = connection.cursor()

            # Set query timeout
            if self.db_type == 'mysql':
                cursor.execute(f"SET statement_timeout = {self.query_timeout * 1000}")
            elif self.db_type == 'postgresql':
                cursor.execute(f"SET statement_timeout = '{self.query_timeout}s'")

            # Execute test query
            cursor.execute(self.test_query)
            query_result = cursor.fetchall()
            query_time = int((time.time() - query_start) * 1000)

            # Validate query result
            validation_result = self._validate_query_result(query_result)

            if not validation_result['valid']:
                return {
                    'status': 'failure',
                    'message': f"Query result validation failed: {validation_result['message']}",
                    'connection_time': connection_time,
                    'query_time': query_time,
                    'total_time': int((time.time() - start_time) * 1000),
                    'db_info': self._get_db_info(),
                    'query_result': query_result,
                    'error_type': 'validation_error',
                    'error_detail': validation_result['message']
                }

            # Get database information
            db_info = self._get_db_info()

            # Build success result
            total_time = int((time.time() - start_time) * 1000)

            logger.info(f"Database check successful: Connection time {connection_time}ms, Query time {query_time}ms, Total time {total_time}ms")

            return {
                'status': 'success',
                'message': f"Database check successful: {self.db_type} connection normal",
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

            logger.error(f"Database check failed: {error_msg}\n{error_detail}")

            # Error classification
            error_type = self._classify_error(e)

            return {
                'status': 'failure',
                'message': f"Database check failed: {error_msg}",
                'connection_time': 0,
                'query_time': 0,
                'total_time': total_time,
                'db_info': self._get_db_info() if 'connection' in locals() else {},
                'query_result': None,
                'error_type': error_type,
                'error_detail': error_detail
            }

        finally:
            # Clean up resources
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
        """Create database connection"""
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
                # Oracle connection string
                dsn = f"{self.host}:{self.port}/{self.service_name}"
                return cx_Oracle.connect(
                    user=self.user,
                    password=self.password,
                    dsn=dsn,
                    encoding='UTF-8'
                )

            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")

        except Exception as e:
            raise Exception(f"Database connection failed: {str(e)}")

    def _validate_query_result(self, query_result):
        """Validate query result"""
        if self.expected_result is not None:
            if query_result != self.expected_result:
                return {
                    'valid': False,
                    'message': f"Query result mismatch: Expected {self.expected_result}, Actual {query_result}"
                }

        # Basic validation: query result not empty
        if not query_result:
            return {
                'valid': False,
                'message': "Query result is empty"
            }

        return {
            'valid': True,
            'message': 'Validation passed'
        }

    def _get_db_info(self):
        """Get database information"""
        info = {
            'type': self.db_type,
            'host': self.host,
            'port': self.port,
            'database': self.database,
            'user': self.user
        }

        # Add database-specific information
        if self.db_type == 'mysql':
            info['driver'] = 'pymysql'
        elif self.db_type == 'postgresql':
            info['driver'] = 'psycopg2'
        elif self.db_type == 'oracle':
            info['driver'] = 'cx_Oracle'
            info['service_name'] = self.service_name

        return info

    def _classify_error(self, error):
        """Classify error"""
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
        """Apply variable substitution"""
        # Perform variable substitution on strings in configuration
        for key, value in self.task_config.items():
            if isinstance(value, str):
                self.task_config[key] = self._render_template(value, variables)

        # Reset instance variables
        self.host = self.task_config.get('host', 'localhost')
        self.port = self.task_config.get('port')
        self.user = self.task_config.get('user')
        self.password = self.task_config.get('password')
        self.database = self.task_config.get('database')
        self.service_name = self.task_config.get('service_name')
        self.test_query = self.task_config.get('test_query', 'SELECT 1')

    def get_required_fields(self) -> list:
        """
        Get required field list

        Returns:
            list: Required field list
        """
        base_fields = [
            {
                'name': 'db_type',
                'label': 'Database Type',
                'type': 'select',
                'required': True,
                'options': list(self.SUPPORTED_DATABASES.keys()),
                'description': 'Select database type to check'
            },
            {
                'name': 'host',
                'label': 'Host Address',
                'type': 'text',
                'required': True,
                'description': 'Database server host address'
            },
            {
                'name': 'port',
                'label': 'Port Number',
                'type': 'number',
                'required': False,
                'description': 'Database port, leave blank for default value'
            },
            {
                'name': 'user',
                'label': 'Username',
                'type': 'text',
                'required': True,
                'description': 'Database username'
            },
            {
                'name': 'password',
                'label': 'Password',
                'type': 'password',
                'required': True,
                'description': 'Database password'
            }
        ]

        # Add specific fields based on database type
        if self.db_type == 'oracle':
            base_fields.append({
                'name': 'service_name',
                'label': 'Service Name',
                'type': 'text',
                'required': True,
                'description': 'Oracle service name'
            })
        else:
            base_fields.append({
                'name': 'database',
                'label': 'Database Name',
                'type': 'text',
                'required': True,
                'description': 'Database name to connect to'
            })

        # Add advanced configuration fields
        base_fields.extend([
            {
                'name': 'connection_timeout',
                'label': 'Connection Timeout',
                'type': 'number',
                'required': False,
                'default': 10,
                'description': 'Database connection timeout (seconds)'
            },
            {
                'name': 'query_timeout',
                'label': 'Query Timeout',
                'type': 'number',
                'required': False,
                'default': 30,
                'description': 'Query timeout (seconds)'
            },
            {
                'name': 'test_query',
                'label': 'Test Query',
                'type': 'text',
                'required': False,
                'default': 'SELECT 1',
                'description': 'Query statement to test database connection'
            }
        ])

        return base_fields
```

### 3. Register to Factory Class

#### Step 1: Modify Factory Class

Edit `src/core/task_executor_factory.py` file:

```python
# src/core/task_executor_factory.py
from typing import Dict, Any, Optional
from .task_executors.base_executor import BaseExecutor
from .task_executors.ip_check_executor import IPCheckExecutor
from .task_executors.iport_check_executor import IPortCheckExecutor
from .task_executors.script_executor import ScriptExecutor
from .task_executors.database_executor import DatabaseExecutor  # Add import

class TaskExecutorFactory:
    """Task executor factory class"""

    # Executor type mapping
    EXECUTOR_TYPES = {
        'IP Check': IPCheckExecutor,
        'IPort Check': IPortCheckExecutor,
        'Execute Script': ScriptExecutor,
        'Database Check': DatabaseExecutor,  # Add database executor
    }

    @classmethod
    def create_executor(cls, task_type: str, task_config: Dict[str, Any]) -> Optional[BaseExecutor]:
        """
        Create task executor instance

        Args:
            task_type: Task type
            task_config: Task configuration

        Returns:
            BaseExecutor: Executor instance
        """
        executor_class = cls.EXECUTOR_TYPES.get(task_type)
        if executor_class:
            return executor_class(task_config)
        return None

    @classmethod
    def get_executor_types(cls) -> list:
        """
        Get supported executor type list

        Returns:
            list: Executor type list
        """
        return list(cls.EXECUTOR_TYPES.keys())

    @classmethod
    def get_executor_class(cls, task_type: str):
        """
        Get executor class

        Args:
            task_type: Task type

        Returns:
            Type[BaseExecutor]: Executor class
        """
        return cls.EXECUTOR_TYPES.get(task_type)
```

## Deployment Guide

### 1. Code Deployment

1. Place new executor file in `src/core/task_executors/` directory
2. Modify factory class `task_executor_factory.py`, add new executor
3. Update UI components to support new task type
4. Run tests to verify functionality

### 2. Dependency Management

If new executor requires additional dependencies, add to `requirements.txt`:

```
# Database related dependencies
pymysql>=1.0.2
psycopg2-binary>=2.9.0
cx_Oracle>=8.3.0

# API monitoring related dependencies
requests>=2.28.0
jsonpath-ng>=1.5.3

# File check related dependencies
chardet>=5.0.0
```

### 3. Configuration Instructions

Add new task type in configuration file:

```json
{
  "task_types": {
    "database": {
      "name": "Database Check",
      "description": "Check database connection and query performance",
      "required_config": ["db_type", "host", "user", "password"],
      "optional_config": [
        "port",
        "connection_timeout",
        "query_timeout",
        "test_query"
      ]
    },
    "api_monitor": {
      "name": "API Monitor",
      "description": "Monitor API service availability and performance",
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
      "name": "File Check",
      "description": "Check file existence, size, modification time, etc.",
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

## Best Practices

### 1. Error Handling

- **Exception catching**: All external calls must be exception caught
- **Error classification**: Distinguish between recoverable and non-recoverable errors
- **Detailed information**: Provide detailed error information and debugging information
- **Resource cleanup**: Ensure proper resource cleanup in exception cases

### 2. Performance Optimization

- **Connection pool**: Use connection pool for tasks requiring frequent connections
- **Timeout settings**: Set reasonable timeout values
- **Batch processing**: Support batch operations to reduce overhead
- **Caching**: Cache unchanged data and configuration

### 3. Security Considerations

- **Input validation**: Validate all input parameters
- **Sensitive information**: Encrypt sensitive information like passwords
- **Permission control**: Ensure tasks have sufficient permissions
- **Audit logging**: Log critical operations and exception information

### 4. Maintainability

- **Code standards**: Follow PEP 8 coding standards
- **Complete documentation**: Provide complete documentation and comments
- **Unit testing**: Write comprehensive unit tests
- **Configuration management**: Support flexible configuration management

## Summary

Through this guide, you should have learned how to extend new task types for the service monitoring system. The system provides a complete extension framework; you only need to implement according to standard interfaces to easily add various monitoring tasks.

### Development Key Points:

1. **Inherit BaseExecutor**: Implement standard executor interface
2. **Implement core methods**: `execute()`, `get_required_fields()`
3. **Register to factory**: Add new executor type in factory class
4. **Add UI support**: Add corresponding configuration options in interface
5. **Write tests**: Ensure functionality correctness and stability
6. **Complete documentation**: Provide complete usage documentation

### Future Optimization Directions:

- Support more monitoring types
- Provide richer monitoring metrics
- Implement smarter monitoring strategies
- Add more test cases
- Optimize performance and stability
