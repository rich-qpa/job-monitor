#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统设置页面
"""
import os
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider,
    QFileDialog, QLineEdit
)
from src.database.db_manager import DatabaseManager
from src.utils.i18n import translator, tr
from src.utils.ui_utils import create_message_box
from qfluentwidgets import (
    TitleLabel, SubtitleLabel, FluentIcon,
    PushButton, MessageBox, CardWidget, PushSettingCard,
    RangeSettingCard, ComboBoxSettingCard
)


class SettingsPage(QWidget):
    """
    系统设置页面
    用于管理系统级别的配置，包括最大日志数量和运行目录
    """
    
    def __init__(self, main_window=None):
        """
        初始化设置页面
        
        Args:
            main_window: 主窗口实例
        """
        super().__init__()
        
        # 保存主窗口引用
        self.main_window = main_window
        
        # 获取数据库管理器实例
        self.db_manager = DatabaseManager.get_instance()
        
        # 初始化设置值
        self.working_dir = os.getcwd()
        self.max_logs = 5000
        self.language = "zh_CN"
        
        # 从数据库加载设置
        self._load_settings_from_db()
        
        # 设置页面布局
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(20)
        self.layout.setAlignment(Qt.AlignTop)  # 设置垂直对齐方式为顶部
        
        # 初始化页面组件
        self._init_widgets()
        
        # 连接PushSettingCard的信号，处理文件夹选择
        self.working_dir_card.clicked.connect(self._on_dir_button_clicked)
    
    def _load_settings_from_db(self):
        """
        从数据库加载设置
        """
        # 从数据库加载运行目录
        saved_dir = self.db_manager.setting_dao.get_value("working_dir")
        if saved_dir:
            self.working_dir = saved_dir
        
        # 从数据库加载最大日志数量
        saved_max_logs = self.db_manager.setting_dao.get_value("max_logs")
        if saved_max_logs:
            self.max_logs = int(saved_max_logs)
        
        # 从数据库加载语言设置
        saved_language = self.db_manager.setting_dao.get_value("language")
        if saved_language:
            self.language = saved_language
            # 设置当前语言
            translator.set_language(saved_language)
    
    def _init_widgets(self):
        """
        初始化页面组件
        """
        # 页面标题区域
        title_layout = QVBoxLayout()
        self.layout.addLayout(title_layout)
        
        # 页面标题
        self.title_label = TitleLabel(tr("系统设置"))
        title_layout.addWidget(self.title_label)
        
        # 页面描述
        self.desc_label = SubtitleLabel(tr("管理系统级别的配置选项"))
        title_layout.addWidget(self.desc_label)
        
        # 最大日志数量设置卡片 - 使用RangeSettingCard组件
        from qfluentwidgets.common.config import RangeConfigItem, RangeValidator
        from qfluentwidgets.common.config import OptionsConfigItem, OptionsValidator
        
        # 创建临时配置项用于RangeSettingCard
        self.max_logs_config = RangeConfigItem(
            group="System",
            name="MaxLogs",
            default=self.max_logs,
            validator=RangeValidator(1000, 20000)
        )
        
        self.max_logs_card = RangeSettingCard(
            configItem=self.max_logs_config,
            icon=FluentIcon.TILES,
            title=tr("最大日志数量"),
            content=tr("设置系统中保存的最大日志记录条数")
        )
        # 将卡片添加到主布局
        self.layout.addWidget(self.max_logs_card)
        
        # 运行目录设置卡片 - 使用PushSettingCard组件
        self.working_dir_card = PushSettingCard(
            text=tr("选择文件夹"),
            icon=FluentIcon.DOWNLOAD,
            title=tr("运行目录"),
            content=self.working_dir
        )
        # 将卡片添加到主布局
        self.layout.addWidget(self.working_dir_card)
        
        # 语言设置卡片 - 使用ComboBoxSettingCard组件
        self.language_config = OptionsConfigItem(
            group="System",
            name="Language",
            default=self.language,
            validator=OptionsValidator(["zh_CN", "en_US"])
        )
        
        self.language_card = ComboBoxSettingCard(
            configItem=self.language_config,
            icon=FluentIcon.LANGUAGE,
            title=tr("语言设置"),
            content=tr("选择应用程序显示语言"),
            texts=[tr("简体中文"), tr("English")]
        )
        # 连接语言变化信号
        self.language_card.comboBox.currentIndexChanged.connect(self._on_language_changed)
        # 将卡片添加到主布局
        self.layout.addWidget(self.language_card)
        
        # 保存按钮布局
        self.button_layout = QHBoxLayout()
        self.button_layout.setSpacing(12)
        self.button_layout.addStretch()
        
        # 保存设置按钮
        self.save_button = PushButton(FluentIcon.SAVE, tr("保存设置"))
        self.save_button.clicked.connect(self._save_settings)
        self.button_layout.addWidget(self.save_button)
        
        # 重置按钮
        self.reset_button = PushButton(FluentIcon.ROTATE, tr("重置为默认值"))
        self.reset_button.clicked.connect(self._reset_settings)
        self.button_layout.addWidget(self.reset_button)
        
        self.layout.addLayout(self.button_layout)
    
    def _on_dir_button_clicked(self):
        """
        处理PushSettingCard的点击事件，打开文件夹选择对话框
        """
        from PyQt5.QtWidgets import QFileDialog
        
        # 打开文件夹选择对话框
        directory = QFileDialog.getExistingDirectory(
            self, "选择运行目录", self.working_dir, QFileDialog.ShowDirsOnly
        )
        
        # 如果用户选择了目录，更新working_dir和卡片内容
        if directory:
            self.working_dir = directory
            self.working_dir_card.setContent(directory)
    
    def _save_settings(self):
        """
        保存设置到数据库
        """
        try:
            # 获取当前设置值 - 通过配置项获取值
            self.max_logs = self.max_logs_config.value
            
            # 保存到数据库
            self.db_manager.setting_dao.set_setting("working_dir", self.working_dir, "运行目录")
            self.db_manager.setting_dao.set_setting("max_logs", str(self.max_logs), "最大日志数量")
            self.db_manager.setting_dao.set_setting("language", self.language, "语言设置")
            
            # 显示保存成功的提示
            msg_box = create_message_box(tr("保存成功"), 
                                     f"{tr('设置已保存')}：\n- {tr('最大日志数量')}：{self.max_logs}\n- {tr('运行目录')}：{self.working_dir}\n- {tr('语言')}：{self.language}", 
                                     self, "info")
            msg_box.exec_()
            
        except Exception as e:
            # 显示保存失败的提示
            msg_box = create_message_box(tr("保存失败"), 
                                     f"{tr('保存设置时发生错误')}：{str(e)}", 
                                     self, "error")
            msg_box.exec_()
    
    def _on_language_changed(self, index):
        """
        处理语言变化事件
        
        Args:
            index: 选中的语言索引
        """
        # 根据索引设置语言
        languages = ["zh_CN", "en_US"]
        language = languages[index]
        self.language = language
        
        # 保存到数据库
        self.db_manager.setting_dao.set_setting("language", language, "语言设置")
        
        # 显示设置成功的提示，告知用户重启后生效
        msg_box = create_message_box(tr("提示"), tr("语言设置已保存，将在重启后生效"), self, "info")
        msg_box.exec_()
    
    def _update_ui_texts(self):
        """
        更新UI文本
        """
        # 更新页面标题和描述
        self.title_label.setText(tr("系统设置"))
        self.desc_label.setText(tr("管理系统级别的配置选项"))
        
        # 更新最大日志数量卡片文本
        self.max_logs_card.titleLabel.setText(tr("最大日志数量"))
        self.max_logs_card.contentLabel.setText(tr("设置系统中保存的最大日志记录条数"))
        
        # 更新运行目录卡片文本
        self.working_dir_card.titleLabel.setText(tr("运行目录"))
        self.working_dir_card.contentLabel.setText(self.working_dir)
        
        # 更新语言设置卡片文本
        self.language_card.titleLabel.setText(tr("语言设置"))
        self.language_card.contentLabel.setText(tr("选择应用程序显示语言"))
        # 使用comboBox.setItemText方法更新选项文本
        self.language_card.comboBox.setItemText(0, tr("简体中文"))
        self.language_card.comboBox.setItemText(1, tr("English"))
        
        # 更新按钮文本
        self.save_button.setText(tr("保存设置"))
        self.reset_button.setText(tr("重置为默认值"))
    
    def _reset_settings(self):
        """
        重置设置为默认值
        """
        # 创建确认消息框
        msg_box = create_message_box(tr("确认重置"), tr("确定要将所有设置重置为默认值吗？"), self, "warning")
        
        # 显示消息框并获取结果
        if msg_box.exec_():
            # 重置为默认值
            default_logs = 5000
            default_dir = os.getcwd()
            default_language = "zh_CN"
            
            # 更新UI
            # 重置日志数量
            self.max_logs = default_logs
            self.max_logs_card.setValue(default_logs)
            # 重置运行目录
            self.working_dir = default_dir
            self.working_dir_card.setContent(default_dir)
            # 重置语言
            self.language = default_language
            self.language_card.setCurrentIndex(0)
            
            # 保存到数据库
            self.db_manager.setting_dao.set_setting("max_logs", str(default_logs), "最大日志数量")
            self.db_manager.setting_dao.set_setting("working_dir", default_dir, "运行目录")
            self.db_manager.setting_dao.set_setting("language", default_language, "语言设置")
            
            # 更新语言设置
            translator.set_language(default_language)
            
            # 更新UI文本
            self._update_ui_texts()
            if self.main_window:
                self.main_window.update_ui_texts()
            
            # 显示重置成功的提示
            msg_box = create_message_box(tr("重置成功"), tr("设置已重置为默认值"), self, "info")
            msg_box.exec_()
