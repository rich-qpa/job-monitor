# Guide to Extending New Notification Types

This document provides detailed instructions on how to extend new notification types for the service monitoring system, including development workflow, interface specifications, and integration steps.

## Overview

The system uses factory and strategy patterns for flexible extension of new notification types. By implementing standard interfaces, you can easily add custom notification methods such as SMS, WeChat Work, Feishu, Slack, etc.

## Development Workflow

### 1. Understand System Architecture

Before starting development, understand the notification architecture:

```
Notification sending flow:
Task execution → Alarm rule judgment → Notification handler → Notification sender factory → Specific sender → Send notification
```

Core components:

- **BaseSender** - Base class for all notification senders
- **NotificationSenderFactory** - Sender factory class
- **NotificationHandler** - Notification handler
- **Notification Configuration** - Notification type configuration information

### 2. Create New Sender Class

#### Step 1: Create Sender File

Create new sender file in `src/core/notification_senders/` directory:

```python
# src/core/notification_senders/sms_sender.py
import json
import logging
from typing import Dict, Any, Optional
from .base_sender import BaseSender

logger = logging.getLogger(__name__)

class SMSSender(BaseSender):
    """SMS notification sender"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize SMS sender

        Args:
            config: Sender configuration information
                - api_key: API key
                - api_secret: API secret
                - sign_name: SMS signature
                - template_code: SMS template code
        """
        super().__init__(config)
        self.api_key = config.get('api_key')
        self.api_secret = config.get('api_secret')
        self.sign_name = config.get('sign_name')
        self.template_code = config.get('template_code')

        # Validate required configuration
        self._validate_config()

    def _validate_config(self):
        """Validate configuration completeness"""
        required_fields = ['api_key', 'api_secret', 'sign_name', 'template_code']
        for field in required_fields:
            if not self.config.get(field):
                raise ValueError(f"Missing required configuration field: {field}")

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send SMS notification

        Args:
            context: Notification context information
                - phone_numbers: List of recipient phone numbers
                - message: Message content
                - template_params: Template parameters
            variables: Variable substitution dictionary

        Returns:
            Dict: Sending result
                - success: Whether successful
                - message: Result message
                - message_id: Message ID
                - cost: Sending cost
        """
        try:
            # Variable substitution
            phone_numbers = self._render_template(
                context.get('phone_numbers', []),
                variables
            )
            message = self._render_template(
                context.get('message', ''),
                variables
            )
            template_params = self._render_template(
                context.get('template_params', {}),
                variables
            )

            # Parameter validation
            if not phone_numbers:
                return {
                    'success': False,
                    'message': 'Recipient phone numbers cannot be empty',
                    'message_id': None,
                    'cost': 0
                }

            # Call SMS API to send
            result = self._send_sms(
                phone_numbers=phone_numbers,
                message=message,
                template_params=template_params
            )

            logger.info(f"SMS sent successfully: {result}")
            return result

        except Exception as e:
            error_msg = f"SMS sending failed: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'message': error_msg,
                'message_id': None,
                'cost': 0
            }

    def _send_sms(self, phone_numbers: list, message: str, template_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actual SMS sending interface implementation

        Args:
            phone_numbers: Phone number list
            message: Message content
            template_params: Template parameters

        Returns:
            Dict: Sending result
        """
        # Implement specific SMS sending logic here
        # Below is an example implementation, replace with actual SMS service API when using

        import requests
        import time

        # Build request parameters
        api_url = "https://sms-api.example.com/send"

        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }

        # Send to each phone number
        success_count = 0
        failed_count = 0
        message_ids = []
        total_cost = 0

        for phone_number in phone_numbers:
            payload = {
                'phone': phone_number,
                'sign_name': self.sign_name,
                'template_code': self.template_code,
                'template_params': template_params or {'message': message},
                'timestamp': int(time.time())
            }

            try:
                response = requests.post(api_url, json=payload, headers=headers, timeout=30)
                response_data = response.json()

                if response_data.get('code') == 0:
                    success_count += 1
                    message_ids.append(response_data.get('message_id'))
                    total_cost += response_data.get('cost', 0)
                else:
                    failed_count += 1
                    logger.warning(f"SMS sending failed: {phone_number}, Error: {response_data.get('message')}")

            except Exception as e:
                failed_count += 1
                logger.error(f"SMS sending exception: {phone_number}, Error: {str(e)}")

        # Return overall result
        if success_count > 0:
            return {
                'success': True,
                'message': f'SMS sent successfully: {success_count} sent, {failed_count} failed',
                'message_id': ','.join(message_ids),
                'cost': total_cost
            }
        else:
            return {
                'success': False,
                'message': f'All SMS sending failed: {failed_count} failed',
                'message_id': None,
                'cost': 0
            }

    def test_connection(self) -> Dict[str, Any]:
        """
        Test SMS service connection

        Returns:
            Dict: Test result
                - success: Whether successful
                - message: Result message
        """
        try:
            # Test API connection
            test_url = "https://sms-api.example.com/test"
            headers = {
                'Authorization': f'Bearer {self.api_key}'
            }

            response = requests.get(test_url, headers=headers, timeout=10)

            if response.status_code == 200:
                return {
                    'success': True,
                    'message': 'SMS service connection normal'
                }
            else:
                return {
                    'success': False,
                    'message': f'SMS service connection abnormal: HTTP {response.status_code}'
                }

        except Exception as e:
            return {
                'success': False,
                'message': f'SMS service connection failed: {str(e)}'
            }

    def get_required_fields(self) -> list:
        """
        Get required field list

        Returns:
            list: Required field list
        """
        return [
            {
                'name': 'api_key',
                'label': 'API Key',
                'type': 'text',
                'required': True,
                'description': 'SMS service API key'
            },
            {
                'name': 'api_secret',
                'label': 'API Secret',
                'type': 'password',
                'required': True,
                'description': 'SMS service API secret'
            },
            {
                'name': 'sign_name',
                'label': 'SMS Signature',
                'type': 'text',
                'required': True,
                'description': 'SMS signature name'
            },
            {
                'name': 'template_code',
                'label': 'SMS Template Code',
                'type': 'text',
                'required': True,
                'description': 'SMS template code'
            }
        ]

    def get_context_fields(self) -> list:
        """
        Get context field list

        Returns:
            list: Context field list
        """
        return [
            {
                'name': 'phone_numbers',
                'label': 'Recipient Phone Numbers',
                'type': 'list',
                'required': True,
                'description': 'List of phone numbers to receive SMS'
            },
            {
                'name': 'message',
                'label': 'Message Content',
                'type': 'textarea',
                'required': False,
                'description': 'SMS message content (when not using template)'
            },
            {
                'name': 'template_params',
                'label': 'Template Parameters',
                'type': 'json',
                'required': False,
                'description': 'SMS template parameters (JSON format)'
            }
        ]
```

