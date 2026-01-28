#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志记录页面
"""
import os
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QTableWidgetItem, QLabel
from qfluentwidgets import MessageBox
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout
from qfluentwidgets import (
    CardWidget, TitleLabel, SubtitleLabel, TableWidget,
    ComboBox, LineEdit, PushButton, FluentIcon
)
from src.utils.logger import logger
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box

from src.database.db_manager import DatabaseManager


class LogsPage(QWidget):
    """
    日志记录页面
    """
    
    def __init__(self):
        """
        初始化日志页面
        """
        super().__init__()
        
        # 设置页面布局
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(20)
        
        # 分页相关属性
        self.current_page = 1
        self.page_size = 20
        self.total_pages = 1
        
        # 防止无限递归的标志位
        self._is_loading = False
        
        # 初始化页面组件
        self._init_widgets()
        
    def _init_widgets(self):
        """
        初始化页面组件
        """
        # 页面标题区域
        title_layout = QVBoxLayout()
        self.layout.addLayout(title_layout)
        
        # 页面标题
        self.title_label = TitleLabel(tr("日志记录"))
        title_layout.addWidget(self.title_label)
        
        # 页面描述
        self.desc_label = SubtitleLabel(tr("查看系统运行日志和任务执行记录"))
        title_layout.addWidget(self.desc_label)
        
        # 搜索区域布局
        self.search_layout = QHBoxLayout()
        self.layout.addLayout(self.search_layout)
        self.search_layout.setSpacing(12)
        
        # 类型选择
        self.type_combo = ComboBox()
        self.type_combo.addItem(tr("全部类型"))
        self.type_combo.addItem(tr("任务执行"))
        self.type_combo.addItem(tr("通知"))
        self.type_combo.addItem(tr("系统"))
        self.search_layout.addWidget(self.type_combo)
        
        # 级别选择
        self.level_combo = ComboBox()
        self.level_combo.addItem(tr("全部级别"))
        self.level_combo.addItem("INFO")
        self.level_combo.addItem("ERROR")
        self.level_combo.addItem("WARNING")
        self.search_layout.addWidget(self.level_combo)
        
        # 内容搜索框
        self.keyword_edit = LineEdit()
        self.keyword_edit.setPlaceholderText(tr("搜索日志内容..."))
        self.search_layout.addWidget(self.keyword_edit)
        
        # 搜索按钮
        self.search_button = PushButton(FluentIcon.SEARCH, tr("搜索"))
        self.search_button.clicked.connect(self._on_search)
        self.search_layout.addWidget(self.search_button)
        
        # 刷新日志按钮
        self.refresh_button = PushButton(tr("刷新日志"))
        self.refresh_button.clicked.connect(self._load_logs)
        self.search_layout.addWidget(self.refresh_button)
        
        # 清除日志按钮
        self.clear_button = PushButton(FluentIcon.DELETE, tr("清除日志"))
        self.clear_button.clicked.connect(self._clear_logs)
        self.search_layout.addWidget(self.clear_button)
        
        self.search_layout.addStretch()
        
        # 卡片容器
        self.card = CardWidget()
        self.card_layout = QVBoxLayout(self.card)
        self.card_layout.setContentsMargins(20, 20, 20, 20)
        self.card_layout.setSpacing(16)
        
        # 日志列表表格
        self.logs_table = TableWidget(self)
        self.logs_table.setBorderRadius(8)
        self.logs_table.setColumnCount(4)
        
        # 添加列
        self.logs_table.setHorizontalHeaderLabels([
            tr("时间"), tr("类型"), tr("级别"), tr("消息")
        ])
        
        # 设置表格为只读
        self.logs_table.setEditTriggers(self.logs_table.NoEditTriggers)
        
        # 设置表格支持横向滚动
        self.logs_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # 设置表格列宽自适应
        self.logs_table.horizontalHeader().setSectionResizeMode(3, self.logs_table.horizontalHeader().Stretch)  # 消息列自适应宽度
        self.logs_table.setColumnWidth(0, 180)  # 时间列固定宽度
        self.logs_table.setColumnWidth(1, 120)  # 类型列固定宽度
        self.logs_table.setColumnWidth(2, 80)   # 级别列固定宽度
        
        # 将表格添加到卡片
        self.card_layout.addWidget(self.logs_table)
        
        # 分页控件布局
        self.pagination_layout = QHBoxLayout()
        self.pagination_layout.setSpacing(12)
        self.pagination_layout.addStretch()
        
        # 首页按钮
        self.first_page_btn = PushButton(tr("首页"))
        self.first_page_btn.clicked.connect(self._on_first_page)
        self.pagination_layout.addWidget(self.first_page_btn)
        
        # 上一页按钮
        self.prev_page_btn = PushButton(FluentIcon.LEFT_ARROW, tr("上一页"))
        self.prev_page_btn.clicked.connect(self._on_prev_page)
        self.pagination_layout.addWidget(self.prev_page_btn)
        
        # 页码显示
        self.page_info_label = QLabel(f"{tr('第')} {self.current_page} / {self.total_pages} {tr('页')}")
        self.pagination_layout.addWidget(self.page_info_label)
        
        # 下一页按钮
        self.next_page_btn = PushButton(FluentIcon.RIGHT_ARROW, tr("下一页"))
        self.next_page_btn.clicked.connect(self._on_next_page)
        self.pagination_layout.addWidget(self.next_page_btn)
        
        # 末页按钮
        self.last_page_btn = PushButton(tr("末页"))
        self.last_page_btn.clicked.connect(self._on_last_page)
        self.pagination_layout.addWidget(self.last_page_btn)
        
        # 每页显示条数
        self.page_size_layout = QHBoxLayout()
        self.page_size_layout.setSpacing(8)
        self.page_size_label = QLabel(tr("每页"))
        self.page_size_combo = ComboBox()
        self.page_size_combo.addItems(["20", "50", "100", "200"])
        self.page_size_combo.setCurrentText(str(self.page_size))
        self.page_size_combo.currentTextChanged.connect(self._on_page_size_changed)
        self.page_size_unit = QLabel(tr("条"))
        
        self.page_size_layout.addWidget(self.page_size_label)
        self.page_size_layout.addWidget(self.page_size_combo)
        self.page_size_layout.addWidget(self.page_size_unit)
        self.pagination_layout.addLayout(self.page_size_layout)
        
        self.card_layout.addLayout(self.pagination_layout)
        
        # 将卡片添加到页面
        self.layout.addWidget(self.card)
        
        # 从数据库加载日志
        self._load_logs()
    
    def _load_logs(self):
        """
        从数据库加载日志数据并更新表格
        支持根据类型、级别和关键词搜索，以及分页
        """
        # 防止无限递归：如果正在加载，则直接返回
        if self._is_loading:
            return
            
        try:
            # 设置加载标志位
            self._is_loading = True
            
            # 从数据库加载日志
            db_manager = DatabaseManager.get_instance()
            
            # 获取搜索条件
            log_type_index = self.type_combo.currentIndex()
            log_type = None
            
            # 特殊处理：系统日志应该包含多种日志类型
            if log_type_index == 1:  # 任务执行
                log_type = "task_execution"
            elif log_type_index == 2:  # 通知
                log_type = "notification"
            elif log_type_index == 3:  # 系统
                # 传递 "system" 给 search 方法，让它处理多种系统日志类型
                log_type = "system"
            
            level_index = self.level_combo.currentIndex()
            level = self.level_combo.currentText() if level_index != 0 else None
            
            keyword = self.keyword_edit.text().strip()
            if not keyword:
                keyword = None
            
            # 使用搜索方法获取日志，支持分页
            logs, total_count = db_manager.log_dao.search(
                log_type=log_type, 
                level=level, 
                keyword=keyword,
                page=self.current_page,
                page_size=self.page_size
            )
            
            # 计算总页数
            self.total_pages = max(1, (total_count + self.page_size - 1) // self.page_size)
            
            # 清空表格
            self.logs_table.setRowCount(0)
            
            # 添加日志到表格
            self.logs_table.setRowCount(len(logs))
            for row, log in enumerate(logs):
                # 时间
                time_item = QTableWidgetItem(log.created_at.strftime("%Y-%m-%d %H:%M:%S"))
                self.logs_table.setItem(row, 0, time_item)
                # 类型
                type_item = QTableWidgetItem(log.log_type)
                self.logs_table.setItem(row, 1, type_item)
                # 级别
                level_item = QTableWidgetItem(log.level)
                self.logs_table.setItem(row, 2, level_item)
                # 消息
                message_item = QTableWidgetItem(log.message)
                self.logs_table.setItem(row, 3, message_item)
            
            # 更新页码信息和按钮状态
            self._update_page_info()
        except RecursionError:
            # 忽略递归错误，防止程序崩溃
            pass
        except Exception as e:
            # 避免在日志加载过程中再次记录日志，防止无限递归
            print(f"加载日志失败: {e}")
        finally:
            # 重置加载标志位
            self._is_loading = False
            
    def _on_first_page(self):
        """
        跳转到第一页
        """
        self.current_page = 1
        self._load_logs()
    
    def _on_prev_page(self):
        """
        跳转到上一页
        """
        if self.current_page > 1:
            self.current_page -= 1
            self._load_logs()
    
    def _on_next_page(self):
        """
        跳转到下一页
        """
        if self.current_page < self.total_pages:
            self.current_page += 1
            self._load_logs()
    
    def _on_last_page(self):
        """
        跳转到最后一页
        """
        self.current_page = self.total_pages
        self._load_logs()
    
    def _on_search(self):
        """
        执行搜索操作
        """
        self.current_page = 1  # 重置页码为1，确保搜索结果从第一页开始显示
        self._load_logs()
    
    def _on_page_size_changed(self, page_size_str):
        """
        改变每页显示条数
        
        Args:
            page_size_str: 新的每页显示条数（字符串）
        """
        self.page_size = int(page_size_str)
        self.current_page = 1  # 重置页码为1
        self._load_logs()
    
    def _update_page_info(self):
        """
        更新页码显示信息
        """
        self.page_info_label.setText(f"{tr('第')} {self.current_page} / {self.total_pages} {tr('页')}")
        
        # 控制按钮可用性
        self.first_page_btn.setEnabled(self.current_page > 1)
        self.prev_page_btn.setEnabled(self.current_page > 1)
        self.next_page_btn.setEnabled(self.current_page < self.total_pages)
        self.last_page_btn.setEnabled(self.current_page < self.total_pages)
    
    def _clear_logs(self):
        """
        清除所有日志记录
        包括数据库日志和文件日志
        """
        # 创建消息框
        msg_box = create_message_box(tr("确认清除日志"), tr("确定要清除所有日志记录吗？此操作不可恢复。"), self, "warning")
        # 显示消息框并获取结果
        if msg_box.exec_():
            try:
                # 清除数据库日志
                db_manager = DatabaseManager.get_instance()
                deleted_count = db_manager.log_dao.delete_all()
                
                # 清除文件日志
                log_file_path = os.path.join(os.getcwd(), "logs", "app.log")
                if os.path.exists(log_file_path):
                    # 清空日志文件内容
                    with open(log_file_path, "w") as f:
                        f.write("")
                
                # 重新加载日志（此时应该显示为空）
                self._load_logs()
                
                # 记录清除日志操作
                logger.info("logs", f"{tr('成功清除')} {deleted_count} {tr('条日志记录')}")
            except Exception as e:
                logger.error_db("logs", f"{tr('清除日志失败')}: {e}")
                # 显示错误消息
                msg_box = create_message_box(tr("清除日志失败"), f"{tr('清除日志失败')}: {e}", self, "error")
                msg_box.exec_()
    
    def _update_ui_texts(self):
        """
        更新UI文本
        """
        # 更新页面标题和描述
        self.title_label.setText(tr("日志记录"))
        self.desc_label.setText(tr("查看系统运行日志和任务执行记录"))
        
        # 更新表格列标题
        self.logs_table.setHorizontalHeaderLabels([
            tr("时间"), tr("类型"), tr("级别"), tr("消息")
        ])
        
        # 更新分页信息
        self._update_page_info()
        
        # 更新按钮文本
        self.search_button.setText(tr("搜索"))
        self.refresh_button.setText(tr("刷新日志"))
        self.clear_button.setText(tr("清除日志"))
        self.first_page_btn.setText(tr("首页"))
        self.prev_page_btn.setText(tr("上一页"))
        self.next_page_btn.setText(tr("下一页"))
        self.last_page_btn.setText(tr("末页"))
        
        # 更新ComboBox选项文本
        self.type_combo.setItemText(0, tr("全部类型"))
        self.type_combo.setItemText(1, tr("任务执行"))
        self.type_combo.setItemText(2, tr("通知"))
        self.type_combo.setItemText(3, tr("系统"))
        
        self.level_combo.setItemText(0, tr("全部级别"))
        
        # 更新LineEdit占位文本
        self.keyword_edit.setPlaceholderText(tr("搜索日志内容..."))
        
        # 更新分页标签文本
        self.page_size_label.setText(tr("每页"))
        self.page_size_unit.setText(tr("条"))
        
        # 重新加载日志数据
        self._load_logs()
