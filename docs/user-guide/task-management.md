# Task Management Detailed Guide

This document provides detailed instructions on configuring and using task management in the service monitoring system, including task types, Cron expressions, variable configuration, and other core features.

## Overview

Task management is the core feature of the system, responsible for defining and managing various monitoring tasks. The system implements flexible scheduled scheduling based on Cron expressions, supporting multiple task types including IP check, port check, and script execution.

## Task Types Details

### 1. IP Check Task

IP check task is used to detect whether a specified IP address is reachable and measure network latency.

#### Configuration Parameters

| Parameter     | Description                           | Required | Example             |
| -------------- | ------------------------------------- | -------- | ------------------- |
| Task Name     | Unique identifier for task            | Yes      | "Server Connectivity Check" |
| Task Type     | Select "IP Check"                     | Yes      | "IP Check"          |
| Target IP     | IP address to check                   | Yes      | "192.168.1.1"       |
| Check Count   | Number of ping executions per run      | No       | 4                   |
| Timeout       | Timeout for single check (seconds)    | No       | 5                   |
| Expected Delay| Maximum expected delay (milliseconds) | No       | 100                 |

#### Execution Result

IP check task returns the following information:

```json
{
  "ip": "192.168.1.1",
  "reachable": true,
  "avg_delay": 25,
  "min_delay": 20,
  "max_delay": 30,
  "packet_loss": 0,
  "total_packets": 4,
  "successful_packets": 4
}
```

#### Usage Scenarios

- **Server monitoring**: Detect if critical servers are online
- **Network connectivity**: Detect connectivity status between network devices
- **Latency monitoring**: Monitor network latency trends
- **Fault warning**: Detect network faults in time

#### Best Practices

- **Check frequency**: Recommended to set 1-5 minutes to avoid too frequent checks
- **Timeout settings**: Set reasonable timeout based on network environment, usually 3-10 seconds
- **Expected delay**: Set reasonable delay threshold based on business requirements
- **Multi-location checks**: Check critical services from multiple locations

### 2. IPort Check Task

IPort check task is used to detect whether a specified IP address and port are reachable, supporting TCP connection detection.

#### Configuration Parameters

| Parameter          | Description                           | Required | Example               |
| ----------------- | ------------------------------------- | -------- | --------------------- |
| Task Name          | Unique identifier for task            | Yes      | "Web Service Port Check" |
| Task Type          | Select "IPort Check"                  | Yes      | "IPort Check"          |
| Target IP          | IP address to check                   | Yes      | "192.168.1.100"       |
| Target Port        | Port number to check                  | Yes      | 8080                  |
| Timeout            | Connection timeout (seconds)           | No       | 10                    |
| Expected Response Time| Maximum expected response time (milliseconds)| No | 500            |

#### Execution Result

IPort check task returns the following information:

```json
{
  "ip": "192.168.1.100",
  "port": 8080,
  "reachable": true,
  "response_time": 45,
  "service_available": true,
  "connection_time": 45
}
```

#### Usage Scenarios

- **Web service monitoring**: Detect if HTTP/HTTPS services are available
- **Database monitoring**: Detect if database ports are open
- **API service monitoring**: Detect API service port availability
- **Load balancer monitoring**: Detect backend service health status

#### Supported Port Types

- **Web services**: 80, 443, 8080, 8443, etc.
- **Databases**: 3306 (MySQL), 5432 (PostgreSQL), 1433 (SQL Server), etc.
- **Message queues**: 5672 (RabbitMQ), 9092 (Kafka), etc.
- **Cache services**: 6379 (Redis), 11211 (Memcached), etc.
- **Custom ports**: Any valid port number (1-65535)

### 3. Script Execution Task

Script execution task allows executing custom Python scripts to implement flexible monitoring logic.

#### Configuration Parameters

| Parameter        | Description                           | Required | Example                                                                        |
| ---------------- | ------------------------------------- | -------- | ------------------------------------------------------------------------------ |
| Task Name        | Unique identifier for task            | Yes      | "Custom Business Check"                                                       |
| Task Type        | Select "Execute Script"                | Yes      | "Execute Script"                                                               |
| Script Content   | Python script code                    | Yes      | `import requests\nresponse = requests.get('http://api.example.com/health')` |
| Timeout          | Script execution timeout (seconds)    | No       | 30                                                                             |
| Expected Return Value| Expected script return value     | No       | "success"                                                                      |

