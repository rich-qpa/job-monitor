# 扩展新的通知类型开发指南

本文档详细介绍如何为服务监控系统扩展新的通知类型，包括开发流程、接口规范、集成步骤等。

## 概述

系统采用工厂模式和策略模式设计，支持灵活扩展新的通知类型。通过实现标准接口，可以轻松添加自定义的通知发送方式，如短信、企业微信、飞书、Slack 等。

## 开发流程

### 1. 了解系统架构

在开始开发之前，需要了解系统的通知架构：

```
通知发送流程：
任务执行 → 报警规则判断 → 通知处理器 → 通知发送器工厂 → 具体发送器 → 发送通知
```

核心组件：

- **BaseSender** - 所有通知发送器的基类
- **NotificationSenderFactory** - 发送器工厂类
- **NotificationHandler** - 通知处理器
- **通知配置** - 通知类型的配置信息

### 2. 创建新的发送器类

#### 步骤 1：创建发送器文件

在 `src/core/notification_senders/` 目录下创建新的发送器文件：

```python
# src/core/notification_senders/sms_sender.py
import json
import logging
from typing import Dict, Any, Optional
from .base_sender import BaseSender

logger = logging.getLogger(__name__)

class SMSSender(BaseSender):
    """短信通知发送器"""

    def __init__(self, config: Dict[str, Any]):
        """
        初始化短信发送器

        Args:
            config: 发送器配置信息
                - api_key: API 密钥
                - api_secret: API 密钥密文
                - sign_name: 短信签名
                - template_code: 短信模板代码
        """
        super().__init__(config)
        self.api_key = config.get('api_key')
        self.api_secret = config.get('api_secret')
        self.sign_name = config.get('sign_name')
        self.template_code = config.get('template_code')

        # 验证必要配置
        self._validate_config()

    def _validate_config(self):
        """验证配置完整性"""
        required_fields = ['api_key', 'api_secret', 'sign_name', 'template_code']
        for field in required_fields:
            if not self.config.get(field):
                raise ValueError(f"缺少必要的配置字段: {field}")

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """
        发送短信通知

        Args:
            context: 通知上下文信息
                - phone_numbers: 接收手机号列表
                - message: 消息内容
                - template_params: 模板参数
            variables: 变量替换字典

        Returns:
            Dict: 发送结果
                - success: 是否成功
                - message: 结果消息
                - message_id: 消息 ID
                - cost: 发送成本
        """
        try:
            # 变量替换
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

            # 参数验证
            if not phone_numbers:
                return {
                    'success': False,
                    'message': '接收手机号不能为空',
                    'message_id': None,
                    'cost': 0
                }

            # 调用短信 API 发送
            result = self._send_sms(
                phone_numbers=phone_numbers,
                message=message,
                template_params=template_params
            )

            logger.info(f"短信发送成功: {result}")
            return result

        except Exception as e:
            error_msg = f"短信发送失败: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'message': error_msg,
                'message_id': None,
                'cost': 0
            }

    def _send_sms(self, phone_numbers: list, message: str, template_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        实际发送短信的接口实现

        Args:
            phone_numbers: 手机号列表
            message: 消息内容
            template_params: 模板参数

        Returns:
            Dict: 发送结果
        """
        # 这里实现具体的短信发送逻辑
        # 以下是一个示例实现，实际使用时需要替换为真实的短信服务 API

        import requests
        import time

        # 构建请求参数
        api_url = "https://sms-api.example.com/send"

        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }

        # 发送给每个手机号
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
                    logger.warning(f"短信发送失败: {phone_number}, 错误: {response_data.get('message')}")

            except Exception as e:
                failed_count += 1
                logger.error(f"发送短信异常: {phone_number}, 错误: {str(e)}")

        # 返回总体结果
        if success_count > 0:
            return {
                'success': True,
                'message': f'短信发送成功: {success_count} 条, 失败: {failed_count} 条',
                'message_id': ','.join(message_ids),
                'cost': total_cost
            }
        else:
            return {
                'success': False,
                'message': f'短信发送全部失败: {failed_count} 条',
                'message_id': None,
                'cost': 0
            }

    def test_connection(self) -> Dict[str, Any]:
        """
        测试短信服务连接

        Returns:
            Dict: 测试结果
                - success: 是否成功
                - message: 结果消息
        """
        try:
            # 测试 API 连接
            test_url = "https://sms-api.example.com/test"
            headers = {
                'Authorization': f'Bearer {self.api_key}'
            }

            response = requests.get(test_url, headers=headers, timeout=10)

            if response.status_code == 200:
                return {
                    'success': True,
                    'message': '短信服务连接正常'
                }
            else:
                return {
                    'success': False,
                    'message': f'短信服务连接异常: HTTP {response.status_code}'
                }

        except Exception as e:
            return {
                'success': False,
                'message': f'短信服务连接失败: {str(e)}'
            }

    def get_required_fields(self) -> list:
        """
        获取必填字段列表

        Returns:
            list: 必填字段列表
        """
        return [
            {
                'name': 'api_key',
                'label': 'API 密钥',
                'type': 'text',
                'required': True,
                'description': '短信服务 API 密钥'
            },
            {
                'name': 'api_secret',
                'label': 'API 密钥密文',
                'type': 'password',
                'required': True,
                'description': '短信服务 API 密钥密文'
            },
            {
                'name': 'sign_name',
                'label': '短信签名',
                'type': 'text',
                'required': True,
                'description': '短信签名名称'
            },
            {
                'name': 'template_code',
                'label': '短信模板代码',
                'type': 'text',
                'required': True,
                'description': '短信模板代码'
            }
        ]

    def get_context_fields(self) -> list:
        """
        获取上下文字段列表

        Returns:
            list: 上下文字段列表
        """
        return [
            {
                'name': 'phone_numbers',
                'label': '接收手机号',
                'type': 'list',
                'required': True,
                'description': '接收短信的手机号列表'
            },
            {
                'name': 'message',
                'label': '消息内容',
                'type': 'textarea',
                'required': False,
                'description': '短信消息内容（不使用模板时）'
            },
            {
                'name': 'template_params',
                'label': '模板参数',
                'type': 'json',
                'required': False,
                'description': '短信模板参数（JSON 格式）'
            }
        ]
```

