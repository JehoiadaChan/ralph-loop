# Ralph Loop - 自动化任务执行循环系统

一个基于 AI 代理的自动化任务执行循环系统，能够持续迭代执行任务直到完成。

## ✨ 特性

- 🔄 **自动循环执行**: 持续选择并执行任务，直到所有任务完成
- 🤖 **多 AI 代理支持**: 支持 Codex 等多种 AI 代理
- 📊 **状态管理**: 完整的任务状态跟踪和进度管理
- 💾 **持久化存储**: 自动保存执行状态和进度
- ⚙️ **灵活配置**: 支持自定义最大迭代次数和任务文件

## 🚀 快速开始

### 安装

```bash
# 创建并激活虚拟环境
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate  # Windows

# 安装项目
pip install -e .
```

### 使用示例任务

```bash
# 运行示例任务（推荐首次使用）
ralph-loop --task-file ./examples/task.json

# 指定最大迭代次数
ralph-loop --task-file ./examples/task.json --max-iterations 5

# 指定 AI 代理类型
ralph-loop --task-file ./examples/task.json --agent codex
```

### 使用自定义任务文件

```bash
# 运行你自己的任务文件
ralph-loop --task-file ./my-tasks.json

# 更多选项
ralph-loop --task-file ./my-tasks.json --max-iterations 10 --agent codex
```

📖 **任务文件格式**: 查看 [examples/README.md](examples/README.md) 了解任务文件的格式和更多示例。

## 📖 使用方法

### 命令行参数

```bash
ralph-loop [OPTIONS]

选项:
  --task-file PATH      任务文件路径（必需）
  --max-iterations N    最大迭代次数（可选）
  --agent NAME          AI 代理类型，如 codex（可选）
  --state-file PATH     状态文件路径（可选，默认自动生成）
  --progress-file PATH  进度文件路径（可选，默认自动生成）
```

### 退出码

- `0`: 正常结束，所有任务已完成
- `1`: 验证失败（参数或配置错误）
- `2`: 达到最大迭代次数，仍有未完成任务
- `3`: 执行器异常

## 📁 项目结构

```
python/
├── src/                    # 源代码
│   ├── core/              # 核心模型和工具
│   ├── execution/         # 任务执行引擎
│   ├── infrastructure/    # 基础设施层
│   ├── managers/          # 管理器层
│   └── runner.py          # 主入口
├── docs/                  # 文档
│   └── DEVELOPMENT.md     # 开发者指南
├── examples/              # 示例文件
├── pyproject.toml         # 项目配置
└── README.md              # 本文件
```

## 🔗 相关文档

- **[开发者指南](docs/DEVELOPMENT.md)** - 开发环境设置、代码规范、依赖管理等
- **[示例说明](examples/README.md)** - 任务文件格式和示例