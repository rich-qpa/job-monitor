#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础页面管理类
提供统一的页面结构和通用功能
"""

from PyQt5.QtCore import Qt, QSize
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QListWidgetItem, QLabel, QHeaderView
from qfluentwidgets import TitleLabel, SubtitleLabel, PushButton, ListWidget, CardWidget, TableWidget, LineEdit, ComboBox
from src.utils.i18n import tr
from src.utils.logger import logger
from src.database.db_manager import DatabaseManager


class BasePageConstants:
    """基础页面常量"""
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


class BasePageStyles:
    """基础页面样式"""
    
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


class BaseManagementPage(QWidget):
    """
    基础页面管理类
    提供统一的页面结构和通用功能
    """
    
    def __init__(self, page_title="", page_desc="", category_type="", dialog_class=None):
        """
        初始化基础页面管理类
        
        Args:
            page_title: 页面标题
            page_desc: 页面描述
            category_type: 分类类型（如"task"、"alarm"、"notification"）
            dialog_class: 编辑对话框类
        """
        super().__init__()
        
        self.page_title = page_title
        self.page_desc = page_desc
        self.category_type = category_type
        self.dialog_class = dialog_class
        
        # 分页相关属性
        self.current_page = 1
        self.page_size = BasePageConstants.DEFAULT_PAGE_SIZE
        self.total_pages = 1
        
        # 初始化变量
        self.selected_category_name = None
        self.categories = {}
        self.is_collapsed = False
        
        # 批量操作相关
        self.selected_items = set()  # 存储选中的项目ID
        self.select_all_checkbox = None  # 全选复选框
        
        # 设置页面布局
        self._setup_page_layout()
        
        # 初始化页面组件
        self._init_widgets()
        
        # 初始化数据
        self._init_data()
    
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
    
    def _init_title_section(self):
        """初始化页面标题区域"""
        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 5)
        self.content_layout.addLayout(title_layout)
        
        # 页面标题
        self.title_label = TitleLabel(self.page_title)
        title_layout.addWidget(self.title_label)
        
        # 添加间距
        title_layout.addSpacing(10)
        
        # 页面描述
        self.desc_label = SubtitleLabel(self.page_desc)
        title_layout.addWidget(self.desc_label)
        
        # 添加伸缩项
        title_layout.addStretch()
    
    def _init_toolbar(self):
        """初始化工具栏（子类可重写）"""
        self.tool_bar_layout = QHBoxLayout()
        self.content_layout.addLayout(self.tool_bar_layout)
        
        # 添加按钮
        from qfluentwidgets import FluentIcon
        self.add_button = PushButton(FluentIcon.ADD, tr("添加"))
        self.add_button.clicked.connect(self._on_add_item)
        self.tool_bar_layout.addWidget(self.add_button)
        
        # 搜索框
        self.name_search_edit = LineEdit()
        self.name_search_edit.setPlaceholderText(tr("搜索名称..."))
        self.tool_bar_layout.addWidget(self.name_search_edit)
        
        self.desc_search_edit = LineEdit()
        self.desc_search_edit.setPlaceholderText(tr("搜索描述..."))
        self.tool_bar_layout.addWidget(self.desc_search_edit)
        
        # 搜索按钮
        self.search_button = PushButton(FluentIcon.SEARCH, tr("搜索"))
        self.search_button.clicked.connect(self._on_search)
        self.tool_bar_layout.addWidget(self.search_button)
        
        # 批量删除按钮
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
        
        # 初始化右侧表格
        self._init_data_table()
        
        # 加载数据
        self._load_data()
    
    def _init_category_panel(self):
        """初始化左侧分类面板"""
        # 创建分类面板
        self.category_panel = QWidget()
        self.category_panel.setObjectName("category_panel")
        self.category_layout = QVBoxLayout(self.category_panel)
        self.category_layout.setContentsMargins(0, 0, 0, 0)
        self.category_layout.setSpacing(16)
        self.category_panel.setFixedWidth(BasePageConstants.CATEGORY_PANEL_WIDTH)
        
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
        self.category_title = SubtitleLabel(tr("分类"))
        title_layout.addWidget(self.category_title)
        
        # 占位符
        title_layout.addStretch()
        
        # 添加分类按钮
        from qfluentwidgets import ToolButton, FluentIcon
        self.add_category_btn = ToolButton(FluentIcon.ADD)
        self._setup_tool_button(self.add_category_btn, tr("添加分类"), 
                                BasePageConstants.BUTTON_SIZE, BasePageConstants.ICON_SIZE)
        self.add_category_btn.clicked.connect(self._show_add_category_dialog)
        title_layout.addWidget(self.add_category_btn)
        
        # 折叠/展开按钮
        self.collapse_btn = ToolButton(FluentIcon.CHEVRON_DOWN_MED)
        self._setup_tool_button(self.collapse_btn, tr("折叠/展开"), 
                                BasePageConstants.BUTTON_SIZE, BasePageConstants.ICON_SIZE)
        self.collapse_btn.clicked.connect(self._on_collapse_clicked)
        title_layout.addWidget(self.collapse_btn)
        
        self.category_layout.addLayout(title_layout)
    
    def _setup_tool_button(self, button, tooltip, size, icon_size):
        """设置工具按钮的通用属性"""
        button.setFixedSize(*size)
        button.setIconSize(QSize(*icon_size))
        button.setToolTip(tooltip)
        button.setStyleSheet(BasePageStyles.get_tool_button_style())
    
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
    
    def _init_data_table(self):
        """初始化数据表格（子类可重写）"""
        # 卡片容器
        self.card = CardWidget()
        self.card_layout = QVBoxLayout(self.card)
        self.card_layout.setContentsMargins(5, 20, 10, 20)
        self.card_layout.setSpacing(16)
        
        # 数据列表表格
        self.data_table = TableWidget(self)
        self.data_table.setBorderRadius(8)
        self.data_table.setColumnCount(7)  # 增加一列用于复选框
        
        # 设置表头（子类可重写）
        headers = [tr(""), tr("名称"), tr("类型"), tr("状态"), tr("创建时间"), tr("操作")]
        self.data_table.setHorizontalHeaderLabels(headers)
        
        # 设置表格属性
        self._setup_table_properties()
        
        # 将表格添加到卡片
        self.card_layout.addWidget(self.data_table)
        
        # 初始化分页控件
        self._init_pagination_controls()
        
        # 将卡片添加到主内容布局
        self.main_content_layout.addWidget(self.card)
    
    def _setup_table_properties(self):
        """设置表格属性"""
        # 设置列宽
        self.data_table.setColumnWidth(0, 50)   # 选择列
        self.data_table.setColumnWidth(1, 150)  # 名称
        self.data_table.setColumnWidth(3, 80)   # 状态
        self.data_table.setColumnWidth(4, 180)  # 创建时间
        self.data_table.setColumnWidth(5, 180)  # 操作列
        
        # 设置描述列自动拉伸
        self.data_table.horizontalHeader().setSectionResizeMode(
            2, self.data_table.horizontalHeader().Stretch
        )
        
        # 设置表格为只读
        self.data_table.setEditTriggers(self.data_table.NoEditTriggers)
        
        # 设置表格自适应宽度
        self.data_table.setSizeAdjustPolicy(self.data_table.AdjustToContents)
        self.data_table.horizontalHeader().setStretchLastSection(False)
        
        # 创建全选复选框
        self._create_select_all_checkbox()
    
    def _create_select_all_checkbox(self):
        """创建全选复选框"""
        self.select_all_checkbox = QLabel()  # 占位符，子类可实现具体逻辑
    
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
            
            # 只获取指定类型的分类
            filtered_categories = [c for c in categories if c.type == self.category_type]
            
            # 保存分类映射
            self.categories = {}
            for category in filtered_categories:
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
            
            logger.info("base_page", tr("加载分类列表成功"))
        except Exception as e:
            logger.error_db("base_page", f"{tr('加载分类列表失败')}: {e}")
    
    def _get_category_icon(self, icon_name):
        """获取分类图标"""
        from qfluentwidgets import FluentIcon
        try:
            icon_enum = getattr(FluentIcon, icon_name, FluentIcon.APPLICATION)
            return icon_enum.icon()
        except Exception as e:
            logger.error("base_page", f"加载图标失败: {e}, 分类图标: {icon_name}")
            return FluentIcon.APPLICATION.icon()
    
    def _create_collapsed_icon_item(self, category, icon):
        """创建折叠状态下的图标列表项"""
        collapsed_item = QListWidgetItem()
        collapsed_item.setIcon(icon)
        collapsed_item.setToolTip(category.name)
        collapsed_item.setData(Qt.UserRole, category.name)
        collapsed_item.setTextAlignment(Qt.AlignCenter)
        collapsed_item.setSizeHint(QSize(*BasePageConstants.BUTTON_SIZE))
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
        icon_label.setPixmap(icon.pixmap(*BasePageConstants.ICON_SIZE))
        icon_label.setFixedSize(*BasePageConstants.ICON_SIZE)
        icon_name_layout.addWidget(icon_label)
        
        # 分类名称标签
        category_label = QLabel(name)
        category_label.setStyleSheet(BasePageStyles.get_category_label_style())
        icon_name_layout.addWidget(category_label)
        
        layout.addWidget(icon_name_container)
    
    def _add_category_action_buttons(self, layout, category):
        """添加分类操作按钮（子类可重写）"""
        from qfluentwidgets import ToolButton, FluentIcon
        
        # 修改按钮
        edit_button = ToolButton(FluentIcon.EDIT)
        self._setup_small_button(edit_button, tr("修改"))
        edit_button.clicked.connect(
            lambda checked, cid=category.id, cname=category.name, cicon=category.icon: 
            self._show_edit_category_dialog(cid, cname, cicon)
        )
        layout.addWidget(edit_button)
        
        # 删除按钮
        delete_button = ToolButton(FluentIcon.DELETE)
        self._setup_small_button(delete_button, tr("删除"))
        delete_button.clicked.connect(
            lambda checked, cid=category.id, cname=category.name: 
            self._on_delete_category(cid, cname)
        )
        layout.addWidget(delete_button)
    
    def _setup_small_button(self, button, tooltip):
        """设置小按钮的通用属性"""
        button.setFixedSize(*BasePageConstants.SMALL_BUTTON_SIZE)
        button.setIconSize(QSize(*BasePageConstants.SMALL_ICON_SIZE))
        button.setToolTip(tooltip)
        button.setStyleSheet(BasePageStyles.get_small_button_style())
    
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
        self.category_panel.setFixedWidth(BasePageConstants.COLLAPSED_PANEL_WIDTH)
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
        self.category_panel.setFixedWidth(BasePageConstants.CATEGORY_PANEL_WIDTH)
        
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
        """选择分类并重新加载数据"""
        self.selected_category_name = category_name
        self.current_page = 1
        self._load_data()
    
    def _show_add_category_dialog(self):
        """显示添加分类对话框（子类可重写）"""
        pass
    
    def _show_edit_category_dialog(self, category_id, category_name, category_icon):
        """显示修改分类对话框（子类可重写）"""
        pass
    
    def _on_add_category(self, category_name, icon='APPLICATION'):
        """添加分类到数据库"""
        if not category_name:
            return
        
        try:
            db_manager = DatabaseManager.get_instance()
            db_manager.category_dao.create(
                type=self.category_type,
                name=category_name,
                icon=icon
            )
            
            # 重新加载分类列表和数据
            self._load_categories()
            self._load_data()
            
            logger.info_db("base_page", f"添加分类成功: {category_name}")
        except Exception as e:
            logger.error_db("base_page", f"{tr('添加分类失败')}: {e}")
            self._show_message_box(tr("错误"), f"{tr('添加分类失败')}: {e}")
    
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
            
            # 重新加载分类列表和数据
            self._load_categories()
            self._load_data()
            
            logger.info_db("base_page", f"修改分类成功: {category_name}")
        except Exception as e:
            logger.error_db("base_page", f"{tr('修改分类失败')}: {e}")
            self._show_message_box(tr("错误"), f"{tr('修改分类失败')}: {e}")
    
    def _on_delete_category(self, category_id, category_name):
        """删除数据库中的分类"""
        # 确认删除
        if self._show_confirm_dialog(
            tr("删除确认"),
            f"{tr('确定要删除分类')} '{category_name}' {tr('吗？')}"
        ):
            self._execute_category_delete(category_id, category_name)
    
    def _execute_category_delete(self, category_id, category_name):
        """执行分类删除操作"""
        try:
            db_manager = DatabaseManager.get_instance()
            
            # 检查是否有项目使用该分类
            if self._has_items_in_category(category_id):
                self._show_message_box(
                    tr("警告"),
                    f"{tr('该分类下有项目，无法删除')}"
                )
                return
            
            # 删除分类
            db_manager.category_dao.delete(category_id)
            
            # 重新加载分类列表和数据
            self._load_categories()
            self._load_data()
            
            logger.info_db("base_page", f"删除分类成功: {category_name}")
        except Exception as e:
            logger.error_db("base_page", f"{tr('删除分类失败')}: {e}")
            self._show_message_box(tr("错误"), f"{tr('删除分类失败')}: {e}")
    
    def _has_items_in_category(self, category_id):
        """检查分类下是否有项目（子类必须实现）"""
        raise NotImplementedError("子类必须实现此方法")
    
    def _on_add_item(self):
        """添加项目按钮点击事件"""
        if not self.selected_category_name:
            self._show_message_box(tr("提示"), tr("请先选择一个分类"))
            return
        
        dialog = self.dialog_class(self, category_name=self.selected_category_name)
        
        if dialog.exec_():
            self._load_data()
            logger.info_db("base_page", tr("添加项目成功"))
    
    def _on_search(self):
        """执行搜索操作"""
        self.current_page = 1
        self._load_data()
    
    def _on_first_page(self):
        """跳转到第一页"""
        self.current_page = 1
        self._load_data()
    
    def _on_prev_page(self):
        """跳转到上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self._load_data()
    
    def _on_next_page(self):
        """跳转到下一页"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self._load_data()
    
    def _on_last_page(self):
        """跳转到最后一页"""
        self.current_page = self.total_pages
        self._load_data()
    
    def _on_page_size_changed(self, page_size_str):
        """改变每页显示条数"""
        self.page_size = int(page_size_str)
        self.current_page = 1
        self._load_data()
    
    def _update_page_info(self):
        """更新页码显示信息"""
        self.page_info_label.setText(f"{tr('第')} {self.current_page} / {self.total_pages} {tr('页')}")
        
        # 控制按钮可用性
        self.first_page_btn.setEnabled(self.current_page > 1)
        self.prev_page_btn.setEnabled(self.current_page > 1)
        self.next_page_btn.setEnabled(self.current_page < self.total_pages)
        self.last_page_btn.setEnabled(self.current_page < self.total_pages)
    
    def _load_data(self):
        """加载数据（子类必须实现）"""
        raise NotImplementedError("子类必须实现此方法")
    
    def _on_batch_delete(self):
        """批量删除按钮点击事件（子类可重写）"""
        pass
    
    def _show_message_box(self, title, content, message_type="info"):
        """显示消息框的通用方法"""
        from src.utils.ui_utils import create_message_box
        return create_message_box(title, content, self, message_type)
    
    def _show_confirm_dialog(self, title, content):
        """显示确认对话框"""
        from qfluentwidgets import MessageBox
        msg_box = MessageBox(title, content, self)
        msg_box.yesButton.setText(tr("确认"))
        msg_box.cancelButton.setText(tr("取消"))
        return msg_box.exec()