### 3. 注册到工厂类

#### 步骤 1：修改工厂类

编辑 `src/core/notification_sender_factory.py` 文件：

```python
# src/core/notification_sender_factory.py
from typing import Dict, Any, Optional
from .notification_senders.base_sender import BaseSender
from .notification_senders.email_sender import EmailSender
from .notification_senders.http_sender import HttpSender
from .notification_senders.sms_sender import SMSSender  # 添加导入

class NotificationSenderFactory:
    """通知发送器工厂类"""

    # 发送器类型映射
    SENDER_TYPES = {
        'HTTP': HttpSender,
        '邮件': EmailSender,
        '短信': SMSSender,  # 添加短信发送器
    }

    @classmethod
    def create_sender(cls, sender_type: str, config: Dict[str, Any]) -> Optional[BaseSender]:
        """
        创建通知发送器实例

        Args:
            sender_type: 发送器类型
            config: 发送器配置

        Returns:
            BaseSender: 发送器实例
        """
        sender_class = cls.SENDER_TYPES.get(sender_type)
        if sender_class:
            return sender_class(config)
        return None

    @classmethod
    def get_sender_types(cls) -> list:
        """
        获取支持的发送器类型列表

        Returns:
            list: 发送器类型列表
        """
        return list(cls.SENDER_TYPES.keys())

    @classmethod
    def get_sender_class(cls, sender_type: str):
        """
        获取发送器类

        Args:
            sender_type: 发送器类型

        Returns:
            Type[BaseSender]: 发送器类
        """
        return cls.SENDER_TYPES.get(sender_type)
```

### 4. 添加 UI 支持

#### 步骤 1：修改通知编辑对话框

编辑 `src/ui/dialogs/notification_edit_dialog.py` 文件，添加短信类型的 UI 支持：

