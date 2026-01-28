# 打包发布说明

本文档详细介绍如何将服务监控系统打包成可执行文件，并发布到不同平台。

## 概述

系统使用 PyInstaller 将 Python 应用打包成独立的可执行文件，支持 Windows、macOS 和 Linux 平台。打包后的应用无需安装 Python 环境即可运行。

## 打包前准备

### 1. 环境检查

```bash
# 确保虚拟环境已激活
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# 检查依赖完整性
pip check

# 运行测试确保功能正常
python -m pytest tests/ -v
```

### 2. 清理项目

```bash
# 清理临时文件
find . -type f -name "*.pyc" -delete
find . -type d -name "__pycache__" -delete
find . -type d -name "*.egg-info" -exec rm -rf {} +

# 清理日志文件
rm -rf logs/*

# 清理构建缓存
rm -rf build/ dist/ *.spec

# 清理数据库（可选）
rm -f data/*.db
```

### 3. 更新版本信息

```python
# 在 __init__.py 或 version.py 中更新版本号
__version__ = "1.0.0"
__build__ = "20240125"
```

### 4. 准备图标文件

确保图标文件存在：

- Windows: `res/favicon.ico` (256x256)
- macOS: `res/favicon.icns` (512x512)
- Linux: `res/favicon.png` (256x256)

## PyInstaller 配置

### 1. 安装 PyInstaller

```bash
pip install pyinstaller
```

### 2. 创建打包配置文件

#### Windows 配置 (build_windows.spec)

```python
# -*- mode: python ; coding: utf-8 -*-

import sys
sys.setrecursionlimit(5000)

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['src'],
    binaries=[],
    datas=[
        ('res', 'res'),
        ('config', 'config'),
        ('i18n', 'i18n'),
        ('data', 'data'),
    ],
    hiddenimports=[
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'PyQt5.QtNetwork',
        'PyQt5.QtPrintSupport',
        'PyQt5.QtSql',
        'apscheduler',
        'apscheduler.schedulers.qt',
        'apscheduler.executors.pool',
        'requests',
        'sqlite3',
        'pymysql',
        'psycopg2',
        'cx_Oracle',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='job-monitor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='res/favicon.ico',
)
```

#### macOS 配置 (build_macos.spec)

```python
# -*- mode: python ; coding: utf-8 -*-

import sys
sys.setrecursionlimit(5000)

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['src'],
    binaries=[],
    datas=[
        ('res', 'res'),
        ('config', 'config'),
        ('i18n', 'i18n'),
        ('data', 'data'),
    ],
    hiddenimports=[
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'PyQt5.QtNetwork',
        'PyQt5.QtPrintSupport',
        'PyQt5.QtSql',
        'apscheduler',
        'apscheduler.schedulers.qt',
        'apscheduler.executors.pool',
        'requests',
        'sqlite3',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

app = BUNDLE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    name='job-monitor.app',
    icon='res/favicon.icns',
    bundle_identifier='com.yourcompany.job-monitor',
    info_plist={
        'NSHighResolutionCapable': 'True',
        'LSUIElement': 'False',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleVersion': '1.0.0',
        'NSHumanReadableCopyright': 'Copyright © 2024 Your Company',
    },
)
```

#### Linux 配置 (build_linux.spec)

```python
# -*- mode: python ; coding: utf-8 -*-

import sys
sys.setrecursionlimit(5000)

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['src'],
    binaries=[],
    datas=[
        ('res', 'res'),
        ('config', 'config'),
        ('i18n', 'i18n'),
        ('data', 'data'),
    ],
    hiddenimports=[
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'PyQt5.QtNetwork',
        'PyQt5.QtPrintSupport',
        'PyQt5.QtSql',
        'apscheduler',
        'apscheduler.schedulers.qt',
        'apscheduler.executors.pool',
        'requests',
        'sqlite3',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='job-monitor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='res/favicon.png',
)
```

### 3. 创建打包脚本

#### Windows 打包脚本 (build_windows.py)

