# Notification Management Detailed Guide

This document provides detailed instructions on configuring and using notification management in the service monitoring system.

## Overview

Notification management is one of the core features of the system, responsible for sending alarm notifications in a timely manner when services are abnormal. The system supports multiple notification methods, including HTTP requests and email notifications, and provides flexible variable substitution functionality to send personalized notification content for different scenarios.

## Notification Types

### 1. HTTP Notification

HTTP notification supports GET and POST requests, and can send JSON data to specified Webhook addresses.

#### Configuration Parameters

| Parameter     | Description                   | Required | Example                                                      |
| -------------- | ----------------------------- | -------- | ------------------------------------------------------------ |
| Name           | Notification configuration name | Yes      | "DingTalk Alarm"                                             |
| Type           | Select HTTP notification type  | Yes      | "HTTP"                                                       |
| Request Method | GET or POST                   | Yes      | "POST"                                                       |
| URL            | Target address                | Yes      | "https://oapi.dingtalk.com/robot/send"                      |
| Request Headers| Custom HTTP headers           | No       | `{"Content-Type": "application/json"}`                       |
| Request Body   | POST request data             | No       | `{"msgtype": "text", "text": {"content": "{{message}}"}}`  |

#### Variable Substitution

HTTP notification supports automatic substitution of the following variables:

- `{{task_name}}` - Task name
- `{{task_type}}` - Task type
- `{{status}}` - Execution status (success/failure)
- `{{result}}` - Execution result description
- `{{execution_time}}` - Execution time
- `{{error_message}}` - Error message (if any)
- `{{timestamp}}` - Timestamp

#### Usage Examples

**DingTalk Robot Notification:**

```json
{
  "msgtype": "text",
  "text": {
    "content": "Task {{task_name}} executed {{status}}\nTime: {{execution_time}}\nResult: {{result}}"
  }
}
```

**WeChat Work Robot Notification:**

```json
{
  "msgtype": "text",
  "text": {
    "content": "Monitoring Alarm: {{task_name}}\nStatus: {{status}}\nDetails: {{result}}"
  }
}
```

**Custom Webhook:**

```json
{
  "task": "{{task_name}}",
  "status": "{{status}}",
  "message": "{{result}}",
  "timestamp": "{{timestamp}}"
}
```

### 2. Email Notification

Email notification supports sending HTML or plain text emails to specified email addresses.

#### Configuration Parameters

| Parameter       | Description                   | Required | Example                     |
| --------------- | ----------------------------- | -------- | --------------------------- |
| Name            | Notification configuration name | Yes      | "Email Alarm"               |
| Type            | Select email notification type| Yes      | "Email"                     |
| SMTP Server     | Email server address          | Yes      | "smtp.gmail.com"            |
| SMTP Port       | Server port                   | Yes      | "587"                       |
| Username        | Email account                 | Yes      | "your-email@gmail.com"      |
| Password        | Email password or auth code   | Yes      | "your-password"             |
| Sender          | Displayed sender             | No       | "Monitoring System"         |
| Recipient       | Recipient email address       | Yes      | "admin@company.com"         |
| Subject         | Email subject                 | Yes      | "{{task_name}} Monitoring Alarm" |
| Content         | Email body                    | Yes      | Supports HTML and variable substitution |
| SSL/TLS         | Whether to enable encryption  | Yes      | Recommended to enable       |

#### Variable Substitution

Email notification supports the same variable substitution functionality as HTTP notification:

- `{{task_name}}` - Task name
- `{{task_type}}` - Task type
- `{{status}}` - Execution status
- `{{result}}` - Execution result description
- `{{execution_time}}` - Execution time
- `{{error_message}}` - Error message
- `{{timestamp}}` - Timestamp

#### Usage Examples

**HTML Format Email:**

```html
<html>
  <body>
    <h2>Monitoring Alarm Notification</h2>
    <table border="1">
      <tr>
        <td><strong>Task Name</strong></td>
        <td>{{task_name}}</td>
      </tr>
      <tr>
        <td><strong>Task Type</strong></td>
        <td>{{task_type}}</td>
      </tr>
      <tr>
        <td><strong>Execution Status</strong></td>
        <td>{{status}}</td>
      </tr>
      <tr>
        <td><strong>Execution Time</strong></td>
        <td>{{execution_time}}</td>
      </tr>
      <tr>
        <td><strong>Execution Result</strong></td>
        <td>{{result}}</td>
      </tr>
    </table>
    <p>Time: {{timestamp}}</p>
  </body>
</html>
```

**Plain Text Format Email:**

