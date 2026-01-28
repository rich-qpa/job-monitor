# 搜索工具栏组件

from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QLineEdit, QPushButton, 
                           QComboBox, QLabel, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon

from .constants import UIConstants
from .style_manager import StyleManager

class SearchToolbar(QWidget):
    """搜索工具栏组件"""
    
    # 搜索信号
    search_triggered = pyqtSignal(dict)  # 搜索条件字典
    
    def __init__(self, search_fields=None, on_search=None, parent=None):
        """
        初始化搜索工具栏
        
        Args:
            search_fields: 搜索字段配置列表，格式：[{"name": "字段名", "placeholder": "提示文本", "type": "text|combo"}]
            on_search: 搜索回调函数
            parent: 父窗口
        """
        super().__init__(parent)
        self.search_fields = search_fields or []
        self.on_search = on_search
        self.search_widgets = {}
        
        self._init_ui()
        
    def _init_ui(self):
        """初始化UI"""
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(10)
        
        # 创建搜索字段控件
        for field_config in self.search_fields:
            self._create_search_field(layout, field_config)
            
        layout.addStretch()
        
        # 搜索按钮
        self.search_btn = QPushButton("搜索")
        self.search_btn.setIcon(QIcon("res/icons/search.png"))
        self.search_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {UIConstants.PRIMARY_COLOR};
                color: white;
                border: none;
                border-radius: 3px;
                padding: 6px 15px;
                font-size: {UIConstants.DEFAULT_FONT_SIZE}pt;
            }}
            QPushButton:hover {{
                background-color: #106ebe;
            }}
            QPushButton:pressed {{
                background-color: #005a9e;
            }}
        """)
        self.search_btn.clicked.connect(self._on_search_clicked)
        layout.addWidget(self.search_btn)
        
        # 重置按钮
        self.reset_btn = QPushButton("重置")
        self.reset_btn.setIcon(QIcon("res/icons/reset.png"))
        self.reset_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: white;
                color: {UIConstants.TEXT_COLOR};
                border: 1px solid {UIConstants.BORDER_COLOR};
                border-radius: 3px;
                padding: 6px 15px;
                font-size: {UIConstants.DEFAULT_FONT_SIZE}pt;
            }}
            QPushButton:hover {{
                background-color: {UIConstants.SECONDARY_COLOR};
            }}
            QPushButton:pressed {{
                background-color: {UIConstants.BORDER_COLOR};
            }}
        """)
        self.reset_btn.clicked.connect(self._on_reset_clicked)
        layout.addWidget(self.reset_btn)
        
        # 刷新按钮
        self.refresh_btn = QPushButton()
        self.refresh_btn.setIcon(QIcon("res/icons/refresh.png"))
        self.refresh_btn.setFixedSize(*UIConstants.BUTTON_SIZE)
        self.refresh_btn.setStyleSheet(StyleManager.get_tool_button_style())
        self.refresh_btn.clicked.connect(self._on_refresh_clicked)
        layout.addWidget(self.refresh_btn)
        
        self.setLayout(layout)
        self.setStyleSheet("background-color: white; border-bottom: 1px solid #e1e1e1;")
        
    def _create_search_field(self, layout, field_config):
        """创建搜索字段控件"""
        field_name = field_config.get("name")
        field_type = field_config.get("type", "text")
        placeholder = field_config.get("placeholder", f"请输入{field_name}...")
        label_text = field_config.get("label", field_name)
        
        # 标签
        if label_text:
            label = QLabel(f"{label_text}:")
            label.setStyleSheet(StyleManager.get_category_label_style())
            layout.addWidget(label)
            
        # 输入控件
        if field_type == "combo":
            # 下拉框
            combo = QComboBox()
            combo.setStyleSheet(StyleManager.get_combo_box_style())
            
            # 添加选项
            options = field_config.get("options", [])
            for option in options:
                if isinstance(option, dict):
                    combo.addItem(option.get("text", ""), option.get("value"))
                else:
                    combo.addItem(str(option), option)
                    
            # 添加空选项
            combo.insertItem(0, "全部", None)
            combo.setCurrentIndex(0)
            
            self.search_widgets[field_name] = combo
            layout.addWidget(combo)
            
        else:
            # 文本输入框
            line_edit = QLineEdit()
            line_edit.setPlaceholderText(placeholder)
            line_edit.setStyleSheet(StyleManager.get_line_edit_style())
            line_edit.setFixedWidth(150)
            
            # 添加回车搜索支持
            line_edit.returnPressed.connect(self._on_search_clicked)
            
            self.search_widgets[field_name] = line_edit
            layout.addWidget(line_edit)
            
    def _on_search_clicked(self):
        """搜索按钮点击事件"""
        search_criteria = self.get_search_criteria()
        
        # 发送信号
        self.search_triggered.emit(search_criteria)
        
        # 调用回调
        if self.on_search:
            self.on_search(search_criteria)
            
    def _on_reset_clicked(self):
        """重置按钮点击事件"""
        # 清空所有输入
        for field_name, widget in self.search_widgets.items():
            if isinstance(widget, QLineEdit):
                widget.clear()
            elif isinstance(widget, QComboBox):
                widget.setCurrentIndex(0)
                
        # 触发搜索（使用空条件）
        self._on_search_clicked()
        
    def _on_refresh_clicked(self):
        """刷新按钮点击事件"""
        # 重新触发搜索
        self._on_search_clicked()
        
    def get_search_criteria(self):
        """获取搜索条件
        
        Returns:
            dict: 搜索条件字典，格式：{字段名: 值}
        """
        criteria = {}
        
        for field_name, widget in self.search_widgets.items():
            value = None
            
            if isinstance(widget, QLineEdit):
                value = widget.text().strip()
                if value:  # 只添加非空值
                    criteria[field_name] = value
                    
            elif isinstance(widget, QComboBox):
                value = widget.currentData()
                if value is not None:  # 只添加非空值
                    criteria[field_name] = value
                    
        return criteria
        
    def set_search_criteria(self, criteria):
        """设置搜索条件
        
        Args:
            criteria: 搜索条件字典，格式：{字段名: 值}
        """
        for field_name, value in criteria.items():
            widget = self.search_widgets.get(field_name)
            if not widget:
                continue
                
            if isinstance(widget, QLineEdit):
                widget.setText(str(value) if value is not None else "")
                
            elif isinstance(widget, QComboBox):
                # 查找对应的索引
                index = widget.findData(value)
                if index >= 0:
                    widget.setCurrentIndex(index)
                else:
                    # 如果没找到，设置为"全部"
                    widget.setCurrentIndex(0)
                    
    def clear_search_criteria(self):
        """清空搜索条件"""
        self._on_reset_clicked()
        
    def set_on_search_callback(self, callback):
        """设置搜索回调
        
        Args:
            callback: 回调函数，参数为搜索条件字典
        """
        self.on_search = callback
        
    def add_search_field(self, field_config):
        """动态添加搜索字段
        
        Args:
            field_config: 字段配置字典
        """
        self.search_fields.append(field_config)
        
        # 重新创建UI
        self._clear_layout()
        self._init_ui()
        
    def remove_search_field(self, field_name):
        """动态移除搜索字段
        
        Args:
            field_name: 字段名
        """
        self.search_fields = [f for f in self.search_fields if f.get("name") != field_name]
        
        # 重新创建UI
        self._clear_layout()
        self._init_ui()
        
    def _clear_layout(self):
        """清空布局"""
        if self.layout():
            while self.layout().count():
                child = self.layout().takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
                    
    def set_buttons_enabled(self, enabled):
        """设置按钮状态
        
        Args:
            enabled: 是否启用
        """
        self.search_btn.setEnabled(enabled)
        self.reset_btn.setEnabled(enabled)
        self.refresh_btn.setEnabled(enabled)