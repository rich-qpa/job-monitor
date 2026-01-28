# Alarm Rules Detailed Guide

This document provides detailed instructions on configuring and using alarm rules in the service monitoring system, including rule definition, condition settings, notification mechanisms, and other core features.

## Overview

Alarm rules serve as the bridge between task execution and notification sending, responsible for determining whether to trigger alarm notifications based on task execution results. The system provides flexible rule configuration, supporting multiple condition judgments, variable usage, and status management features.

## Alarm Rule Core Concepts

### 1. Rule Composition

Alarm rules consist of the following core components:

- **Associated Task**: Target task monitored by the rule
- **Trigger Conditions**: Condition expressions to determine if alarm is triggered
- **Notification Configuration**: Notification configuration when alarm is triggered
- **Status Management**: Rule enable/disable status and alarm status
- **Suppression Mechanism**: Mechanism to prevent frequent alarms

### 2. Rule Status

| Status  | Description                           | Icon |
| ------- | ------------------------------------- | ---- |
| Enabled | Rule is active and monitors task      | 🟢   |
| Disabled| Rule is inactive and won't trigger    | 🔴   |
| Alarming| Currently in alarm state             | 🚨   |
| Recovered| Alarm has recovered, waiting for next trigger | ✅   |

### 3. Alarm Lifecycle

```
Task execution → Condition judgment → Trigger alarm → Send notification → Alarm status → Task recovery → Recovery notification → Normal status
```

## Trigger Condition Configuration

### 1. Basic Condition Types

The system supports the following basic condition types:

#### Execution Status Conditions

| Condition    | Description                      | Example                 |
| ------------ | -------------------------------- | ----------------------- |
| Execution Failed | Trigger when task fails       | `status == "failure"`   |
| Execution Success | Trigger when task succeeds   | `status == "success"`   |
| Execution Timeout | Trigger when task times out | `timeout == true`        |

#### Performance Conditions

| Condition    | Description                      | Example                   |
| ------------ | -------------------------------- | ------------------------- |
| Response Time | Response time exceeds threshold | `response_time > 5000`  |
| Delay Time   | Network delay exceeds threshold  | `delay > 100`            |
| Packet Loss  | Packet loss exceeds threshold    | `packet_loss > 10`       |

#### Custom Conditions

| Condition    | Description                      | Example                     |
| ------------ | -------------------------------- | --------------------------- |
| Return Value Check | Judge based on task return value | `result.code != 200`      |
| Data Validation | Validate returned data           | `result.data == null`      |
| Threshold Comparison | Compare numerical results     | `result.cpu_usage > 80`    |

### 2. Condition Expression Syntax

The system uses Python-like expression syntax:

#### Comparison Operators

```python
# Equal
status == "failure"
result.code == 500

# Not equal
status != "success"
result.status != "healthy"

# Greater than
delay > 100
response_time > 5000

# Less than
packet_loss < 5
cpu_usage < 90

# Greater than or equal
memory_usage >= 80

# Less than or equal
free_space <= 1024
```

#### Logical Operators

```python
# AND operation
status == "failure" and delay > 100

# OR operation
status == "failure" or timeout == true

# NOT operation
not (status == "success")

# Complex logic
(status == "failure" and retry_count > 3) or (response_time > 10000)
```

#### Membership Operators

```python
# Contains
"error" in result.message
500 in result.error_codes

# Does not contain
"success" not in result.message
```

### 3. Common Condition Examples

#### IP Check Task Conditions

```python
# Check failed
status == "failure"

# High delay
delay > 100

# Severe packet loss
packet_loss > 10

# Comprehensive condition
status == "failure" or (status == "success" and delay > 200)
```

#### Port Check Task Conditions

```python
# Port unreachable
reachable == false

# Response time too long
response_time > 5000

# Service unavailable
service_available == false

# Composite condition
reachable == false or response_time > 10000
```

#### Script Task Conditions

```python
# Execution failed
status == "failure"

# Returned specific error code
result.code == 500

# Data anomaly
result.data == null or len(result.data) == 0

# Performance threshold
result.cpu_usage > 80 or result.memory_usage > 90

# Business status
result.business_status != "normal"

# Complex business logic
result.status == "error" and result.error_type == "critical"
```