```
Monitoring Alarm Notification

Task Name: {{task_name}}
Task Type: {{task_type}}
Execution Status: {{status}}
Execution Time: {{execution_time}}
Execution Result: {{result}}

Time: {{timestamp}}
```

## Notification Management Interface

### Create Notification

1. Click "Notification Management" in left navigation bar
2. Click "Add Notification" button on toolbar
3. Configure notification parameters in dialog
4. Click "Test" button to verify configuration is correct
5. Click "Save" button to complete creation

### Edit Notification

1. Select notification to edit in notification list
2. Click "Edit" button on toolbar, or double-click the notification
3. Modify parameters in edit dialog
4. Click "Save" button to save changes

### Delete Notification

1. Select notification to delete in notification list
2. Click "Delete" button on toolbar
3. Click "Confirm" in confirmation dialog

### Test Notification

1. Select notification to test in notification list
2. Click "Test" button on toolbar
3. System sends test notification to configured address
4. View test result, confirm configuration is correct

### Search and Filter

- Use search box to search notifications by name
- Use type filter to filter by notification type
- Supports fuzzy search and real-time filtering

## Best Practices

### 1. Notification Configuration Recommendations

- **Naming conventions**: Use clear, descriptive names, such as "DingTalk Alarm-Production Environment", "Email Alarm-Operations Team"
- **Test verification**: Always test after creating notification to ensure notification can be sent normally
- **Variable usage**: Make full use of variable substitution to make notification content more specific and useful
- **Error handling**: Configure appropriate error handling mechanisms to avoid notification failure affecting task execution

### 2. HTTP Notification Optimization

- **Timeout settings**: Set reasonable HTTP request timeout, recommended 10-30 seconds
- **Retry mechanism**: For important notifications, implement retry logic at receiving end
- **Data format**: Use standard JSON format for easy parsing by receiving end
- **Security considerations**: Use HTTPS protocol to avoid sensitive information leakage

### 3. Email Notification Optimization

- **SMTP selection**: Use stable and reliable SMTP services, such as enterprise email, Gmail, etc.
- **Authentication method**: Prioritize OAuth2 or app-specific passwords to improve security
- **Email format**: HTML format provides better visual effects, but ensure compatibility
- **Clear subject**: Email subject should be concise and clear for quick identification

### 4. Notification Strategy

- **Tiered notifications**: Set different notification methods based on task importance
- **Notification frequency**: Avoid too frequent notifications, can set notification intervals
- **Notification time**: Consider setting notification time windows to avoid disturbing non-work hours
- **Backup notifications**: Configure backup notification methods for primary notifications to improve reliability

## Common Questions

### Q: What to do if notification sending fails?

A: Check the following aspects:

1. Whether network connection is normal
2. Whether notification configuration parameters are correct
3. Whether authentication information is valid
4. Whether receiving service is available
5. Check system logs for detailed error information

### Q: Variable substitution not working?

A: Ensure:

1. Variable names are spelled correctly, use double curly braces
2. Variable names match system definitions
3. Check for syntax errors affecting variable parsing

### Q: How to send rich text format emails?

A: Use HTML tags directly in email content, system will automatically recognize and render HTML format.

### Q: Which SMTP servers are supported?

A: System supports any standard SMTP server, including:

- Gmail (smtp.gmail.com)
- Outlook (smtp.office365.com)
- QQ Mail (smtp.qq.com)
- 163 Mail (smtp.163.com)
- Enterprise self-built SMTP servers

## Advanced Configuration

### Custom Request Headers

HTTP notification supports custom request headers, commonly used for:

- Setting authentication information (such as API Key)
- Specifying content type
- Adding custom identifiers

Example:

```json
{
  "Authorization": "Bearer your-api-key",
  "X-Custom-Header": "monitor-system",
  "Content-Type": "application/json;charset=utf-8"
}
```

### Template Engine

System has built-in simple template engine supporting conditional judgment and loops (advanced usage):

```html
{{#if status == "failure"}}
<div style="color: red;">
  <h3>Task Execution Failed</h3>
  <p>Error message: {{error_message}}</p>
</div>
{{/if}} {{#if status == "success"}}
<div style="color: green;">
  <h3>Task Execution Succeeded</h3>
  <p>Execution result: {{result}}</p>
</div>
{{/if}}
```

## Update Log

### v1.0.0

- Support HTTP and email notifications
- Variable substitution functionality
- Notification testing functionality
- Batch management functionality

### Planned Features

- Support more notification types (SMS, WeChat Work, Feishu, etc.)
- Notification template management
- Notification sending statistics
- Notification failure retry mechanism
