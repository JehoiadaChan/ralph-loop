# 开发者指南

本文档面向 Ralph Loop 项目的开发者，包含开发环境配置、代码规范、测试等内容。

## 📋 目录

- [开发环境设置](#开发环境设置)
- [代码质量工具](#代码质量工具)
- [项目结构](#项目结构)
- [依赖管理](#依赖管理)
- [常用命令](#常用命令)

---

## 开发环境设置

### 1. 创建虚拟环境

```bash
# Linux/Mac
python3 -m venv .venv

# Windows
python -m venv .venv
```

### 2. 激活虚拟环境

```bash
# Linux/Mac
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3. 安装项目和开发依赖

```bash
pip install -e ".[dev]"
```

### 4. 验证安装

```bash
# 检查工具版本
black --version
isort --version
pylint --version

# 测试命令行工具
ralph-loop --help
```

---

## 代码质量工具

本项目使用以下代码质量工具，配置在 `pyproject.toml` 中：

### Black - 代码格式化

- **行长度**: 88 字符
- **目标 Python 版本**: 3.8+
- **自动格式化**: VSCode 保存时自动执行

### isort - 导入排序

- **配置文件**: 与 Black 兼容 (`profile = "black"`)
- **行长度**: 88 字符
- **第一方模块**: `src`

### Pylint - 代码静态检查

- **最大行长度**: 88 字符
- **Src 布局支持**: 通过 `init-hook` 配置
- **禁用警告**: 部分非关键警告已禁用（见配置）

### VSCode 集成

项目包含 `.vscode/settings.json`，提供：
- ✅ 保存时自动格式化（Black）
- ✅ 保存时自动排序导入（isort）
- ✅ 实时代码检查（Pylint）
- ✅ 88 字符标尺线

---

## 项目结构

```
python/
├── src/                    # 源代码目录
│   ├── core/              # 核心模型和工具
│   │   ├── models/        # 数据模型 (Task, Config, State等)
│   │   ├── utils/         # 工具函数 (JSON, 时间处理)
│   │   └── exceptions.py  # 自定义异常
│   ├── execution/         # 任务执行引擎
│   │   ├── task_executor.py
│   │   ├── prompt_builder.py
│   │   └── agent_executor.py
│   ├── infrastructure/    # 基础设施层
│   │   ├── config.py      # 配置解析
│   │   └── workspace.py   # 工作空间管理
│   ├── managers/          # 管理器层
│   │   ├── task_manager.py
│   │   ├── state_manager.py
│   │   └── progress_manager.py
│   └── runner.py          # 主入口文件
├── docs/                  # 文档目录
│   └── DEVELOPMENT.md     # 开发者指南（本文件）
├── examples/              # 示例文件
├── pyproject.toml         # 项目配置
├── .vscode/               # VSCode 配置
└── README.md              # 用户文档
```

### 架构说明

- **Core 层**: 纯数据模型和工具函数，无业务逻辑
- **Infrastructure 层**: 配置解析、工作空间管理等基础设施
- **Managers 层**: 负责状态管理和持久化（类似 Repository 模式）
- **Execution 层**: 任务执行引擎和 AI 代理集成
- **Runner**: 协调各层的入口点

---

## 依赖管理

### 添加新的开发依赖

编辑 `pyproject.toml` 中的 `[project.optional-dependencies]` 部分：

```toml
[project.optional-dependencies]
dev = [
    "black>=24.0",
    "isort>=5.13",
    "pylint>=3.2",
    "your-new-package>=1.0",  # 新增依赖
]
```

然后重新安装：

```bash
pip install -e ".[dev]"
```

### 添加运行时依赖

编辑 `pyproject.toml` 中的 `[project.dependencies]` 部分（如果有的话）。

---

## 常用命令

```bash
# 手动格式化代码
black src/

# 手动排序导入
isort src/

# 运行代码检查
pylint src/

# 退出虚拟环境
deactivate
```

---

## 配置说明

所有工具配置都在 `pyproject.toml` 中：
- `[tool.black]` - Black 配置
- `[tool.isort]` - isort 配置  
- `[tool.pylint]` - Pylint 配置（含 src 布局支持）
- `[tool.setuptools.packages.find]` - 包发现配置

详细配置说明请查看 `pyproject.toml` 文件中的注释。