#### Script Specifications

Script execution environment features:

- **Python version**: Python 3.8+
- **Available modules**: All Python modules installed in the system
- **Network access**: Supports network requests
- **File access**: Supports file read/write (note permissions)
- **Return value**: Script can return values via `return` statement

#### Script Examples

**HTTP API Check:**

```python
import requests
import json

def execute():
    try:
        # Detect API health status
        response = requests.get('http://api.example.com/health', timeout=10)

        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'healthy':
                return {
                    'status': 'success',
                    'message': 'API service normal',
                    'response_time': response.elapsed.total_seconds()
                }
            else:
                return {
                    'status': 'failure',
                    'message': f'API status abnormal: {data}',
                    'response_time': response.elapsed.total_seconds()
                }
        else:
            return {
                'status': 'failure',
                'message': f'HTTP status code abnormal: {response.status_code}',
                'response_time': response.elapsed.total_seconds()
            }

    except requests.exceptions.Timeout:
        return {
            'status': 'failure',
            'message': 'API request timeout'
        }
    except Exception as e:
        return {
            'status': 'failure',
            'message': f'Check exception: {str(e)}'
        }

# Execute script
result = execute()
return result
```

**Database Connection Check:**

```python
import pymysql
import time

def test_database_connection():
    start_time = time.time()

    try:
        # Connect to database
        connection = pymysql.connect(
            host='localhost',
            user='test_user',
            password='test_password',
            database='test_db',
            connect_timeout=10
        )

        # Execute simple query
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()

        connection_time = time.time() - start_time

        if result and result[0] == 1:
            return {
                'status': 'success',
                'message': 'Database connection normal',
                'connection_time': connection_time,
                'database_status': 'healthy'
            }
        else:
            return {
                'status': 'failure',
                'message': 'Database query result abnormal',
                'connection_time': connection_time
            }

    except pymysql.MySQLError as e:
        return {
            'status': 'failure',
            'message': f'Database connection failed: {str(e)}',
            'connection_time': time.time() - start_time
        }
    except Exception as e:
        return {
            'status': 'failure',
            'message': f'Check exception: {str(e)}',
            'connection_time': time.time() - start_time
        }
    finally:
        if 'connection' in locals():
            connection.close()

# Execute check
result = test_database_connection()
return result
```

**Disk Space Monitoring:**

```python
import shutil
import psutil

def check_disk_space():
    # Get disk usage
    disk_usage = shutil.disk_usage("/")

    # Calculate usage rate
    total_space = disk_usage.total
    used_space = disk_usage.used
    free_space = disk_usage.free
    usage_percent = (used_space / total_space) * 100

    # Convert to GB
    total_gb = total_space / (1024**3)
    used_gb = used_space / (1024**3)
    free_gb = free_space / (1024**3)

    # Judge status
    if usage_percent > 90:
        status = 'failure'
        message = f'Disk space severely insufficient! Used {usage_percent:.1f}%'
    elif usage_percent > 80:
        status = 'warning'
        message = f'Disk space usage rate high: {usage_percent:.1f}%'
    else:
        status = 'success'
        message = f'Disk space normal: {usage_percent:.1f}%'

    return {
        'status': status,
        'message': message,
        'total_space_gb': round(total_gb, 2),
        'used_space_gb': round(used_gb, 2),
        'free_space_gb': round(free_gb, 2),
        'usage_percent': round(usage_percent, 2)
    }

# Execute check
result = check_disk_space()
return result
```

#### Usage Scenarios

- **Business logic check**: Detect whether specific business functions are normal
- **Composite condition monitoring**: Combine multiple conditions for comprehensive judgment
- **Custom metrics**: Monitor specific system or application metrics
- **Data validation**: Validate data integrity and accuracy
- **Third-party integration**: Integrate with external systems for detection

## Cron Expression Details

The system uses standard Cron expressions to define task execution times.

### Cron Expression Format

```
┌───────────── Second (0-59)
│ ┌───────────── Minute (0-59)
│ │ ┌───────────── Hour (0-23)
│ │ │ ┌───────────── Day (1-31)
│ │ │ │ ┌───────────── Month (1-12)
│ │ │ │ │ ┌───────────── Day of week (0-7) (0 and 7 both represent Sunday)
│ │ │ │ │ │
│ │ │ │ │ │
* * * * * *
```

### Common Examples