### 3. Register to Factory Class

#### Step 1: Modify Factory Class

Edit `src/core/notification_sender_factory.py` file:

```python
# src/core/notification_sender_factory.py
from typing import Dict, Any, Optional
from .notification_senders.base_sender import BaseSender
from .notification_senders.email_sender import EmailSender
from .notification_senders.http_sender import HttpSender
from .notification_senders.sms_sender import SMSSender  # Add import

class NotificationSenderFactory:
    """Notification sender factory class"""

    # Sender type mapping
    SENDER_TYPES = {
        'HTTP': HttpSender,
        'Email': EmailSender,
        'SMS': SMSSender,  # Add SMS sender
    }

    @classmethod
    def create_sender(cls, sender_type: str, config: Dict[str, Any]) -> Optional[BaseSender]:
        """
        Create notification sender instance

        Args:
            sender_type: Sender type
            config: Sender configuration

        Returns:
            BaseSender: Sender instance
        """
        sender_class = cls.SENDER_TYPES.get(sender_type)
        if sender_class:
            return sender_class(config)
        return None

    @classmethod
    def get_sender_types(cls) -> list:
        """
        Get supported sender type list

        Returns:
            list: Sender type list
        """
        return list(cls.SENDER_TYPES.keys())

    @classmethod
    def get_sender_class(cls, sender_type: str):
        """
        Get sender class

        Args:
            sender_type: Sender type

        Returns:
            Type[BaseSender]: Sender class
        """
        return cls.SENDER_TYPES.get(sender_type)
```

### 4. Add UI Support

#### Step 1: Modify Notification Edit Dialog

Edit `src/ui/dialogs/notification_edit_dialog.py` file, add SMS type UI support:

```python
# src/ui/dialogs/notification_edit_dialog.py
# Add SMS option in type selector
self.type_combo.addItems(["HTTP", "Email", "SMS"])  # Add SMS option

# Add SMS type field processing logic
def _create_sms_fields(self):
    """Create SMS type fields"""
    # API configuration group
    api_group = self._create_group_box("API Configuration")

    # API key
    self.api_key_input = self._create_line_edit("API Key", True)
    api_group.layout().addWidget(self.api_key_input)

    # API secret
    self.api_secret_input = self._create_line_edit("API Secret", True)
    self.api_secret_input.setEchoMode(QLineEdit.Password)
    api_group.layout().addWidget(self.api_secret_input)

    # SMS signature
    self.sign_name_input = self._create_line_edit("SMS Signature", True)
    api_group.layout().addWidget(self.sign_name_input)

    # SMS template code
    self.template_code_input = self._create_line_edit("SMS Template Code", True)
    api_group.layout().addWidget(self.template_code_input)

    return api_group

def _create_context_sms_fields(self):
    """Create SMS type context fields"""
    context_group = self._create_group_box("Notification Content")

    # Recipient phone numbers
    self.phone_numbers_input = self._create_text_edit("Recipient Phone Numbers", True)
    self.phone_numbers_input.setPlaceholderText("One phone number per line")
    context_group.layout().addWidget(self.phone_numbers_input)

    # Message content
    self.message_input = self._create_text_edit("Message Content", False)
    self.message_input.setPlaceholderText("Fill when not using template")
    context_group.layout().addWidget(self.message_input)

    # Template parameters
    self.template_params_input = self._create_text_edit("Template Parameters", False)
    self.template_params_input.setPlaceholderText("JSON format, e.g.: {\"code\": \"123456\"}")
    context_group.layout().addWidget(self.template_params_input)

    return context_group
```

