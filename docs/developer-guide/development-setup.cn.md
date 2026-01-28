# 开发环境搭建指南

本文档详细介绍如何搭建服务监控系统的开发环境，包括系统要求、依赖安装、开发工具配置等。

## 系统要求

### 1. 硬件要求

| 组件 | 最低要求       | 推荐配置     |
| ---- | -------------- | ------------ |
| CPU  | 双核 2.0GHz    | 四核 2.5GHz+ |
| 内存 | 4GB            | 8GB+         |
| 硬盘 | 10GB 可用空间  | 20GB+ SSD    |
| 网络 | 稳定的网络连接 | 高速网络连接 |

### 2. 软件要求

| 软件     | 最低版本                                | 推荐版本                             |
| -------- | --------------------------------------- | ------------------------------------ |
| 操作系统 | Windows 10 / macOS 10.14 / Ubuntu 18.04 | Windows 11 / macOS 12 / Ubuntu 22.04 |
| Python   | 3.8                                     | 3.9+                                 |
| Git      | 2.20                                    | 2.30+                                |

### 3. 支持的操作系统

- **Windows**: Windows 10 及以上版本

## 环境搭建步骤

### 1. 安装 Python

#### Windows 系统

1. **下载 Python 安装包**
   - 访问 [Python 官方网站](https://www.python.org/downloads/)
   - 下载 Python 3.9+ 版本的 Windows 安装包

2. **安装 Python**

   ```powershell
   # 运行安装程序，勾选 "Add Python to PATH"
   # 选择 "Customize installation"
   # 确保勾选 "pip" 和 "py launcher"
   # 点击 "Install Now"
   ```

3. **验证安装**
   ```powershell
   python --version
   pip --version
   ```

#### macOS 系统

1. **使用 Homebrew 安装（推荐）**

   ```bash
   # 安装 Homebrew（如果尚未安装）
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

   # 安装 Python
   brew install python@3.9
   ```

2. **验证安装**
   ```bash
   python3 --version
   pip3 --version
   ```

#### Linux 系统

1. **Ubuntu/Debian**

   ```bash
   # 更新包列表
   sudo apt update

   # 安装 Python 和 pip
   sudo apt install python3.9 python3.9-pip python3.9-venv
   ```

2. **CentOS/RHEL**

   ```bash
   # 启用 EPEL 仓库
   sudo yum install epel-release

   # 安装 Python
   sudo yum install python39 python39-pip
   ```

3. **验证安装**
   ```bash
   python3.9 --version
   pip3.9 --version
   ```

### 2. 安装 Git

#### Windows 系统

1. **下载 Git**
   - 访问 [Git 官方网站](https://git-scm.com/download/win)
   - 下载 Windows 版本的 Git 安装包

2. **安装 Git**

   ```powershell
   # 运行安装程序
   # 选择 "Use Git from Windows Command Prompt"
   # 其他选项保持默认即可
   ```

3. **验证安装**
   ```powershell
   git --version
   ```

#### macOS 系统

1. **使用 Homebrew 安装（推荐）**

   ```bash
   brew install git
   ```

2. **验证安装**
   ```bash
   git --version
   ```

#### Linux 系统

1. **Ubuntu/Debian**

   ```bash
   sudo apt install git
   ```

2. **CentOS/RHEL**

   ```bash
   sudo yum install git
   ```

3. **验证安装**
   ```bash
   git --version
   ```

### 3. 克隆项目代码

1. **创建项目目录**

   ```bash
   # Windows (PowerShell)
   mkdir D:\Projects
   cd D:\Projects

   # macOS/Linux
   mkdir -p ~/Projects
   cd ~/Projects
   ```

2. **克隆代码仓库**
   ```bash
   git clone https://github.com/yourusername/job-monitor.git
   cd job-monitor
   ```

### 4. 创建虚拟环境

#### 创建虚拟环境

```bash
# Windows
python -m venv venv

# macOS/Linux
python3 -m venv venv
```

#### 激活虚拟环境

```bash
# Windows (PowerShell)
.\venv\Scripts\activate

# Windows (Command Prompt)
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

#### 验证虚拟环境

```bash
# 检查 Python 路径
which python  # macOS/Linux
where python  # Windows

# 检查 pip 路径
which pip  # macOS/Linux
where pip  # Windows
```

### 5. 安装项目依赖

#### 安装基础依赖

```bash
# 确保虚拟环境已激活
pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt
```

#### 验证依赖安装

```bash
# 检查已安装的包
pip list

# 测试导入主要模块
python -c "import PyQt5; print('PyQt5:', PyQt5.__version__)"
python -c "import apscheduler; print('APScheduler:', apscheduler.__version__)"
python -c "import requests; print('Requests:', requests.__version__)"
```

### 6. 安装开发工具

#### 代码编辑器/IDE

**VS Code（推荐）**

```bash
# 下载地址: https://code.visualstudio.com/
# 安装 Python 扩展
# 安装以下扩展：
# - Python
# - Pylance
# - Python Extension Pack
# - GitLens
```

**PyCharm（可选）**

```bash
# 下载地址: https://www.jetbrains.com/pycharm/download/
# 选择 Community 版本（免费）或 Professional 版本（付费）
```

#### 代码质量工具

```bash
# 安装代码格式化工具
pip install black

# 安装代码检查工具
pip install flake8

# 安装类型检查工具
pip install mypy

# 安装自动排序导入工具
pip install isort
```

#### Git 工具

```bash
# 配置 Git 用户信息
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 配置 Git 编辑器（可选）
git config --global core.editor "code --wait"  # VS Code
git config --global core.editor "pycharm"     # PyCharm
```

### 7. 配置开发环境

#### 创建配置文件

```bash
# 复制示例配置文件
cp config/config.example.json config/config.json

# 编辑配置文件
# Windows
notepad config/config.json

# macOS/Linux
nano config/config.json
```

#### 配置日志级别

```python
# 在开发环境中，建议设置 DEBUG 级别
# config/config.json
{
    "logging": {
        "level": "DEBUG",
        "file": "logs/app.log",
        "max_size": "10MB",
        "backup_count": 5
    }
}
```

#### 配置数据库

```python
# 使用 SQLite 进行开发（默认配置）
# config/config.json
{
    "database": {
        "type": "sqlite",
        "path": "data/monitor.db"
    }
}
```

### 8. 验证开发环境

#### 运行基本测试

```bash
# 测试 Python 导入
python -c "
import sys
sys.path.append('src')
from core.task_scheduler import TaskScheduler
from database.db_manager import DatabaseManager
print('✓ 基本导入测试通过')
"
```

#### 运行应用

```bash
# 启动应用
python main.py

# 如果看到主界面，说明环境配置成功
```

#### 运行测试

```bash
# 运行单元测试（如果有）
python -m pytest tests/ -v

# 或者运行特定的测试文件
python -m pytest tests/test_basic.py -v
```

## 开发工具配置

### 1. VS Code 配置

#### 创建 VS Code 配置文件

在项目根目录下创建 `.vscode/settings.json`：

```json
{
  "python.defaultInterpreterPath": "./venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "python.linting.pylintEnabled": false,
  "python.formatting.provider": "black",
  "python.sortImports.args": ["--profile", "black"],
  "python.analysis.autoImportCompletions": true,
  "python.analysis.typeCheckingMode": "basic",
  "files.exclude": {
    "**/__pycache__": true,
    "**/*.pyc": true,
    "**/venv": true,
    "**/.git": true
  },
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  },
  "python.analysis.extraPaths": ["src"]
}
```

#### 创建调试配置

在项目根目录下创建 `.vscode/launch.json`：

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Main",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/main.py",
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/src"
      },
      "args": ["--debug"]
    },
    {
      "name": "Python: Current File",
      "type": "python",
      "request": "launch",
      "program": "${file}",
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/src"
      }
    }
  ]
}
```

### 2. PyCharm 配置

#### 项目配置

1. **打开项目**
   - 启动 PyCharm
   - 选择 "Open" 或 "File" -> "Open"
   - 选择项目根目录

2. **配置 Python 解释器**
   - File -> Settings -> Project -> Python Interpreter
   - 点击齿轮图标 -> Add
   - 选择 "Existing environment"
   - 选择虚拟环境中的 Python 解释器：`venv/bin/python` 或 `venv\Scripts\python.exe`

3. **配置项目结构**
   - File -> Settings -> Project -> Project Structure
   - 将 `src` 目录标记为 "Sources"
   - 将 `tests` 目录标记为 "Tests"

#### 运行配置

1. **创建运行配置**
   - Run -> Edit Configurations
   - 点击 "+" -> Python
   - Name: "Main"
   - Script path: 选择 `main.py`
   - Python interpreter: 选择项目解释器
   - Working directory: 选择项目根目录
   - Environment variables: 添加 `PYTHONPATH=src`

### 3. Git 配置

#### 创建 `.gitignore` 文件

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Logs
logs/
*.log

# Database
data/
*.db
*.sqlite
*.sqlite3

# Configuration
config/config.json
config/*.local.json

# OS
.DS_Store
Thumbs.db

# Temporary files
temp/
tmp/
*.tmp

# Build artifacts
build/
dist/
*.spec
```

#### Git 工作流

```bash
# 创建功能分支
git checkout -b feature/new-feature

# 开发完成后
# 1. 添加修改的文件
git add .

# 2. 提交修改
git commit -m "feat: add new feature"

# 3. 推送到远程仓库
git push origin feature/new-feature

# 4. 创建 Pull Request（在 GitHub/GitLab 上）
```

## 开发最佳实践

### 1. 代码规范

#### 使用 Black 格式化代码

```bash
# 格式化单个文件
black src/core/task_scheduler.py

# 格式化整个目录
black src/

# 检查格式但不修改
black --check src/
```

#### 使用 Flake8 检查代码

```bash
# 检查整个项目
flake8 src/ --max-line-length=100 --ignore=E203,W503

# 检查特定文件
flake8 src/core/task_scheduler.py --max-line-length=100
```

#### 使用 isort 整理导入

```bash
# 整理导入顺序
isort src/ --profile=black

# 检查但不修改
isort src/ --check-only --profile=black
```

### 2. 类型注解

```python
# 添加类型注解
def create_task(
    name: str,
    task_type: str,
    config: Dict[str, Any],
    schedule: str,
    enabled: bool = True
) -> Task:
    """创建新任务"""
    pass
```

### 3. 文档字符串

```python
def execute_task(self, task_id: int) -> Dict[str, Any]:
    """
    执行指定任务

    Args:
        task_id: 任务ID

    Returns:
        Dict: 执行结果，包含状态、消息、耗时等信息

    Raises:
        TaskNotFoundError: 任务不存在
        TaskExecutionError: 任务执行失败
    """
    pass
```

### 4. 错误处理

```python
try:
    result = risky_operation()
except SpecificException as e:
    logger.error(f"具体操作失败: {str(e)}")
    raise CustomException(f"操作失败: {str(e)}") from e
except Exception as e:
    logger.error(f"未知错误: {str(e)}", exc_info=True)
    raise
```

### 5. 日志记录

```python
import logging

# 获取模块日志器
logger = logging.getLogger(__name__)

def some_function():
    logger.debug("调试信息")
    logger.info("一般信息")
    logger.warning("警告信息")
    logger.error("错误信息")
    logger.critical("严重错误")
```

## 调试技巧

### 1. 使用调试器

#### VS Code 调试

1. 设置断点：在代码行号左侧点击
2. 启动调试：按 F5 或点击 "Run" -> "Start Debugging"
3. 使用调试控制：
   - F10：单步跳过
   - F11：单步进入
   - Shift+F11：单步跳出
   - F5：继续执行

#### PyCharm 调试

1. 设置断点：在代码行号左侧点击
2. 启动调试：点击调试按钮或按 Shift+F9
3. 使用调试工具窗口

### 2. 使用日志调试

```python
# 在关键位置添加日志
logger.debug(f"变量值: {variable}")
logger.info(f"函数被调用，参数: {args}")
logger.error(f"发生错误: {error}", exc_info=True)
```

### 3. 使用 Python 调试器

```bash
# 使用 pdb 调试
python -m pdb main.py

# 常用 pdb 命令
# n：执行下一行
# s：进入函数
# c：继续执行
# l：查看代码
# p：打印变量值
# q：退出调试
```

## 常见问题解决

### 1. 依赖安装失败

```bash
# 升级 pip
python -m pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 清理缓存后重试
pip cache purge
pip install -r requirements.txt
```

### 2. PyQt5 安装问题

```bash
# Windows 系统可能需要安装 Visual C++
# 下载地址: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# 使用预编译的 wheel
pip install PyQt5 --only-binary=all
```

### 3. 权限问题

```bash
# Linux/macOS 系统
# 给脚本添加执行权限
chmod +x main.py

# 使用 sudo 安装系统依赖（不推荐）
sudo pip install package_name
```

### 4. 虚拟环境问题

```bash
# 重新创建虚拟环境
rm -rf venv
python -m venv venv
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate  # Windows

# 重新安装依赖
pip install -r requirements.txt
```

## 性能优化建议

### 1. 开发环境优化

- 使用 SSD 硬盘提高文件读写速度
- 增加内存到 8GB 以上
- 使用多核 CPU
- 关闭不必要的后台程序

### 2. IDE 优化

- 禁用不必要的插件
- 调整代码检查级别
- 使用增量编译
- 配置合适的内存设置

### 3. 代码优化

- 使用懒加载
- 避免循环导入
- 使用生成器处理大数据
- 合理使用缓存

## 安全注意事项

### 1. 敏感信息保护

- 不要将 API 密钥、密码等敏感信息提交到代码仓库
- 使用环境变量或配置文件存储敏感信息
- 配置文件添加到 `.gitignore`

### 2. 依赖安全

- 定期更新依赖包
- 使用 `pip-audit` 检查安全漏洞
- 使用虚拟环境隔离依赖

### 3. 代码安全

- 验证所有用户输入
- 使用参数化查询防止 SQL 注入
- 避免使用 `eval()` 等危险函数

## 更新和维护

### 1. 定期更新

```bash
# 更新 pip
python -m pip install --upgrade pip

# 更新依赖
pip install -r requirements.txt --upgrade

# 更新开发工具
pip install black flake8 mypy isort --upgrade
```

### 2. 环境备份

```bash
# 导出当前依赖
pip freeze > requirements-dev.txt

# 备份配置文件
cp config/config.json config/config.json.backup
```

### 3. 清理环境

```bash
# 清理 pip 缓存
pip cache purge

# 清理临时文件
find . -type f -name "*.pyc" -delete
find . -type d -name "__pycache__" -delete

# 清理日志
rm -rf logs/*
```

通过按照本指南配置开发环境，您应该能够顺利地进行服务监控系统的开发工作。如遇到问题，请参考常见问题解决部分或寻求社区帮助。