| Expression       | Description                              |
| ---------------- | ---------------------------------------- |
| `0 */5 * * * *` | Execute every 5 minutes                 |
| `0 0 */1 * * *` | Execute every 1 hour                    |
| `0 0 9 * * *`   | Execute at 9 AM every day               |
| `0 0 18 * * *`  | Execute at 6 PM every day               |
| `0 0 12 * * 1`  | Execute at 12 PM every Monday          |
| `0 0 0 1 * *`   | Execute at midnight on 1st of every month|
| `0 */30 * * * *` | Execute every 30 minutes               |
| `0 0 8-18 * * *`| Execute every hour from 8 AM to 6 PM    |
| `0 0 0 * * 1-5` | Execute at midnight on weekdays       |

### Special Characters

| Character | Description       | Example                                    |
| -------- | ----------------- | ------------------------------------------- |
| `*`      | Match any value   | `* * * * * *` Execute every second        |
| `,`      | Specify multiple values | `0 0 9,18 * * *` Execute at 9 AM and 6 PM daily |
| `-`      | Specify range     | `0 0 8-18 * * *` Execute every hour from 8 AM to 6 PM |
| `/`      | Specify step      | `*/5 * * * * *` Execute every 5 seconds    |
| `?`      | No value specified | Used for mutual exclusion of day and day-of-week fields |

### Configuration Recommendations

- **Check frequency**: Set reasonable frequency based on monitoring requirements
- **Avoid conflicts**: Multiple tasks should avoid executing at the same time
- **Consider performance**: High-frequency tasks may affect system performance
- **Business time**: Consider business peak and off-peak hours

## Task Variable System

The system supports task variables, which can be used in task configuration to implement dynamic configuration.

### Predefined Variables

| Variable Name      | Description   | Example Value               |
| ------------------ | ------------- | --------------------------- |
| `{{task_name}}`   | Task name    | "Server Check"             |
| `{{task_id}}`     | Task ID      | 123                         |
| `{{execution_time}}` | Execution time | "2024-01-25 14:30:00"    |
| `{{task_type}}`   | Task type    | "IP Check"                 |

### Custom Variables

Custom variables can be defined in task configuration:

```json
{
  "target_ip": "{{target_server}}",
  "timeout": "{{connection_timeout}}",
  "retry_count": "{{max_retries}}"
}
```

### Variable Usage Scenarios

- **Environment switching**: Switch between test and production environments via variables
- **Parameterized configuration**: Extract common parameters as variables
- **Template tasks**: Create reusable task templates
- **Dynamic configuration**: Dynamically set parameters based on runtime conditions

## Task Status Management

### Task Status

| Status   | Description         | Icon |
| -------- | ------------------- | ---- |
| Enabled  | Task executes normally | 🟢   |
| Disabled | Task paused execution | 🔴   |
| Running  | Task is executing   | 🟡   |
| Failed   | Last execution failed| ⚠️   |

### Status Switching

- **Enable task**: Task executes according to configured Cron expression
- **Disable task**: Task pauses execution but retains configuration information
- **Temporary disable**: Task can be temporarily disabled and enabled later

## Task Execution Log

### Log Content

Detailed log information is recorded for each task execution:

```json
{
  "task_id": 123,
  "task_name": "Server Check",
  "execution_time": "2024-01-25 14:30:00",
  "status": "success",
  "duration": 1250,
  "result": {
    "ip": "192.168.1.1",
    "reachable": true,
    "avg_delay": 25
  },
  "error_message": null,
  "retry_count": 0
}
```

### Log Viewing

1. Double-click task in task list to view detailed logs
2. View execution logs of all tasks in "Log Management" page
3. Filter by time, status, task name, etc.

### Log Analysis

- **Success rate statistics**: Analyze task execution success rate
- **Performance trends**: Monitor task execution time changes
- **Error analysis**: Analyze failure causes and patterns
- **Performance optimization**: Optimize task configuration based on logs

## Task Management Interface

### Create Task

1. Click "Task Management" in left navigation bar
2. Click "Add Task" button on toolbar
3. Configure task parameters in dialog
4. Click "Test" button to verify task configuration
5. Click "Save" button to complete creation

### Edit Task

1. Select task to edit in task list
2. Click "Edit" button on toolbar, or double-click the task
3. Modify parameters in edit dialog
4. Click "Save" button to save changes

### Delete Task

