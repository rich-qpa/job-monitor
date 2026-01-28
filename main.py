#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
服务监控系统主应用程序
"""

import os
import sys
import warnings
from dotenv import load_dotenv

# 抑制所有DeprecationWarning，包括PyQt5的sipPyTypeDict警告
warnings.filterwarnings("ignore", category=DeprecationWarning)

# 加载.env文件（从运行目录）
load_dotenv(dotenv_path=os.path.join(os.getcwd(), '.env'), override=True)

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtCore import Qt, QCoreApplication, QLocale
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QAction, QDesktopWidget
from PyQt5.QtGui import QIcon

from src.ui.main_window import MainWindow
from src.utils.logger import logger
from src.database.db_manager import DatabaseManager
from src.core.task_scheduler import TaskScheduler

from src.utils.i18n import translator, load_translators, tr

class ServiceMonitorApp(QApplication):
    """
    服务监控系统主应用类
    """
    
    def __init__(self, sys_argv):
        """
        初始化应用程序
        
        Args:
            sys_argv: 系统命令行参数
        """
        super().__init__(sys_argv)
        
        # 加载翻译器
        load_translators()
        
        # 初始化数据库后从数据库加载语言设置
        # 先设置默认语言
        QLocale.setDefault(QLocale(QLocale.Chinese, QLocale.China))
        
        # 设置应用程序属性
        self.setApplicationName(tr("服务监控系统"))
        self.setApplicationVersion("1.0.0")
        self.setOrganizationName("MonitorApp")
        self.setOrganizationDomain("monitorapp.example")
        
        # 记录应用程序启动日志
        logger.info("application", tr("服务监控系统启动"))
        
        # 设置应用程序图标（处理打包后的路径问题）
        if getattr(sys, 'frozen', False):
            # 打包后的exe程序
            base_path = sys._MEIPASS
        else:
            # 开发环境
            base_path = os.path.dirname(os.path.abspath(__file__))
        
        icon_path = os.path.join(base_path, "res", "favicon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # 初始化托盘图标
        self._init_tray()
        
        # 初始化UI
        self._init_ui()
        
    def _init_ui(self):
        """
        初始化UI
        """
        # 创建主窗口
        self.main_window = MainWindow()
        
        # 连接语言变化信号，更新托盘菜单
        self.main_window.language_changed.connect(self._update_tray_menu)
        
        self.main_window.show()
        
    def _init_tray(self):
        """
        初始化系统托盘
        """
        try:
            # 检查系统是否支持托盘图标
            if not QSystemTrayIcon.isSystemTrayAvailable():
                logger.warning("initialize", "系统不支持托盘图标")
                return
            
            # 获取图标路径（处理打包后的路径问题）
            if getattr(sys, 'frozen', False):
                # 打包后的exe程序
                base_path = sys._MEIPASS
            else:
                # 开发环境
                base_path = os.path.dirname(os.path.abspath(__file__))
            
            icon_path = os.path.join(base_path, "res", "favicon.ico")
            
            # 检查图标文件是否存在
            if not os.path.exists(icon_path):
                logger.error("initialize", f"托盘图标文件不存在: {icon_path}")
                # 使用应用程序默认图标作为备选
                icon = self.style().standardIcon(getattr(self.style(), 'SP_ComputerIcon'))
            else:
                icon = QIcon(icon_path)
            
            # 创建托盘图标
            self.tray_icon = QSystemTrayIcon(self)
            self.tray_icon.setIcon(icon)
            
            # 设置托盘提示
            self.tray_icon.setToolTip(tr("服务监控系统"))
             # 创建托盘菜单
            self._update_tray_menu()
            
            # 托盘图标激活事件
            self.tray_icon.activated.connect(self._tray_icon_activated)
            
            # 显示托盘图标
            self.tray_icon.show()
            
            # 在Windows上，确保托盘图标可见
            if sys.platform == 'win32':
                # 强制刷新托盘区域
                self.tray_icon.showMessage(
                    tr("服务监控系统"), 
                    tr("系统托盘已启动"), 
                    QSystemTrayIcon.Information, 
                    2000
                )
            
            logger.info("initialize", "系统托盘初始化成功")
        except Exception as e:
            logger.error("initialize", f"创建托盘图标失败: {e}")
            return
       
    
    def _update_tray_menu(self):
        """
        更新托盘菜单文本
        """
        try:    
            # 如果菜单已存在，先清除所有菜单项
            if hasattr(self, 'tray_menu'):
                self.tray_menu.clear()
            else:
                self.tray_menu = QMenu()
            
            # 显示主窗口菜单项
            self.show_action = QAction(tr("显示主窗口"), self)
            self.show_action.triggered.connect(self._show_main_window)
            self.tray_menu.addAction(self.show_action)
            
            # 退出应用程序菜单项
            self.quit_action = QAction(tr("退出"), self)
            self.quit_action.triggered.connect(self._quit_application)
            self.tray_menu.addAction(self.quit_action)
            
            # 设置托盘菜单
            self.tray_icon.setContextMenu(self.tray_menu)
            
            # 更新托盘提示
            self.tray_icon.setToolTip(tr("服务监控系统"))
        except Exception as e:
            logger.error("initialize", f"更新托盘菜单失败: {e}")
        
    def _show_main_window(self):
        """
        显示主窗口
        """
        self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()
        
    def _quit_application(self):
        """
        退出应用程序
        """
        # 关闭数据库连接
        db_manager = DatabaseManager.get_instance()
        db_manager.close()
        
        # 隐藏托盘图标
        self.tray_icon.hide()
        
        # 退出应用
        self.quit()
        
    def _tray_icon_activated(self, reason):
        """
        托盘图标激活事件处理
        
        Args:
            reason: 激活原因
        """
        try:    
            # 左键单击显示主窗口
            if reason == QSystemTrayIcon.Trigger:
                self._show_main_window()
            # 右键单击显示菜单
            elif reason == QSystemTrayIcon.Context:
                self.tray_menu.popup(QApplication.desktop().cursor().pos())
        except Exception as e:
            logger.error("initialize", f"托盘图标激活事件处理失败: {e}")
    
    def run(self):
        """
        运行应用程序
        
        Returns:
            int: 应用程序退出码
        """
        return self.exec_()


def main():
    """
    应用程序入口函数
    """
    # 允许应用程序在没有主窗口的情况下运行
    QApplication.setQuitOnLastWindowClosed(False)
    
    # 初始化数据库（使用当前工作目录）
    db_path = os.path.join(os.getcwd(), 'data', 'monitor.db')
    # 创建data目录（如果不存在）
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    db_manager = DatabaseManager.get_instance()
    db_manager.init(db_path)
    
    # 从数据库加载语言设置
    language_setting = db_manager.setting_dao.get_by_key("language")
    language = language_setting.value if language_setting else "zh_CN"
    
    # 应用语言设置
    translator.set_language(language)
    
    # 根据语言设置更新QLocale
    if language == "en_US":
        QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates))
    else:
        QLocale.setDefault(QLocale(QLocale.Chinese, QLocale.China))
    
    # 初始化任务调度器
    scheduler = TaskScheduler()
    scheduler.start()
    
    # 创建应用实例
    app = ServiceMonitorApp(sys.argv)
    
    try:
        # 运行应用
        sys.exit(app.run())
    except Exception as e:
        logger.error("run", f"应用程序运行失败: {e}")
        sys.exit(1)
    finally:
        # 停止任务调度器
        scheduler.stop()


if __name__ == "__main__":
    main()