## Variable Usage Details

### 1. System Variables

Predefined variables provided by the system:

| Variable Name      | Description   | Example Value               |
| ------------------ | ------------- | --------------------------- |
| `{{task_name}}`   | Task name    | "Server Check"             |
| `{{task_type}}`   | Task type    | "IP Check"                 |
| `{{task_id}}`     | Task ID      | 123                         |
| `{{execution_time}}` | Execution time | "2024-01-25 14:30:00"    |
| `{{status}}`      | Execution status | "success"/"failure"     |
| `{{duration}}`    | Execution duration | 1250                   |
| `{{retry_count}}` | Retry count  | 0                           |

### 2. Task Result Variables

Specific variables provided based on task type:

#### IP Check Task

```python
# Network related
delay              # Network delay
packet_loss        # Packet loss rate
reachable          # Whether reachable

# Condition examples
delay > 100 or packet_loss > 5
reachable == false
```

#### Port Check Task

```python
# Port related
reachable          # Whether port is reachable
response_time      # Response time
service_available  # Whether service is available

# Condition examples
reachable == false or response_time > 5000
service_available == false
```

#### Script Task

```python
# Script return value
result             # Script return result object
result.status      # Return status
result.message     # Return message
result.code        # Return code
result.data        # Return data

# Condition examples
result.status == "error"
result.code >= 400
"timeout" in result.message
```

## Notification Configuration

### 1. Notification Templates

Alarm notifications use template system supporting variable substitution:

#### Email Template Example

```html
<html>
  <body>
    <h2 style="color: red;">🚨 Monitoring Alarm Notification</h2>
    <table border="1" style="border-collapse: collapse;">
      <tr>
        <td><strong>Task Name</strong></td>
        <td>{{task_name}}</td>
      </tr>
      <tr>
        <td><strong>Execution Time</strong></td>
        <td>{{execution_time}}</td>
      </tr>
      <tr>
        <td><strong>Alarm Reason</strong></td>
        <td>{{alert_reason}}</td>
      </tr>
      <tr>
        <td><strong>Detailed Information</strong></td>
        <td>{{detail_info}}</td>
      </tr>
    </table>
    <p>Please handle immediately!</p>
  </body>
</html>
```

#### HTTP Template Example

```json
{
  "msgtype": "text",
  "text": {
    "content": "🚨 Monitoring Alarm\nTask: {{task_name}}\nTime: {{execution_time}}\nStatus: {{status}}\nDetails: {{result}}"
  },
  "at": {
    "isAtAll": true
  }
}
```

### 2. Notification Levels

Support setting different notification levels:

| Level   | Description                              | Response Time  |
| ------- | ---------------------------------------- | ------------- |
| Urgent  | System unavailable, need immediate action | Immediate     |
| Important | Functionality affected, handle ASAP   | Within 5 min |
| General | Minor issue, can be delayed             | Within 30 min|
| Info    | Informational, no action needed         | Summary       |

### 3. Notification Frequency Control

#### Suppression Mechanism

Mechanism to prevent frequent alarms:

```python
# Suppression time setting
"suppression": {
    "enabled": true,
    "duration": 300,  # No repeat alarm within 5 minutes
    "escalation": true  # Support escalation mechanism
}
```

#### Escalation Mechanism

Alarm escalation strategy:

```python
# Escalation rules
"escalation": {
    "enabled": true,
    "levels": [
        {"delay": 0, "notify": "level1"},      # Immediate notification
        {"delay": 300, "notify": "level2"},    # Escalate after 5 minutes
        {"delay": 900, "notify": "level3"}     # Escalate after 15 minutes
    ]
}
```

## Status Management

### 1. Alarm Status Flow

```
Normal status → Alarm triggered → Alarming → Alarm recovered → Normal status
     ↑           ↓
     └───────────┘
```

### 2. Status Persistence

Alarm status is persisted to database to ensure state is not lost after system restart:

