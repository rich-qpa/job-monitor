#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础编辑对话框
提供统一的对话框结构和通用功能
"""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QScrollArea, QWidget,
    QPushButton, QFrame
)
from qfluentwidgets import PrimaryPushButton, PushButton, setFont
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box


class BaseEditDialog(QDialog):
    """
    基础编辑对话框
    提供统一的对话框结构和通用功能
    """
    
    def __init__(self, parent=None, title_prefix="", item=None, category_name=None):
        """
        初始化基础编辑对话框
        
        Args:
            parent: 父窗口
            title_prefix: 标题前缀（如"任务"、"报警规则"等）
            item: 要编辑的对象，None表示添加新对象
            category_name: 分类名称，添加新对象时使用
        """
        super().__init__(parent)
        
        self.item = item
        self.category_name = category_name
        self.title_prefix = title_prefix
        
        # 设置窗口标题
        self._setup_window_title()
        
        # 设置对话框属性
        self._setup_dialog_properties()
        
        # 初始化UI
        self._init_base_ui()
        
        # 初始化具体UI（子类实现）
        self._init_specific_ui()
        
        # 连接信号
        self._connect_signals()
        
        # 加载数据（如果是编辑模式）
        if self.item:
            self._load_item_data()
    
    def _setup_window_title(self):
        """设置窗口标题"""
        if self.item:
            self.setWindowTitle(tr(f"编辑{self.title_prefix}"))
        else:
            self.setWindowTitle(tr(f"添加{self.title_prefix}"))
    
    def _setup_dialog_properties(self):
        """设置对话框属性"""
        # 设置对话框样式
        self.setStyleSheet("""QDialog {
            background-color: #f3f3f3;
        }
        """)
        
        # 设置布局
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        self.main_layout.setSpacing(25)
    
    def _init_base_ui(self):
        """初始化基础UI结构"""
        # 创建滚动区域
        self.scroll_area = self._create_scroll_area()
        self.main_layout.addWidget(self.scroll_area)
        
        # 创建按钮区域
        self.button_layout = self._create_button_layout()
        self.main_layout.addLayout(self.button_layout)
    
    def _create_scroll_area(self):
        """创建滚动区域"""
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""QScrollArea {
            border: none;
        }
        QScrollBar:vertical {
            width: 10px;
            background: #f0f0f0;
            border-radius: 5px;
        }
        QScrollBar::handle:vertical {
            background: #c0c0c0;
            border-radius: 5px;
        }
        QScrollBar::handle:vertical:hover {
            background: #a0a0a0;
        }
        """)
        
        # 创建滚动区域的内容部件
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(20)
        
        scroll_area.setWidget(self.scroll_content)
        return scroll_area
    
    def _create_button_layout(self):
        """创建按钮布局"""
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        # 取消按钮
        self.cancel_button = PushButton(tr("取消"))
        self.cancel_button.setFixedWidth(100)
        button_layout.addWidget(self.cancel_button)
        
        # 确认按钮
        self.confirm_button = PrimaryPushButton(tr("确认"))
        self.confirm_button.setFixedWidth(100)
        button_layout.addWidget(self.confirm_button)
        
        return button_layout
    
    def _init_specific_ui(self):
        """初始化具体UI（子类实现）"""
        raise NotImplementedError("子类必须实现此方法")
    
    def _connect_signals(self):
        """连接信号"""
        self.cancel_button.clicked.connect(self.reject)
        self.confirm_button.clicked.connect(self._on_confirm_clicked)
    
    def _on_confirm_clicked(self):
        """确认按钮点击事件"""
        try:
            # 验证输入
            if not self._validate_input():
                return
            
            # 收集数据
            data = self._collect_data()
            
            # 保存数据
            self._save_data(data)
            
            # 关闭对话框
            self.accept()
            
        except Exception as e:
            create_message_box(tr("错误"), str(e), self, "error")
    
    def _validate_input(self):
        """
        验证输入数据
        
        Returns:
            bool: 验证是否通过
        """
        # 基础验证：检查必填字段
        return True
    
    def _collect_data(self):
        """
        收集表单数据
        
        Returns:
            dict: 收集的数据
        """
        # 子类实现具体的数据收集逻辑
        return {}
    
    def _save_data(self, data):
        """
        保存数据
        
        Args:
            data: 要保存的数据
        """
        # 子类实现具体的数据保存逻辑
        pass
    
    def _load_item_data(self):
        """加载编辑对象的数据（编辑模式时调用）"""
        # 子类实现具体的数据加载逻辑
        pass
    
    def validate_required_field(self, field, field_name):
        """
        验证必填字段
        
        Args:
            field: 字段控件
            field_name: 字段名称
            
        Returns:
            bool: 验证是否通过
        """
        if hasattr(field, 'text'):
            value = field.text().strip()
        elif hasattr(field, 'currentText'):
            value = field.currentText().strip()
        else:
            return True
            
        if not value:
            create_message_box(tr("警告"), tr(f"请输入{field_name}"), self, "warning")
            field.setFocus()
            return False
        return True
    
    def validate_ip_address(self, ip_text):
        """
        验证IP地址格式
        
        Args:
            ip_text: IP地址文本
            
        Returns:
            bool: 验证是否通过
        """
        import re
        pattern = r'^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
        if not re.match(pattern, ip_text):
            create_message_box(tr("警告"), tr("请输入有效的IP地址"), self, "warning")
            return False
        return True
    
    def validate_url(self, url_text):
        """
        验证URL格式
        
        Args:
            url_text: URL文本
            
        Returns:
            bool: 验证是否通过
        """
        import re
        pattern = r'^https?://.+$'
        if not re.match(pattern, url_text):
            create_message_box(tr("警告"), tr("请输入有效的URL地址"), self, "warning")
            return False
        return True
    
    def validate_email(self, email_text):
        """
        验证邮箱格式
        
        Args:
            email_text: 邮箱文本
            
        Returns:
            bool: 验证是否通过
        """
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email_text):
            create_message_box(tr("警告"), tr("请输入有效的邮箱地址"), self, "warning")
            return False
        return True