```python
#!/usr/bin/env python3
"""
Windows 平台打包脚本
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def clean_build():
    """清理构建文件"""
    print("清理构建文件...")

    dirs_to_clean = ['build', 'dist', '__pycache__']
    files_to_clean = ['*.spec', '*.pyc']

    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"已删除: {dir_name}")

    for pattern in files_to_clean:
        for file_path in Path('.').glob(pattern):
            file_path.unlink()
            print(f"已删除: {file_path}")

def install_dependencies():
    """安装依赖"""
    print("安装依赖...")

    # 升级 pip
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])

    # 安装项目依赖
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])

    # 安装 PyInstaller
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])

def build_application():
    """构建应用程序"""
    print("构建应用程序...")

    # 构建命令
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=job-monitor',
        '--windowed',
        '--onefile',
        '--icon=res/favicon.ico',
        '--add-data=res;res',
        '--add-data=config;config',
        '--add-data=i18n;i18n',
        '--add-data=data;data',
        '--hidden-import=PyQt5.QtCore',
        '--hidden-import=PyQt5.QtGui',
        '--hidden-import=PyQt5.QtWidgets',
        '--hidden-import=PyQt5.QtNetwork',
        '--hidden-import=PyQt5.QtPrintSupport',
        '--hidden-import=PyQt5.QtSql',
        '--hidden-import=apscheduler',
        '--hidden-import=apscheduler.schedulers.qt',
        '--hidden-import=apscheduler.executors.pool',
        '--hidden-import=requests',
        '--hidden-import=sqlite3',
        '--hidden-import=pymysql',
        '--hidden-import=psycopg2',
        '--hidden-import=cx_Oracle',
        'main.py'
    ]

    # 执行构建
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("构建失败:")
        print(result.stderr)
        return False

    print("构建成功!")
    return True

def create_installer():
    """创建安装程序（可选）"""
    print("创建安装程序...")

    # 这里可以使用 NSIS、Inno Setup 等工具创建安装程序
    # 示例：创建简单的 ZIP 包

    import zipfile
    from datetime import datetime

    # 创建发布包
    version = "1.0.0"
    timestamp = datetime.now().strftime("%Y%m%d")
    zip_name = f"job-monitor-v{version}-{timestamp}-windows.zip"

    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 添加可执行文件
        zipf.write('dist/job-monitor.exe', 'job-monitor.exe')

        # 添加资源文件
        for root, dirs, files in os.walk('res'):
            for file in files:
                file_path = os.path.join(root, file)
                arc_path = os.path.relpath(file_path, '.')
                zipf.write(file_path, arc_path)

        # 添加配置文件
        zipf.write('config/config.example.json', 'config/config.example.json')

        # 添加文档
        if os.path.exists('README.md'):
            zipf.write('README.md', 'README.md')

        # 添加许可证
        if os.path.exists('LICENSE'):
            zipf.write('LICENSE', 'LICENSE')

    print(f"安装包已创建: {zip_name}")

def main():
    """主函数"""
    print("=== Job Monitor Windows 打包脚本 ===")

    # 检查是否在项目根目录
    if not os.path.exists('main.py'):
        print("错误: 请在项目根目录运行此脚本")
        sys.exit(1)

    # 清理构建文件
    clean_build()

    # 安装依赖
    install_dependencies()

    # 构建应用
    if build_application():
        # 创建安装包
        create_installer()
        print("打包完成!")
    else:
        print("打包失败!")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

#### macOS 打包脚本 (build_macos.py)

```python
#!/usr/bin/env python3
"""
macOS 平台打包脚本
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def clean_build():
    """清理构建文件"""
    print("清理构建文件...")

    dirs_to_clean = ['build', 'dist', '__pycache__', '*.app']
    files_to_clean = ['*.spec', '*.pyc']

    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"已删除: {dir_name}")

    for pattern in files_to_clean:
        for file_path in Path('.').glob(pattern):
            file_path.unlink()
            print(f"已删除: {file_path}")

def install_dependencies():
    """安装依赖"""
    print("安装依赖...")

    # 升级 pip
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])

    # 安装项目依赖
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])

    # 安装 PyInstaller
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])

def build_application():
    """构建应用程序"""
    print("构建应用程序...")

    # 构建命令
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=job-monitor',
        '--windowed',
        '--onefile',
        '--icon=res/favicon.icns',
        '--add-data=res:res',
        '--add-data=config:config',
        '--add-data=i18n:i18n',
        '--add-data=data:data',
        '--osx-bundle-identifier=com.yourcompany.job-monitor',
        '--hidden-import=PyQt5.QtCore',
        '--hidden-import=PyQt5.QtGui',
        '--hidden-import=PyQt5.QtWidgets',
        '--hidden-import=PyQt5.QtNetwork',
        '--hidden-import=PyQt5.QtPrintSupport',
        '--hidden-import=PyQt5.QtSql',
        '--hidden-import=apscheduler',
        '--hidden-import=apscheduler.schedulers.qt',
        '--hidden-import=apscheduler.executors.pool',
        '--hidden-import=requests',
        '--hidden-import=sqlite3',
        'main.py'
    ]

    # 执行构建
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("构建失败:")
        print(result.stderr)
        return False

    print("构建成功!")
    return True

def create_dmg():
    """创建 DMG 安装包（需要 create-dmg）"""
    print("创建 DMG 安装包...")

    # 检查 create-dmg 是否安装
    try:
        subprocess.run(['create-dmg', '--version'], capture_output=True)
    except FileNotFoundError:
        print("警告: create-dmg 未安装，跳过 DMG 创建")
        print("可以使用以下命令安装: brew install create-dmg")
        return

    # 创建应用包
    app_path = 'dist/job-monitor.app'

    if not os.path.exists(app_path):
        print("错误: 应用包不存在")
        return

    # 创建 DMG
    version = "1.0.0"
    timestamp = subprocess.check_output(['date', '+%Y%m%d']).decode().strip()
    dmg_name = f"job-monitor-v{version}-{timestamp}.dmg"

    cmd = [
        'create-dmg',
        '--volname', 'Job Monitor',
        '--volicon', 'res/favicon.icns',
        '--window-pos', '200', '120',
        '--window-size', '600', '400',
        '--icon-size', '100',
        '--icon', 'job-monitor.app', '175', '120',
        '--hide-extension', 'job-monitor.app',
        '--app-drop-link', '450', '120',
        dmg_name,
        app_path
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print(f"DMG 安装包已创建: {dmg_name}")
    else:
        print("DMG 创建失败:")
        print(result.stderr)

def main():
    """主函数"""
    print("=== Job Monitor macOS 打包脚本 ===")

    # 检查是否在项目根目录
    if not os.path.exists('main.py'):
        print("错误: 请在项目根目录运行此脚本")
        sys.exit(1)

    # 清理构建文件
    clean_build()

    # 安装依赖
    install_dependencies()

    # 构建应用
    if build_application():
        # 创建 DMG
        create_dmg()
        print("打包完成!")
    else:
        print("打包失败!")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

#### Linux 打包脚本 (build_linux.py)

```python
#!/usr/bin/env python3
"""
Linux 平台打包脚本
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def clean_build():
    """清理构建文件"""
    print("清理构建文件...")

    dirs_to_clean = ['build', 'dist', '__pycache__']
    files_to_clean = ['*.spec', '*.pyc']

    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"已删除: {dir_name}")

    for pattern in files_to_clean:
        for file_path in Path('.').glob(pattern):
            file_path.unlink()
            print(f"已删除: {file_path}")

