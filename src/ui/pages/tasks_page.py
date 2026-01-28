#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
定时任务管理页面
"""

import json
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QTableWidgetItem, QWidget, QVBoxLayout, QHBoxLayout, QListWidgetItem, QLabel, QCheckBox, QHeaderView
from qfluentwidgets import CardWidget, TitleLabel, SubtitleLabel, PushButton, TableWidget, LineEdit, MessageBox, ListWidget, ComboBox

from src.database.db_manager import DatabaseManager
from src.ui.dialogs.task_edit_dialog import TaskEditDialog
from src.ui.dialogs.notification_category_dialog import CategoryDialog
from src.utils.logger import logger
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box
from src.ui.pages.base_management_page import BaseManagementPage


class TasksPage(BaseManagementPage):
    """
    定时任务管理页面
    """
    
    def __init__(self):
        """
        初始化任务管理页面
        """
        super().__init__(
            page_title=tr("定时任务管理"),
            page_desc=tr("管理各种类型的定时监控任务"),
            category_type="task",
            dialog_class=TaskEditDialog
        )
    
    def _init_data_table(self):
        """初始化数据表格"""
        # 调用父类的基础实现
        super()._init_data_table()
        
        # 设置任务特定的表头
        headers = [tr(""), tr("名称"), tr("类型"), tr("Cron表达式"), tr("状态"), tr("创建时间"), tr("操作")]
        self.data_table.setHorizontalHeaderLabels(headers)
        
        # 设置任务特定的列宽
        self.data_table.setColumnWidth(0, 50)   # 选择列
        self.data_table.setColumnWidth(1, 150)  # 名称
        self.data_table.setColumnWidth(2, 100)  # 类型
        self.data_table.setColumnWidth(4, 80)   # 状态
        self.data_table.setColumnWidth(5, 180)  # 创建时间
        self.data_table.setColumnWidth(6, 180)  # 操作列
        
        # 设置Cron表达式列自动拉伸
        self.data_table.horizontalHeader().setSectionResizeMode(
            3, self.data_table.horizontalHeader().Stretch
        )
    
    def _create_select_all_checkbox(self):
        """创建全选复选框"""
        self.select_all_checkbox = QCheckBox()
        self.select_all_checkbox.setToolTip(tr("全选/取消全选"))
        self.select_all_checkbox.stateChanged.connect(self._on_select_all_changed)
        
        # 创建表头复选框容器
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.addWidget(self.select_all_checkbox)
        header_layout.setAlignment(Qt.AlignCenter)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # 使用定时器延迟设置复选框位置
        header = self.data_table.horizontalHeader()
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(200, lambda: self._position_header_checkbox(header, header_widget))
        # 设置列宽为固定值
        self.data_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
    
    def _position_header_checkbox(self, header, checkbox_widget):
        """定位表头复选框"""
        section_width = header.sectionSize(0)
        header_height = 30
        checkbox_size = self.select_all_checkbox.sizeHint()
        
        # 计算居中位置
        checkbox_x = max((section_width - checkbox_size.width()) // 2, 5)
        checkbox_y = (header_height - checkbox_size.height()) // 2
        
        # 设置位置
        checkbox_widget.setParent(header)
        checkbox_widget.setGeometry(checkbox_x, checkbox_y, checkbox_size.width(), checkbox_size.height())
        checkbox_widget.show()
        checkbox_widget.raise_()
    
    def _on_select_all_changed(self, state):
        """全选复选框状态改变事件"""
        # 临时断开信号，避免递归调用
        self.select_all_checkbox.blockSignals(True)
        
        if state == Qt.Checked:
            # 全选
            self._select_all_items()
        else:
            # 取消全选
            self._deselect_all_items()
        
        self.select_all_checkbox.blockSignals(False)
        
        # 更新批量删除按钮状态
        self.batch_delete_button.setEnabled(len(self.selected_items) > 0)
    
    def _select_all_items(self):
        """全选所有当前页面的项目"""
        self.selected_items.clear()
        for row in range(self.data_table.rowCount()):
            checkbox_widget = self.data_table.cellWidget(row, 0)
            if checkbox_widget:
                checkbox = checkbox_widget.findChild(QCheckBox)
                if checkbox:
                    checkbox.blockSignals(True)
                    checkbox.setChecked(True)
                    checkbox.blockSignals(False)
                    item_id = checkbox.property("item_id")
                    if item_id:
                        self.selected_items.add(item_id)
    
    def _deselect_all_items(self):
        """取消全选所有项目"""
        self.selected_items.clear()
        for row in range(self.data_table.rowCount()):
            checkbox_widget = self.data_table.cellWidget(row, 0)
            if checkbox_widget:
                checkbox = checkbox_widget.findChild(QCheckBox)
                if checkbox:
                    checkbox.blockSignals(True)
                    checkbox.setChecked(False)
                    checkbox.blockSignals(False)
    
    def _update_select_all_checkbox(self):
        """更新全选复选框状态"""
        if not self.select_all_checkbox:
            return
        
        # 临时断开信号
        self.select_all_checkbox.blockSignals(True)
        
        total_checkboxes = 0
        checked_checkboxes = 0
        
        for row in range(self.data_table.rowCount()):
            checkbox_widget = self.data_table.cellWidget(row, 0)
            if checkbox_widget:
                checkbox = checkbox_widget.findChild(QCheckBox)
                if checkbox:
                    total_checkboxes += 1
                    if checkbox.isChecked():
                        checked_checkboxes += 1
        
        if total_checkboxes == 0:
            self.select_all_checkbox.setCheckState(Qt.Unchecked)
        elif checked_checkboxes == total_checkboxes:
            self.select_all_checkbox.setCheckState(Qt.Checked)
        else:
            self.select_all_checkbox.setCheckState(Qt.PartiallyChecked)
        
        self.select_all_checkbox.blockSignals(False)
    
    def _has_items_in_category(self, category_id):
        """检查分类下是否有项目"""
        db_manager = DatabaseManager.get_instance()
        tasks = db_manager.task_dao.get_all()
        tasks_in_category = [t for t in tasks if t.category_id == category_id]
        return len(tasks_in_category) > 0
    
    def _load_data(self):
        """加载任务数据"""
        try:
            # 清空表格
            self.data_table.setRowCount(0)
            
            # 清空选择状态
            self.selected_items.clear()
            self.batch_delete_button.setEnabled(False)
            if self.select_all_checkbox:
                self.select_all_checkbox.setCheckState(Qt.Unchecked)
            
            # 获取数据库连接
            db_manager = DatabaseManager.get_instance()
            
            # 获取搜索关键词
            name_search_text = self.name_search_edit.text().strip() if hasattr(self, 'name_search_edit') else ""
            desc_search_text = self.desc_search_edit.text().strip() if hasattr(self, 'desc_search_edit') else ""
            
            # 使用搜索方法获取任务，支持分页
            tasks, total_count = db_manager.task_dao.search(
                keyword=None,
                name_keyword=name_search_text if name_search_text else None,
                desc_keyword=desc_search_text if desc_search_text else None,
                category_name=self.selected_category_name,
                page=self.current_page,
                page_size=self.page_size
            )
            
            # 计算总页数
            self.total_pages = max(1, (total_count + self.page_size - 1) // self.page_size)
            
            # 遍历任务并添加到表格
            for i, task in enumerate(tasks):
                self.data_table.insertRow(i)
                self._populate_task_row(i, task)
            
            # 更新页码信息
            self._update_page_info()
            
            logger.info("task", tr("加载任务列表成功"))
        except Exception as e:
            logger.error_db("task", f"{tr('加载任务列表失败')}: {e}")
    
    def _populate_task_row(self, row_index, task):
        """填充任务行数据"""
        # 添加复选框
        checkbox = QCheckBox()
        checkbox.setProperty("item_id", task.id)
        checkbox.stateChanged.connect(lambda state, item_id=task.id: self._on_item_checkbox_changed(item_id, state))
        
        # 创建复选框容器
        checkbox_widget = QWidget()
        checkbox_layout = QHBoxLayout(checkbox_widget)
        checkbox_layout.addWidget(checkbox)
        checkbox_layout.setAlignment(Qt.AlignCenter)
        checkbox_layout.setContentsMargins(0, 0, 0, 0)
        
        self.data_table.setCellWidget(row_index, 0, checkbox_widget)
        
        # 设置名称
        self.data_table.setItem(row_index, 1, QTableWidgetItem(task.name))
        
        # 设置类型
        self.data_table.setItem(row_index, 2, QTableWidgetItem(task.task_type))
        
        # 设置Cron表达式
        self.data_table.setItem(row_index, 3, QTableWidgetItem(task.cron_expression))
        
        # 设置状态
        status = tr("启用") if task.enabled else tr("禁用")
        status_item = QTableWidgetItem(status)
        # 设置不同状态的颜色
        if task.enabled:
            status_item.setForeground(Qt.green)
        else:
            status_item.setForeground(Qt.red)
        self.data_table.setItem(row_index, 4, status_item)
        
        # 设置创建时间
        time_text = task.created_at.strftime("%Y-%m-%d %H:%M:%S")
        self.data_table.setItem(row_index, 5, QTableWidgetItem(time_text))
        
        # 添加操作按钮
        button_widget = self._create_table_buttons(task)
        self.data_table.setCellWidget(row_index, 6, button_widget)
        
        # 设置行高
        self.data_table.setRowHeight(row_index, BasePageConstants.ROW_HEIGHT)
    
    def _create_table_buttons(self, task):
        """创建表格操作按钮"""
        # 编辑按钮
        edit_button = PushButton(tr("编辑"))
        edit_button.setFixedWidth(60)
        edit_button.setFixedHeight(30)
        edit_button.clicked.connect(lambda checked, t=task: self._on_edit_item(t))
        
        # 删除按钮
        delete_button = PushButton(tr("删除"))
        delete_button.setFixedWidth(60)
        delete_button.setFixedHeight(30)
        delete_button.clicked.connect(lambda checked, t=task: self._on_delete_item(t))
        
        # 启用/禁用按钮
        toggle_button = PushButton(tr("禁用") if task.enabled else tr("启用"))
        toggle_button.setFixedWidth(60)
        toggle_button.setFixedHeight(30)
        # 设置按钮颜色
        if task.enabled:
            toggle_button.setStyleSheet("background-color: #FF6B6B; color: white;")
        else:
            toggle_button.setStyleSheet("background-color: #4ECDC4; color: white;")
        toggle_button.clicked.connect(lambda checked, t=task: self._on_toggle_task_enabled(t))
        
        # 创建按钮容器
        button_widget = QWidget()
        button_layout = QHBoxLayout(button_widget)
        button_layout.setContentsMargins(5, 5, 5, 5)
        button_layout.setSpacing(10)
        button_layout.setAlignment(Qt.AlignCenter)
        button_layout.addWidget(edit_button)
        button_layout.addWidget(delete_button)
        button_layout.addWidget(toggle_button)
        
        return button_widget
    
    def _on_item_checkbox_changed(self, item_id, state):
        """单个复选框状态改变事件"""
        if state == Qt.Checked:
            self.selected_items.add(item_id)
        else:
            self.selected_items.discard(item_id)
        
        # 更新全选复选框状态
        self._update_select_all_checkbox()
        
        # 更新批量删除按钮状态
        self.batch_delete_button.setEnabled(len(self.selected_items) > 0)
    
    def _on_edit_item(self, task):
        """编辑项目按钮点击事件"""
        dialog = TaskEditDialog(self, task)
        
        if dialog.exec_():
            self._load_data()
            logger.info_db("task", f"{tr('编辑任务成功')}: {task.name}")
    
    def _on_delete_item(self, task):
        """删除项目按钮点击事件"""
        if self._show_confirm_dialog(
            tr("删除确认"), 
            f"{tr('确定要删除任务')} '{task.name}' {tr('吗？')}"
        ):
            self._execute_item_delete(task)
    
    def _execute_item_delete(self, task):
        """执行项目删除操作"""
        try:
            db_manager = DatabaseManager.get_instance()
            db_manager.task_dao.delete(task.id)
            
            # 重新加载数据列表
            self._load_data()
            
            logger.info_db("task", f"{tr('删除任务成功')}: {task.name}")
        except Exception as e:
            self._show_message_box(
                tr("错误"), 
                f"{tr('删除任务失败')}: {e}"
            )
            logger.error_db("task", f"{tr('删除任务失败')}: {e}")
    
    def _on_toggle_task_enabled(self, task):
        """切换任务启用/禁用状态按钮点击事件"""
        try:
            # 获取数据库连接
            db_manager = DatabaseManager.get_instance()
            
            # 切换任务启用状态
            new_enabled = not task.enabled
            db_manager.task_dao.update(task.id, enabled=new_enabled)
            
            # 记录日志
            logger.info_db("task", f"{tr('任务')} '{task.name}' {tr('启用') if new_enabled else tr('禁用')}{tr('成功')}")
            
            # 通知任务调度器更新任务
            from src.core.task_scheduler import TaskScheduler
            scheduler = TaskScheduler()
            updated_task = db_manager.task_dao.get_by_id(task.id)
            scheduler.update_task(updated_task)
            
            # 重新加载数据列表
            self._load_data()
        except Exception as e:
            logger.error_db("task", f"{tr('切换任务状态失败')}: {e}")
            # 显示错误消息
            self._show_message_box(tr("错误"), f"{tr('切换任务状态失败')}: {e}")
    
    def _on_batch_delete(self):
        """批量删除按钮点击事件"""
        if not self.selected_items:
            self._show_message_box(tr("提示"), tr("请选择要删除的任务"))
            return
        
        # 确认删除
        if self._show_confirm_dialog(
            tr("批量删除确认"), 
            f"{tr('确定要删除选中的')} {len(self.selected_items)} {tr('个任务吗？')}"
        ):
            self._execute_batch_delete()
    
    def _execute_batch_delete(self):
        """执行批量删除操作"""
        try:
            db_manager = DatabaseManager.get_instance()
            deleted_count = 0
            error_count = 0
            
            for task_id in list(self.selected_items):  # 使用list副本避免修改集合
                try:
                    db_manager.task_dao.delete(task_id)
                    deleted_count += 1
                except Exception as e:
                    error_count += 1
                    logger.error_db("task", f"{tr('删除任务失败')}: {e}")
            
            # 清空选择
            self.selected_items.clear()
            
            # 重新加载数据
            self._load_data()
            
            # 显示结果
            if error_count == 0:
                self._show_message_box(
                    tr("成功"), 
                    f"{tr('成功删除')} {deleted_count} {tr('个任务')}"
                )
            else:
                self._show_message_box(
                    tr("部分成功"), 
                    f"{tr('成功删除')} {deleted_count} {tr('个任务，')} {error_count} {tr('个删除失败')}",
                    "warning"
                )
            
            logger.info_db("task", f"{tr('批量删除任务完成')}: 成功 {deleted_count} 个，失败 {error_count} 个")
            
        except Exception as e:
            logger.error_db("task", f"{tr('批量删除任务失败')}: {e}")
            self._show_message_box(tr("错误"), f"{tr('批量删除失败')}: {e}")