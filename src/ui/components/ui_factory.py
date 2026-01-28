#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI组件工厂
提供统一的UI组件创建功能，消除重复的UI构建代码
"""

from typing import List, Optional, Callable, Any
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QCheckBox, QPushButton
from qfluentwidgets import (
    PushButton as FluentPushButton, PrimaryPushButton, ToolButton,
    LineEdit, ComboBox, SpinBox, CheckBox as FluentCheckBox,
    TableWidget, ListWidget, CardWidget
)
from qfluentwidgets import FluentIcon

from src.utils.i18n import tr


class ComponentFactory:
    """
    UI组件工厂类
    提供统一的UI组件创建方法
    """
    
    @staticmethod
    def create_button(text: str, icon: Optional[FluentIcon] = None, 
                     width: int = 80, height: int = 30) -> FluentPushButton:
        """
        创建按钮
        
        Args:
            text: 按钮文本
            icon: 图标
            width: 宽度
            height: 高度
            
        Returns:
            FluentPushButton: 按钮组件
        """
        if icon:
            button = FluentPushButton(icon, text)
        else:
            button = FluentPushButton(text)
        
        button.setFixedWidth(width)
        button.setFixedHeight(height)
        return button
    
    @staticmethod
    def create_primary_button(text: str, icon: Optional[FluentIcon] = None,
                            width: int = 80, height: int = 30) -> PrimaryPushButton:
        """
        创建主要按钮
        
        Args:
            text: 按钮文本
            icon: 图标
            width: 宽度
            height: 高度
            
        Returns:
            PrimaryPushButton: 主要按钮组件
        """
        if icon:
            button = PrimaryPushButton(icon, text)
        else:
            button = PrimaryPushButton(text)
        
        button.setFixedWidth(width)
        button.setFixedHeight(height)
        return button
    
    @staticmethod
    def create_tool_button(icon: FluentIcon, tooltip: str = "",
                          size: tuple = (24, 24), icon_size: tuple = (16, 16)) -> ToolButton:
        """
        创建工具按钮
        
        Args:
            icon: 图标
            tooltip: 提示文本
            size: 按钮大小
            icon_size: 图标大小
            
        Returns:
            ToolButton: 工具按钮组件
        """
        button = ToolButton(icon)
        button.setFixedSize(*size)
        button.setIconSize(QSize(*icon_size))
        button.setToolTip(tooltip)
        return button
    
    @staticmethod
    def create_line_edit(placeholder: str = "", width: int = 200) -> LineEdit:
        """
        创建输入框
        
        Args:
            placeholder: 占位符文本
            width: 宽度
            
        Returns:
            LineEdit: 输入框组件
        """
        edit = LineEdit()
        edit.setPlaceholderText(placeholder)
        edit.setFixedWidth(width)
        return edit
    
    @staticmethod
    def create_combo_box(items: List[str], width: int = 150) -> ComboBox:
        """
        创建下拉框
        
        Args:
            items: 选项列表
            width: 宽度
            
        Returns:
            ComboBox: 下拉框组件
        """
        combo = ComboBox()
        combo.addItems(items)
        combo.setFixedWidth(width)
        return combo
    
    @staticmethod
    def create_spin_box(min_val: int = 0, max_val: int = 100, 
                       default_val: int = 0, width: int = 80) -> SpinBox:
        """
        创建数值输入框
        
        Args:
            min_val: 最小值
            max_val: 最大值
            default_val: 默认值
            width: 宽度
            
        Returns:
            SpinBox: 数值输入框组件
        """
        spin = SpinBox()
        spin.setRange(min_val, max_val)
        spin.setValue(default_val)
        spin.setFixedWidth(width)
        return spin
    
    @staticmethod
    def create_checkbox(text: str = "", checked: bool = False) -> FluentCheckBox:
        """
        创建复选框
        
        Args:
            text: 文本
            checked: 是否选中
            
        Returns:
            FluentCheckBox: 复选框组件
        """
        checkbox = FluentCheckBox()
        checkbox.setText(text)
        checkbox.setChecked(checked)
        return checkbox
    
    @staticmethod
    def create_table_widget(columns: int, headers: List[str]) -> TableWidget:
        """
        创建表格
        
        Args:
            columns: 列数
            headers: 表头列表
            
        Returns:
            TableWidget: 表格组件
        """
        table = TableWidget()
        table.setBorderRadius(8)
        table.setColumnCount(columns)
        table.setHorizontalHeaderLabels(headers)
        table.setEditTriggers(table.NoEditTriggers)
        return table
    
    @staticmethod
    def create_list_widget() -> ListWidget:
        """
        创建列表控件
        
        Returns:
            ListWidget: 列表组件
        """
        list_widget = ListWidget()
        list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        return list_widget
    
    @staticmethod
    def create_card_widget() -> CardWidget:
        """
        创建卡片容器
        
        Returns:
            CardWidget: 卡片组件
        """
        card = CardWidget()
        card.setStyleSheet("""CardWidget {
            border-radius: 8px;
        }
        """)
        return card
    
    @staticmethod
    def create_button_container(buttons: List[QPushButton], spacing: int = 10,
                               alignment: Qt.AlignmentFlag = Qt.AlignCenter) -> QWidget:
        """
        创建按钮容器
        
        Args:
            buttons: 按钮列表
            spacing: 间距
            alignment: 对齐方式
            
        Returns:
            QWidget: 按钮容器
        """
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(spacing)
        layout.setAlignment(alignment)
        
        for button in buttons:
            layout.addWidget(button)
        
        return container
    
    @staticmethod
    def create_checkbox_with_label(text: str, checked: bool = False) -> tuple:
        """
        创建带标签的复选框
        
        Args:
            text: 标签文本
            checked: 是否选中
            
        Returns:
            tuple: (复选框, 容器)
        """
        checkbox = ComponentFactory.create_checkbox()
        
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        layout.addWidget(checkbox)
        
        label = QLabel(text)
        layout.addWidget(label)
        layout.addStretch()
        
        return checkbox, container


class TableButtonFactory:
    """
    表格按钮工厂
    专门用于创建表格中的操作按钮
    """
    
    @staticmethod
    def create_action_buttons(actions: List[dict]) -> QWidget:
        """
        创建表格操作按钮
        
        Args:
            actions: 操作配置列表，每个元素包含:
                - text: 按钮文本
                - callback: 点击回调函数
                - color: 按钮颜色（可选）
                - icon: 图标（可选）
                
        Returns:
            QWidget: 按钮容器
        """
        buttons = []
        
        for action in actions:
            text = action.get('text', '')
            callback = action.get('callback')
            color = action.get('color')
            icon = action.get('icon')
            
            if icon:
                button = FluentPushButton(icon, text)
            else:
                button = FluentPushButton(text)
            
            button.setFixedWidth(60)
            button.setFixedHeight(30)
            
            if color:
                button.setStyleSheet(f"background-color: {color}; color: white;")
            
            if callback:
                button.clicked.connect(callback)
            
            buttons.append(button)
        
        return ComponentFactory.create_button_container(buttons, spacing=10)
    
    @staticmethod
    def create_standard_edit_delete_buttons(edit_callback: Callable, delete_callback: Callable) -> QWidget:
        """
        创建标准的编辑和删除按钮
        
        Args:
            edit_callback: 编辑按钮回调
            delete_callback: 删除按钮回调
            
        Returns:
            QWidget: 按钮容器
        """
        actions = [
            {'text': tr('编辑'), 'callback': edit_callback, 'color': '#0078D4'},
            {'text': tr('删除'), 'callback': delete_callback, 'color': '#FF6B6B'}
        ]
        
        return TableButtonFactory.create_action_buttons(actions)
    
    @staticmethod
    def create_toggle_button(current_state: bool, callback: Callable) -> QWidget:
        """
        创建启用/禁用切换按钮
        
        Args:
            current_state: 当前状态（True为启用）
            callback: 点击回调函数
            
        Returns:
            QWidget: 按钮容器
        """
        text = tr('禁用') if current_state else tr('启用')
        color = '#FF6B6B' if current_state else '#4ECDC4'
        
        actions = [
            {'text': text, 'callback': callback, 'color': color}
        ]
        
        return TableButtonFactory.create_action_buttons(actions)


class FormLayoutFactory:
    """
    表单布局工厂
    提供统一的表单布局创建功能
    """
    
    @staticmethod
    def create_form_row(label_text: str, widget: QWidget, 
                       label_width: int = 100, spacing: int = 18) -> tuple:
        """
        创建表单行
        
        Args:
            label_text: 标签文本
            widget: 输入控件
            label_width: 标签宽度
            spacing: 间距
            
        Returns:
            tuple: (标签, 控件)
        """
        from qfluentwidgets import CaptionLabel
        
        label = CaptionLabel(label_text)
        
        return label, widget
    
    @staticmethod
    def create_labeled_input(label_text: str, placeholder: str = "",
                           width: int = 200, label_width: int = 100) -> tuple:
        """
        创建带标签的输入框
        
        Args:
            label_text: 标签文本
            placeholder: 占位符
            width: 输入框宽度
            label_width: 标签宽度
            
        Returns:
            tuple: (标签, 输入框)
        """
        edit = ComponentFactory.create_line_edit(placeholder, width)
        return FormLayoutFactory.create_form_row(label_text, edit, label_width)
    
    @staticmethod
    def create_labeled_combo_box(label_text: str, items: List[str],
                               width: int = 150, label_width: int = 100) -> tuple:
        """
        创建带标签的下拉框
        
        Args:
            label_text: 标签文本
            items: 选项列表
            width: 下拉框宽度
            label_width: 标签宽度
            
        Returns:
            tuple: (标签, 下拉框)
        """
        combo = ComponentFactory.create_combo_box(items, width)
        return FormLayoutFactory.create_form_row(label_text, combo, label_width)


class IconFactory:
    """
    图标工厂
    提供统一的图标创建和管理功能
    """
    
    # 常用图标映射
    ICON_MAPPING = {
        'application': FluentIcon.APPLICATION,
        'message': FluentIcon.MESSAGE,
        'mail': FluentIcon.MAIL,
        'tag': FluentIcon.TAG,
        'folder': FluentIcon.FOLDER,
        'document': FluentIcon.DOCUMENT,
        'globe': FluentIcon.GLOBE,
        'home': FluentIcon.HOME,
        'info': FluentIcon.INFO,
        'setting': FluentIcon.SETTING,
        'ringer': FluentIcon.RINGER,
        'chat': FluentIcon.CHAT,
        'add': FluentIcon.ADD,
        'edit': FluentIcon.EDIT,
        'delete': FluentIcon.DELETE,
        'search': FluentIcon.SEARCH,
        'save': FluentIcon.SAVE,
        'cancel': FluentIcon.CANCEL,
        'accept': FluentIcon.ACCEPT,
        'close': FluentIcon.CLOSE
    }
    
    @staticmethod
    def get_icon(icon_name: str) -> FluentIcon:
        """
        获取图标
        
        Args:
            icon_name: 图标名称
            
        Returns:
            FluentIcon: 图标枚举
        """
        return IconFactory.ICON_MAPPING.get(icon_name.lower(), FluentIcon.APPLICATION)
    
    @staticmethod
    def get_available_icons() -> List[FluentIcon]:
        """
        获取所有可用图标
        
        Returns:
            List[FluentIcon]: 可用图标列表
        """
        return list(IconFactory.ICON_MAPPING.values())
    
    @staticmethod
    def get_icon_names() -> List[str]:
        """
        获取所有图标名称
        
        Returns:
            List[str]: 图标名称列表
        """
        return list(IconFactory.ICON_MAPPING.keys())