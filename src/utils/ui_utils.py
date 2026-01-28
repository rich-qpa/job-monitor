#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI工具函数
"""

from qfluentwidgets import MessageBox
from src.utils.i18n import tr


def create_message_box(title, content, parent=None, message_type="info"):
    """
    创建标准化的消息框，按钮文本自动设置为中文
    
    Args:
        title: 消息框标题
        content: 消息框内容
        parent: 父窗口
        message_type: 消息类型 ("info", "warning", "error")
        
    Returns:
        MessageBox: 消息框实例
    """
    msg_box = MessageBox(title, content, parent)
    
    # 设置按钮文本为中文
    msg_box.yesButton.setText(tr("确认"))
    if message_type in ["info", "warning"]:
        msg_box.cancelButton.setText(tr("取消"))
    
    return msg_box