def install_dependencies():
    """安装依赖"""
    print("安装依赖...")

    # 升级 pip
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])

    # 安装项目依赖
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])

    # 安装 PyInstaller
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])

def build_application():
    """构建应用程序"""
    print("构建应用程序...")

    # 构建命令
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=job-monitor',
        '--windowed',
        '--onefile',
        '--icon=res/favicon.png',
        '--add-data=res:res',
        '--add-data=config:config',
        '--add-data=i18n:i18n',
        '--add-data=data:data',
        '--hidden-import=PyQt5.QtCore',
        '--hidden-import=PyQt5.QtGui',
        '--hidden-import=PyQt5.QtWidgets',
        '--hidden-import=PyQt5.QtNetwork',
        '--hidden-import=PyQt5.QtPrintSupport',
        '--hidden-import=PyQt5.QtSql',
        '--hidden-import=apscheduler',
        '--hidden-import=apscheduler.schedulers.qt',
        '--hidden-import=apscheduler.executors.pool',
        '--hidden-import=requests',
        '--hidden-import=sqlite3',
        'main.py'
    ]

    # 执行构建
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("构建失败:")
        print(result.stderr)
        return False

    print("构建成功!")
    return True

def create_tarball():
    """创建 tarball 安装包"""
    print("创建 tarball 安装包...")

    import tarfile
    from datetime import datetime

    # 创建发布包
    version = "1.0.0"
    timestamp = datetime.now().strftime("%Y%m%d")
    tar_name = f"job-monitor-v{version}-{timestamp}-linux.tar.gz"

    with tarfile.open(tar_name, 'w:gz') as tar:
        # 添加可执行文件
        tar.add('dist/job-monitor', 'job-monitor/job-monitor')

        # 添加资源文件
        for root, dirs, files in os.walk('res'):
            for file in files:
                file_path = os.path.join(root, file)
                arc_path = os.path.join('job-monitor', os.path.relpath(file_path, '.'))
                tar.add(file_path, arc_path)

        # 添加配置文件
        tar.add('config/config.example.json', 'job-monitor/config/config.example.json')

        # 添加文档
        if os.path.exists('README.md'):
            tar.add('README.md', 'job-monitor/README.md')

        # 添加许可证
        if os.path.exists('LICENSE'):
            tar.add('LICENSE', 'job-monitor/LICENSE')

        # 添加桌面文件
        desktop_content = """[Desktop Entry]
Name=Job Monitor
Comment=External Service Monitoring System
Exec=job-monitor
Icon=job-monitor
Terminal=false
Type=Application
Categories=System;Monitor;
"""

        import io
        desktop_file = io.BytesIO(desktop_content.encode())
        desktop_info = tarfile.TarInfo(name='job-monitor/job-monitor.desktop')
        desktop_info.size = len(desktop_content)
        desktop_info.mode = 0o644
        tar.addfile(desktop_info, desktop_file)

    # 创建安装脚本
    install_script = """#!/bin/bash
# Job Monitor 安装脚本

INSTALL_DIR="/opt/job-monitor"
DESKTOP_DIR="$HOME/.local/share/applications"

# 创建安装目录
sudo mkdir -p "$INSTALL_DIR"

# 复制文件
sudo cp -r job-monitor/* "$INSTALL_DIR/"

# 创建符号链接
sudo ln -sf "$INSTALL_DIR/job-monitor" /usr/local/bin/job-monitor

# 创建桌面文件
mkdir -p "$DESKTOP_DIR"
cp "$INSTALL_DIR/job-monitor.desktop" "$DESKTOP_DIR/"

# 设置权限
sudo chmod +x "$INSTALL_DIR/job-monitor"
chmod +x "$DESKTOP_DIR/job-monitor.desktop"

echo "安装完成！可以在应用程序菜单中找到 Job Monitor"
"""

    with open('install.sh', 'w') as f:
        f.write(install_script)

    os.chmod('install.sh', 0o755)

    print(f"tarball 安装包已创建: {tar_name}")
    print("安装脚本已创建: install.sh")