1. Select task to delete in task list
2. Click "Delete" button on toolbar
3. Click "Confirm" in confirmation dialog

### Enable/Disable Task

1. Select task in task list
2. Click "Enable" or "Disable" button on toolbar
3. Task status updates immediately

### Manual Task Execution

1. Select task to execute in task list
2. Click "Execute Now" button on toolbar
3. System executes the task immediately, not limited by Cron expression

### Batch Operations

- **Batch enable**: Select multiple tasks, click "Enable" button
- **Batch disable**: Select multiple tasks, click "Disable" button
- **Batch delete**: Select multiple tasks, click "Delete" button

### Search and Filter

- **Search by name**: Enter task name in search box
- **Filter by type**: Use type filter to filter task types
- **Filter by status**: Filter by enabled/disabled status
- **Advanced filter**: Combine multiple conditions for filtering

## Best Practices

### 1. Task Naming Conventions

- **Clear and specific**: Use descriptive names, such as "Production Environment Web Server Check"
- **Include environment**: Distinguish between test, staging, and production environments
- **Include type**: Reflect check type, such as "Port Check", "API Check"
- **Unified format**: Maintain consistent naming format for easy management

### 2. Execution Frequency Configuration

- **Critical services**: 1-5 minutes check once
- **General services**: 5-15 minutes check once
- **Non-critical services**: 30 minutes-2 hours check once
- **Batch tasks**: Set according to business requirements

### 3. Timeout Settings

- **Network checks**: 3-10 seconds
- **API checks**: 10-30 seconds
- **Script checks**: 30-300 seconds (depending on complexity)
- **Database checks**: 5-15 seconds

### 4. Task Grouping Management

- **Group by environment**: Test environment, staging environment, production environment
- **Group by type**: Network checks, application checks, database checks
- **Group by importance**: Core services, important services, general services
- **Group by business**: User services, order services, payment services

### 5. Performance Optimization

- **Avoid concurrency**: Multiple tasks should avoid executing at the same time
- **Resource limits**: Control number of simultaneously executing tasks
- **Cache usage**: Use caching appropriately to reduce duplicate checks
- **Batch operations**: Support batch checks to reduce overhead

## Common Questions

### Q: How to write Cron expressions?

A: Refer to the "Cron Expression Details" section of this document. You can use online Cron expression generators to assist in writing.

### Q: What to do if task execution fails?

A: Check the following aspects:

1. Whether task configuration parameters are correct
2. Whether network connection is normal
3. Whether target service is available
4. Whether timeout settings are reasonable
5. View detailed execution logs

### Q: Which modules are supported in script tasks?

A: The system supports all installed Python modules, including requests, pymysql, psutil, and other common modules.

### Q: How to monitor task execution status?

A: You can monitor through the following methods:

1. View status icons in task list
2. View task execution logs
3. Set alarm rules to send notifications when task fails
4. Use dashboard to view overall status

### Q: What to do if task execution takes too long?

A: Consider the following optimization solutions:

1. Optimize check logic, reduce unnecessary operations
2. Adjust timeout settings to avoid long waits
3. Use async execution for checks
4. Add retry mechanism to avoid single failure

## Advanced Features

### Task Dependencies

Support setting dependencies between tasks:

- **Predecessor task**: A task must execute after predecessor task succeeds
- **Successor task**: Trigger successor task after a task executes
- **Conditional dependency**: Decide whether to execute based on predecessor task execution result

### Task Chains

Support creating task chains to implement complex check flows:

```
Task1 (IP Check) → Task2 (Port Check) → Task3 (API Check)
```

### Dynamic Tasks

Support creating tasks dynamically based on runtime conditions:

- **Service discovery**: Automatically discover new services and create check tasks
- **Load changes**: Adjust check frequency based on load changes
- **Fault recovery**: Automatically adjust check strategy after fault recovery

### Smart Scheduling

The system provides smart scheduling functionality:

- **Load balancing**: Balance task load among multiple executors
- **Failover**: Automatically transfer tasks when an executor fails
- **Resource optimization**: Adjust scheduling strategy based on system resource usage

## Update Log

### v1.0.0

- Support IP check, port check, script execution tasks
- Cron expression scheduling
- Task status management
- Execution log recording
- Variable substitution functionality

### Planned Features

- Task dependency management
- Task chain support
- Dynamic task creation
- Smart scheduling algorithm
- Task performance analysis
