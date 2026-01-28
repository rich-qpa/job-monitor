# 数据表格组件

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                           QTableWidgetItem, QPushButton, QLabel, QHeaderView,
                           QAbstractItemView, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QIcon, QFont

from .constants import UIConstants
from .style_manager import StyleManager

class DataTableWidget(QWidget):
    """数据表格组件"""
    
    # 表格事件信号
    item_selected = pyqtSignal(dict)  # 选中项数据
    item_double_clicked = pyqtSignal(dict)  # 双击项数据
    item_deleted = pyqtSignal(dict)  # 删除项数据
    item_toggled = pyqtSignal(dict)  # 状态切换项数据
    refresh_requested = pyqtSignal()  # 刷新请求
    
    def __init__(self, columns, on_refresh=None, parent=None):
        """
        初始化数据表格
        
        Args:
            columns: 表格列配置列表，格式：[{"name": "列名", "width": 宽度, "field": "数据字段"}]
            on_refresh: 刷新回调函数
            parent: 父窗口
        """
        super().__init__(parent)
        self.columns = columns
        self.on_refresh = on_refresh
        self.data = []
        self.selected_item = None
        
        self._init_ui()
        
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 工具栏
        self._init_toolbar(layout)
        
        # 表格
        self._init_table(layout)
        
        self.setLayout(layout)
        self.setStyleSheet("background-color: white;")
        
    def _init_toolbar(self, parent_layout):
        """初始化工具栏"""
        toolbar = QWidget()
        toolbar.setStyleSheet("background-color: #f3f2f1; border-bottom: 1px solid #e1e1e1;")
        toolbar_layout = QHBoxLayout()
        toolbar_layout.setContentsMargins(10, 5, 10, 5)
        
        # 标题
        self.title_label = QLabel("数据列表")
        self.title_label.setFont(StyleManager.get_title_font())
        toolbar_layout.addWidget(self.title_label)
        
        toolbar_layout.addStretch()
        
        # 刷新按钮
        self.refresh_btn = QPushButton()
        self.refresh_btn.setIcon(QIcon("res/icons/refresh.png"))
        self.refresh_btn.setFixedSize(*UIConstants.BUTTON_SIZE)
        self.refresh_btn.setStyleSheet(StyleManager.get_tool_button_style())
        self.refresh_btn.clicked.connect(self._on_refresh_clicked)
        toolbar_layout.addWidget(self.refresh_btn)
        
        toolbar.setLayout(toolbar_layout)
        parent_layout.addWidget(toolbar)
        
    def _init_table(self, parent_layout):
        """初始化表格"""
        self.table = QTableWidget()
        self.table.setStyleSheet(StyleManager.get_table_widget_style())
        
        # 设置表格属性
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setGridStyle(Qt.SolidLine)
        self.table.setSortingEnabled(True)
        
        # 设置列
        self._setup_columns()
        
        # 连接信号
        self.table.itemSelectionChanged.connect(self._on_item_selection_changed)
        self.table.itemDoubleClicked.connect(self._on_item_double_clicked)
        
        parent_layout.addWidget(self.table)
        
    def _setup_columns(self):
        """设置表格列"""
        if not self.columns:
            return
            
        # 设置列数
        self.table.setColumnCount(len(self.columns))
        
        # 设置列标题
        headers = []
        for i, column in enumerate(self.columns):
            headers.append(column.get("name", ""))
            
        self.table.setHorizontalHeaderLabels(headers)
        
        # 设置列宽
        for i, column in enumerate(self.columns):
            width = column.get("width", UIConstants.DEFAULT_COLUMN_WIDTH)
            if width == "stretch":
                self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.Stretch)
            else:
                self.table.setColumnWidth(i, width)
                
        # 设置行高
        self.table.verticalHeader().setDefaultSectionSize(UIConstants.ROW_HEIGHT)
        
    def load_data(self, data):
        """加载数据
        
        Args:
            data: 数据列表，格式：[{字段名: 值, ...}]
        """
        self.data = data or []
        
        # 设置行数
        self.table.setRowCount(len(self.data))
        
        # 填充数据
        for row, item_data in enumerate(self.data):
            for col, column in enumerate(self.columns):
                field_name = column.get("field", "")
                value = item_data.get(field_name, "")
                
                # 处理操作列
                if field_name == "actions":
                    # 创建操作按钮容器
                    button_widget = self._create_action_buttons(item_data)
                    self.table.setCellWidget(row, col, button_widget)
                else:
                    # 格式化显示值
                    display_value = self._format_display_value(value, column)
                    
                    # 创建表格项
                    table_item = QTableWidgetItem(display_value)
                    table_item.setData(Qt.UserRole, item_data)
                    
                    # 设置对齐方式
                    alignment = column.get("alignment", Qt.AlignLeft | Qt.AlignVCenter)
                    table_item.setTextAlignment(alignment)
                    
                    self.table.setItem(row, col, table_item)
                
        # 调整列宽
        self.table.resizeColumnsToContents()
        
    def _format_display_value(self, value, column):
        """格式化显示值
        
        Args:
            value: 原始值
            column: 列配置
            
        Returns:
            str: 格式化后的显示值
        """
        if value is None:
            return ""
            
        # 根据类型格式化
        value_type = column.get("type", "text")
        
        if value_type == "datetime":
            # 日期时间格式化
            if isinstance(value, str) and len(value) > 19:
                return value[:19]
            return str(value)
            
        elif value_type == "status":
            # 状态格式化
            status_map = column.get("status_map", {})
            return status_map.get(value, str(value))
            
        elif value_type == "boolean":
            # 布尔值格式化
            return "是" if value else "否"
            
        else:
            return str(value)
            
    def clear_data(self):
        """清空数据"""
        self.data = []
        self.table.setRowCount(0)
        self.selected_item = None
        
    def get_selected_item(self):
        """获取选中项数据
        
        Returns:
            dict: 选中项数据，如果没有选中则返回None
        """
        selected_items = self.table.selectedItems()
        if selected_items:
            return selected_items[0].data(Qt.UserRole)
        return None
        
    def get_selected_items(self):
        """获取所有选中项数据
        
        Returns:
            list: 选中项数据列表
        """
        selected_items = []
        for item in self.table.selectedItems():
            if item.column() == 0:  # 只处理第一列，避免重复
                data = item.data(Qt.UserRole)
                if data:
                    selected_items.append(data)
        return selected_items
        
    def select_item(self, row):
        """选择指定行
        
        Args:
            row: 行索引
        """
        if 0 <= row < self.table.rowCount():
            self.table.selectRow(row)
            
    def set_column_hidden(self, column_name, hidden):
        """设置列隐藏状态
        
        Args:
            column_name: 列名
            hidden: 是否隐藏
        """
        for i, column in enumerate(self.columns):
            if column.get("field") == column_name:
                self.table.setColumnHidden(i, hidden)
                break
                
    def set_column_width(self, column_name, width):
        """设置列宽
        
        Args:
            column_name: 列名
            width: 宽度
        """
        for i, column in enumerate(self.columns):
            if column.get("field") == column_name:
                self.table.setColumnWidth(i, width)
                break
                
    def add_action_button(self, text, icon_path, callback, position="toolbar"):
        """添加操作按钮
        
        Args:
            text: 按钮文本
            icon_path: 图标路径
            callback: 回调函数
            position: 位置 ("toolbar" 或 "row")
        """
        if position == "toolbar":
            # 添加到工具栏
            button = QPushButton(text)
            if icon_path:
                button.setIcon(QIcon(icon_path))
            button.clicked.connect(callback)
            
            # 找到工具栏布局
            toolbar_layout = self.findChild(QWidget).layout()
            if toolbar_layout:
                # 在刷新按钮前插入
                toolbar_layout.insertWidget(toolbar_layout.count() - 1, button)
                
        elif position == "row":
            # 添加到表格操作列
            # 这里可以实现行内操作按钮
            pass
            
    def _create_action_buttons(self, item_data):
        """创建操作按钮容器
        
        Args:
            item_data: 行数据
            
        Returns:
            QWidget: 按钮容器
        """
        from PyQt5.QtWidgets import QHBoxLayout
        
        button_widget = QWidget()
        button_layout = QHBoxLayout(button_widget)
        button_layout.setContentsMargins(5, 5, 5, 5)
        button_layout.setSpacing(5)
        button_layout.setAlignment(Qt.AlignCenter)
        
        # 编辑按钮
        edit_btn = QPushButton(tr("编辑"))
        edit_btn.setFixedWidth(50)
        edit_btn.clicked.connect(lambda: self._on_edit_item(item_data))
        button_layout.addWidget(edit_btn)
        
        # 删除按钮
        delete_btn = QPushButton(tr("删除"))
        delete_btn.setFixedWidth(50)
        delete_btn.clicked.connect(lambda: self._on_delete_item(item_data))
        button_layout.addWidget(delete_btn)
        
        # 状态切换按钮
        toggle_btn = QPushButton(tr("启用") if not item_data.get("enabled", True) else tr("禁用"))
        toggle_btn.setFixedWidth(50)
        toggle_btn.clicked.connect(lambda: self._on_toggle_item(item_data))
        button_layout.addWidget(toggle_btn)
        
        return button_widget
        
    def _on_edit_item(self, item_data):
        """编辑项事件"""
        self.item_double_clicked.emit(item_data)
        
    def _on_delete_item(self, item_data):
        """删除项事件"""
        # 发出删除信号
        self.item_deleted.emit(item_data)
        
    def _on_toggle_item(self, item_data):
        """切换项状态事件"""
        # 发出状态切换信号
        self.item_toggled.emit(item_data)
            
    def set_title(self, title):
        """设置标题
        
        Args:
            title: 标题文本
        """
        self.title_label.setText(title)
        
    def _on_item_selection_changed(self):
        """选中项变化事件"""
        self.selected_item = self.get_selected_item()
        self.item_selected.emit(self.selected_item)
        
    def _on_item_double_clicked(self, item):
        """项双击事件"""
        data = item.data(Qt.UserRole)
        if data:
            self.item_double_clicked.emit(data)
            
    def _on_refresh_clicked(self):
        """刷新按钮点击事件"""
        self.refresh_requested.emit()
        if self.on_refresh:
            self.on_refresh()
            
    def set_on_refresh_callback(self, callback):
        """设置刷新回调
        
        Args:
            callback: 回调函数
        """
        self.on_refresh = callback
        
    def set_on_item_selected_callback(self, callback):
        """设置选中项回调
        
        Args:
            callback: 回调函数，参数为选中项数据
        """
        self.item_selected.connect(callback)
        
    def set_on_item_double_clicked_callback(self, callback):
        """设置双击项回调
        
        Args:
            callback: 回调函数，参数为双击项数据
        """
        self.item_double_clicked.connect(callback)
        
    def enable_multi_selection(self, enabled=True):
        """启用/禁用多选
        
        Args:
            enabled: 是否启用多选
        """
        if enabled:
            self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        else:
            self.table.setSelectionMode(QAbstractItemView.SingleSelection)
            
    def set_sorting_enabled(self, enabled=True):
        """启用/禁用排序
        
        Args:
            enabled: 是否启用排序
        """
        self.table.setSortingEnabled(enabled)
        
    def resize_columns_to_contents(self):
        """根据内容调整列宽"""
        self.table.resizeColumnsToContents()
        
    def get_row_count(self):
        """获取行数"""
        return self.table.rowCount()
        
    def get_column_count(self):
        """获取列数"""
        return self.table.columnCount()