```python
# src/ui/dialogs/notification_edit_dialog.py
# 在类型选择器中添加短信选项
self.type_combo.addItems(["HTTP", "邮件", "短信"])  # 添加短信选项

# 添加短信类型的字段处理逻辑
def _create_sms_fields(self):
    """创建短信类型字段"""
    # API 配置组
    api_group = self._create_group_box("API 配置")

    # API 密钥
    self.api_key_input = self._create_line_edit("API 密钥", True)
    api_group.layout().addWidget(self.api_key_input)

    # API 密钥密文
    self.api_secret_input = self._create_line_edit("API 密钥密文", True)
    self.api_secret_input.setEchoMode(QLineEdit.Password)
    api_group.layout().addWidget(self.api_secret_input)

    # 短信签名
    self.sign_name_input = self._create_line_edit("短信签名", True)
    api_group.layout().addWidget(self.sign_name_input)

    # 短信模板代码
    self.template_code_input = self._create_line_edit("短信模板代码", True)
    api_group.layout().addWidget(self.template_code_input)

    return api_group

def _create_context_sms_fields(self):
    """创建短信类型的上下文字段"""
    context_group = self._create_group_box("通知内容")

    # 接收手机号
    self.phone_numbers_input = self._create_text_edit("接收手机号", True)
    self.phone_numbers_input.setPlaceholderText("每行一个手机号")
    context_group.layout().addWidget(self.phone_numbers_input)

    # 消息内容
    self.message_input = self._create_text_edit("消息内容", False)
    self.message_input.setPlaceholderText("不使用模板时填写")
    context_group.layout().addWidget(self.message_input)

    # 模板参数
    self.template_params_input = self._create_text_edit("模板参数", False)
    self.template_params_input.setPlaceholderText("JSON 格式，如：{\"code\": \"123456\"}")
    context_group.layout().addWidget(self.template_params_input)

    return context_group
```

### 5. 实现高级功能

#### 批量发送优化

```python
def _send_batch_sms(self, phone_numbers: list, message: str, template_params: Dict[str, Any]) -> Dict[str, Any]:
    """
    批量发送短信优化

    Args:
        phone_numbers: 手机号列表
        message: 消息内容
        template_params: 模板参数

    Returns:
        Dict: 发送结果
    """
    # 批量发送优化
    batch_size = 100  # 每批发送数量
    results = []

    for i in range(0, len(phone_numbers), batch_size):
        batch_numbers = phone_numbers[i:i + batch_size]
        batch_result = self._send_batch(batch_numbers, message, template_params)
        results.append(batch_result)

        # 添加延迟，避免 API 限制
        if i + batch_size < len(phone_numbers):
            time.sleep(0.1)

    # 汇总结果
    total_success = sum(r.get('success_count', 0) for r in results)
    total_failed = sum(r.get('failed_count', 0) for r in results)
    total_cost = sum(r.get('cost', 0) for r in results)

    return {
        'success': total_success > 0,
        'message': f'批量发送完成: 成功 {total_success} 条, 失败 {total_failed} 条',
        'success_count': total_success,
        'failed_count': total_failed,
        'cost': total_cost
    }
```

#### 发送状态追踪

```python
def _track_delivery_status(self, message_id: str) -> Dict[str, Any]:
    """
    追踪短信发送状态

    Args:
        message_id: 消息 ID

    Returns:
        Dict: 发送状态
    """
    try:
        # 调用状态查询 API
        status_url = f"https://sms-api.example.com/status/{message_id}"
        headers = {
            'Authorization': f'Bearer {self.api_key}'
        }

        response = requests.get(status_url, headers=headers, timeout=10)
        status_data = response.json()

        return {
            'delivered': status_data.get('status') == 'delivered',
            'delivery_time': status_data.get('delivery_time'),
            'status': status_data.get('status'),
            'error_code': status_data.get('error_code'),
            'error_message': status_data.get('error_message')
        }

    except Exception as e:
        logger.error(f"查询短信状态失败: {str(e)}")
        return {
            'delivered': False,
            'status': 'unknown',
            'error_message': str(e)
        }
```

## 测试验证

### 1. 单元测试

