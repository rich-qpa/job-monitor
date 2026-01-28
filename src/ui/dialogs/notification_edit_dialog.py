#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通知编辑对话框
用于添加和编辑外部通知
"""

import json
import requests
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QTextOption
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QHBoxLayout,
    QLabel, QHeaderView, QTableWidgetItem, QScrollArea, QWidget, QStackedWidget
)
from qfluentwidgets import (
    CardWidget, TitleLabel, SubtitleLabel, CaptionLabel, PushButton,
    PrimaryPushButton, LineEdit, ComboBox,
    TableWidget, PlainTextEdit, TextEdit,
    FluentIcon, setFont
)
from src.ui.components.code_editor import CodeEditorWidget
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box
from src.database.db_manager import DatabaseManager
from src.utils.logger import logger
from src.utils.i18n import tr


class NotificationEditDialog(QDialog):
    """
    通知编辑对话框
    用于添加和编辑外部通知
    """
    
    def __init__(self, parent=None, notification=None, category_name=None):
        """
        初始化通知编辑对话框
        
        Args:
            parent: 父窗口
            notification: 要编辑的通知对象，None表示添加新通知
            category_name: 默认选中的分类名称，用于添加通知时自动选择分类
        """
        super().__init__(parent)
        
        # 保存通知对象和默认分类名称
        self.notification = notification
        self.default_category_name = category_name
        
        # 设置窗口标题
        if self.notification:
            self.setWindowTitle(tr("编辑通知"))
        else:
            self.setWindowTitle(tr("添加通知"))
        
        # 设置对话框大小
        self.resize(850, 800)
        self.setMinimumSize(650, 700)
        
        # 设置对话框样式
        self.setStyleSheet("""QDialog {
            background-color: #f3f3f3;
        }
        """)
        
        # 初始化数据库管理器
        self.db_manager = DatabaseManager.get_instance()
        
        # 设置布局
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(25)
        
        # 初始化UI组件
        self._init_ui()
        
        # 如果是编辑通知，加载现有数据
        if self.notification:
            self._load_notification_data()
        
    def _load_notification_data(self):
        """
        加载现有通知数据到对话框
        """
        if not self.notification:
            return
        
        # 设置现有数据到对话框
        self.name_edit.setText(self.notification.name)
        # 设置描述
        self.description_edit.setPlainText(self.notification.description or "")
        
        # 解析配置
        configuration = json.loads(self.notification.configuration)
        
        # 设置通知类型
        notification_type_index = 0 if self.notification.notification_type == "http" else 1
        self.notification_type_combo.setCurrentIndex(notification_type_index)
        
        # 根据通知类型设置相应的配置
        if self.notification.notification_type == "http":
            # 设置HTTP通知配置
            self.method_combo.setCurrentText(configuration.get("method", "GET"))
            self.url_edit.setText(configuration.get("url", ""))
            
            # 解析并设置请求头
            headers = configuration.get("headers", {})
            # 清空表格
            self.headers_table.setRowCount(0)
            # 添加请求头到表格
            for i, (key, value) in enumerate(headers.items()):
                self.headers_table.insertRow(i)
                self.headers_table.setItem(i, 0, QTableWidgetItem(key))
                self.headers_table.setItem(i, 1, QTableWidgetItem(value))
            
            # 设置请求体
            self.http_body_edit.set_text(configuration.get("body", ""))
        else:
                # 设置邮件通知配置
                self.smtp_server_edit.setText(configuration.get("smtp_server", ""))
                self.smtp_port_spin.setValue(configuration.get("smtp_port", 25))
                self.smtp_username_edit.setText(configuration.get("smtp_username", ""))
                self.smtp_password_edit.setText(configuration.get("smtp_password", ""))
                self.email_from_edit.setText(configuration.get("email_from", ""))
                self.email_to_edit.setText(configuration.get("email_to", ""))
                self.email_subject_edit.setText(configuration.get("email_subject", ""))
                
                # 设置高级配置
                self.use_ssl_switch.setChecked(configuration.get("use_ssl", False))
                self.use_tls_switch.setChecked(configuration.get("use_tls", True))
                self.is_html_switch.setChecked(configuration.get("is_html", False))
                
                # 设置邮件内容
                self.email_content_edit.setPlainText(configuration.get("body", ""))
    
    def _init_ui(self):
        """
        初始化UI组件
        """
        # 创建滚动区域
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""QScrollArea {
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
        self.scroll_layout.setSpacing(25)
        
        # 页面标题
        self.title = TitleLabel(tr("添加外部通知"))
        self.scroll_layout.addWidget(self.title)
        
        # 页面描述
        self.desc = SubtitleLabel(tr("配置用于发送通知的外部服务"))
        self.scroll_layout.addWidget(self.desc)
        
        # 通知基本信息卡片
        self.basic_info_card = CardWidget()
        self.basic_info_layout = QFormLayout(self.basic_info_card)
        self.basic_info_layout.setContentsMargins(20, 20, 20, 20)
        self.basic_info_layout.setSpacing(18)
        self.basic_info_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 通知名称
        self.name_edit = LineEdit()
        self.name_edit.setPlaceholderText(tr("请输入通知名称"))
        self.name_label = CaptionLabel(tr("通知名称"))
        self.basic_info_layout.addRow(self.name_label, self.name_edit)
        
        # 通知类型
        self.notification_type_combo = ComboBox()
        self.notification_type_combo.addItems([tr("HTTP通知"), tr("邮件通知")])
        self.notification_type_combo.currentIndexChanged.connect(self._on_notification_type_changed)
        self.type_label = CaptionLabel(tr("通知类型"))
        self.basic_info_layout.addRow(self.type_label, self.notification_type_combo)
        
        # 通知描述
        from qfluentwidgets import PlainTextEdit
        self.description_edit = PlainTextEdit()
        self.description_edit.setPlaceholderText(tr("请输入通知描述（可选）"))
        self.description_edit.setMinimumHeight(80)
        self.description_edit.setWordWrapMode(QTextOption.WordWrap)
        self.description_edit.setTabStopDistance(20)
        self.desc_label = CaptionLabel(tr("通知描述"))
        self.basic_info_layout.addRow(self.desc_label, self.description_edit)
        
        self.scroll_layout.addWidget(self.basic_info_card)
        
        # 创建堆叠窗口，用于管理不同通知类型的配置界面
        self.config_stacked_widget = QStackedWidget()
        self.scroll_layout.addWidget(self.config_stacked_widget)
        
        # HTTP通知配置页面
        self.http_config_widget = QWidget()
        self.http_config_layout = QVBoxLayout(self.http_config_widget)
        self.http_config_layout.setSpacing(25)
        
        # HTTP基本配置卡片
        self.http_basic_card = CardWidget()
        self.http_basic_layout = QFormLayout(self.http_basic_card)
        self.http_basic_layout.setContentsMargins(20, 20, 20, 20)
        self.http_basic_layout.setSpacing(18)
        self.http_basic_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 请求方法
        self.method_combo = ComboBox()
        self.method_combo.addItems(["GET", "POST"])
        self.method_label = CaptionLabel(tr("请求方法"))
        self.http_basic_layout.addRow(self.method_label, self.method_combo)
        
        # 请求URL
        self.url_edit = LineEdit()
        self.url_edit.setPlaceholderText(tr("例如: https://example.com/api/notify"))
        self.url_label = CaptionLabel(tr("请求URL"))
        self.http_basic_layout.addRow(self.url_label, self.url_edit)
        
        self.http_config_layout.addWidget(self.http_basic_card)
        
        # 请求头配置卡片
        self.headers_card = CardWidget()
        self.headers_layout = QVBoxLayout(self.headers_card)
        self.headers_layout.setContentsMargins(20, 20, 20, 20)
        self.headers_layout.setSpacing(18)
        self.headers_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 卡片标题
        self.headers_title = SubtitleLabel(tr("请求头配置"))
        self.headers_layout.addWidget(self.headers_title)
        
        # 请求头表格
        self.headers_table = TableWidget()
        self.headers_table.setColumnCount(2)
        self.headers_table.setHorizontalHeaderLabels([tr("Key"), tr("Value")])
        self.headers_table.setRowCount(2)
        self.headers_table.setEditTriggers(TableWidget.DoubleClicked)
        self.headers_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.headers_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.headers_table.setMinimumHeight(150)
        
        # 添加表头默认行
        for i in range(2):
            key_item = QTableWidgetItem("")
            value_item = QTableWidgetItem("")
            self.headers_table.setItem(i, 0, key_item)
            self.headers_table.setItem(i, 1, value_item)
        
        self.headers_layout.addWidget(self.headers_table)
        
        # 请求头操作按钮
        self.headers_button_layout = QHBoxLayout()
        self.headers_button_layout.setSpacing(12)
        
        self.add_header_button = PushButton(tr("添加请求头"))
        self.add_header_button.clicked.connect(self._add_header_row)
        self.headers_button_layout.addWidget(self.add_header_button)
        
        self.remove_header_button = PushButton(tr("删除请求头"))
        self.remove_header_button.clicked.connect(self._remove_header_row)
        self.headers_button_layout.addWidget(self.remove_header_button)
        
        self.headers_button_layout.addStretch()
        self.headers_layout.addLayout(self.headers_button_layout)
        
        self.http_config_layout.addWidget(self.headers_card)
        
        # HTTP请求体配置卡片
        self.http_body_card = CardWidget()
        self.http_body_layout = QVBoxLayout(self.http_body_card)
        self.http_body_layout.setContentsMargins(20, 20, 20, 20)
        self.http_body_layout.setSpacing(18)
        self.http_body_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 卡片标题
        self.http_body_title = SubtitleLabel(tr("请求体配置"))
        self.http_body_layout.addWidget(self.http_body_title)
        
        # 说明文本
        self.http_body_desc = QLabel(tr(f"JSON格式的请求体，支持变量替换（使用{{variable_name}}格式）"))
        self.http_body_desc.setStyleSheet("color: #666; font-size: 12px;")
        self.http_body_layout.addWidget(self.http_body_desc)
        
        # 请求体编辑器 - 使用带语法高亮的代码编辑器组件
        self.http_body_edit = CodeEditorWidget(self, language="json")
        self.http_body_edit.set_placeholder_text(tr('例如: {"message": "{task_name} 任务执行失败"}'))
        self.http_body_edit.set_minimum_height(150)
        self.http_body_layout.addWidget(self.http_body_edit)
        
        self.http_config_layout.addWidget(self.http_body_card)
        
        # 将HTTP配置页面添加到堆叠窗口
        self.config_stacked_widget.addWidget(self.http_config_widget)
        
        # 邮件通知配置页面
        self.email_config_widget = QWidget()
        self.email_config_layout = QVBoxLayout(self.email_config_widget)
        self.email_config_layout.setSpacing(25)
        
        # 邮件基本配置卡片
        self.email_basic_card = CardWidget()
        self.email_basic_layout = QFormLayout(self.email_basic_card)
        self.email_basic_layout.setContentsMargins(20, 20, 20, 20)
        self.email_basic_layout.setSpacing(18)
        self.email_basic_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # SMTP服务器
        self.smtp_server_edit = LineEdit()
        self.smtp_server_edit.setPlaceholderText(tr("例如: smtp.example.com"))
        self.smtp_server_label = CaptionLabel(tr("SMTP服务器"))
        self.email_basic_layout.addRow(self.smtp_server_label, self.smtp_server_edit)
        
        # SMTP端口
        from qfluentwidgets import SpinBox
        self.smtp_port_spin = SpinBox()
        self.smtp_port_spin.setRange(1, 65535)
        self.smtp_port_spin.setValue(25)
        self.smtp_port_label = CaptionLabel(tr("SMTP端口"))
        self.email_basic_layout.addRow(self.smtp_port_label, self.smtp_port_spin)
        
        # SMTP用户名
        self.smtp_username_edit = LineEdit()
        self.smtp_username_edit.setPlaceholderText(tr("请输入SMTP用户名"))
        self.smtp_username_label = CaptionLabel(tr("SMTP用户名"))
        self.email_basic_layout.addRow(self.smtp_username_label, self.smtp_username_edit)
        
        # SMTP密码
        self.smtp_password_edit = LineEdit()
        self.smtp_password_edit.setPlaceholderText(tr("请输入SMTP密码"))
        self.smtp_password_edit.setEchoMode(LineEdit.Password)
        self.smtp_password_label = CaptionLabel(tr("SMTP密码"))
        self.email_basic_layout.addRow(self.smtp_password_label, self.smtp_password_edit)
        
        # 发件人邮箱
        self.email_from_edit = LineEdit()
        self.email_from_edit.setPlaceholderText(tr("例如: sender@example.com"))
        self.email_from_label = CaptionLabel(tr("发件人邮箱"))
        self.email_basic_layout.addRow(self.email_from_label, self.email_from_edit)
        
        # 收件人邮箱
        self.email_to_edit = LineEdit()
        self.email_to_edit.setPlaceholderText(tr("例如: recipient@example.com"))
        self.email_to_label = CaptionLabel(tr("收件人邮箱"))
        self.email_basic_layout.addRow(self.email_to_label, self.email_to_edit)
        
        # 邮件主题
        self.email_subject_edit = LineEdit()
        self.email_subject_edit.setPlaceholderText(tr("例如: 任务执行通知"))
        self.email_subject_label = CaptionLabel(tr("邮件主题"))
        self.email_basic_layout.addRow(self.email_subject_label, self.email_subject_edit)
        
        self.email_config_layout.addWidget(self.email_basic_card)
        
        # 邮件高级配置卡片
        self.email_advanced_card = CardWidget()
        self.email_advanced_layout = QFormLayout(self.email_advanced_card)
        self.email_advanced_layout.setContentsMargins(20, 20, 20, 20)
        self.email_advanced_layout.setSpacing(18)
        self.email_advanced_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # SSL/TLS选项
        from qfluentwidgets import SwitchButton
        
        # 使用SSL
        self.use_ssl_switch = SwitchButton()
        self.use_ssl_switch.setChecked(False)
        self.use_ssl_label = CaptionLabel(tr("使用SSL"))
        self.email_advanced_layout.addRow(self.use_ssl_label, self.use_ssl_switch)
        
        # 使用TLS
        self.use_tls_switch = SwitchButton()
        self.use_tls_switch.setChecked(True)
        self.use_tls_label = CaptionLabel(tr("使用TLS"))
        self.email_advanced_layout.addRow(self.use_tls_label, self.use_tls_switch)
        
        # HTML邮件选项
        self.is_html_switch = SwitchButton()
        self.is_html_switch.setChecked(False)
        self.is_html_label = CaptionLabel(tr("HTML邮件"))
        self.email_advanced_layout.addRow(self.is_html_label, self.is_html_switch)
        
        self.email_config_layout.addWidget(self.email_advanced_card)
        
        # 邮件内容配置卡片
        self.email_content_card = CardWidget()
        self.email_content_layout = QVBoxLayout(self.email_content_card)
        self.email_content_layout.setContentsMargins(20, 20, 20, 20)
        self.email_content_layout.setSpacing(18)
        self.email_content_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 卡片标题
        self.email_content_title = CaptionLabel(tr("邮件内容"))
        self.email_content_layout.addWidget(self.email_content_title)
        
        # 说明文本
        self.email_content_desc = QLabel(tr("邮件内容，支持变量替换（使用{variable_name}格式）"))
        self.email_content_desc.setStyleSheet("color: #666; font-size: 12px;")
        self.email_content_layout.addWidget(self.email_content_desc)
        
        # 邮件内容编辑器
        self.email_content_edit = PlainTextEdit()
        self.email_content_edit.setPlaceholderText(tr('例如: 任务 {task_name} 执行失败，请查看详情。'))
        self.email_content_edit.setMinimumHeight(150)
        # 使用QTextOption.WordWrap模式
        self.email_content_edit.setWordWrapMode(QTextOption.WordWrap)
        self.email_content_edit.setTabStopDistance(20)
        self.email_content_layout.addWidget(self.email_content_edit)
        
        self.email_config_layout.addWidget(self.email_content_card)
        
        # 将邮件配置页面添加到堆叠窗口
        self.config_stacked_widget.addWidget(self.email_config_widget)
        
        # 初始显示HTTP通知配置页面
        self.config_stacked_widget.setCurrentIndex(0)
        
        # 将内容部件设置到滚动区域
        self.scroll_area.setWidget(self.scroll_content)
        
        # 将滚动区域添加到主布局
        self.layout.addWidget(self.scroll_area)
        
        # 按钮布局
        self.button_layout = QHBoxLayout()
        self.button_layout.setSpacing(12)
        self.button_layout.setAlignment(Qt.AlignRight)
        
        # 测试通知按钮
        self.test_button = PushButton(tr("测试通知"))
        self.test_button.clicked.connect(self._on_test_notification)
        self.button_layout.addWidget(self.test_button)
        
        # 取消按钮
        self.cancel_button = PushButton(tr("取消"))
        self.cancel_button.clicked.connect(self.reject)
        self.button_layout.addWidget(self.cancel_button)
        
        # 确认按钮
        self.ok_button = PrimaryPushButton(tr("确认"))
        self.ok_button.clicked.connect(self._on_accept)
        self.button_layout.addWidget(self.ok_button)
        
        self.layout.addLayout(self.button_layout)
        
        # 设置字体
        # 标题和描述
        setFont(self.title, 20, 60)
        setFont(self.desc, 14, 50)
        
        # 基本信息卡片控件
        setFont(self.name_edit, 14, 50)
        setFont(self.notification_type_combo, 14, 50)
        
        # HTTP配置卡片控件
        setFont(self.url_edit, 14, 50)
        setFont(self.method_combo, 14, 50)
        setFont(self.http_body_edit, 14, 50)
        setFont(self.headers_table, 14, 50)
        setFont(self.add_header_button, 14, 50)
        setFont(self.remove_header_button, 14, 50)
        
        # 邮件配置卡片控件
        setFont(self.smtp_server_edit, 14, 50)
        setFont(self.smtp_port_spin, 14, 50)
        setFont(self.smtp_username_edit, 14, 50)
        setFont(self.smtp_password_edit, 14, 50)
        setFont(self.email_from_edit, 14, 50)
        setFont(self.email_to_edit, 14, 50)
        setFont(self.email_subject_edit, 14, 50)
        setFont(self.email_content_title, 16, 60)
        setFont(self.email_content_desc, 12, 50)
        setFont(self.email_content_edit, 14, 50)
        
        # 按钮
        setFont(self.test_button, 14, 50)
        setFont(self.cancel_button, 14, 50)
        setFont(self.ok_button, 14, 50)
    def _add_header_row(self):
        """
        添加新的请求头行
        """
        row = self.headers_table.rowCount()
        self.headers_table.insertRow(row)
        self.headers_table.setItem(row, 0, QTableWidgetItem(""))
        self.headers_table.setItem(row, 1, QTableWidgetItem(""))
    
    def _remove_header_row(self):
        """
        删除选中的请求头行
        """
        selected_rows = self.headers_table.selectedItems()
        if not selected_rows:
            # 显示警告消息
            msg_box = create_message_box(tr("警告"), tr("请先选择要删除的行"), self, "warning")
            msg_box.exec_()
            return
        
        row = selected_rows[0].row()
        self.headers_table.removeRow(row)
    
    def _on_notification_type_changed(self, index):
        """
        通知类型变化时的处理
        
        Args:
            index: 选中的通知类型索引
        """
        # 根据索引切换堆叠窗口的当前页面
        self.config_stacked_widget.setCurrentIndex(index)
    
    def _on_accept(self):
        """
        确认按钮点击事件，包含输入验证和数据保存
        """
        # 输入验证
        if not self.name_edit.text().strip():
            # 显示警告消息
            msg_box = create_message_box(tr("警告"), tr("请输入通知名称"), self, "warning")
            msg_box.exec_()
            return
        
        notification_type = self.notification_type_combo.currentText()
        
        if notification_type == "HTTP通知":
            # HTTP通知验证
            if not self.url_edit.text().strip():
                # 显示警告消息
                msg_box = create_message_box(tr("警告"), tr("请输入请求URL"), self, "warning")
                msg_box.exec_()
                return
            
            # 验证URL格式
            url = self.url_edit.text().strip()
            if not (url.startswith("http://") or url.startswith("https://")):
                # 显示警告消息
                msg_box = create_message_box(tr("警告"), tr("请输入有效的URL（以http://或https://开头）"), self, "warning")
                msg_box.exec_()
                return
        else:
            # 邮件通知验证
            if not self.smtp_server_edit.text().strip():
                # 显示警告消息
                msg_box = create_message_box(tr("警告"), tr("请输入SMTP服务器"), self, "warning")
                msg_box.exec_()
                return
            
            if not self.email_from_edit.text().strip():
                # 显示警告消息
                msg_box = create_message_box(tr("警告"), tr("请输入发件人邮箱"), self, "warning")
                msg_box.exec_()
                return
            
            if not self.email_to_edit.text().strip():
                # 显示警告消息
                msg_box = create_message_box(tr("警告"), tr("请输入收件人邮箱"), self, "warning")
                msg_box.exec_()
                return
        
        # 保存数据到数据库
        try:
            # 获取通知数据
            notification_data = self.get_notification_data()
            
            # 保存到数据库
            db_manager = DatabaseManager.get_instance()
            
            # 根据通知类型构建配置JSON
            if notification_type == "HTTP通知":
                configuration = {
                    "method": notification_data["method"],
                    "url": notification_data["url"],
                    "headers": json.loads(notification_data["headers"]),
                    "body": notification_data["body"]
                }
            else:  # 邮件通知
                configuration = {
                    "smtp_server": notification_data["smtp_server"],
                    "smtp_port": notification_data["smtp_port"],
                    "smtp_username": notification_data["smtp_username"],
                    "smtp_password": notification_data["smtp_password"],
                    "email_from": notification_data["email_from"],
                    "email_to": notification_data["email_to"],
                    "email_subject": notification_data["email_subject"],
                    "body": notification_data["body"],
                    "use_ssl": self.use_ssl_switch.isChecked(),
                    "use_tls": self.use_tls_switch.isChecked(),
                    "is_html": self.is_html_switch.isChecked()
                }
            
            if self.notification:
                # 更新现有通知，保持原有分类
                db_manager.notification_dao.update(
                    self.notification.id,
                    name=notification_data["name"],
                    description=notification_data["description"],
                    notification_type="http" if notification_type == "HTTP通知" else "email",
                    configuration=json.dumps(configuration)
                )
                
                # 记录日志
                logger.info_db("notification", f"更新{notification_type}: {notification_data['name']}")
            else:
                # 创建新通知记录，使用传入的分类ID
                db_manager.notification_dao.create(
                    name=notification_data["name"],
                    description=notification_data["description"],
                    category_name=self.default_category_name,
                    notification_type="http" if notification_type == "HTTP通知" else "email",
                    configuration=json.dumps(configuration)
                )
                
                # 记录日志
                logger.info_db("notification", f"创建新的{notification_type}: {notification_data['name']}")
            
            # 接受对话框
            self.accept()
        except Exception as e:
            # 显示错误消息
            msg_box = create_message_box(tr("错误"), f"{tr('保存通知失败')}: {e}", self, "error")
            msg_box.exec_()
            logger.error("notification", f"保存通知失败: {e}")
    
    def _on_test_notification(self):
        """
        测试通知按钮点击事件，根据当前配置发送测试请求
        """
        try:
            # 输入验证
            if not self.name_edit.text().strip():
                # 显示警告消息
                msg_box = create_message_box(tr("警告"), tr("请输入通知名称"), self, "warning")
                msg_box.exec_()
                return
            
            notification_type = self.notification_type_combo.currentText()
            
            if notification_type == "HTTP通知":
                # HTTP通知测试
                if not self.url_edit.text().strip():
                    # 显示警告消息
                    msg_box = create_message_box(tr("警告"), tr("请输入请求URL"), self, "warning")
                    msg_box.exec_()
                    return
                
                # 验证URL格式
                url = self.url_edit.text().strip()
                if not (url.startswith("http://") or url.startswith("https://")):
                    # 显示警告消息
                    msg_box = create_message_box(tr("警告"), tr("请输入有效的URL（以http://或https://开头）"), self, "warning")
                    msg_box.exec_()
                    return
                
                # 收集请求头
                headers = {}
                for row in range(self.headers_table.rowCount()):
                    key_item = self.headers_table.item(row, 0)
                    value_item = self.headers_table.item(row, 1)
                    
                    if key_item and value_item:
                        key = key_item.text().strip()
                        value = value_item.text().strip()
                        if key and value:
                            headers[key] = value
                
                # 获取请求方法和请求体
                method = self.method_combo.currentText()
                body = self.http_body_edit.get_text()
                
                # 记录测试通知日志
                logger.info("notification", f"发送HTTP测试通知，URL: {url}, 方法: {method}")
                
                # 发送HTTP请求
                response = None
                if method == "GET":
                    response = requests.get(url, headers=headers, timeout=10)
                elif method == "POST":
                    # 如果请求体不为空，尝试解析为JSON
                    try:
                        body_json = json.loads(body)
                        response = requests.post(url, json=body_json, headers=headers, timeout=10)
                    except json.JSONDecodeError:
                        # 如果解析失败，使用普通文本发送
                        response = requests.post(url, data=body, headers=headers, timeout=10)
                
                # 显示测试结果
                if response:
                    # 显示信息消息
                    msg_box = create_message_box(
                        tr("测试成功"), 
                        f"HTTP测试通知发送成功！\n\n" \
                        f"状态码: {response.status_code}\n" \
                        f"响应耗时: {response.elapsed.total_seconds():.2f}秒\n" \
                        f"响应内容: {response.text[:200]}...", 
                        self, "info"
                    )
                    msg_box.exec_()
                    logger.info("notification", f"HTTP测试通知发送成功，状态码: {response.status_code}")
                else:
                    # 显示警告消息
                    msg_box = create_message_box(tr("测试失败"), tr("无法发送HTTP测试通知，请检查配置"), self, "error")
                    msg_box.exec_()
                    logger.error("notification", "HTTP测试通知发送失败，无法获取响应")
            else:  # 邮件通知测试
                # 邮件通知验证
                if not self.smtp_server_edit.text().strip():
                    # 显示警告消息
                    msg_box = create_message_box(tr("警告"), tr("请输入SMTP服务器"), self, "warning")
                    msg_box.exec_()
                    return
                
                if not self.email_from_edit.text().strip():
                    # 显示警告消息
                    msg_box = create_message_box(tr("警告"), tr("请输入发件人邮箱"), self, "warning")
                    msg_box.exec_()
                    return
                
                if not self.email_to_edit.text().strip():
                    # 显示警告消息
                    msg_box = create_message_box(tr("警告"), tr("请输入收件人邮箱"), self, "warning")
                    msg_box.exec_()
                    return
                
                # 记录测试通知日志
                logger.info("notification", f"发送邮件测试通知，从 {self.email_from_edit.text()} 发送到 {self.email_to_edit.text()}")
                
                # 显示邮件测试提示
                # 显示信息消息
                msg_box = create_message_box(
                    tr("测试提示"), 
                    f"邮件测试通知配置已验证！\n\n" \
                    f"SMTP服务器: {self.smtp_server_edit.text()}:{self.smtp_port_spin.value()}\n" \
                    f"发件人: {self.email_from_edit.text()}\n" \
                    f"收件人: {self.email_to_edit.text()}\n" \
                    f"主题: {self.email_subject_edit.text()}\n\n" \
                    f"邮件内容已准备好，实际发送功能将在后续实现。", 
                    self, "info"
                )
                msg_box.exec_()
                logger.info("notification", f"邮件测试通知配置验证成功")
                
        except requests.exceptions.RequestException as e:
            # 显示警告消息
            msg_box = create_message_box(tr("测试失败"), f"{tr('发送HTTP测试通知失败')}: {e}", self, "error")
            msg_box.exec_()
            logger.error("notification", f"HTTP测试通知发送失败: {e}")
        except Exception as e:
            # 显示警告消息
            msg_box = create_message_box(tr("测试失败"), f"{tr('测试通知出错')}: {e}", self, "error")
            msg_box.exec_()
            logger.error("notification", f"测试通知出错: {e}")
    
    def get_notification_data(self):
        """
        获取通知数据
        
        Returns:
            dict: 通知数据字典
        """
        notification_type = self.notification_type_combo.currentText()
        
        # 初始化通知数据
        notification_data = {
            "name": self.name_edit.text(),
            "description": self.description_edit.toPlainText()
        }
        
        # 根据通知类型选择正确的内容编辑器
        if notification_type == "HTTP通知":
            notification_data["body"] = self.http_body_edit.get_text()
        else:  # 邮件通知
            notification_data["body"] = self.email_content_edit.toPlainText()
        
        if notification_type == "HTTP通知":
            # 收集HTTP相关数据
            # 收集请求头
            headers = {}
            for row in range(self.headers_table.rowCount()):
                key_item = self.headers_table.item(row, 0)
                value_item = self.headers_table.item(row, 1)
                
                if key_item and value_item:
                    key = key_item.text().strip()
                    value = value_item.text().strip()
                    if key and value:
                        headers[key] = value
            
            # 添加HTTP特有字段
            notification_data.update({
                "method": self.method_combo.currentText(),
                "url": self.url_edit.text(),
                "headers": json.dumps(headers)
            })
        else:  # 邮件通知
            # 添加邮件特有字段
            notification_data.update({
                "smtp_server": self.smtp_server_edit.text(),
                "smtp_port": self.smtp_port_spin.value(),
                "smtp_username": self.smtp_username_edit.text(),
                "smtp_password": self.smtp_password_edit.text(),
                "email_from": self.email_from_edit.text(),
                "email_to": self.email_to_edit.text(),
                "email_subject": self.email_subject_edit.text()
            })
        
        return notification_data