```json
{
  "rule_id": 123,
  "task_id": 456,
  "current_state": "alerting",
  "last_alert_time": "2024-01-25 14:30:00",
  "alert_count": 3,
  "recovery_time": null,
  "next_check_time": "2024-01-25 14:35:00"
}
```

## Alarm Rule Management Interface

### Create Alarm Rule

1. Click "Alarm Rules" in left navigation bar
2. Click "Add Rule" button on toolbar
3. Configure rule parameters in dialog:
   - Select associated task
   - Set rule name
   - Configure trigger conditions
   - Select notification configuration
   - Set suppression parameters
4. Click "Test" button to verify rule logic
5. Click "Save" button to complete creation

### Edit Alarm Rule

1. Select rule to edit in rule list
2. Click "Edit" button on toolbar, or double-click the rule
3. Modify parameters in edit dialog
4. Click "Save" button to save changes

### Delete Alarm Rule

1. Select rule to delete in rule list
2. Click "Delete" button on toolbar
3. Click "Confirm" in confirmation dialog

### Enable/Disable Rule

1. Select rule in rule list
2. Click "Enable" or "Disable" button on toolbar
3. Rule status updates immediately

### Test Alarm Rule

1. Select rule to test in rule list
2. Click "Test" button on toolbar
3. System simulates task execution result, verifies rule logic
4. View test result, confirm rule configuration is correct

## Best Practices

### 1. Rule Naming Conventions

- **Clear description**: Use names that clearly describe alarm reason
- **Include task**: Include associated task information in name
- **Reflect level**: Reflect alarm severity
- **Unified format**: Maintain consistent naming format

Examples:

- "Production Environment-API Service-Response Timeout Alarm"
- "Database Connection-Failure Retry-Exceeds Threshold Alarm"
- "Disk Space-Usage Rate-Exceeds 90% Alarm"

### 2. Condition Setting Principles

- **Avoid too sensitive**: Set reasonable thresholds to avoid false alarms
- **Consider business time**: Distinguish between work hours and non-work hours
- **Set buffer period**: Allow short-term anomalies to avoid instantaneous fluctuations
- **Multi-condition combination**: Use multiple conditions to improve accuracy

### 3. Notification Strategy Optimization

- **Tiered notifications**: Choose different notification methods based on severity
- **Notification frequency**: Set reasonable suppression time to avoid frequent disturbance
- **Escalation mechanism**: Escalate notification when important issues are not handled timely
- **Notification time**: Consider recipient's work hours and time zone

## Common Questions

### Q: What to do if rule doesn't trigger?

A: Check the following aspects:

1. Whether rule is enabled
2. Whether associated task is executing
3. Whether condition expression syntax is correct
4. Whether variable names are spelled correctly
5. Whether threshold settings are reasonable
6. Check rule execution logs

### Q: What to do if rule triggers false alarms frequently?

A: Consider the following optimization solutions:

1. Adjust threshold settings, increase trigger threshold
2. Increase suppression time to avoid frequent triggers
3. Use multi-condition combination to improve judgment accuracy
4. Consider business time factors
5. Add buffer period judgment

## Advanced Configuration

### 1. Condition Template Library

The system provides common condition templates:

```python
# Network check template
"network_template": {
    "name": "Network Anomaly Detection",
    "condition": "reachable == false or (delay > 100 and packet_loss > 5)",
    "description": "Detect network connection anomalies"
}

# Performance check template
"performance_template": {
    "name": "Performance Degradation Detection",
    "condition": "response_time > baseline * 2 or cpu_usage > 80",
    "description": "Detect system performance degradation"
}

# Availability check template
"availability_template": {
    "name": "Service Unavailability Detection",
    "condition": "status == 'failure' or service_available == false",
    "description": "Detect service unavailability"
}
```

## Update Log

### v1.0.0

- Support multiple condition types and expressions
- Variable substitution functionality
- Notification template system
- Status management and persistence
- Suppression and escalation mechanisms

### Planned Features

- Condition template library
- Machine learning integration
- Business rule engine
- Multi-dimensional alarm
- Predictive alarm
- Smart threshold adjustment
