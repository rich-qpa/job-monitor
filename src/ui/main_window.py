#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
服务监控系统主窗口
"""
from PyQt5.QtCore import pyqtSignal
from qfluentwidgets import (
    FluentWindow, FluentIcon
)

from src.database.db_manager import DatabaseManager
from src.ui.pages.alarm_rules_page import AlarmRulesPage
from src.ui.pages.logs_page import LogsPage
from src.ui.pages.notifications_page import NotificationsPage
from src.ui.pages.tasks_page import TasksPage
from src.ui.pages.settings_page import SettingsPage
from src.utils.i18n import tr


class MainWindow(FluentWindow):
    """
    服务监控系统主窗口
    """
    
    # 语言变化信号
    language_changed = pyqtSignal()
    
    def __init__(self):
        """
        初始化主窗口
        """
        super().__init__()
        
        # 设置窗口基本属性
        self.setWindowTitle(tr("服务监控系统"))
        self.resize(1000, 700)
        self.setMinimumSize(800, 600)
        
        # 初始化UI组件
        self._init_ui()
        
    def _init_ui(self):
        """
        初始化UI组件
        """
        # 添加导航项
        self._add_navigation_items()
        
        # 设置默认页面
        self.navigationInterface.setCurrentItem(self.notifications_page)
        
    def _add_navigation_items(self):
        """
        添加导航菜单项
        """

        # 创建页面实例
        self.notifications_page = NotificationsPage()
        self.notifications_page.setObjectName("notifications_page")
        self.tasks_page = TasksPage()
        self.tasks_page.setObjectName("tasks_page")
        self.alarm_rules_page = AlarmRulesPage()
        self.alarm_rules_page.setObjectName("alarm_rules_page")
        self.logs_page = LogsPage()
        self.logs_page.setObjectName("logs_page")
        self.settings_page = SettingsPage(self)
        self.settings_page.setObjectName("settings_page")
        
        # 添加导航项
        self.addSubInterface(
            self.notifications_page,
            icon=FluentIcon.INFO,
            text=tr("外部通知")
        )
        
        self.addSubInterface(
            self.tasks_page,
            icon=FluentIcon.DATE_TIME,
            text=tr("定时任务")
        )
        
        self.addSubInterface(
            self.alarm_rules_page,
            icon=FluentIcon.ADD,  # 使用可用的图标
            text=tr("报警规则")
        )
        
        self.addSubInterface(
            self.logs_page,
            icon=FluentIcon.TILES,
            text=tr("日志记录")
        )
        
        self.addSubInterface(
            self.settings_page,
            icon=FluentIcon.SETTING,
            text=tr("系统设置")
        )
    
    def update_ui_texts(self):
        """
        更新UI文本
        """
        # 更新窗口标题
        self.setWindowTitle(tr("服务监控系统"))
        
        # 更新所有页面的UI文本
        for page in [self.notifications_page, self.tasks_page, self.alarm_rules_page, self.logs_page, self.settings_page]:
            # 调用页面的_update_ui_texts方法更新UI文本
            if hasattr(page, '_update_ui_texts'):
                page._update_ui_texts()
            
            # 重新加载页面数据，确保数据显示的文本也能正确更新
            if hasattr(page, '_load_notifications'):
                page._load_notifications()
            elif hasattr(page, '_load_alarm_rules'):
                page._load_alarm_rules()
            elif hasattr(page, '_load_tasks'):
                page._load_tasks()
            elif hasattr(page, '_load_logs'):
                page._load_logs()
        
        # 触发语言变化信号，通知应用程序更新所有UI元素
        self.language_changed.emit()
        
    def closeEvent(self, event):
        """
        窗口关闭事件
        
        Args:
            event: 关闭事件对象
        """
        # 隐藏主窗口而不是关闭应用程序
        self.hide()
        # 忽略关闭事件，防止应用程序退出
        event.ignore()
