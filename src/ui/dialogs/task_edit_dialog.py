#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
任务编辑对话框
用于添加和编辑定时任务
"""

from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QTextOption
from PyQt5.QtWidgets import (
    QVBoxLayout, QFormLayout, QHBoxLayout,
    QLabel, QTableWidgetItem, QHeaderView, QScrollArea, QWidget, QGroupBox
)
from qfluentwidgets import (
    CardWidget, TitleLabel, SubtitleLabel, CaptionLabel, PushButton,
    PrimaryPushButton, LineEdit, ComboBox, SpinBox, 
    CheckBox, DatePicker, ZhDatePicker, TableWidget, PlainTextEdit,
    setFont
)

import json
from datetime import datetime
from src.database.db_manager import DatabaseManager
from src.utils.logger import logger
from src.core.task_scheduler import TaskScheduler
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box
from src.ui.dialogs.base_edit_dialog import BaseEditDialog


class TaskEditDialog(BaseEditDialog):
    """
    任务编辑对话框
    用于添加和编辑定时任务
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
        
        # 初始显示IP检测配置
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
        self.name_edit = LineEdit()
        self.name_edit.setPlaceholderText(tr("请输入任务名称"))
        name_label = CaptionLabel(tr("任务名称"))
        self.basic_info_layout.addRow(name_label, self.name_edit)
        
        # 任务描述
        self.description_edit = PlainTextEdit()
        self.description_edit.setPlaceholderText(tr("请输入任务描述（可选）"))
        self.description_edit.setMinimumHeight(80)
        self.description_edit.setWordWrapMode(QTextOption.WordWrap)
        self.description_edit.setTabStopDistance(20)
        desc_label = CaptionLabel(tr("任务描述"))
        self.basic_info_layout.addRow(desc_label, self.description_edit)
        
        # 任务类型
        self.type_combo = ComboBox()
        self.type_combo.addItems([tr("IP检测"), tr("IPort检测"), tr("执行脚本")])
        self.type_combo.currentIndexChanged.connect(self._on_task_type_changed)
        type_label = CaptionLabel(tr("任务类型"))
        self.basic_info_layout.addRow(type_label, self.type_combo)
        
        # Cron表达式
        self.cron_edit = LineEdit()
        self.cron_edit.setPlaceholderText(tr("例如: */5 * * * *"))
        cron_label = CaptionLabel(tr("Cron表达式"))
        self.basic_info_layout.addRow(cron_label, self.cron_edit)
        
        # 失败重试次数
        self.retry_spin = SpinBox()
        self.retry_spin.setRange(0, 10)
        self.retry_spin.setValue(0)
        retry_label = CaptionLabel(tr("失败重试次数"))
        self.basic_info_layout.addRow(retry_label, self.retry_spin)
        
        # 启用任务
        self.enabled_check = CheckBox()
        self.enabled_check.setChecked(True)
        enabled_label = CaptionLabel(tr("启用任务"))
        self.basic_info_layout.addRow(enabled_label, self.enabled_check)
        
        self.scroll_layout.addWidget(self.basic_info_card)
        
        # 设置控件字体
        setFont(self.name_edit, 14, 50)
        setFont(self.type_combo, 14, 50)
        setFont(self.cron_edit, 14, 50)
        setFont(self.retry_spin, 14, 50)
        setFont(self.enabled_check, 14, 50)
    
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
        
        # IP检测配置
        self._create_ip_config_group()
        
        # IPort检测配置
        self._create_iport_config_group()
        
        # 执行脚本配置
        self._create_script_config_group()
        
        self.scroll_layout.addWidget(self.config_card)
    
    def _create_ip_config_group(self):
        """创建IP检测配置组"""
        self.ip_config_group = QGroupBox(tr("IP检测配置"))
        self.ip_config_layout = QFormLayout(self.ip_config_group)
        
        self.ip_edit = LineEdit()
        self.ip_edit.setPlaceholderText(tr("例如: 192.168.1.1"))
        ip_label = CaptionLabel(tr("IP地址"))
        self.ip_config_layout.addRow(ip_label, self.ip_edit)
        
        self.ip_max_delay_spin = SpinBox()
        self.ip_max_delay_spin.setRange(100, 5000)
        self.ip_max_delay_spin.setValue(1000)
        delay_label = CaptionLabel(tr("最大延迟(毫秒)"))
        self.ip_config_layout.addRow(delay_label, self.ip_max_delay_spin)
        
        self.config_layout.addWidget(self.ip_config_group)
        
        # 设置控件字体
        setFont(self.ip_edit, 14, 50)
        setFont(self.ip_max_delay_spin, 14, 50)
    
    def _create_iport_config_group(self):
        """创建IPort检测配置组"""
        self.iport_config_group = QGroupBox(tr("IPort检测配置"))
        self.iport_config_layout = QFormLayout(self.iport_config_group)
        
        self.iport_ip_edit = LineEdit()
        self.iport_ip_edit.setPlaceholderText(tr("例如: 192.168.1.1"))
        iport_ip_label = CaptionLabel(tr("IP地址"))
        self.iport_config_layout.addRow(iport_ip_label, self.iport_ip_edit)
        
        self.port_spin = SpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(80)
        port_label = CaptionLabel(tr("端口号"))
        self.iport_config_layout.addRow(port_label, self.port_spin)
        
        self.iport_max_delay_spin = SpinBox()
        self.iport_max_delay_spin.setRange(100, 5000)
        self.iport_max_delay_spin.setValue(1000)
        iport_delay_label = CaptionLabel(tr("最大延迟(毫秒)"))
        self.iport_config_layout.addRow(iport_delay_label, self.iport_max_delay_spin)
        
        self.config_layout.addWidget(self.iport_config_group)
        
        # 设置控件字体
        setFont(self.iport_ip_edit, 14, 50)
        setFont(self.port_spin, 14, 50)
        setFont(self.iport_max_delay_spin, 14, 50)
    
    def _create_script_config_group(self):
        """创建执行脚本配置组"""
        self.script_config_group = QGroupBox(tr("执行脚本配置"))
        self.script_config_layout = QVBoxLayout(self.script_config_group)
        
        # 脚本方法名输入框
        self.method_name_edit = LineEdit()
        self.method_name_edit.setPlaceholderText(tr("可选，要执行的方法名"))
        method_name_label = CaptionLabel(tr("方法名"))
        self.script_config_layout.addWidget(method_name_label)
        self.script_config_layout.addWidget(self.method_name_edit)
        
        # 使用PlainTextEdit作为脚本编辑器
        self.script_edit = PlainTextEdit()
        self.script_edit.setPlaceholderText(tr("请输入Python脚本"))
        self.script_edit.setMinimumHeight(150)
        self.script_edit.setWordWrapMode(QTextOption.WordWrap)
        self.script_edit.setTabStopDistance(20)
        script_content_label = CaptionLabel(tr("脚本内容"))
        self.script_config_layout.addWidget(script_content_label)
        self.script_config_layout.addWidget(self.script_edit)
        
        self.config_layout.addWidget(self.script_config_group)
        
        # 设置控件字体
        setFont(self.script_edit, 14, 50)
    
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
        start_time_label = CaptionLabel(tr("开始时间（可选）"))
        self.time_range_layout.addRow(start_time_label, self.start_time_edit)
        
        # 结束时间（可选）
        self.end_time_edit = ZhDatePicker()
        end_time_label = CaptionLabel(tr("结束时间（可选）"))
        self.time_range_layout.addRow(end_time_label, self.end_time_edit)
        
        self.scroll_layout.addWidget(self.time_range_card)
        
        # 设置控件字体
        setFont(self.start_time_edit, 14, 50)
        setFont(self.end_time_edit, 14, 50)
    
    def _on_task_type_changed(self, index):
        """
        任务类型变化时的处理
        
        Args:
            index: 选中的任务类型索引
        """
        # 隐藏所有配置组
        self.ip_config_group.hide()
        self.iport_config_group.hide()
        self.script_config_group.hide()
        
        # 根据选中的任务类型显示对应的配置组和更新标题
        if index == 0:  # IP检测
            self.ip_config_group.show()
            self.config_caption.setText(tr("IP检测配置"))
        elif index == 1:  # IPort检测
            self.iport_config_group.show()
            self.config_caption.setText(tr("IPort检测配置"))
        elif index == 2:  # 执行脚本
            self.script_config_group.show()
            self.config_caption.setText(tr("执行脚本配置"))
    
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
        
        # 根据任务类型验证特定字段
        task_type = self.type_combo.currentText()
        if task_type == "IP检测":
            if not self.validate_required_field(self.ip_edit, "IP地址"):
                return False
            if not self.validate_ip_address(self.ip_edit.text().strip()):
                return False
        elif task_type == "IPort检测":
            if not self.validate_required_field(self.iport_ip_edit, "IP地址"):
                return False
            if not self.validate_ip_address(self.iport_ip_edit.text().strip()):
                return False
        elif task_type == "执行脚本":
            if not self.validate_required_field(self.script_edit, "Python脚本"):
                return False
        
        return True
    
    def _collect_data(self):
        """收集表单数据"""
        task_type = self.type_combo.currentText()
        
        # 根据任务类型构建配置
        config = {}
        if task_type == "IP检测":
            config = {
                "ip": self.ip_edit.text(),
                "max_delay": self.ip_max_delay_spin.value()
            }
        elif task_type == "IPort检测":
            config = {
                "ip": self.iport_ip_edit.text(),
                "port": self.port_spin.value(),
                "max_delay": self.iport_max_delay_spin.value()
            }
        elif task_type == "执行脚本":
            config = {
                "script": self.script_edit.toPlainText(),
                "method_name": self.method_name_edit.text().strip()
            }
        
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
        if self.item.task_type == "IP检测":
            self.ip_edit.setText(config.get("ip", ""))
            self.ip_max_delay_spin.setValue(config.get("max_delay", 1000))
        elif self.item.task_type == "IPort检测":
            self.iport_ip_edit.setText(config.get("ip", ""))
            self.port_spin.setValue(config.get("port", 80))
            self.iport_max_delay_spin.setValue(config.get("max_delay", 1000))
        elif self.item.task_type == "执行脚本":
            self.method_name_edit.setText(config.get("method_name", ""))
            self.script_edit.setPlainText(config.get("script", ""))
        
        # 时间范围
        if self.item.start_time:
            start_date = QDate.fromString(self.item.start_time.strftime("%Y-%m-%d"), "yyyy-MM-dd")
            self.start_time_edit.setDate(start_date)
        
        if self.item.end_time:
            end_date = QDate.fromString(self.item.end_time.strftime("%Y-%m-%d"), "yyyy-MM-dd")
            self.end_time_edit.setDate(end_date)