创建测试文件 `tests/test_sms_sender.py`：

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
            'sign_name': '测试签名',
            'template_code': 'SMS_123456'
        }
        self.sender = SMSSender(self.config)

    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.sender.api_key, 'test_api_key')
        self.assertEqual(self.sender.api_secret, 'test_api_secret')
        self.assertEqual(self.sender.sign_name, '测试签名')
        self.assertEqual(self.sender.template_code, 'SMS_123456')

    def test_validate_config_success(self):
        """测试配置验证成功"""
        # 应该不抛出异常
        self.sender._validate_config()

    def test_validate_config_missing_field(self):
        """测试配置验证失败"""
        invalid_config = {
            'api_key': 'test_key',
            # 缺少其他必填字段
        }
        with self.assertRaises(ValueError):
            SMSSender(invalid_config)

    @patch('requests.post')
    def test_send_success(self, mock_post):
        """测试发送成功"""
        # 模拟成功的 API 响应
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
            'message': '测试消息',
            'template_params': {'code': '123456'}
        }
        variables = {'task_name': '测试任务'}

        result = self.sender.send(context, variables)

        self.assertTrue(result['success'])
        self.assertIn('发送成功', result['message'])
        self.assertEqual(result['message_id'], 'msg_123')

    @patch('requests.post')
    def test_send_failure(self, mock_post):
        """测试发送失败"""
        # 模拟失败的 API 响应
        mock_response = Mock()
        mock_response.json.return_value = {
            'code': 1001,
            'message': '余额不足'
        }
        mock_post.return_value = mock_response

        context = {
            'phone_numbers': ['13800138000'],
            'message': '测试消息'
        }
        variables = {}

        result = self.sender.send(context, variables)

        self.assertFalse(result['success'])
        self.assertIn('余额不足', result['message'])

    def test_send_empty_phone_numbers(self):
        """测试空手机号列表"""
        context = {
            'phone_numbers': [],
            'message': '测试消息'
        }
        variables = {}

        result = self.sender.send(context, variables)

        self.assertFalse(result['success'])
        self.assertIn('手机号不能为空', result['message'])

    @patch('requests.get')
    def test_test_connection_success(self, mock_get):
        """测试连接成功"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        result = self.sender.test_connection()

        self.assertTrue(result['success'])
        self.assertIn('连接正常', result['message'])

    def test_get_required_fields(self):
        """测试获取必填字段"""
        fields = self.sender.get_required_fields()

        self.assertIsInstance(fields, list)
        self.assertGreater(len(fields), 0)

        # 验证字段格式
        for field in fields:
            self.assertIn('name', field)
            self.assertIn('label', field)
            self.assertIn('type', field)
            self.assertIn('required', field)

    def test_get_context_fields(self):
        """测试获取上下文字段"""
        fields = self.sender.get_context_fields()

        self.assertIsInstance(fields, list)
        self.assertGreater(len(fields), 0)

        # 验证字段格式
        for field in fields:
            self.assertIn('name', field)
            self.assertIn('label', field)
            self.assertIn('type', field)
            self.assertIn('required', field)

if __name__ == '__main__':
    unittest.main()
```

### 2. 集成测试

```python
# tests/integration/test_notification_integration.py
import unittest
from src.core.notification_sender_factory import NotificationSenderFactory

class TestNotificationIntegration(unittest.TestCase):

    def test_sms_sender_factory(self):
        """测试短信发送器工厂创建"""
        config = {
            'api_key': 'test_key',
            'api_secret': 'test_secret',
            'sign_name': '测试',
            'template_code': 'TEST_123'
        }

        sender = NotificationSenderFactory.create_sender('短信', config)

        self.assertIsNotNone(sender)
        self.assertEqual(sender.__class__.__name__, 'SMSSender')

    def test_sender_types(self):
        """测试发送器类型列表"""
        sender_types = NotificationSenderFactory.get_sender_types()

        self.assertIn('短信', sender_types)
        self.assertIn('HTTP', sender_types)
        self.assertIn('邮件', sender_types)

if __name__ == '__main__':
    unittest.main()
```

## 部署指南

### 1. 代码部署

1. 将新的发送器文件放入 `src/core/notification_senders/` 目录
2. 修改工厂类 `notification_sender_factory.py`，添加新的发送器
3. 更新 UI 组件，支持新的通知类型
4. 运行测试验证功能

### 2. 配置说明

在配置文件中添加新的通知类型：

```json
{
  "notification_types": {
    "sms": {
      "name": "短信通知",
      "description": "通过短信发送通知",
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

### 3. 依赖管理

如果新的发送器需要额外的依赖，在 `requirements.txt` 中添加：

```
# 短信服务相关依赖
requests>=2.28.0
cryptography>=3.4.8
```

## 最佳实践

### 1. 错误处理

- **异常捕获**：所有外部调用都要进行异常捕获
- **错误分类**：区分可恢复错误和不可恢复错误
- **重试机制**：对临时性错误实现重试机制
- **日志记录**：详细记录错误信息和上下文

### 2. 性能优化

- **批量处理**：支持批量发送，减少 API 调用次数
- **连接池**：使用连接池复用 HTTP 连接
- **异步处理**：支持异步发送，避免阻塞
- **缓存机制**：缓存配置信息，避免重复读取

### 3. 安全考虑

- **敏感信息加密**：API 密钥等敏感信息要加密存储
- **输入验证**：对所有输入参数进行验证
- **权限控制**：实现适当的权限控制机制
- **审计日志**：记录关键操作审计日志

### 4. 可维护性

- **代码规范**：遵循 PEP 8 代码规范
- **文档完整**：提供完整的文档和注释
- **单元测试**：编写充分的单元测试
- **配置管理**：支持灵活的配置管理

## 常见通知类型实现示例

### 企业微信通知发送器

```python
# src/core/notification_senders/wechat_sender.py
import json
import requests
from typing import Dict, Any
from .base_sender import BaseSender

class WeChatSender(BaseSender):
    """企业微信通知发送器"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.corp_id = config.get('corp_id')
        self.corp_secret = config.get('corp_secret')
        self.agent_id = config.get('agent_id')
        self.access_token = None

    def get_access_token(self) -> str:
        """获取访问令牌"""
        url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken"
        params = {
            'corpid': self.corp_id,
            'corpsecret': self.corp_secret
        }

        response = requests.get(url, params=params)
        data = response.json()

        if data.get('errcode') == 0:
            self.access_token = data.get('access_token')
            return self.access_token
        else:
            raise Exception(f"获取访问令牌失败: {data.get('errmsg')}")

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """发送企业微信消息"""
        try:
            # 获取访问令牌
            access_token = self.get_access_token()

            # 构建消息内容
            message_content = self._build_message(context, variables)

            # 发送消息
            url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send"
            params = {'access_token': access_token}

            payload = {
                'touser': context.get('to_user', '@all'),
                'msgtype': 'text',
                'agentid': self.agent_id,
                'text': {
                    'content': message_content
                }
            }

            response = requests.post(url, json=payload, params=params)
            result = response.json()

            if result.get('errcode') == 0:
                return {
                    'success': True,
                    'message': '企业微信消息发送成功',
                    'message_id': result.get('msgid'),
                    'cost': 0
                }
            else:
                return {
                    'success': False,
                    'message': f"发送失败: {result.get('errmsg')}",
                    'message_id': None,
                    'cost': 0
                }

        except Exception as e:
            return {
                'success': False,
                'message': f"发送异常: {str(e)}",
                'message_id': None,
                'cost': 0
            }

    def _build_message(self, context: Dict[str, Any], variables: Dict[str, Any]) -> str:
        """构建消息内容"""
        template = context.get('message', '')
        return self._render_template(template, variables)