## Testing and Verification

### 1. Unit Testing

Create test file `tests/test_sms_sender.py`:

```python
# tests/test_sms_sender.py
import unittest
from unittest.mock import Mock, patch
from src.core.notification_senders.sms_sender import SMSSender

class TestSMSSender(unittest.TestCase):

    def setUp(self):
        self.config = {
            'api_key': 'test_api_key',
            'api_secret': 'test_api_secret',
            'sign_name': 'Test Signature',
            'template_code': 'SMS_123456'
        }
        self.sender = SMSSender(self.config)

    def test_init(self):
        """Test initialization"""
        self.assertEqual(self.sender.api_key, 'test_api_key')
        self.assertEqual(self.sender.api_secret, 'test_api_secret')
        self.assertEqual(self.sender.sign_name, 'Test Signature')
        self.assertEqual(self.sender.template_code, 'SMS_123456')

    def test_validate_config_success(self):
        """Test successful configuration validation"""
        # Should not raise exception
        self.sender._validate_config()

    def test_validate_config_missing_field(self):
        """Test failed configuration validation"""
        invalid_config = {
            'api_key': 'test_key',
            # Missing other required fields
        }
        with self.assertRaises(ValueError):
            SMSSender(invalid_config)

    @patch('requests.post')
    def test_send_success(self, mock_post):
        """Test successful sending"""
        # Mock successful API response
        mock_response = Mock()
        mock_response.json.return_value = {
            'code': 0,
            'message': 'success',
            'message_id': 'msg_123',
            'cost': 0.1
        }
        mock_post.return_value = mock_response

        context = {
            'phone_numbers': ['13800138000'],
            'message': 'Test message',
            'template_params': {'code': '123456'}
        }
        variables = {'task_name': 'Test Task'}

        result = self.sender.send(context, variables)

        self.assertTrue(result['success'])
        self.assertIn('Sent successfully', result['message'])
        self.assertEqual(result['message_id'], 'msg_123')

if __name__ == '__main__':
    unittest.main()
```

## Deployment Guide

### 1. Code Deployment

1. Place new sender file in `src/core/notification_senders/` directory
2. Modify factory class `notification_sender_factory.py`, add new sender
3. Update UI components to support new notification type
4. Run tests to verify functionality

### 2. Configuration Instructions

Add new notification type in configuration file:

```json
{
  "notification_types": {
    "sms": {
      "name": "SMS Notification",
      "description": "Send notifications via SMS",
      "required_config": [
        "api_key",
        "api_secret",
        "sign_name",
        "template_code"
      ],
      "optional_config": ["timeout", "retry_count"]
    }
  }
}
```

### 3. Dependency Management

If new sender requires additional dependencies, add to `requirements.txt`:

```
# SMS service related dependencies
requests>=2.28.0
cryptography>=3.4.8
```

## Best Practices

### 1. Error Handling

- **Exception catching**: All external calls must be exception caught
- **Error classification**: Distinguish between recoverable and non-recoverable errors
- **Retry mechanism**: Implement retry mechanism for temporary errors
- **Logging**: Log detailed error information and context

### 2. Performance Optimization

- **Batch processing**: Support batch sending to reduce API calls
- **Connection pool**: Use connection pool to reuse HTTP connections
- **Async processing**: Support async sending to avoid blocking
- **Caching**: Cache configuration information to avoid repeated reads

### 3. Security Considerations

- **Sensitive information encryption**: Encrypt sensitive information like API keys
- **Input validation**: Validate all input parameters
- **Permission control**: Implement appropriate permission control mechanisms
- **Audit logging**: Log critical operations and audit information

### 4. Maintainability

- **Code standards**: Follow PEP 8 coding standards
- **Complete documentation**: Provide complete documentation and comments
- **Unit testing**: Write comprehensive unit tests
- **Configuration management**: Support flexible configuration management

## Summary

Through this guide, you should have learned how to extend new notification types for the service monitoring system. The system provides a complete extension framework; you only need to implement according to standard interfaces to easily add various notification methods.

### Development Key Points:

1. **Inherit BaseSender**: Implement standard sender interface
2. **Implement core methods**: `send()`, `test_connection()`, `get_required_fields()`
3. **Register to factory**: Add new sender type in factory class
4. **Add UI support**: Add corresponding configuration options in interface
5. **Write tests**: Ensure functionality correctness and stability
6. **Complete documentation**: Provide complete usage documentation

### Future Optimization Directions:

- Support more notification channels
- Provide richer message formats
- Implement smarter sending strategies
- Add more test cases
- Optimize performance and stability
