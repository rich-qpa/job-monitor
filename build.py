#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
job-monitor 打包脚本
"""

import os
import sys
import subprocess
import shutil


# 项目根目录（脚本所在目录）
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

# 输出目录（相对路径）
DIST_DIR = os.path.join(ROOT_DIR, "dist")
BUILD_DIR = os.path.join(ROOT_DIR, "build")

MAIN_SCRIPT = os.path.join(ROOT_DIR, "main.py")
APP_NAME = "job-monitor"


def clean_build_dirs():
    """清理旧的构建和输出目录"""
    for path in [DIST_DIR, BUILD_DIR]:
        if os.path.exists(path):
            print(f"清理目录: {path}")
            shutil.rmtree(path, ignore_errors=True)


def build_exe():
    """执行 PyInstaller 打包"""
    clean_build_dirs()

    cmd = [
        "pyinstaller",
        "--name", APP_NAME,
        "--onefile",
        "--noconsole",
        "--windowed",  # 确保以窗口模式运行，这对系统托盘很重要
        "--icon", os.path.join(ROOT_DIR, "res", "favicon.ico"),
        "--distpath", DIST_DIR,
        "--workpath", BUILD_DIR,
        "--clean",
        "--log-level", "INFO", # 可改为 DEBUG 调试
        # 数据文件 - 相对路径
        "--add-data", f"{os.path.join(ROOT_DIR, 'res')};res",
        # hidden imports（精简版，按需增减）
        "--hidden-import", "sqlalchemy",
        "--hidden-import", "sqlalchemy.orm",
        "--hidden-import", "apscheduler.schedulers.background",
        "--hidden-import", "qfluentwidgets",
        "--hidden-import", "darkdetect",
        # Windows 相关模块（解决打包后缺失问题）
        "--hidden-import", "win32ctypes",
        "--hidden-import", "pywintypes",
        "--hidden-import", "pythoncom",
        "--hidden-import", "win32com",
        "--hidden-import", "win32comext",
        "--hidden-import", "win32api",
        "--hidden-import", "win32gui",
        "--hidden-import", "win32con",
        "--hidden-import", "win32clipboard",
        "--hidden-import", "win32process",
        "--hidden-import", "win32event",
        "--hidden-import", "win32file",
        "--hidden-import", "win32pdh",
        "--hidden-import", "win32security",
        "--hidden-import", "win32service",
        "--hidden-import", "win32pipe",
        "--hidden-import", "win32profile",
        # 自定义模块（根据项目实际需要保留）
        "--hidden-import", "src",
        "--hidden-import", "sqlalchemy",
        "--hidden-import", "apscheduler",
         "--hidden-import", "requests",
        "--hidden-import", "loguru",
        "--hidden-import", "PyQt5.QtGui",
        "--hidden-import", "PyQt5.QtWidgets",
        "--hidden-import", "PyQt5.QtCore",
        "--hidden-import", "PyQt5.QtSvg",
        "--hidden-import", "PyQt5.QtXml",
        MAIN_SCRIPT,
    ]

    print("开始打包 job-monitor ...")
    print(f"命令:\n{' '.join(cmd)}")
    print("=" * 80)

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("\n打包成功！")
        print(f"输出目录: {DIST_DIR}")
        print(f"可执行文件: {os.path.join(DIST_DIR, f'{APP_NAME}.exe')}")
        return True
    except subprocess.CalledProcessError as e:
        print("\n打包失败！")
        print(f"错误信息:\n{e.stderr}")
        return False
    except Exception as e:
        print(f"执行过程中发生异常: {e}")
        return False


def main():
    print("job-monitor 打包脚本（相对路径优化版）")
    print("=" * 60)

    # 检查 PyInstaller 是否存在
    try:
        subprocess.run(["pyinstaller", "--version"], check=True, capture_output=True)
    except Exception:
        print("PyInstaller 未安装，正在尝试安装...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
            print("PyInstaller 安装成功")
        except Exception as e:
            print(f"安装 PyInstaller 失败: {e}")
            return False

    return build_exe()


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)