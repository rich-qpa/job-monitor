#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警规则管理页面
"""

import json
from PyQt5.QtCore import Qt, QSize, QTimer
from PyQt5.QtGui import QBrush, QColor
from PyQt5.QtWidgets import QTableWidgetItem, QWidget, QVBoxLayout, QHBoxLayout, QListWidgetItem, QLabel, QCheckBox, QHeaderView
from qfluentwidgets import (
    CardWidget, TitleLabel, SubtitleLabel, PushButton,
    TableWidget, LineEdit, MessageBox, ListWidget, ComboBox
)

from src.database.db_manager import DatabaseManager
from src.ui.dialogs.alarm_rule_edit_dialog import AlarmRuleEditDialog
from src.ui.dialogs.notification_category_dialog import CategoryDialog
from src.utils.logger import logger
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box


class UIConstants:
    """UI常量定义"""
    # 页面尺寸
    CATEGORY_PANEL_WIDTH = 200
    COLLAPSED_PANEL_WIDTH = 50
    BUTTON_SIZE = (24, 24)
    ICON_SIZE = (16, 16)
    SMALL_BUTTON_SIZE = (20, 20)
    SMALL_ICON_SIZE = (14, 14)
    
    # 分页
    DEFAULT_PAGE_SIZE = 20
    ROW_HEIGHT = 40


class UIStyles:
    """UI样式定义"""
    
    @staticmethod
    def get_tool_button_style():
        """获取工具按钮样式"""
        return """
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 4px;
                padding: 0px;
                margin: 0px;
                color: #606060;
                text-align: center;
                font-weight: normal;
            }
            QPushButton:hover {
                background-color: rgba(0, 0, 0, 0.05);
                padding: 0px;
                margin: 0px;
            }
            QPushButton:pressed {
                background-color: rgba(0, 0, 0, 0.1);
                padding: 0px;
                margin: 0px;
            }
        """
    
    @staticmethod
    def get_small_button_style():
        """获取小按钮样式"""
        return """
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 3px;
                padding: 0px;
                margin: 0px;
                color: #606060;
                text-align: center;
                font-weight: normal;
            }
            QPushButton:hover {
                background-color: rgba(0, 0, 0, 0.05);
                padding: 0px;
                margin: 0px;
            }
            QPushButton:pressed {
                background-color: rgba(0, 0, 0, 0.1);
                padding: 0px;
                margin: 0px;
            }
        """
    
    @staticmethod
    def get_category_label_style():
        """获取分类标签样式"""
        return """
            QLabel {
                font-size: 14px;
                font-weight: normal;
                color: #2c3e50;
                padding: 4px 0;
            }
        """


class AlarmRulesPage(QWidget):
    """
    报警规则管理页面
    """
    
    def __init__(self):
        """
        初始化报警规则管理页面
        """
        super().__init__()
        
        # 分页相关属性
        self.current_page = 1
        self.page_size = UIConstants.DEFAULT_PAGE_SIZE
        self.total_pages = 1
        
        # 自动刷新相关
        self.auto_refresh_timer = QTimer(self)
        self.auto_refresh_timer.setInterval(1000)  # 1秒刷新一次
        self.auto_refresh_timer.timeout.connect(self._load_alarm_rules)
        self.is_auto_refresh_enabled = False
        
        # 初始化变量
        self.selected_category_name = None
        self.categories = {}
        self.is_collapsed = False
        
        # 批量操作相关
        self.selected_rules = set()  # 存储选中的规则ID
        self.select_all_checkbox = None  # 全选复选框
        
        # 设置页面布局
        self._setup_page_layout()
        
        # 初始化页面组件
        self._init_widgets()
        
    def _setup_page_layout(self):
        """设置页面布局"""
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(15, 15, 15, 15)
        self.layout.setSpacing(15)
        
        # 右侧内容面板
        self.content_panel = QWidget()
        self.content_layout = QVBoxLayout(self.content_panel)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(15)
        
        # 将内容面板添加到主布局
        self.layout.addWidget(self.content_panel)
        
    def _init_widgets(self):
        """初始化页面组件"""
        self._init_title_section()
        self._init_toolbar()
        self._init_main_content()
        self._init_data()
    
    def _init_title_section(self):
        """初始化页面标题区域"""
        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 5)
        self.content_layout.addLayout(title_layout)
        
        # 页面标题
        self.title_label = TitleLabel(tr("报警规则管理"))
        title_layout.addWidget(self.title_label)
        
        # 添加间距
        title_layout.addSpacing(10)
        
        # 页面描述
        self.desc_label = SubtitleLabel(tr("管理任务的报警规则和通知设置"))
        title_layout.addWidget(self.desc_label)
        
        # 添加伸缩项
        title_layout.addStretch()
    
    def _init_toolbar(self):
        """初始化工具栏"""
        self.tool_bar_layout = QHBoxLayout()
        self.content_layout.addLayout(self.tool_bar_layout)
        
        # 添加报警规则按钮
        from qfluentwidgets import FluentIcon
        self.add_button = PushButton(FluentIcon.ADD, tr("添加报警规则"))
        self.add_button.clicked.connect(self._on_add_alarm_rule)
        self.tool_bar_layout.addWidget(self.add_button)
        
        # 搜索框
        self.name_search_edit = LineEdit()
        self.name_search_edit.setPlaceholderText(tr("搜索规则名称..."))
        self.tool_bar_layout.addWidget(self.name_search_edit)
        
        self.desc_search_edit = LineEdit()
        self.desc_search_edit.setPlaceholderText(tr("搜索规则描述..."))
        self.tool_bar_layout.addWidget(self.desc_search_edit)
        
        # 搜索按钮
        self.search_button = PushButton(FluentIcon.SEARCH, tr("搜索"))
        self.search_button.clicked.connect(self._on_search)
        self.tool_bar_layout.addWidget(self.search_button)
        
        # 添加刷新按钮
        self.refresh_button = PushButton(FluentIcon.SYNC, tr("刷新"))
        self.refresh_button.clicked.connect(self._load_alarm_rules)
        self.tool_bar_layout.addWidget(self.refresh_button)
        
        # 添加自动刷新按钮
        self.auto_refresh_button = PushButton(tr("开启自动刷新"))
        self.auto_refresh_button.clicked.connect(self._toggle_auto_refresh)
        self.tool_bar_layout.addWidget(self.auto_refresh_button)
        
        # 添加批量删除按钮
        self.batch_delete_button = PushButton(tr("批量删除"))
        self.batch_delete_button.clicked.connect(self._on_batch_delete)
        self.batch_delete_button.setEnabled(False)  # 初始状态为禁用
        self.tool_bar_layout.addWidget(self.batch_delete_button)
        
        self.tool_bar_layout.addStretch()
    
    def _init_main_content(self):
        """初始化主内容区域（分类面板和表格）"""
        # 主内容区域布局
        self.main_content_layout = QHBoxLayout()
        self.main_content_layout.setSpacing(5)
        self.content_layout.addLayout(self.main_content_layout)
        
        # 初始化左侧分类面板
        self._init_category_panel()
        
        # 初始化右侧报警规则表格
        self._init_alarm_rules_table()
        
        # 加载报警规则数据
        self._load_alarm_rules()
    
    def _init_category_panel(self):
        """初始化左侧分类面板"""
        # 创建分类面板
        self.category_panel = QWidget()
        self.category_panel.setObjectName("category_panel")
        self.category_layout = QVBoxLayout(self.category_panel)
        self.category_layout.setContentsMargins(0, 0, 0, 0)
        self.category_layout.setSpacing(16)
        self.category_panel.setFixedWidth(UIConstants.CATEGORY_PANEL_WIDTH)
        
        # 添加到主内容布局
        self.main_content_layout.addWidget(self.category_panel)
        
        # 初始化分类面板标题和按钮
        self._init_category_header()
        
        # 初始化分类列表容器
        self._init_category_lists_container()
        
        self.category_layout.addStretch()
    
    def _init_category_header(self):
        """初始化分类面板标题和按钮"""
        title_layout = QHBoxLayout()
        title_layout.setSpacing(8)
        title_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 分类面板标题
        self.category_title = SubtitleLabel(tr("报警规则分类"))
        title_layout.addWidget(self.category_title)
        
        # 占位符
        title_layout.addStretch()
        
        # 添加分类按钮
        from qfluentwidgets import ToolButton, FluentIcon
        self.add_category_btn = ToolButton(FluentIcon.ADD)
        self._setup_tool_button(self.add_category_btn, tr("添加分类"), 
                                UIConstants.BUTTON_SIZE, UIConstants.ICON_SIZE)
        self.add_category_btn.clicked.connect(self._show_add_category_dialog)
        title_layout.addWidget(self.add_category_btn)
        
        # 折叠/展开按钮
        self.collapse_btn = ToolButton(FluentIcon.CHEVRON_DOWN_MED)
        self._setup_tool_button(self.collapse_btn, tr("折叠/展开"), 
                                UIConstants.BUTTON_SIZE, UIConstants.ICON_SIZE)
        self.collapse_btn.clicked.connect(self._on_collapse_clicked)
        title_layout.addWidget(self.collapse_btn)
        
        self.category_layout.addLayout(title_layout)
    
    def _setup_tool_button(self, button, tooltip, size, icon_size):
        """设置工具按钮的通用属性"""
        button.setFixedSize(*size)
        button.setIconSize(QSize(*icon_size))
        button.setToolTip(tooltip)
        button.setStyleSheet(UIStyles.get_tool_button_style())
    
    def _init_category_lists_container(self):
        """初始化分类列表容器"""
        # 创建容器
        self.category_lists_container = QWidget()
        self.category_lists_layout = QVBoxLayout(self.category_lists_container)
        self.category_lists_layout.setContentsMargins(0, 0, 0, 0)
        self.category_lists_layout.setSpacing(0)
        self.category_lists_layout.setAlignment(Qt.AlignTop)
        
        # 分类列表（展开状态）
        self.category_list = ListWidget()
        self._setup_list_widget(self.category_list)
        self.category_list.itemClicked.connect(self._on_category_clicked)
        self.category_lists_layout.addWidget(self.category_list)
        
        # 折叠状态下的图标列表
        self.collapsed_icons_list = ListWidget()
        self._setup_list_widget(self.collapsed_icons_list)
        self.collapsed_icons_list.itemClicked.connect(self._on_collapsed_icon_clicked)
        self.collapsed_icons_list.hide()
        self.category_lists_layout.addWidget(self.collapsed_icons_list)
        
        # 添加到主布局
        self.category_layout.addWidget(self.category_lists_container)
    
    def _setup_list_widget(self, list_widget):
        """设置列表控件的通用属性"""
        list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    
    def _init_alarm_rules_table(self):
        """初始化右侧报警规则表格"""
        # 卡片容器
        self.card = CardWidget()
        self.card_layout = QVBoxLayout(self.card)
        self.card_layout.setContentsMargins(5, 20, 10, 20)
        self.card_layout.setSpacing(16)
        
        # 报警规则列表表格
        self.alarm_rules_table = TableWidget(self)
        self.alarm_rules_table.setBorderRadius(8)
        self.alarm_rules_table.setColumnCount(10)  # 增加一列用于复选框
        
        # 设置表头
        headers = [tr(""), tr("名称"), tr("关联任务"), tr("关联通知"), tr("抑制类型"), tr("抑制状态"), tr("报警状态"), 
                  tr("上次报警时间"), tr("创建时间"), tr("操作")]
        self.alarm_rules_table.setHorizontalHeaderLabels(headers)
        
        # 设置表格属性
        self._setup_table_properties()
        
        # 将表格添加到卡片
        self.card_layout.addWidget(self.alarm_rules_table)
        
        # 初始化分页控件
        self._init_pagination_controls()
        
        # 将卡片添加到主内容布局
        self.main_content_layout.addWidget(self.card)
    
    def _setup_table_properties(self):
        """设置表格属性"""
        # 设置列宽
        self.alarm_rules_table.setColumnWidth(0, 50)   # 选择列
        self.alarm_rules_table.setColumnWidth(1, 150)  # 名称
        self.alarm_rules_table.setColumnWidth(2, 150)  # 关联任务
        self.alarm_rules_table.setColumnWidth(3, 150)  # 关联通知
        self.alarm_rules_table.setColumnWidth(4, 120)  # 抑制类型
        self.alarm_rules_table.setColumnWidth(5, 100)  # 抑制状态
        self.alarm_rules_table.setColumnWidth(6, 100)  # 报警状态
        self.alarm_rules_table.setColumnWidth(7, 150)  # 上次报警时间
        self.alarm_rules_table.setColumnWidth(8, 150)  # 创建时间
        self.alarm_rules_table.setColumnWidth(9, 250)  # 操作列
        
        # 设置表格为只读
        self.alarm_rules_table.setEditTriggers(self.alarm_rules_table.NoEditTriggers)
        
        # 设置表格自适应宽度
        self.alarm_rules_table.setSizeAdjustPolicy(self.alarm_rules_table.AdjustToContents)
        self.alarm_rules_table.horizontalHeader().setStretchLastSection(False)
        
        # 创建全选复选框
        self._create_select_all_checkbox()
    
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
        header = self.alarm_rules_table.horizontalHeader()
        QTimer.singleShot(200, lambda: self._position_header_checkbox(header, header_widget))
        # 设置列宽为固定值
        self.alarm_rules_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
    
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

    def _init_pagination_controls(self):
        """初始化分页控件"""
        # 分页控件布局
        self.pagination_layout = QHBoxLayout()
        self.pagination_layout.setSpacing(12)
        self.pagination_layout.addStretch()
        
        # 分页按钮
        self.first_page_btn = PushButton(tr("首页"))
        self.first_page_btn.clicked.connect(self._on_first_page)
        self.pagination_layout.addWidget(self.first_page_btn)
        
        from qfluentwidgets import FluentIcon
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
        self._init_page_size_controls()
        
        self.card_layout.addLayout(self.pagination_layout)
    
    def _init_page_size_controls(self):
        """初始化每页显示条数控件"""
        self.page_size_layout = QHBoxLayout()
        self.page_size_layout.setSpacing(8)
        
        self.page_size_label = QLabel(tr("每页"))
        self.page_size_combo = ComboBox()
        self.page_size_combo.addItems(["5", "10", "20", "50", "100"])
        self.page_size_combo.setCurrentText(str(self.page_size))
        self.page_size_combo.currentTextChanged.connect(self._on_page_size_changed)
        self.page_size_unit = QLabel(tr("条"))
        
        self.page_size_layout.addWidget(self.page_size_label)
        self.page_size_layout.addWidget(self.page_size_combo)
        self.page_size_layout.addWidget(self.page_size_unit)
        self.pagination_layout.addLayout(self.page_size_layout)
    
    def _init_data(self):
        """初始化数据"""
        # 加载分类列表
        self._load_categories()
    
    def _load_categories(self):
        """加载分类列表到左侧ListWidget"""
        try:
            # 清空列表
            self.category_list.clear()
            self.collapsed_icons_list.clear()
            
            # 获取数据库连接
            db_manager = DatabaseManager.get_instance()
            categories = db_manager.category_dao.get_all()
            
            # 只获取报警规则类型的分类
            alarm_categories = [c for c in categories if c.type == "alarm_rule"]
            
            # 保存分类映射
            self.categories = {}
            for category in alarm_categories:
                self.categories[category.name] = category
                
                # 获取图标
                icon = self._get_category_icon(category.icon)
                
                # 创建折叠图标列表项
                self._create_collapsed_icon_item(category, icon)
                
                # 创建展开状态下的完整分类列表项
                item_widget = self._create_category_list_item(category, icon)
                item = QListWidgetItem()
                item.setSizeHint(item_widget.sizeHint())
                item.setData(Qt.UserRole, category.name)
                
                self.category_list.addItem(item)
                self.category_list.setItemWidget(item, item_widget)
            
            # 默认选中第一个分类
            if self.categories:
                self.category_list.setCurrentRow(0)
                first_category_name = next(iter(self.categories.keys()))
                self.selected_category_name = first_category_name
            else:
                self.selected_category_name = None
            
            logger.info("alarm", tr("加载分类列表成功"))
        except Exception as e:
            logger.error_db("alarm", f"{tr('加载分类列表失败')}: {e}")
    
    def _get_category_icon(self, icon_name):
        """获取分类图标"""
        from qfluentwidgets import FluentIcon
        try:
            icon_enum = getattr(FluentIcon, icon_name, FluentIcon.APPLICATION)
            return icon_enum.icon()
        except Exception as e:
            logger.error("alarm", f"加载图标失败: {e}, 分类图标: {icon_name}")
            return FluentIcon.APPLICATION.icon()
    
    def _create_collapsed_icon_item(self, category, icon):
        """创建折叠状态下的图标列表项"""
        collapsed_item = QListWidgetItem()
        collapsed_item.setIcon(icon)
        collapsed_item.setToolTip(category.name)
        collapsed_item.setData(Qt.UserRole, category.name)
        collapsed_item.setTextAlignment(Qt.AlignCenter)
        collapsed_item.setSizeHint(QSize(*UIConstants.BUTTON_SIZE))
        self.collapsed_icons_list.addItem(collapsed_item)
    
    def _create_category_list_item(self, category, icon):
        """创建分类列表项的小部件"""
        # 创建列表项小部件
        item_widget = QWidget()
        item_layout = QHBoxLayout(item_widget)
        item_layout.setContentsMargins(8, 4, 8, 4)
        item_layout.setSpacing(8)
        
        # 添加图标和名称
        self._add_category_icon_name(item_layout, icon, category.name)
        
        # 占位符
        item_layout.addStretch()
        
        # 添加操作按钮
        self._add_category_action_buttons(item_layout, category)
        
        return item_widget
    
    def _add_category_icon_name(self, layout, icon, name):
        """添加分类图标和名称"""
        # 图标和名称容器
        icon_name_container = QWidget()
        icon_name_layout = QHBoxLayout(icon_name_container)
        icon_name_layout.setContentsMargins(0, 0, 0, 0)
        icon_name_layout.setSpacing(8)
        
        # 分类图标
        icon_label = QLabel()
        icon_label.setPixmap(icon.pixmap(*UIConstants.ICON_SIZE))
        icon_label.setFixedSize(*UIConstants.ICON_SIZE)
        icon_name_layout.addWidget(icon_label)
        
        # 分类名称标签
        category_label = QLabel(name)
        category_label.setStyleSheet(UIStyles.get_category_label_style())
        icon_name_layout.addWidget(category_label)
        
        layout.addWidget(icon_name_container)
    
    def _add_category_action_buttons(self, layout, category):
        """添加分类操作按钮"""
        from qfluentwidgets import ToolButton, FluentIcon
        
        # 修改按钮
        edit_button = ToolButton(FluentIcon.EDIT)
        self._setup_small_button(edit_button, tr("修改"))
        edit_button.clicked.connect(
            lambda checked, cname=category.name, cname2=category.name, cicon=category.icon: 
            self._show_edit_category_dialog(cname, cname2, cicon)
        )
        layout.addWidget(edit_button)
        
        # 删除按钮
        delete_button = ToolButton(FluentIcon.DELETE)
        self._setup_small_button(delete_button, tr("删除"))
        delete_button.clicked.connect(
            lambda checked, cname=category.name, cname2=category.name: 
            self._on_delete_category(cname, cname2)
        )
        layout.addWidget(delete_button)
    
    def _setup_small_button(self, button, tooltip):
        """设置小按钮的通用属性"""
        button.setFixedSize(*UIConstants.SMALL_BUTTON_SIZE)
        button.setIconSize(QSize(*UIConstants.SMALL_ICON_SIZE))
        button.setToolTip(tooltip)
        button.setStyleSheet(UIStyles.get_small_button_style())
    
    def _show_message_box(self, title, content, message_type="info"):
        """显示消息框的通用方法"""
        return create_message_box(title, content, self, message_type)
    
    def _create_table_buttons(self, rule):
        """创建表格操作按钮"""
        # 编辑按钮
        edit_button = PushButton(tr("编辑"))
        edit_button.setFixedWidth(60)
        edit_button.setFixedHeight(30)
        edit_button.clicked.connect(lambda checked, r=rule: self._on_edit_alarm_rule(r))
        
        # 切换抑制状态按钮
        toggle_button = PushButton(tr("启用") if not rule.suppressed else tr("禁用"))
        toggle_button.setFixedWidth(60)
        toggle_button.setFixedHeight(30)
        toggle_button.clicked.connect(lambda checked, r=rule: self._on_toggle_suppress(r))
        
        # 删除按钮
        delete_button = PushButton(tr("删除"))
        delete_button.setFixedWidth(60)
        delete_button.setFixedHeight(30)
        delete_button.clicked.connect(lambda checked, r=rule: self._on_delete_alarm_rule(r))
        
        # 创建按钮容器
        button_widget = QWidget()
        button_layout = QHBoxLayout(button_widget)
        button_layout.setContentsMargins(5, 5, 5, 5)
        button_layout.setSpacing(10)
        button_layout.setAlignment(Qt.AlignCenter)
        button_layout.addWidget(edit_button)
        button_layout.addWidget(toggle_button)
        button_layout.addWidget(delete_button)
        
        return button_widget
    
    def _load_alarm_rules(self):
        """从数据库加载报警规则列表并显示在表格中"""
        try:
            # 清空表格
            self.alarm_rules_table.setRowCount(0)
            
            # 清空选择状态
            self.selected_rules.clear()
            self.batch_delete_button.setEnabled(False)
            if self.select_all_checkbox:
                self.select_all_checkbox.setCheckState(Qt.Unchecked)
            
            # 获取数据库连接
            db_manager = DatabaseManager.get_instance()
            
            # 获取搜索关键词
            name_search_text = self.name_search_edit.text().strip() if hasattr(self, 'name_search_edit') else ""
            desc_search_text = self.desc_search_edit.text().strip() if hasattr(self, 'desc_search_edit') else ""
            
            # 使用搜索方法获取报警规则，支持分页
            alarm_rules, total_count = db_manager.alarm_rule_dao.search(
                keyword=None,
                name_keyword=name_search_text if name_search_text else None,
                desc_keyword=desc_search_text if desc_search_text else None,
                category_name=self.selected_category_name,
                page=self.current_page,
                page_size=self.page_size
            )
            
            # 计算总页数
            self.total_pages = max(1, (total_count + self.page_size - 1) // self.page_size)
            
            # 遍历报警规则并添加到表格
            for i, rule in enumerate(alarm_rules):
                self.alarm_rules_table.insertRow(i)
                self._populate_alarm_rule_row(i, rule)
            
            # 更新页码信息
            if hasattr(self, 'page_info_label'):
                self._update_page_info()
            
            logger.info("alarm", tr("加载报警规则列表成功"))
        except Exception as e:
            logger.error_db("alarm", f"{tr('加载报警规则列表失败')}: {e}")
    
    def _populate_alarm_rule_row(self, row_index, rule):
        """填充报警规则行数据"""
        # 添加复选框
        checkbox = QCheckBox()
        checkbox.setProperty("rule_id", rule.id)
        checkbox.stateChanged.connect(lambda state, rule_id=rule.id: self._on_rule_checkbox_changed(rule_id, state))
        
        # 创建复选框容器
        checkbox_widget = QWidget()
        checkbox_layout = QHBoxLayout(checkbox_widget)
        checkbox_layout.addWidget(checkbox)
        checkbox_layout.setAlignment(Qt.AlignCenter)
        checkbox_layout.setContentsMargins(0, 0, 0, 0)
        
        self.alarm_rules_table.setCellWidget(row_index, 0, checkbox_widget)
        
        # 设置名称
        self.alarm_rules_table.setItem(row_index, 1, QTableWidgetItem(rule.name))
        
        # 设置关联任务
        db_manager = DatabaseManager.get_instance()
        task = db_manager.task_dao.get_by_id(rule.task_id)
        task_name = task.name if task else "无"
        self.alarm_rules_table.setItem(row_index, 2, QTableWidgetItem(task_name))
        
        # 设置关联通知（支持多个）
        notifications = db_manager.alarm_rule_dao.get_notifications(rule.id)
        if notifications:
            notification_names = ", ".join([n.name for n in notifications])
        else:
            notification_names = "无"
        self.alarm_rules_table.setItem(row_index, 3, QTableWidgetItem(notification_names))
        
        # 设置抑制类型
        suppression_type = tr("重复报警") if rule.suppression_type == "repeat" else tr("自动抑制")
        self.alarm_rules_table.setItem(row_index, 4, QTableWidgetItem(suppression_type))
        
        # 设置抑制状态
        suppression_status = tr("已抑制") if rule.suppressed else tr("正常")
        suppression_item = QTableWidgetItem(suppression_status)
        # 设置抑制状态颜色
        if rule.suppressed:
            suppression_item.setForeground(QBrush(QColor(255, 165, 0)))  # 橙色
        else:
            suppression_item.setForeground(QBrush(QColor(0, 128, 0)))  # 绿色
        self.alarm_rules_table.setItem(row_index, 5, suppression_item)
        
        # 设置报警状态
        alarm_status = tr(rule.alarm_status) if rule.alarm_status in ["alarm", "recovered", "normal"] else rule.alarm_status
        alarm_item = QTableWidgetItem(alarm_status)
        # 设置报警状态颜色
        if rule.alarm_status == "alarm":
            alarm_item.setForeground(QBrush(QColor(255, 0, 0)))  # 红色
        elif rule.alarm_status == "recovered":
            alarm_item.setForeground(QBrush(QColor(255, 165, 0)))  # 橙色
        else:  # normal
            alarm_item.setForeground(QBrush(QColor(0, 128, 0)))  # 绿色
        self.alarm_rules_table.setItem(row_index, 6, alarm_item)
        
        # 设置上次报警时间
        last_alert = rule.last_alert_at.strftime("%Y-%m-%d %H:%M:%S") if rule.last_alert_at else tr("无")
        self.alarm_rules_table.setItem(row_index, 7, QTableWidgetItem(last_alert))
        
        # 设置创建时间
        time_text = rule.created_at.strftime("%Y-%m-%d %H:%M:%S")
        self.alarm_rules_table.setItem(row_index, 8, QTableWidgetItem(time_text))
        
        # 添加操作按钮
        button_widget = self._create_table_buttons(rule)
        self.alarm_rules_table.setCellWidget(row_index, 9, button_widget)
        
        # 设置行高
        self.alarm_rules_table.setRowHeight(row_index, UIConstants.ROW_HEIGHT)
    
    def _on_search(self):
        """执行搜索操作"""
        self.current_page = 1
        self._load_alarm_rules()
    
    def _on_first_page(self):
        """跳转到第一页"""
        self.current_page = 1
        self._load_alarm_rules()
    
    def _on_prev_page(self):
        """跳转到上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self._load_alarm_rules()
    
    def _on_next_page(self):
        """跳转到下一页"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self._load_alarm_rules()
    
    def _on_last_page(self):
        """跳转到最后一页"""
        self.current_page = self.total_pages
        self._load_alarm_rules()
    
    def _on_page_size_changed(self, page_size_str):
        """改变每页显示条数"""
        self.page_size = int(page_size_str)
        self.current_page = 1
        self._load_alarm_rules()
    
    def _update_page_info(self):
        """更新页码显示信息"""
        self.page_info_label.setText(f"{tr('第')} {self.current_page} / {self.total_pages} {tr('页')}")
        
        # 控制按钮可用性
        self.first_page_btn.setEnabled(self.current_page > 1)
        self.prev_page_btn.setEnabled(self.current_page > 1)
        self.next_page_btn.setEnabled(self.current_page < self.total_pages)
        self.last_page_btn.setEnabled(self.current_page < self.total_pages)
    
    def _on_add_category(self, category_name, icon='APPLICATION'):
        """添加分类到数据库"""
        if not category_name:
            return
        
        try:
            db_manager = DatabaseManager.get_instance()
            db_manager.category_dao.create(
                type="alarm_rule",  # 报警规则页面默认为alarm_rule类型
                name=category_name,
                icon=icon
            )
            
            # 重新加载分类列表和报警规则
            self._load_categories()
            self._load_alarm_rules()
            
            logger.info_db("alarm", f"添加分类成功: {category_name}")
        except Exception as e:
            logger.error_db("alarm", f"{tr('添加分类失败')}: {e}")
            msg_box = self._show_message_box(tr("错误"), f"{tr('添加分类失败')}: {e}")
            msg_box.exec_()
    
    def _on_edit_category(self, category_id, category_name, icon):
        """修改数据库中的分类信息"""
        if not category_name:
            return
        
        try:
            db_manager = DatabaseManager.get_instance()
            db_manager.category_dao.update(
                category_id,
                name=category_name,
                icon=icon
            )
            
            # 重新加载分类列表和报警规则
            self._load_categories()
            self._load_alarm_rules()
            
            logger.info_db("alarm", f"修改分类成功: {category_name}")
        except Exception as e:
            logger.error_db("alarm", f"{tr('修改分类失败')}: {e}")
            msg_box = self._show_message_box(tr("错误"), f"{tr('修改分类失败')}: {e}")
            msg_box.exec_()
    
    def _on_delete_category(self, category_id, category_name):
        """删除数据库中的分类"""
        # 确认删除
        msg_box = self._show_message_box(
            tr("删除确认"),
            f"{tr('确定要删除分类')} '{category_name}' {tr('吗？')}",
            "warning"
        )
        
        if msg_box.exec():
            self._execute_category_delete(category_id, category_name)
    
    def _execute_category_delete(self, category_name, category_name2):
        """执行分类删除操作"""
        try:
            db_manager = DatabaseManager.get_instance()
            
            # 检查是否有报警规则使用该分类
            alarm_rules = db_manager.alarm_rule_dao.get_all()
            rules_in_category = [r for r in alarm_rules if r.category_name == category_name]
            
            if rules_in_category:
                warning_msg_box = self._show_message_box(
                    tr("警告"),
                    f"{tr('该分类下有')} {len(rules_in_category)} {tr('个报警规则，无法删除')}"
                )
                warning_msg_box.exec_()
                return
            
            # 删除分类
            category = self.categories.get(category_name)
            if category:
                db_manager.category_dao.delete(category.id)
            
            # 重新加载分类列表和报警规则
            self._load_categories()
            self._load_alarm_rules()
            
            logger.info_db("alarm", f"删除分类成功: {category_name2}")
        except Exception as e:
            logger.error_db("alarm", f"{tr('删除分类失败')}: {e}")
            error_msg_box = self._show_message_box(tr("错误"), f"{tr('删除分类失败')}: {e}")
            error_msg_box.exec_()
            
    def _show_edit_category_dialog(self, category_name, category_name2, category_icon):
        """显示修改分类对话框"""
        dialog = self._create_category_dialog(category_name2, category_icon, is_edit=True)
        if dialog.exec():
            new_category_name = dialog.categoryLineEdit.text().strip()
            selected_icon = dialog.iconComboBox.currentData()
            new_category_icon = selected_icon.name if selected_icon else category_icon
            if new_category_name and (new_category_name != category_name2 or new_category_icon != category_icon):
                self._on_edit_category(new_category_name, new_category_name, new_category_icon)
    
    def _on_collapse_clicked(self):
        """折叠/展开分类列表"""
        self.is_collapsed = not self.is_collapsed
        
        if self.is_collapsed:
            self._collapse_category_panel()
        else:
            self._expand_category_panel()
    
    def _collapse_category_panel(self):
        """折叠分类侧边栏"""
        # 隐藏标题和添加按钮
        self.category_title.setVisible(False)
        self.add_category_btn.setVisible(False)
        
        # 调整主布局间距
        self.layout.setSpacing(8)
        
        # 设置面板宽度
        self.category_panel.setFixedWidth(UIConstants.COLLAPSED_PANEL_WIDTH)
        self.category_panel.setContentsMargins(0, 0, 0, 0)
        
        # 更新折叠按钮图标和提示
        from qfluentwidgets import FluentIcon
        self.collapse_btn.setIcon(FluentIcon.CHEVRON_RIGHT_MED)
        self.collapse_btn.setToolTip(tr("展开"))
        
        # 调整折叠图标列表样式
        self._setup_collapsed_list_style()
        
        # 更新标题布局
        self._update_title_layout_for_collapsed()
        
        # 切换列表显示
        self.category_list.hide()
        self.collapsed_icons_list.show()
    
    def _expand_category_panel(self):
        """展开分类侧边栏"""
        # 显示标题和添加按钮
        self.category_title.setVisible(True)
        self.add_category_btn.setVisible(True)
        
        # 恢复主布局间距
        self.layout.setSpacing(20)
        
        # 设置面板宽度
        self.category_panel.setFixedWidth(UIConstants.CATEGORY_PANEL_WIDTH)
        
        # 更新折叠按钮图标和提示
        from qfluentwidgets import FluentIcon
        self.collapse_btn.setIcon(FluentIcon.CHEVRON_DOWN_MED)
        self.collapse_btn.setToolTip(tr("折叠"))
        
        # 恢复列表样式
        self._restore_expanded_list_style()
        
        # 重新构建完整的标题布局
        self._rebuild_title_layout_for_expanded()
        
        # 切换列表显示
        self.category_list.show()
        self.collapsed_icons_list.hide()
    
    def _setup_collapsed_list_style(self):
        """设置折叠状态下列表样式"""
        self.category_lists_layout.setContentsMargins(0, 0, 0, 0)
        self.category_list.setContentsMargins(0, 0, 0, 0)
        self.collapsed_icons_list.setContentsMargins(0, 0, 0, 0)
        self.collapsed_icons_list.setIconSize(QSize(20, 20))
        self.collapsed_icons_list.setUniformItemSizes(True)
        self.collapsed_icons_list.setSpacing(0)
        self.collapsed_icons_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.collapsed_icons_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.collapsed_icons_list.setItemAlignment(Qt.AlignmentFlag.AlignCenter)
        self.collapsed_icons_list.setMinimumHeight(24 * len(self.categories) if self.categories else 24)
    
    def _restore_expanded_list_style(self):
        """恢复展开状态下列表样式"""
        self.category_lists_layout.setContentsMargins(0, 0, 0, 0)
        self.category_list.setContentsMargins(0, 0, 0, 0)
        self.collapsed_icons_list.setContentsMargins(0, 0, 0, 0)
        self.category_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.category_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.collapsed_icons_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.collapsed_icons_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    
    def _update_title_layout_for_collapsed(self):
        """更新折叠状态下的标题布局"""
        title_layout = self.category_layout.itemAt(0)
        title_layout.removeWidget(self.category_title)
        title_layout.removeItem(title_layout.itemAt(1))
        title_layout.removeWidget(self.add_category_btn)
        title_layout.removeWidget(self.collapse_btn)
        
        # 重新添加按钮
        title_layout.addWidget(self.collapse_btn)
        title_layout.addStretch()
    
    def _rebuild_title_layout_for_expanded(self):
        """重新构建展开状态下的标题布局"""
        title_layout = self.category_layout.itemAt(0)
        while title_layout.count() > 0:
            item = title_layout.takeAt(0)
            if item.widget():
                title_layout.removeWidget(item.widget())
        
        # 重新添加所有组件
        title_layout.addWidget(self.category_title)
        title_layout.addStretch()
        title_layout.addWidget(self.add_category_btn)
        title_layout.addWidget(self.collapse_btn)
    
    def _on_category_clicked(self, item):
        """展开状态下的分类点击事件处理"""
        category_name = item.data(Qt.UserRole)
        self._select_category(category_name)
    
    def _on_collapsed_icon_clicked(self, item):
        """折叠状态下的分类图标点击事件处理"""
        category_name = item.data(Qt.UserRole)
        self._select_category(category_name)
    
    def _select_category(self, category_name):
        """选择分类并重新加载报警规则"""
        self.selected_category_name = category_name
        self.current_page = 1
        self._load_alarm_rules()
    
    def _show_add_category_dialog(self):
        """显示添加分类对话框"""
        dialog = self._create_category_dialog()
        if dialog.exec():
            category_name = dialog.categoryLineEdit.text().strip()
            if category_name:
                selected_icon = dialog.iconComboBox.currentData()
                if not selected_icon:
                    selected_icon = dialog.available_icons[0]
                # 报警规则页面默认为alarm_rule类型
                self._on_add_category(category_name, selected_icon.name)
    
    def _create_category_dialog(self, category_name="", category_icon="APPLICATION", is_edit=False):
        """创建通用的分类对话框"""
        from qfluentwidgets import MessageBoxBase, SubtitleLabel, LineEdit, ComboBox, FluentIcon
        
        class CategoryMessageBox(MessageBoxBase):
            """自定义分类消息框"""
            
            def __init__(self, category_name, category_icon, is_edit, parent=None):
                super().__init__(parent)
                
                # 设置标题
                title = tr('修改分类') if is_edit else tr('添加分类')
                self.titleLabel = SubtitleLabel(title)
                
                # 分类名称输入框
                self.categoryLineEdit = LineEdit()
                self.categoryLineEdit.setText(category_name)
                self.categoryLineEdit.setPlaceholderText(tr('输入分类名称') if not is_edit else '')
                self.categoryLineEdit.setClearButtonEnabled(True)
                
                # 图标选择下拉框
                self.iconComboBox = ComboBox()
                self.iconComboBox.setPlaceholderText(tr('选择图标'))
                
                # 添加可用图标选项
                self.available_icons = [
                    FluentIcon.APPLICATION,
                    FluentIcon.MESSAGE,
                    FluentIcon.MAIL,
                    FluentIcon.TAG,
                    FluentIcon.FOLDER,
                    FluentIcon.DOCUMENT,
                    FluentIcon.GLOBE,
                    FluentIcon.HOME,
                    FluentIcon.INFO,
                    FluentIcon.SETTING,
                    FluentIcon.RINGER,
                    FluentIcon.CHAT
                ]
                
                # 添加图标选项到下拉框
                for icon in self.available_icons:
                    self.iconComboBox.addItem(icon.name, icon, icon)
                
                # 设置当前图标（编辑模式）
                if is_edit:
                    for i, icon in enumerate(self.available_icons):
                        if icon.name == category_icon:
                            self.iconComboBox.setCurrentIndex(i)
                            break
                else:
                    self.iconComboBox.setCurrentIndex(0)
                
                # 将组件添加到布局中
                self.viewLayout.addWidget(self.titleLabel)
                self.viewLayout.addWidget(self.categoryLineEdit)
                self.viewLayout.addWidget(self.iconComboBox)
                
                # 设置对话框的最小宽度
                self.widget.setMinimumWidth(350 if is_edit else 400)
                
                # 将按钮文本替换为中文
                self.yesButton.setText(tr('确认'))
                self.cancelButton.setText(tr('取消'))
        
        return CategoryMessageBox(category_name, category_icon, is_edit, self)
    
    def _on_edit_category(self, category_name, new_category_name, new_category_icon):
        """修改数据库中的分类信息"""
        if not new_category_name:
            return
        
        try:
            db_manager = DatabaseManager.get_instance()
            category = self.categories.get(category_name)
            if category:
                db_manager.category_dao.update(
                    category.id,
                    name=new_category_name,
                    icon=new_category_icon
                )
            
            # 重新加载分类列表和报警规则
            self._load_categories()
            self._load_alarm_rules()
            
            logger.info_db("alarm", f"修改分类成功: {new_category_name}")
        except Exception as e:
            logger.error_db("alarm", f"{tr('修改分类失败')}: {e}")
            msg_box = self._show_message_box(tr("错误"), f"{tr('修改分类失败')}: {e}")
            msg_box.exec_()
    
    def _on_add_alarm_rule(self):
        """添加报警规则按钮点击事件"""
        if not self.selected_category_name:
            msg_box = self._show_message_box(tr("提示"), tr("请先选择一个分类"))
            msg_box.exec_()
            return
        
        dialog = AlarmRuleEditDialog(self, category_name=self.selected_category_name)
        
        if dialog.exec_():
            self._load_alarm_rules()
            logger.info_db("alarm", tr("添加报警规则成功"))
    
    def _on_edit_alarm_rule(self, rule):
        """编辑报警规则按钮点击事件"""
        dialog = AlarmRuleEditDialog(self, rule)
        dialog.title.setText(tr("编辑报警规则"))
        
        if dialog.exec_():
            self._load_alarm_rules()
            logger.info_db("alarm", f"{tr('编辑报警规则成功')}: {rule.name}")
    
    def _on_toggle_suppress(self, rule):
        """切换抑制状态按钮点击事件"""
        try:
            # 获取数据库连接
            db_manager = DatabaseManager.get_instance()
            
            # 切换抑制状态
            new_status = not rule.suppressed
            db_manager.alarm_rule_dao.update(rule.id, suppressed=new_status)
            
            # 记录日志
            logger.info_db("alarm", f"{rule.name} {tr('抑制状态已')}{tr('启用') if new_status else tr('禁用')}")
            
            # 重新加载报警规则列表
            self._load_alarm_rules()
        except Exception as e:
            logger.error_db("alarm", f"{tr('切换抑制状态失败')}: {e}")
            # 显示错误消息
            msg_box = self._show_message_box(tr("错误"), f"{tr('切换抑制状态失败')}: {e}")
            msg_box.exec_()
    
    def _on_delete_alarm_rule(self, rule):
        """删除报警规则按钮点击事件"""
        msg_box = self._show_message_box(
            tr("删除确认"), 
            f"{tr('确定要删除报警规则')} '{rule.name}' {tr('吗？')}"
        )
        
        if msg_box.exec_():
            self._execute_alarm_rule_delete(rule)
    
    def _execute_alarm_rule_delete(self, rule):
        """执行报警规则删除操作"""
        try:
            db_manager = DatabaseManager.get_instance()
            db_manager.alarm_rule_dao.delete(rule.id)
            
            # 重新加载报警规则列表
            self._load_alarm_rules()
            
            logger.info_db("alarm", f"{tr('删除报警规则成功')}: {rule.name}")
        except Exception as e:
            error_msg_box = self._show_message_box(
                tr("错误"), 
                f"{tr('删除报警规则失败')}: {e}"
            )
            error_msg_box.exec_()
            logger.error_db("alarm", f"{tr('删除报警规则失败')}: {e}")
    
    def _on_rule_checkbox_changed(self, rule_id, state):
        """单个复选框状态改变事件"""
        if state == Qt.Checked:
            self.selected_rules.add(rule_id)
        else:
            self.selected_rules.discard(rule_id)
        
        # 更新全选复选框状态
        self._update_select_all_checkbox()
        
        # 更新批量删除按钮状态
        self.batch_delete_button.setEnabled(len(self.selected_rules) > 0)
    
    def _on_select_all_changed(self, state):
        """全选复选框状态改变事件"""
        # 临时断开信号，避免递归调用
        self.select_all_checkbox.blockSignals(True)
        
        if state == Qt.Checked:
            # 全选
            self._select_all_rules()
        else:
            # 取消全选
            self._deselect_all_rules()
        
        self.select_all_checkbox.blockSignals(False)
        
        # 更新批量删除按钮状态
        self.batch_delete_button.setEnabled(len(self.selected_rules) > 0)
    
    def _select_all_rules(self):
        """全选所有当前页面的规则"""
        self.selected_rules.clear()
        for row in range(self.alarm_rules_table.rowCount()):
            checkbox_widget = self.alarm_rules_table.cellWidget(row, 0)
            if checkbox_widget:
                checkbox = checkbox_widget.findChild(QCheckBox)
                if checkbox:
                    checkbox.blockSignals(True)
                    checkbox.setChecked(True)
                    checkbox.blockSignals(False)
                    rule_id = checkbox.property("rule_id")
                    if rule_id:
                        self.selected_rules.add(rule_id)
    
    def _deselect_all_rules(self):
        """取消全选所有规则"""
        self.selected_rules.clear()
        for row in range(self.alarm_rules_table.rowCount()):
            checkbox_widget = self.alarm_rules_table.cellWidget(row, 0)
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
        
        for row in range(self.alarm_rules_table.rowCount()):
            checkbox_widget = self.alarm_rules_table.cellWidget(row, 0)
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
    
    def _on_batch_delete(self):
        """批量删除按钮点击事件"""
        if not self.selected_rules:
            msg_box = self._show_message_box(tr("提示"), tr("请选择要删除的报警规则"))
            msg_box.exec_()
            return
        
        # 确认删除
        msg_box = self._show_message_box(
            tr("批量删除确认"), 
            f"{tr('确定要删除选中的')} {len(self.selected_rules)} {tr('个报警规则吗？')}",
            "warning"
        )
        
        if msg_box.exec_():
            self._execute_batch_delete()
    
    def _execute_batch_delete(self):
        """执行批量删除操作"""
        try:
            db_manager = DatabaseManager.get_instance()
            deleted_count = 0
            error_count = 0
            
            for rule_id in list(self.selected_rules):  # 使用list副本避免修改集合
                try:
                    db_manager.alarm_rule_dao.delete(rule_id)
                    deleted_count += 1
                except Exception as e:
                    error_count += 1
                    logger.error_db("alarm", f"{tr('删除报警规则失败')}: {e}")
            
            # 清空选择
            self.selected_rules.clear()
            
            # 重新加载数据
            self._load_alarm_rules()
            
            # 显示结果
            if error_count == 0:
                msg_box = self._show_message_box(
                    tr("成功"), 
                    f"{tr('成功删除')} {deleted_count} {tr('个报警规则')}"
                )
            else:
                msg_box = self._show_message_box(
                    tr("部分成功"), 
                    f"{tr('成功删除')} {deleted_count} {tr('个报警规则，')} {error_count} {tr('个删除失败')}",
                    "warning"
                )
            msg_box.exec_()
            
            logger.info_db("alarm", f"{tr('批量删除报警规则完成')}: 成功 {deleted_count} 个，失败 {error_count} 个")
            
        except Exception as e:
            logger.error_db("alarm", f"{tr('批量删除报警规则失败')}: {e}")
            error_msg_box = self._show_message_box(tr("错误"), f"{tr('批量删除失败')}: {e}")
            error_msg_box.exec_()
    
    def _toggle_auto_refresh(self):
        """切换自动刷新状态按钮点击事件"""
        try:
            if self.is_auto_refresh_enabled:
                # 关闭自动刷新
                self.auto_refresh_timer.stop()
                self.auto_refresh_button.setText(tr("开启自动刷新"))
                self.is_auto_refresh_enabled = False
                logger.info("alarm", tr("已关闭报警规则自动刷新"))
            else:
                # 开启自动刷新
                self.auto_refresh_timer.start()
                self.auto_refresh_button.setText(tr("关闭自动刷新"))
                self.is_auto_refresh_enabled = True
                logger.info("alarm", tr("已开启报警规则自动刷新"))
        except Exception as e:
            logger.error_db("alarm", f"{tr('切换自动刷新状态失败')}: {e}")
            # 显示错误消息
            msg_box = self._show_message_box(tr("错误"), f"{tr('切换自动刷新状态失败')}: {e}")
            msg_box.exec_()
    
    def _update_ui_texts(self):
        """更新UI文本"""
        # 更新页面标题和描述
        self.title_label.setText(tr("报警规则管理"))
        self.desc_label.setText(tr("管理任务的报警规则和通知设置"))
        
        # 更新按钮文本
        self.add_button.setText(tr("添加报警规则"))
        self.refresh_button.setText(tr("刷新"))
        self.auto_refresh_button.setText(tr("关闭自动刷新") if self.is_auto_refresh_enabled else tr("开启自动刷新"))
        self.batch_delete_button.setText(tr("批量删除"))
        
        # 更新搜索框占位符
        if hasattr(self, 'name_search_edit'):
            self.name_search_edit.setPlaceholderText(tr("搜索规则名称..."))
        
        if hasattr(self, 'desc_search_edit'):
            self.desc_search_edit.setPlaceholderText(tr("搜索规则描述..."))
        
        # 更新搜索按钮文本
        if hasattr(self, 'search_button'):
            self.search_button.setText(tr("搜索"))
        
        # 更新分页按钮文本
        if hasattr(self, 'first_page_btn'):
            self.first_page_btn.setText(tr("首页"))
            self.prev_page_btn.setText(tr("上一页"))
            self.next_page_btn.setText(tr("下一页"))
            self.last_page_btn.setText(tr("末页"))
            
            # 更新分页信息
            self._update_page_info()
            
            # 更新每页显示条数相关文本
            self.page_size_label.setText(tr("每页"))
            self.page_size_unit.setText(tr("条"))
        
        # 重新加载数据以更新表格内容
        self._load_alarm_rules()