# 示例文件

本目录包含 Ralph Loop 的示例任务文件,用于快速上手和测试。

## 📁 文件说明

### task.json

基础任务列表示例,包含两个简单的文件创建任务:

```json
{
  "tasks": [
    {
      "id": "T-001",
      "title": "新增 tmp1 文件",
      "description": "在当前目录新增 tmp1 文件"
    },
    {
      "id": "T-002",
      "title": "新增 tmp2 文件",
      "description": "在当前目录新增 tmp2 文件"
    }
  ]
}
```

## 🚀 使用方法

```bash
# 使用示例任务文件运行 Ralph Loop
ralph-loop --task-file ./examples/task.json

# 指定最大迭代次数
ralph-loop --task-file ./examples/task.json --max-iterations 5

# 指定 AI 代理类型
ralph-loop --task-file ./examples/task.json --agent codex
```

## 📝 任务文件格式

任务文件是一个 JSON 文件,包含 `tasks` 数组,每个任务对象包含:

- `id`: 任务唯一标识符(字符串)
- `title`: 任务标题(字符串)
- `description`: 任务详细描述(字符串)
- `status`: 任务状态(可选): `"pending"`, `"running"`, `"done"`, `"failed"`
- `started_at`: 开始时间(可选,ISO 8601 格式)
- `ended_at`: 结束时间(可选,ISO 8601 格式)

## 💡 提示

1. **首次使用**: 建议先运行此示例文件,验证环境配置是否正确
2. **自定义任务**: 复制此文件并修改,创建你自己的任务列表
3. **状态管理**: Ralph Loop 会自动更新任务状态和时间戳,无需手动维护
