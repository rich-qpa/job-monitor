#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
任务编辑对话框 - 重构版本
使用策略模式简化任务类型处理
"""

from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QTextOption
from PyQt5.QtWidgets import QVBoxLayout, QFormLayout, QHBoxLayout, QLabel, QGroupBox
from qfluentwidgets import (
    CardWidget, TitleLabel, SubtitleLabel, CaptionLabel, PushButton,
    PrimaryPushButton, LineEdit, ComboBox, SpinBox, 
    CheckBox, DatePicker, ZhDatePicker, PlainTextEdit,
    setFont
)

import json
from datetime import datetime
from src.database.db_manager import DatabaseManager
from src.core.task_scheduler import TaskScheduler
from src.core.task_config_strategy import TaskConfigManager
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box
from src.ui.dialogs.base_edit_dialog import BaseEditDialog
from src.ui.components.ui_factory import ComponentFactory, FormLayoutFactory


class TaskEditDialog(BaseEditDialog):
    """
    任务编辑对话框
    使用策略模式管理不同任务类型的配置
    """
    
    def __init__(self, parent=None, task=None, category_name=None):
        """
        初始化任务编辑对话框
        
        Args:
            parent: 父窗口
            task: 要编辑的任务对象，None表示添加新任务
            category_name: 任务分类名称，添加新任务时使用
        """
        super().__init__(parent, "任务", task, category_name)
        
        # 保存任务对象引用
        self.task = task
        
        # 初始化配置管理器
        self.config_manager = TaskConfigManager()
        
        # 设置对话框大小
        self.resize(750, 800)
        self.setMinimumSize(650, 700)
    
    def _init_specific_ui(self):
        """初始化具体UI"""
        # 页面标题
        if self.item:
            title = TitleLabel(tr("编辑定时任务"))
            desc = SubtitleLabel(tr("修改定时监控任务配置"))
        else:
            title = TitleLabel(tr("添加定时任务"))
            desc = SubtitleLabel(tr("配置新的定时监控任务"))
        self.scroll_layout.addWidget(title)
        self.scroll_layout.addWidget(desc)
        
        # 任务基本信息卡片
        self._create_basic_info_card()
        
        # 任务配置卡片
        self._create_config_card()
        
        # 时间范围卡片
        self._create_time_range_card()
        
        # 设置字体
        setFont(desc, 14, 50)
        
        # 初始显示第一个任务类型的配置
        self._on_task_type_changed(0)
    
    def _create_basic_info_card(self):
        """创建基本信息卡片"""
        self.basic_info_card = CardWidget()
        self.basic_info_layout = QFormLayout(self.basic_info_card)
        self.basic_info_layout.setContentsMargins(20, 20, 20, 20)
        self.basic_info_layout.setSpacing(18)
        self.basic_info_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 任务名称
        self.name_edit = ComponentFactory.create_line_edit(tr("请输入任务名称"), 300)
        name_label, _ = FormLayoutFactory.create_labeled_input(tr("任务名称"), "", 300)
        self.basic_info_layout.addRow(name_label, self.name_edit)
        
        # 任务描述
        self.description_edit = PlainTextEdit()
        self.description_edit.setPlaceholderText(tr("请输入任务描述（可选）"))
        self.description_edit.setMinimumHeight(80)
        self.description_edit.setWordWrapMode(QTextOption.WordWrap)
        self.description_edit.setTabStopDistance(20)
        desc_label, _ = FormLayoutFactory.create_labeled_input(tr("任务描述"), "", 300)
        self.basic_info_layout.addRow(desc_label, self.description_edit)
        
        # 任务类型
        task_types = self.config_manager.get_all_task_types()
        self.type_combo = ComponentFactory.create_combo_box(task_types, 150)
        self.type_combo.currentIndexChanged.connect(self._on_task_type_changed)
        type_label, _ = FormLayoutFactory.create_labeled_combo_box(tr("任务类型"), task_types, 150)
        self.basic_info_layout.addRow(type_label, self.type_combo)
        
        # Cron表达式
        self.cron_edit = ComponentFactory.create_line_edit(tr("例如: */5 * * * *"), 200)
        cron_label, _ = FormLayoutFactory.create_labeled_input(tr("Cron表达式"), "", 200)
        self.basic_info_layout.addRow(cron_label, self.cron_edit)
        
        # 失败重试次数
        self.retry_spin = ComponentFactory.create_spin_box(0, 10, 0, 120)
        retry_label, _ = FormLayoutFactory.create_labeled_input(tr("失败重试次数"), "", 120)
        self.basic_info_layout.addRow(retry_label, self.retry_spin)
        
        # 启用任务
        self.enabled_check = ComponentFactory.create_checkbox("", True)
        enabled_label, _ = FormLayoutFactory.create_labeled_input(tr("启用任务"), "", 100)
        self.basic_info_layout.addRow(enabled_label, self.enabled_check)
        
        self.scroll_layout.addWidget(self.basic_info_card)
    
    def _create_config_card(self):
        """创建配置卡片"""
        self.config_card = CardWidget()
        self.config_layout = QVBoxLayout(self.config_card)
        self.config_layout.setContentsMargins(20, 20, 20, 20)
        self.config_layout.setSpacing(18)
        self.config_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 配置标题
        self.config_caption = SubtitleLabel(tr("任务配置"))
        self.config_layout.addWidget(self.config_caption)
        
        # 创建所有配置UI并添加到布局
        self.config_uis = self.config_manager.create_all_config_uis(self.config_card)
        for config_ui in self.config_uis.values():
            self.config_layout.addWidget(config_ui)
        
        self.scroll_layout.addWidget(self.config_card)
    
    def _create_time_range_card(self):
        """创建时间范围卡片"""
        self.time_range_card = CardWidget()
        self.time_range_layout = QFormLayout(self.time_range_card)
        self.time_range_layout.setContentsMargins(20, 20, 20, 20)
        self.time_range_layout.setSpacing(18)
        self.time_range_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 时间范围标题
        time_range_title = SubtitleLabel(tr("时间范围"))
        self.time_range_layout.addRow(time_range_title)
        
        # 开始时间（可选）
        self.start_time_edit = ZhDatePicker()
        start_time_label, _ = FormLayoutFactory.create_labeled_input(tr("开始时间（可选）"), "", 200)
        self.time_range_layout.addRow(start_time_label, self.start_time_edit)
        
        # 结束时间（可选）
        self.end_time_edit = ZhDatePicker()
        end_time_label, _ = FormLayoutFactory.create_labeled_input(tr("结束时间（可选）"), "", 200)
        self.time_range_layout.addRow(end_time_label, self.end_time_edit)
        
        self.scroll_layout.addWidget(self.time_range_card)
    
    def _on_task_type_changed(self, index):
        """
        任务类型变化时的处理
        
        Args:
            index: 选中的任务类型索引
        """
        # 获取当前选中的任务类型
        task_type = self.type_combo.currentText()
        
        # 隐藏所有配置
        for strategy in self.config_manager.strategies.values():
            strategy.hide_config()
        
        # 显示选中的配置
        if self.config_manager.set_current_strategy(task_type):
            self.config_manager.get_current_strategy().show_config()
            self.config_caption.setText(f"{task_type}{tr('配置')}")
    
    def _validate_input(self):
        """验证输入数据"""
        # 验证任务名称
        if not self.validate_required_field(self.name_edit, "任务名称"):
            return False
        
        # 验证Cron表达式
        cron_expression = self.cron_edit.text().strip()
        if not cron_expression:
            create_message_box(tr("警告"), tr("请输入Cron表达式"), self, "warning")
            self.cron_edit.setFocus()
            return False
        
        # 检查Cron表达式是否为标准的5字段格式
        cron_fields = cron_expression.split()
        if len(cron_fields) != 5:
            create_message_box(tr("警告"), tr("Cron表达式格式错误，请输入标准的5字段格式（例如: */5 * * * *）"), self, "warning")
            self.cron_edit.setFocus()
            return False
        
        # 验证当前任务类型的配置
        current_strategy = self.config_manager.get_current_strategy()
        if current_strategy:
            error_msg = current_strategy.validate_config()
            if error_msg:
                create_message_box(tr("警告"), error_msg, self, "warning")
                return False
        
        return True
    
    def _collect_data(self):
        """收集表单数据"""
        task_type = self.type_combo.currentText()
        
        # 获取当前策略的配置数据
        config = {}
        current_strategy = self.config_manager.get_current_strategy()
        if current_strategy:
            config = current_strategy.get_config_data()
        
        # 构建任务数据
        start_date = self.start_time_edit.getDate()
        end_date = self.end_time_edit.getDate()
        
        # 创建 QDateTime 对象并设置时间为当前时间
        start_dt = QDateTime(start_date)
        start_dt.setTime(QDateTime.currentDateTime().time())
        
        end_dt = QDateTime(end_date)
        end_dt.setTime(QDateTime.currentDateTime().time())
        
        # 对于新任务，默认不设置开始时间和结束时间
        # 对于编辑任务，如果原来有开始时间或结束时间，或者用户修改了默认日期，则使用
        start_time_str = ""
        end_time_str = ""
        
        if self.item:
            # 编辑任务
            if self.item.start_time or self.item.end_time:
                start_time_str = start_dt.toString("yyyy-MM-dd HH:mm:ss")
                end_time_str = end_dt.toString("yyyy-MM-dd HH:mm:ss")
        
        return {
            "name": self.name_edit.text(),
            "description": self.description_edit.toPlainText(),
            "type": task_type,
            "cron_expression": self.cron_edit.text(),
            "config": json.dumps(config),
            "retry_count": self.retry_spin.value(),
            "enabled": self.enabled_check.isChecked(),
            "start_time": start_time_str,
            "end_time": end_time_str
        }
    
    def _save_data(self, data):
        """保存数据"""
        # 转换日期时间字符串为 datetime 对象
        start_time = None
        if data["start_time"]:
            start_time = datetime.strptime(data["start_time"], "%Y-%m-%d %H:%M:%S")
        
        end_time = None
        if data["end_time"]:
            end_time = datetime.strptime(data["end_time"], "%Y-%m-%d %H:%M:%S")
        
        db_manager = DatabaseManager.get_instance()
        
        if self.item:
            # 编辑现有任务
            updated_task = db_manager.task_dao.update(
                self.item.id,
                name=data["name"],
                description=data["description"],
                task_type=data["type"],
                cron_expression=data["cron_expression"],
                config=data["config"],
                retry_count=data["retry_count"],
                enabled=data["enabled"],
                start_time=start_time,
                end_time=end_time
            )
            
            # 提交所有更改
            db_manager.commit()
            
            # 记录日志
            logger.info("task", f"更新定时任务: {data['name']}")
            
            # 通知任务调度器更新任务
            scheduler = TaskScheduler()
            scheduler.update_task(updated_task)
            
        else:
            # 创建新任务
            task = db_manager.task_dao.create(
                name=data["name"],
                description=data["description"],
                category_name=self.category_name,
                task_type=data["type"],
                cron_expression=data["cron_expression"],
                config=data["config"],
                retry_count=data["retry_count"],
                enabled=data["enabled"],
                start_time=start_time,
                end_time=end_time
            )
            
            # 提交所有更改
            db_manager.commit()
            
            # 记录日志
            logger.info("task", f"创建新的定时任务: {data['name']}")
            
            # 通知任务调度器添加新任务
            scheduler = TaskScheduler()
            scheduler.add_task(task)
    
    def _load_item_data(self):
        """加载编辑对象的数据"""
        # 基本信息
        self.name_edit.setText(self.item.name)
        self.description_edit.setPlainText(self.item.description)
        self.type_combo.setCurrentText(self.item.task_type)
        self.cron_edit.setText(self.item.cron_expression)
        self.retry_spin.setValue(self.item.retry_count)
        self.enabled_check.setChecked(self.item.enabled)
        
        # 配置信息
        config = json.loads(self.item.config)
        current_strategy = self.config_manager.get_strategy(self.item.task_type)
        if current_strategy:
            current_strategy.set_config_data(config)
        
        # 时间范围
        if self.item.start_time:
            start_date = QDate.fromString(self.item.start_time.strftime("%Y-%m-%d"), "yyyy-MM-dd")
            self.start_time_edit.setDate(start_date)
        
        if self.item.end_time:
            end_date = QDate.fromString(self.item.end_time.strftime("%Y-%m-%d"), "yyyy-MM-dd")
            self.end_time_edit.setDate(end_date)