def main():
    """主函数"""
    print("=== Job Monitor Linux 打包脚本 ===")

    # 检查是否在项目根目录
    if not os.path.exists('main.py'):
        print("错误: 请在项目根目录运行此脚本")
        sys.exit(1)

    # 清理构建文件
    clean_build()

    # 安装依赖
    install_dependencies()

    # 构建应用
    if build_application():
        # 创建 tarball
        create_tarball()
        print("打包完成!")
    else:
        print("打包失败!")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

## 通用打包脚本

### 1. 创建通用打包脚本 (build.py)

```python
#!/usr/bin/env python3
"""
通用打包脚本 - 支持多平台
"""

import os
import sys
import platform
import subprocess
from pathlib import Path

def get_platform():
    """获取当前平台"""
    system = platform.system().lower()
    if system == 'windows':
        return 'windows'
    elif system == 'darwin':
        return 'macos'
    elif system == 'linux':
        return 'linux'
    else:
        return 'unknown'

def run_platform_script():
    """运行平台特定的打包脚本"""
    platform_name = get_platform()

    if platform_name == 'windows':
        script = 'build_windows.py'
    elif platform_name == 'macos':
        script = 'build_macos.py'
    elif platform_name == 'linux':
        script = 'build_linux.py'
    else:
        print(f"不支持的平台: {platform.system()}")
        return False

    if not os.path.exists(script):
        print(f"打包脚本不存在: {script}")
        return False

    print(f"运行 {platform_name} 打包脚本...")
    result = subprocess.run([sys.executable, script])

    return result.returncode == 0

def main():
    """主函数"""
    print("=== Job Monitor 通用打包脚本 ===")
    print(f"当前平台: {platform.system()} {platform.release()}")

    # 运行平台特定脚本
    if run_platform_script():
        print("打包完成!")
    else:
        print("打包失败!")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

## 高级打包配置

### 1. 优化打包大小

```python
# 在 spec 文件中添加优化
a = Analysis(
    ['main.py'],
    # ... 其他配置 ...
    excludes=[
        'tkinter',
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'test',
        'unittest',
        'pytest',
        'doctest',
        'pydoc',
        'turtle',
        'idlelib',
        'ensurepip',
        'distutils',
        'setuptools',
        'pkg_resources',
    ],
)
```

### 2. 代码签名（macOS）

```bash
# 创建开发者证书（需要 Apple Developer 账户）
# 在 Xcode 中创建证书

