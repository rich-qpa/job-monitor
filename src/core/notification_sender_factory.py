#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通知发送器工厂
负责创建和管理不同类型的通知发送器实例
"""

from src.core.notification_senders.http_sender import HTTPNotificationSender
from src.utils.singleton import Singleton


class NotificationSenderFactory(Singleton):
    """
    通知发送器工厂
    负责创建和管理不同类型的通知发送器实例
    使用单例模式确保全局只有一个工厂实例
    """
    
    def __init__(self):
        """
        初始化通知发送器工厂
        只在第一次创建实例时初始化
        """
        if not hasattr(self, '_senders'):
            self._initialize()
    
    def _initialize(self):
        """
        初始化通知发送器工厂
        加载所有通知发送器
        """
        # 导入通知发送器类
        from src.core.notification_senders.email_sender import EmailNotificationSender
        
        # 通知类型到发送器类的映射
        self._senders = {
            "http": HTTPNotificationSender(),
            "email": EmailNotificationSender()
            # 这里可以添加更多的通知类型
        }
    
    def get_sender(self, notification_type):
        """
        获取指定类型的通知发送器
        
        Args:
            notification_type: 通知类型，如 "http", "email" 等
            
        Returns:
            BaseNotificationSender: 对应的通知发送器实例，如果找不到则返回None
        """
        return self._senders.get(notification_type, self._senders.get("http"))  # 默认使用HTTP发送器
    
    def register_sender(self, notification_type, sender):
        """
        注册新的通知发送器
        
        Args:
            notification_type: 通知类型
            sender: 通知发送器实例，必须继承自BaseNotificationSender
        """
        from src.core.notification_senders.base_sender import BaseNotificationSender
        
        if isinstance(sender, BaseNotificationSender):
            self._senders[notification_type] = sender
        else:
            raise TypeError("sender必须是BaseNotificationSender的实例")
    
    def get_all_sender_types(self):
        """
        获取所有支持的通知类型
        
        Returns:
            list: 支持的通知类型列表
        """
        return list(self._senders.keys())