```

### Slack 通知发送器

```python
# src/core/notification_senders/slack_sender.py
import json
import requests
from typing import Dict, Any
from .base_sender import BaseSender

class SlackSender(BaseSender):
    """Slack 通知发送器"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.webhook_url = config.get('webhook_url')
        self.bot_token = config.get('bot_token')
        self.default_channel = config.get('default_channel', '#general')

    def send(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """发送 Slack 消息"""
        try:
            # 构建消息内容
            message_content = self._build_slack_message(context, variables)

            # 发送消息
            if self.webhook_url:
                result = self._send_webhook_message(message_content)
            else:
                result = self._send_api_message(message_content, context)

            return result

        except Exception as e:
            return {
                'success': False,
                'message': f"Slack 消息发送失败: {str(e)}",
                'message_id': None,
                'cost': 0
            }

    def _build_slack_message(self, context: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """构建 Slack 消息格式"""
        template = context.get('message', '')
        content = self._render_template(template, variables)

        # 支持丰富的消息格式
        if context.get('use_rich_format', True):
            return {
                'text': '监控告警通知',
                'blocks': [
                    {
                        'type': 'header',
                        'text': {
                            'type': 'plain_text',
                            'text': '🚨 监控告警'
                        }
                    },
                    {
                        'type': 'section',
                        'text': {
                            'type': 'mrkdwn',
                            'text': content
                        }
                    },
                    {
                        'type': 'context',
                        'elements': [
                            {
                                'type': 'mrkdwn',
                                'text': f'时间: {variables.get("timestamp", "")}'
                            }
                        ]
                    }
                ]
            }
        else:
            return {
                'text': content
            }
```

## 总结

通过本指南，您应该已经了解了如何为服务监控系统扩展新的通知类型。系统提供了完整的扩展框架，只需要按照标准接口实现，就可以轻松添加各种通知方式。

### 开发要点回顾：

1. **继承 BaseSender**：实现标准的发送器接口
2. **实现核心方法**：`send()`、`test_connection()`、`get_required_fields()`
3. **注册到工厂**：在工厂类中添加新的发送器类型
4. **添加 UI 支持**：在界面中添加对应的配置选项
5. **编写测试**：确保功能的正确性和稳定性
6. **文档完善**：提供完整的使用文档

### 后续优化方向：

- 支持更多的通知渠道
- 提供更丰富的消息格式
- 实现更智能的发送策略
- 添加更多的测试用例
- 优化性能和稳定性