# 签名应用
codesign --deep --force --verify --verbose --sign "Developer ID Application: Your Name" dist/job-monitor.app

# 验证签名
codesign --verify --deep --strict dist/job-monitor.app
spctl --assess --type exec dist/job-monitor.app
```

### 3. Windows 代码签名

```bash
# 使用 signtool 进行代码签名
signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com dist/job-monitor.exe

# 验证签名
signtool verify /pa dist/job-monitor.exe
```

### 4. UPX 压缩

```bash
# 安装 UPX
# Windows: 下载 UPX 并添加到 PATH
# macOS: brew install upx
# Linux: sudo apt install upx

# 在 PyInstaller 中启用 UPX
pyinstaller --upx-dir=/path/to/upx build.spec
```

## 打包后测试

### 1. 基本功能测试

```bash
# 运行打包后的应用
# Windows
dist\job-monitor.exe

# macOS
dist/job-monitor.app/Contents/MacOS/job-monitor

# Linux
dist/job-monitor

# 测试基本功能
# - 界面显示正常
# - 任务创建和编辑
# - 通知发送
# - 数据存储
```

### 2. 性能测试

```bash
# 检查启动时间
# 检查内存使用
# 检查 CPU 占用
# 检查磁盘 I/O
```

### 3. 兼容性测试

```bash
# 在不同版本的系统上测试
# Windows: 7, 8, 10, 11
# macOS: 10.14, 10.15, 11, 12, 13
# Linux: Ubuntu 18.04, 20.04, 22.04
```

## 发布流程

### 1. 版本管理

```bash
# 创建版本标签
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0

# 创建发布分支
git checkout -b release/v1.0.0
```

### 2. 创建发布包

```bash
# 创建发布目录
mkdir releases/v1.0.0

# 复制打包文件
cp dist/job-monitor.exe releases/v1.0.0/
cp dist/job-monitor.dmg releases/v1.0.0/
cp dist/job-monitor.tar.gz releases/v1.0.0/

# 创建校验和
cd releases/v1.0.0
sha256sum * > SHA256SUMS
```

### 3. 创建发布说明

```markdown
# Job Monitor v1.0.0 发布说明

## 新功能

- 新增数据库检测任务类型
- 支持短信通知
- 添加任务依赖关系

## 改进

- 优化界面响应速度
- 改进错误处理机制
- 增强日志功能

## 修复

- 修复任务调度异常
- 修复通知发送失败问题
- 修复内存泄漏问题

## 下载

- Windows: [job-monitor-v1.0.0-windows.zip](下载链接)
- macOS: [job-monitor-v1.0.0.dmg](下载链接)
- Linux: [job-monitor-v1.0.0-linux.tar.gz](下载链接)

## 校验和
```

SHA256(job-monitor-v1.0.0-windows.zip) = xxxxxxxx
SHA256(job-monitor-v1.0.0.dmg) = xxxxxxxx
SHA256(job-monitor-v1.0.0-linux.tar.gz) = xxxxxxxx

```

## 总结

通过本指南，您应该已经了解了如何将服务监控系统打包成可执行文件，并发布到不同平台。打包过程需要注意以下几点：

1. **环境准备**：确保开发环境干净，依赖完整
2. **配置优化**：根据目标平台选择合适的配置
3. **测试验证**：打包后充分测试功能
4. **发布管理**：使用版本控制和发布流程

### 最佳实践：

- 定期清理构建缓存
- 使用版本控制系统管理打包脚本
- 自动化打包流程
- 充分测试打包后的应用
- 提供详细的发布说明

### 常见问题：

- **打包大小过大**：使用 excludes 排除不需要的模块
- **启动速度慢**：优化 hiddenimports 配置
- **兼容性问题**：在目标平台上进行打包
- **签名问题**：确保证书有效且配置正确
```
