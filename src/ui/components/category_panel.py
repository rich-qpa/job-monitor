# 分类面板组件

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                           QListWidget, QListWidgetItem, QLabel, QScrollArea,
                           QFrame, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QIcon, QFont
import os

from .constants import UIConstants
from .style_manager import StyleManager
from ...database.daos.base_dao import BaseDAO
from ...utils.i18n import tr

class CategoryPanel(QWidget):
    """分类面板组件"""
    
    # 分类选择信号
    category_selected = pyqtSignal(str, str)  # category_name, category_type
    category_updated = pyqtSignal()  # 分类更新信号
    
    def __init__(self, category_type, on_category_selected=None, parent=None):
        """
        初始化分类面板
        
        Args:
            category_type: 分类类型 ('task', 'alarm_rule', 'notification')
            on_category_selected: 分类选择回调函数
            parent: 父窗口
        """
        super().__init__(parent)
        self.category_type = category_type
        self.on_category_selected = on_category_selected
        self.categories = []
        self.selected_category_name = None
        self.is_collapsed = False
        
        # 初始化DAO
        self.category_dao = BaseDAO('categories')
        
        self._init_ui()
        self._load_categories()
        
    def _init_ui(self):
        """初始化UI"""
        self.setFixedWidth(UIConstants.CATEGORY_PANEL_WIDTH)
        self.setStyleSheet("background-color: white;")
        
        # 主布局
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 标题栏
        self._init_header(layout)
        
        # 分类列表容器
        self._init_category_lists_container(layout)
        
        self.setLayout(layout)
        
    def _init_header(self, parent_layout):
        """初始化标题栏"""
        header_widget = QWidget()
        header_widget.setStyleSheet("background-color: #f3f2f1; border-bottom: 1px solid #e1e1e1;")
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        # 标题
        self.title_label = QLabel(tr(f"category.{self.category_type}"))
        self.title_label.setFont(StyleManager.get_title_font())
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        # 折叠按钮
        self.collapse_btn = QPushButton()
        self.collapse_btn.setIcon(QIcon("res/icons/collapse.png"))
        self.collapse_btn.setFixedSize(*UIConstants.BUTTON_SIZE)
        self.collapse_btn.setStyleSheet(StyleManager.get_tool_button_style())
        self.collapse_btn.clicked.connect(self._on_collapse_clicked)
        header_layout.addWidget(self.collapse_btn)
        
        # 添加按钮
        self.add_btn = QPushButton()
        self.add_btn.setIcon(QIcon("res/icons/add.png"))
        self.add_btn.setFixedSize(*UIConstants.BUTTON_SIZE)
        self.add_btn.setStyleSheet(StyleManager.get_tool_button_style())
        self.add_btn.clicked.connect(self._on_add_category)
        header_layout.addWidget(self.add_btn)
        
        header_widget.setLayout(header_layout)
        parent_layout.addWidget(header_widget)
        
    def _init_category_lists_container(self, parent_layout):
        """初始化分类列表容器"""
        # 滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("border: none;")
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # 列表容器
        lists_container = QWidget()
        lists_layout = QVBoxLayout()
        lists_layout.setContentsMargins(10, 10, 10, 10)
        lists_layout.setSpacing(10)
        
        # 全部分类
        self._setup_list_widget("all", tr("category.all"), lists_layout)
        
        # 未分类
        self._setup_list_widget("uncategorized", tr("category.uncategorized"), lists_layout)
        
        # 自定义分类
        self.custom_list = QListWidget()
        self.custom_list.setStyleSheet(StyleManager.get_list_widget_style())
        self.custom_list.itemClicked.connect(self._on_category_clicked)
        lists_layout.addWidget(self.custom_list)
        
        lists_container.setLayout(lists_layout)
        scroll_area.setWidget(lists_container)
        parent_layout.addWidget(scroll_area)
        
    def _setup_list_widget(self, list_type, title, layout):
        """设置列表控件"""
        # 标题
        label = QLabel(title)
        label.setStyleSheet(StyleManager.get_category_label_style())
        layout.addWidget(label)
        
        # 列表
        list_widget = QListWidget()
        list_widget.setStyleSheet(StyleManager.get_list_widget_style())
        list_widget.setMaximumHeight(UIConstants.ROW_HEIGHT * 3)
        list_widget.itemClicked.connect(self._on_category_clicked)
        
        # 设置属性
        list_widget.setProperty("category_type", list_type)
        list_widget.setProperty("is_system", True)
        
        # 添加项目
        if list_type == "all":
            item = QListWidgetItem(title)
            item.setData(Qt.UserRole, {"name": None, "type": "all"})
            list_widget.addItem(item)
            self.all_list = list_widget
        elif list_type == "uncategorized":
            item = QListWidgetItem(title)
            item.setData(Qt.UserRole, {"name": "", "type": "uncategorized"})
            list_widget.addItem(item)
            self.uncategorized_list = list_widget
            
        layout.addWidget(list_widget)
        
    def _load_categories(self):
        """加载分类数据"""
        try:
            # 加载自定义分类
            categories = self.category_dao.get_by_type(self.category_type)
            self.categories = categories
            
            # 清空现有项目
            self.custom_list.clear()
            
            # 添加分类项目
            for category in categories:
                self._add_category_item(category)
                
            # 默认选中全部分类
            if self.all_list.count() > 0:
                self.all_list.setCurrentRow(0)
                self.selected_category_name = None
                
        except Exception as e:
            print(f"Error loading categories: {e}")
            
    def _add_category_item(self, category):
        """添加分类项目"""
        item = QListWidgetItem(category['name'])
        item.setData(Qt.UserRole, {
            "name": category['name'],
            "type": "custom",
            "category": category
        })
        
        # 添加图标
        icon = self._get_category_icon(category)
        if icon:
            item.setIcon(QIcon(icon))
            
        self.custom_list.addItem(item)
        
    def _get_category_icon(self, category):
        """获取分类图标"""
        icon_map = {
            'task': 'res/icons/task.png',
            'alarm_rule': 'res/icons/alarm.png',
            'notification': 'res/icons/notification.png'
        }
        return icon_map.get(self.category_type, 'res/icons/folder.png')
        
    def _on_category_clicked(self, item):
        """分类点击事件"""
        data = item.data(Qt.UserRole)
        if data:
            category_name = data.get("name")
            category_type = data.get("type")
            
            self.selected_category_name = category_name
            
            # 发送信号
            self.category_selected.emit(category_name, category_type)
            
            # 调用回调
            if self.on_category_selected:
                self.on_category_selected(category_name, category_type)
                
    def _on_collapse_clicked(self):
        """折叠按钮点击事件"""
        if self.is_collapsed:
            self._expand_category_panel()
        else:
            self._collapse_category_panel()
            
    def _collapse_category_panel(self):
        """折叠分类面板"""
        self.is_collapsed = True
        self.setFixedWidth(UIConstants.COLLAPSED_PANEL_WIDTH)
        
        # 更新按钮图标
        self.collapse_btn.setIcon(QIcon("res/icons/expand.png"))
        
        # 隐藏标题和添加按钮
        self.title_label.hide()
        self.add_btn.hide()
        
        # 显示折叠图标列表
        self._show_collapsed_icons()
        
    def _expand_category_panel(self):
        """展开分类面板"""
        self.is_collapsed = False
        self.setFixedWidth(UIConstants.CATEGORY_PANEL_WIDTH)
        
        # 更新按钮图标
        self.collapse_btn.setIcon(QIcon("res/icons/collapse.png"))
        
        # 显示标题和添加按钮
        self.title_label.show()
        self.add_btn.show()
        
        # 隐藏折叠图标列表
        self._hide_collapsed_icons()
        
    def _show_collapsed_icons(self):
        """显示折叠图标列表"""
        # 这里可以实现折叠状态下的图标显示
        pass
        
    def _hide_collapsed_icons(self):
        """隐藏折叠图标列表"""
        # 这里可以实现展开状态下的图标隐藏
        pass
        
    def _on_add_category(self):
        """添加分类"""
        # 这里可以实现添加分类的对话框
        self.category_updated.emit()
        
    def get_selected_category_name(self):
        """获取当前选中的分类名称"""
        return self.selected_category_name
        
    def set_on_category_selected_callback(self, callback):
        """设置分类选择回调"""
        self.on_category_selected = callback
        
    def refresh_categories(self):
        """刷新分类列表"""
        self._load_categories()