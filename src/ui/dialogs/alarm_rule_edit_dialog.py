#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警规则编辑对话框
用于添加和编辑报警规则
"""

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QTextOption
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QHBoxLayout,
    QLabel, QTableWidgetItem, QHeaderView, QScrollArea, QWidget,
    QListWidget, QListWidgetItem
)
from qfluentwidgets import MessageBox
from src.database.db_manager import DatabaseManager
from qfluentwidgets import (
    CardWidget, TitleLabel, SubtitleLabel, CaptionLabel, PushButton,
    PrimaryPushButton, LineEdit, ComboBox, CheckBox, TableWidget,
    setFont
)

import json
from datetime import datetime
from src.database.db_manager import DatabaseManager
from src.utils.logger import logger
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box


class AlarmRuleEditDialog(QDialog):
    """
    报警规则编辑对话框
    用于添加和编辑报警规则
    """
    
    def __init__(self, parent=None, rule=None, category_name=None):
        """
        初始化报警规则编辑对话框
        
        Args:
            parent: 父窗口
            rule: 要编辑的报警规则对象，None表示添加新规则
            category_name: 报警规则分类名称，添加新规则时使用
        """
        super().__init__(parent)
        
        # 报警规则对象
        self.rule = rule
        self.category_name = category_name
        
        # 获取数据库管理器实例
        self.db_manager = DatabaseManager.get_instance()
        
        # 设置窗口标题
        if self.rule:
            self.setWindowTitle(tr("编辑报警规则"))
        else:
            self.setWindowTitle(tr("添加报警规则"))
        
        self.resize(700, 600)
        self.setMinimumSize(600, 500)
        
        # 设置对话框样式
        self.setStyleSheet("""QDialog {
            background-color: #f3f3f3;
        }
        """)
        
        # 设置布局
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(25)
        
        # 初始化UI组件
        self._init_ui()
        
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
        if self.rule:
            self.title = TitleLabel(tr("编辑报警规则"))
            self.desc = SubtitleLabel(tr("修改报警规则配置"))
        else:
            self.title = TitleLabel(tr("添加报警规则"))
            self.desc = SubtitleLabel(tr("配置新的报警规则"))
        self.scroll_layout.addWidget(self.title)
        self.scroll_layout.addWidget(self.desc)
        
        # 基本信息卡片
        self.basic_info_card = CardWidget()
        self.basic_info_layout = QFormLayout(self.basic_info_card)
        self.basic_info_layout.setContentsMargins(20, 20, 20, 20)
        self.basic_info_layout.setSpacing(18)
        self.basic_info_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 规则名称
        self.name_edit = LineEdit()
        self.name_edit.setPlaceholderText(tr("请输入报警规则名称"))
        self.name_label = CaptionLabel(tr("规则名称"))
        self.basic_info_layout.addRow(self.name_label, self.name_edit)
        
        # 规则描述
        from qfluentwidgets import PlainTextEdit
        self.description_edit = PlainTextEdit()
        self.description_edit.setPlaceholderText(tr("请输入规则描述（可选）"))
        self.description_edit.setMinimumHeight(80)
        self.description_edit.setWordWrapMode(QTextOption.WordWrap)
        self.description_edit.setTabStopDistance(20)
        self.desc_label = CaptionLabel(tr("规则描述"))
        self.basic_info_layout.addRow(self.desc_label, self.description_edit)
        
        # 关联任务
        self.task_combo = ComboBox()
        self.task_combo.addItem(tr("无"))
        # 加载现有任务
        self._load_tasks()
        self.task_label = CaptionLabel(tr("关联任务"))
        self.basic_info_layout.addRow(self.task_label, self.task_combo)
        
        # 关联通知（支持多选）
        from qfluentwidgets import ListWidget
        
        # 使用QFluentWidgets的ListWidget组件实现多选功能
        self.notification_list = ListWidget()
        self.notification_list.setSelectionMode(QListWidget.MultiSelection)
        self.notification_list.setMaximumHeight(120)
        
        # 加载现有通知
        self._load_notifications()
        
        self.notification_label = CaptionLabel(tr("关联通知"))
        self.basic_info_layout.addRow(self.notification_label, self.notification_list)
        
        # 抑制类型
        self.suppression_type_combo = ComboBox()
        self.suppression_type_combo.addItems([tr("重复报警"), tr("自动抑制")])
        self.suppression_type_label = CaptionLabel(tr("抑制类型"))
        self.basic_info_layout.addRow(self.suppression_type_label, self.suppression_type_combo)
        
        # 抑制状态
        self.suppressed_check = CheckBox()
        self.suppressed_check.setChecked(False)
        self.suppressed_label = CaptionLabel(tr("抑制状态"))
        self.basic_info_layout.addRow(self.suppressed_label, self.suppressed_check)
        
        self.scroll_layout.addWidget(self.basic_info_card)
        
        # 规则变量卡片
        self.variables_card = CardWidget()
        self.variables_layout = QVBoxLayout(self.variables_card)
        self.variables_layout.setContentsMargins(20, 20, 20, 20)
        self.variables_layout.setSpacing(18)
        self.variables_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 卡片标题
        self.variables_title = CaptionLabel(tr("规则变量"))
        self.variables_layout.addWidget(self.variables_title)
        
        # 变量表格
        self.variables_table = TableWidget()
        self.variables_table.setColumnCount(2)
        self.variables_table.setHorizontalHeaderLabels([tr("变量名"), tr("变量值")])
        self.variables_table.setRowCount(0)
        # 设置表格可以编辑
        self.variables_table.setEditTriggers(TableWidget.DoubleClicked | TableWidget.SelectedClicked)
        # 设置单元格选择模式
        self.variables_table.setSelectionBehavior(TableWidget.SelectItems)
        # 设置表格最小高度
        self.variables_table.setMinimumHeight(200)
        # 设置行高度
        self.variables_table.setRowHeight(0, 40)
        # 设置列宽和拉伸策略
        self.variables_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.variables_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        # 设置垂直滚动条策略
        self.variables_table.setVerticalScrollMode(TableWidget.ScrollPerPixel)
        # 设置垂直表头不可见
        self.variables_table.verticalHeader().setVisible(False)
        
        # 添加初始行
        for i in range(2):
            self._add_variable_row()
            self.variables_table.setRowHeight(i, 40)
        
        self.variables_layout.addWidget(self.variables_table)
        
        # 变量操作按钮
        self.vars_button_layout = QHBoxLayout()
        self.vars_button_layout.setSpacing(12)
        
        self.add_var_button = PushButton(tr("添加变量行"))
        self.add_var_button.clicked.connect(self._add_variable_row)
        self.vars_button_layout.addWidget(self.add_var_button)
        
        self.remove_var_button = PushButton(tr("删除变量行"))
        self.remove_var_button.clicked.connect(self._remove_variable_row)
        self.vars_button_layout.addWidget(self.remove_var_button)
        
        self.vars_button_layout.addStretch()
        self.variables_layout.addLayout(self.vars_button_layout)
        
        self.scroll_layout.addWidget(self.variables_card)
        
        # 条件组卡片
        self.condition_card = CardWidget()
        self.condition_layout = QVBoxLayout(self.condition_card)
        self.condition_layout.setContentsMargins(20, 20, 20, 20)
        self.condition_layout.setSpacing(18)
        self.condition_card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        
        # 卡片标题
        self.condition_title = SubtitleLabel(tr("条件组"))
        self.condition_layout.addWidget(self.condition_title)
        
        # 条件组描述
        self.condition_desc = QLabel(tr("配置报警规则的条件组，支持组内和组间的逻辑关系"))
        self.condition_desc.setStyleSheet("font-size: 14px; color: #666;")
        self.condition_desc.setWordWrap(True)
        self.condition_layout.addWidget(self.condition_desc)
        
        # 组间连接器和条件组操作按钮放在同一行
        self.group_connector_and_buttons_layout = QHBoxLayout()
        self.group_connector_and_buttons_layout.setSpacing(12)
        
        # 组间逻辑关系
        self.group_connector_label = CaptionLabel(tr("组间逻辑关系："))
        self.group_connector_combo = ComboBox()
        self.group_connector_combo.addItems(["AND", "OR"])
        self.group_connector_combo.setCurrentIndex(0)
        self.group_connector_and_buttons_layout.addWidget(self.group_connector_label)
        self.group_connector_and_buttons_layout.addWidget(self.group_connector_combo)
        
        # 添加伸缩项，将添加条件组按钮推到右侧
        self.group_connector_and_buttons_layout.addStretch()
        
        # 添加条件组按钮
        self.add_group_button = PushButton(tr("添加条件组"))
        self.add_group_button.clicked.connect(self._add_condition_group)
        self.group_connector_and_buttons_layout.addWidget(self.add_group_button)
        
        self.condition_layout.addLayout(self.group_connector_and_buttons_layout)
        
        # 条件组容器（用于动态添加条件组）
        self.condition_groups_container = QVBoxLayout()
        self.condition_groups_container.setSpacing(15)
        self.condition_layout.addLayout(self.condition_groups_container)
        
        self.scroll_layout.addWidget(self.condition_card)
        
        # 将内容部件设置到滚动区域
        self.scroll_area.setWidget(self.scroll_content)
        
        # 将滚动区域添加到主布局
        self.layout.addWidget(self.scroll_area)
        
        # 按钮布局
        self.button_layout = QHBoxLayout()
        self.button_layout.setSpacing(12)
        self.button_layout.setAlignment(Qt.AlignRight)
        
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
        setFont(self.task_combo, 14, 50)
        setFont(self.notification_list, 14, 50)
        setFont(self.suppression_type_combo, 14, 50)
        setFont(self.suppressed_check, 14, 50)
        
        # 变量卡片控件
        setFont(self.variables_title, 16, 60)
        setFont(self.variables_table, 14, 50)
        setFont(self.add_var_button, 14, 50)
        setFont(self.remove_var_button, 14, 50)
        
        # 按钮
        setFont(self.cancel_button, 14, 50)
        setFont(self.ok_button, 14, 50)
        
        # 如果是编辑规则，加载现有数据
        if self.rule:
            self._load_rule_data()
            
    def _load_rule_data(self):
        """
        加载报警规则数据到对话框
        """
        # 基本信息
        self.name_edit.setText(self.rule.name)
        self.description_edit.setPlainText(self.rule.description)
        # 设置关联任务
        for i in range(self.task_combo.count()):
            if self.task_combo.itemData(i) == self.rule.task_id:
                self.task_combo.setCurrentIndex(i)
                break
        # 设置关联通知（支持多选）
        from PyQt5.QtCore import QItemSelectionModel
        # 获取报警规则关联的所有通知ID
        notification_ids = self.db_manager.alarm_rule_dao.get_notification_ids(self.rule.id)
        
        # 使用通知ID直接从映射中获取列表项并设置选中状态
        for notification_id in notification_ids:
            if notification_id in self._notification_map:
                self.notification_list.setCurrentItem(self._notification_map[notification_id], QItemSelectionModel.Select | QItemSelectionModel.Rows)
        # 设置抑制类型
        suppression_type_index = 0 if self.rule.suppression_type == "repeat" else 1
        self.suppression_type_combo.setCurrentIndex(suppression_type_index)
        
        # 设置抑制状态
        self.suppressed_check.setChecked(self.rule.suppressed)
        
        # 加载变量
        variables = json.loads(self.rule.variables)
        # 清空变量表格
        self.variables_table.setRowCount(0)
        # 添加变量到表格
        if variables:
            for i, (key, value) in enumerate(variables.items()):
                self.variables_table.insertRow(i)
                self.variables_table.setItem(i, 0, QTableWidgetItem(key))
                self.variables_table.setItem(i, 1, QTableWidgetItem(value))
        
        # 加载条件组
        condition_groups = json.loads(self.rule.condition_groups)
        if condition_groups:
            # 设置组间连接器
            group_connector = condition_groups[0].get("group_connector", "and")
            self.group_connector_combo.setCurrentIndex(0 if group_connector.lower() == "and" else 1)
            
            # 清空现有条件组
            while self.condition_groups_container.count() > 0:
                item = self.condition_groups_container.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # 添加条件组
            for group_data in condition_groups:
                # 添加条件组，不自动添加初始条件
                self._add_condition_group(add_initial_condition=False)
                
                # 获取刚添加的条件组卡片
                group_card = self.condition_groups_container.itemAt(self.condition_groups_container.count() - 1).widget()
                
                # 设置组内运算符
                group_operator = group_data.get("group_operator", "and")
                group_card.group_operator_combo.setCurrentIndex(0 if group_operator.lower() == "and" else 1)
                
                # 添加条件
                conditions = group_data.get("conditions", [])
                for condition_data in conditions:
                    # 添加条件
                    self._add_condition(group_card.conditions_container)
                    
                    # 获取刚添加的条件卡片
                    condition_card = group_card.conditions_container.itemAt(group_card.conditions_container.count() - 1).widget()
                    
                    # 设置表达式
                    expression = condition_data.get("expression", "")
                    condition_card.expression_edit.setText(expression)
                
                # 如果条件组没有条件，添加一个空条件
                if not conditions:
                    self._add_condition(group_card.conditions_container)
    
    def _load_tasks(self):
        """
        加载现有任务到下拉列表
        """
        try:
            db_manager = DatabaseManager.get_instance()
            tasks = db_manager.task_dao.get_all()
            
            for task in tasks:
                # 先添加文本，然后设置对应的data
                self.task_combo.addItem(task.name)
                index = self.task_combo.count() - 1
                self.task_combo.setItemData(index, task.id)
            
            logger.info("alarm", "加载任务列表成功")
        except Exception as e:
            logger.error("alarm", f"加载任务列表失败: {e}")
    
    def _load_notifications(self):
        """
        加载现有通知到列表中，使用QFluentWidgets的ListWidget支持多选
        """
        try:
            db_manager = DatabaseManager.get_instance()
            notifications = db_manager.notification_dao.get_all()
            
            # 清空现有列表
            self.notification_list.clear()
            
            # 保存通知ID与列表项的映射关系，用于后续获取选中的通知ID
            self._notification_map = {}
            
            for notif in notifications:
                # 创建列表项
                item = QListWidgetItem(notif.name)
                item.setData(Qt.UserRole, notif.id)
                self.notification_list.addItem(item)
                # 保存通知ID与列表项的映射关系
                self._notification_map[notif.id] = item
            
            logger.info("alarm", "加载通知列表成功")
        except Exception as e:
            logger.error("alarm", f"加载通知列表失败: {e}")
    

    
    def _add_variable_row(self):
        """
        添加新的变量行
        """
        row = self.variables_table.rowCount()
        self.variables_table.insertRow(row)
        self.variables_table.setItem(row, 0, QTableWidgetItem(""))
        self.variables_table.setItem(row, 1, QTableWidgetItem(""))
    
    def _remove_variable_row(self):
        """
        删除选中的变量行
        """
        selected_rows = self.variables_table.selectedItems()
        if not selected_rows:
            # 显示警告消息
            msg_box = create_message_box(tr("警告"), tr("请先选择要删除的行"), self, "warning")
            msg_box.exec_()
            return
        
        row = selected_rows[0].row()
        self.variables_table.removeRow(row)
    
    def _add_condition_group(self, add_initial_condition=True):
        """
        添加条件组
        
        Args:
            add_initial_condition: 是否添加初始条件，默认为True
        """
        group_index = self.condition_groups_container.count()
        
        # 创建条件组卡片
        group_card = CardWidget()
        group_card.setStyleSheet("""CardWidget {
            border-radius: 6px;
            border: 1px solid #e0e0e0;
        }
        """)
        group_layout = QVBoxLayout(group_card)
        group_layout.setContentsMargins(15, 15, 15, 15)
        group_layout.setSpacing(12)
        
        # 条件组标题和操作
        group_header = QHBoxLayout()
        group_title = CaptionLabel(f"{tr('条件组')} {group_index + 1}")
        
        group_operator_label = CaptionLabel(tr("组内逻辑关系："))
        group_operator_combo = ComboBox()
        group_operator_combo.addItems(["AND", "OR"])
        group_operator_combo.setCurrentIndex(0)
        
        remove_group_button = PushButton(tr("删除组"))
        remove_group_button.setFixedWidth(80)
        remove_group_button.clicked.connect(lambda: self._remove_condition_group(group_card))
        
        group_header.addWidget(group_title)
        group_header.addStretch()
        group_header.addWidget(group_operator_label)
        group_header.addWidget(group_operator_combo)
        group_header.addWidget(remove_group_button)
        group_layout.addLayout(group_header)
        
        # 条件列表标题
        conditions_title = CaptionLabel(tr("条件列表："))
        group_layout.addWidget(conditions_title)
        
        # 条件容器
        conditions_container = QVBoxLayout()
        conditions_container.setSpacing(10)
        group_layout.addLayout(conditions_container)
        
        # 添加条件按钮
        add_condition_button = PushButton(tr("添加条件"))
        add_condition_button.setFixedWidth(100)
        # 使用默认参数解决lambda闭包问题，并忽略clicked信号传递的布尔值参数
        add_condition_button.clicked.connect(lambda checked, container=conditions_container: self._add_condition(container))
        group_layout.addWidget(add_condition_button, alignment=Qt.AlignRight)
        
        # 为条件组添加属性，方便后续获取数据
        group_card.group_operator_combo = group_operator_combo
        group_card.conditions_container = conditions_container
        
        # 添加条件组到容器
        self.condition_groups_container.addWidget(group_card)
        
        # 添加初始条件
        if add_initial_condition:
            self._add_condition(conditions_container)
    
    def _remove_condition_group(self, group_card):
        """
        删除条件组
        
        Args:
            group_card: 要删除的条件组卡片
        """
        # 从布局中移除
        group_card.deleteLater()
    
    def _add_condition(self, conditions_container):
        """
        在条件组中添加条件
        
        Args:
            conditions_container: 条件容器布局
        """
        condition_index = conditions_container.count()
        
        # 创建条件卡片
        condition_card = CardWidget()
        condition_card.setStyleSheet("""CardWidget {
            border-radius: 4px;
            border: 1px solid #f0f0f0;
            background-color: #fafafa;
        }
        """)
        condition_layout = QHBoxLayout(condition_card)
        condition_layout.setContentsMargins(10, 10, 10, 10)
        condition_layout.setSpacing(10)
        
        # 表达式输入框
        expression_label = CaptionLabel(tr("表达式："))
        expression_edit = LineEdit()
        expression_edit.setPlaceholderText(tr("例如：variables.ip == '127.0.0.1' and variables.max_delay > 500"))
        expression_edit.setMinimumWidth(400)
        
        # 删除条件按钮
        remove_condition_button = PushButton(tr("删除"))
        remove_condition_button.setFixedWidth(60)
        remove_condition_button.clicked.connect(lambda: self._remove_condition(conditions_container, condition_card))
        
        condition_layout.addWidget(expression_label)
        condition_layout.addWidget(expression_edit)
        condition_layout.addWidget(remove_condition_button)
        condition_layout.addStretch()
        
        # 为条件卡片添加属性，方便后续获取数据
        condition_card.expression_edit = expression_edit
        
        # 添加条件到容器
        conditions_container.addWidget(condition_card)
    
    def _remove_condition(self, conditions_container, condition_card):
        """
        从条件组中删除条件
        
        Args:
            conditions_container: 条件容器布局
            condition_card: 要删除的条件卡片
        """
        # 从布局中移除
        condition_card.deleteLater()
    
    def _on_accept(self):
        """
        确认按钮点击事件，包含输入验证和数据保存
        """
        # 输入验证
        if not self.name_edit.text().strip():
            # 显示警告消息
            msg_box = create_message_box(tr("警告"), tr("请输入报警规则名称"), self, "warning")
            msg_box.exec_()
            return
        
        # 保存数据到数据库
        try:
            # 获取报警规则数据
            rule_data = self.get_rule_data()
            
            # 获取关联的任务ID和通知ID列表
            task_id = rule_data["task_id"]
            notification_ids = rule_data["notification_ids"]
            
            # 检查是否至少关联了任务或通知
            if not task_id and not notification_ids:
                # 显示警告消息
                msg_box = create_message_box(tr("警告"), tr("请至少关联一个任务或通知"), self, "warning")
                msg_box.exec_()
                return
            
            db_manager = DatabaseManager.get_instance()
            
            if self.rule:
                # 编辑现有规则
                # 更新报警规则基本信息（移除notification_id字段）
                updated_rule = db_manager.alarm_rule_dao.update(
                    self.rule.id,
                    name=rule_data["name"],
                    description=rule_data["description"],
                    task_id=task_id,
                    suppression_type=rule_data["suppression_type"],
                    suppressed=rule_data["suppressed"],
                    variables=rule_data["variables"],
                    condition_groups=rule_data["condition_groups"]
                )
                
                # 更新关联的通知列表
                db_manager.alarm_rule_dao.set_notifications(self.rule.id, notification_ids)
                
                # 提交所有更改
                db_manager.commit()
                
                # 记录日志
                logger.info_db("alarm", f"更新报警规则: {rule_data['name']}")
                
            else:
                # 创建新规则（移除notification_id字段）
                rule = db_manager.alarm_rule_dao.create(
                    name=rule_data["name"],
                    description=rule_data["description"],
                    category_name=self.category_name,
                    task_id=task_id,
                    suppression_type=rule_data["suppression_type"],
                    suppressed=rule_data["suppressed"],
                    variables=rule_data["variables"],
                    condition_groups=rule_data["condition_groups"]
                )
                
                # 设置关联的通知列表
                db_manager.alarm_rule_dao.set_notifications(rule.id, notification_ids)
                
                # 提交所有更改
                db_manager.commit()
                
                # 记录日志
                logger.info_db("alarm", f"创建新的报警规则: {rule_data['name']}")
            
            # 接受对话框
            self.accept()
        except Exception as e:
            # 显示错误消息
            msg_box = create_message_box(tr("错误"), f"{tr('保存报警规则失败')}: {e}", self, "error")
            msg_box.exec_()
            logger.error("alarm", f"保存报警规则失败: {e}")
    
    def get_rule_data(self):
        """
        获取报警规则数据
        
        Returns:
            dict: 报警规则数据字典
        """
        # 获取关联的任务ID
        task_index = self.task_combo.currentIndex()
        task_id = self.task_combo.itemData(task_index) if task_index > 0 else None
        
        # 获取关联的通知ID列表
        notification_ids = []
        # 遍历选中的列表项，获取所有被选中的通知ID
        for item in self.notification_list.selectedItems():
            notification_id = item.data(Qt.UserRole)
            if notification_id:
                notification_ids.append(notification_id)
        
        # 收集规则变量
        variables = {}
        for row in range(self.variables_table.rowCount()):
            key_item = self.variables_table.item(row, 0)
            value_item = self.variables_table.item(row, 1)
            
            if key_item and value_item:
                key = key_item.text().strip()
                value = value_item.text().strip()
                if key and value:
                    variables[key] = value
        
        # 获取抑制类型
        suppression_type = "repeat" if self.suppression_type_combo.currentIndex() == 0 else "auto"
        
        # 收集条件组数据
        condition_groups = []
        group_connector = self.group_connector_combo.currentText().lower()
        
        for group_index in range(self.condition_groups_container.count()):
            group_card = self.condition_groups_container.itemAt(group_index).widget()
            if group_card:
                # 收集组内条件
                conditions = []
                for condition_index in range(group_card.conditions_container.count()):
                    condition_card = group_card.conditions_container.itemAt(condition_index).widget()
                    if condition_card:
                        expression = condition_card.expression_edit.text().strip()
                        if expression:
                            conditions.append({
                                "expression": expression
                            })
                
                # 添加条件组
                if conditions:
                    group_operator = group_card.group_operator_combo.currentText().lower()
                    condition_groups.append({
                        "group_operator": group_operator,
                        "conditions": conditions,
                        "group_connector": group_connector
                    })
        
        # 构建报警规则数据
        rule_data = {
            "name": self.name_edit.text(),
            "description": self.description_edit.toPlainText(),
            "task_id": task_id,
            "notification_ids": notification_ids,
            "suppression_type": suppression_type,
            "suppressed": self.suppressed_check.isChecked(),
            "variables": json.dumps(variables),
            "condition_groups": json.dumps(condition_groups)
        }
        
        return rule_data
